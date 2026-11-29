// Compare zoom terrain and creatures byte for byte against their old
// renderers, and check VRAM after incremental uploads. No emulator is needed.
// gcc -O2 -DNDSSHIM -DGG_HQVOX -DGG_ZOOM_TEST -DGG_ZOOM_COUNT_SAMPLES \
//     -finstrument-functions -Icompat -Isource -include unistd.h \
//     pc_zoom_perf.c -lm -o /tmp/gg_zoom_perf && /tmp/gg_zoom_perf
#define main ds_main
#include "source/main.c"
#undef main
#include <stdio.h>
#include <stddef.h>
static u8 zoomExpected[sizeof gbuf], zoomSaved[256*ZH];
static int errors;
#define CK(ok,msg) do { if(!(ok)){ fprintf(stderr,"ZOOM FAIL: %s\n",msg); errors++; } } while(0)
void shimInput(int frame,int*held,int*tx,int*ty){ (void)frame; *held=*tx=*ty=0; }
void shimPresent(void){}

#ifdef GG_ZOOM_COUNT_SAMPLES
// Measure entry to the real sprite sampler, including inlined calls, without
// adding counters to the game. The reference and test calls have separate deltas.
static unsigned spriteSamples;
__attribute__((no_instrument_function))
void __cyg_profile_func_enter(void *fn,void *caller){
    (void)caller;
    if(fn==(void*)gfxSprIdx) spriteSamples++;
}
__attribute__((no_instrument_function))
void __cyg_profile_func_exit(void *fn,void *caller){ (void)fn; (void)caller; }
#endif

static void legacyTerrain(void){
    zScale(); int S=zS_, sh=zSh_, ox=zOx(), oy=zOy();
    int tx0=ox>>sh,tx1=(ox+255)>>sh;
    memset(gbuf,0,256*ZH);
    int r8=sh-3;
    for(int sy=0;sy<ZH;sy++){
        int v=oy+sy, ty=v>>sh;
        if(ty<0||ty>=WH) continue;
        int ry=(v&(S-1))>>r8;
        u8*d=gbuf+sy*256;
        for(int tx=tx0;tx<=tx1;tx++){
            if(tx<0||tx>=WW) continue;
            const u8*a=zArtOf(tx,ty)+ry*8;
            int sx=(tx<<sh)-ox;
            for(int i=0;i<8;i++){
                u8 c=a[i], dummy=c; (void)dummy;
                int x0=sx+(i<<r8);
                for(int q=0;q<(1<<r8);q++){
                    int xx=x0+q;
                    if((unsigned)xx<256) d[xx]=c;
                }
            }
        }
    }
}
static void checkTiles(void){
    const u8*tiles=(const u8*)BG_TILE_RAM(1);
    for(int ty=0;ty<ZH/8;ty++) for(int tx=0;tx<32;tx++){
        const u8*t=tiles+(ty*32+tx)*64;
        for(int y=0;y<8;y++){
            const u8*src=gbuf+(ty*8+y)*256+tx*8;
            if(memcmp(t+y*8,src,8)){
                fprintf(stderr,"VRAM differs at tile (%d,%d), row %d\n",tx,ty,y);
                errors++;return;
            }
        }
    }
}
static void testZoomMinimum(void){
    zSet(Z_NORMAL);
    zSet(Z_VFAR);
    zSet(zl-1);
#ifdef __3DS__
    CK(zl==Z_PLANET&&view3d,"3DS must retain the globe");
#else
    CK(zl==Z_VFAR&&zBmp&&!view3d,"DS/DSi zoom controls must stop at the widest flat view");
    zSet(Z_PLANET);
    CK(zl==Z_VFAR&&zBmp&&!view3d,"direct zoom requests must remain flat on DS/DSi");
#endif
    zSet(Z_NORMAL);
}
static void testLegacyGlobeSave(void){
    char path[]="/tmp/gg-legacy-globe.XXXXXX";
    int fd=mkstemp(path);
    CK(fd>=0,"create temporary legacy zoom save");
    if(fd<0) return;
    close(fd);

    zSet(Z_NORMAL);
    camX=137;
    camY=205;
    int saved=saveGameRaw(path);
    FILE *f=saved?fopen(path,"r+b"):NULL;
    CK(f!=NULL,"write legacy zoom save fixture");
    if(f){
        int patched=!fseek(f,offsetof(SaveHdr,pad_)+2,SEEK_SET)
                    &&fputc(Z_PLANET,f)!=EOF;
        if(fclose(f)) patched=0;
        CK(patched,"set legacy globe zoom in fixture");
        if(patched){
            zSet(Z_CLOSE);
            zcx+=48;
            zcy+=24;
            zSyncCam();
            CK(loadGameRaw(path),"load legacy zoom save from a different camera");
#ifdef __3DS__
            CK(zl==Z_PLANET&&view3d,"3DS opens the globe setting recorded in the save");
#else
            CK(zl==Z_NORMAL&&!zBmp&&!view3d,"DS/DSi restore a legacy globe save in normal flat view");
            CK(camX==137&&camY==205,"legacy globe save restores its last map position");
#endif
        }
    }
    remove(path);
}
static void testNear(int level){
    zSet(level); tick=200; zForce=1; zArtLookups=0;
    CK(zDraw()==1,"initial zoom draw missing");
    int lookups=zArtLookups;
    CK(lookups<=240,"art resolved once per tile row (rather than once per scanline)");
    memcpy(zoomSaved,gbuf,sizeof zoomSaved);
    legacyTerrain();
    CK(!memcmp(zoomSaved,gbuf,sizeof zoomSaved),"CLOSE/MICRO terrain differs from original pixel output");
    memcpy(gbuf,zoomSaved,sizeof zoomSaved);
    // Reinitializing the tile signatures models re-entering bitmap mode:
    // the first upload must be complete even when the previous zoom was
    // rendered with different tile art.
    zTileHashValid=0;
    int uploaded=zUploadN, skipped=zSkipN;
    zFlush(); CK(zUploadN-uploaded==32*(ZH/8),"first zoom flush must populate every tile");
    checkTiles();
    uploaded=zUploadN; skipped=zSkipN;
    zFlush();
    CK(zUploadN==uploaded&&zSkipN-skipped==32*(ZH/8),"identical picture must skip every VRAM upload");
    tick=201; CK(zDraw()==0,"interleaved close frame should skip composition");
    tick=202; CK(zDraw()==1,"next close frame should refresh animation");
    uploaded=zUploadN; zFlush(); CK(zUploadN==uploaded,"unchanged image should need no VRAM uploads");
    zForce=1; CK(zDraw()==1,"forced edit must repaint immediately");
    zFlush();checkTiles();
    printf("zoom %s: %d art lookups, first upload 672, unchanged upload 0\n",zNm[level],lookups);
}
static void testCitizenBounds(void){
    // Exercise the complete clipping/color path, not just the pixel helper:
    // every civilization, both gait phases, both detailed zooms and four
    // edge positions. Nothing may spill into an adjacent cell or row.
    static const int shapes[8]={5,24,25,26,27,28,29,30};
    static const int pos[4][2]={{96,48},{-7,-7},{250,48},{96,163}};
    int oldA=sp[0].a;nCr=1;memset(&cr[0],0,sizeof cr[0]);
    cr[0].sp=0;cr[0].alive=1;crId[0]=17;crFl[0]=0;
    for(int race=0;race<8;race++){
        int ai=-1;for(unsigned j=0;j<sizeof arch/sizeof *arch;j++)if(arch[j].shape==shapes[race]){ai=(int)j;break;}
        CK(ai>=0,"civilized shape absent from catalogue");if(ai<0)continue;sp[0].a=(u16)ai;
        for(int S=16;S<=32;S+=16)for(int phase=0;phase<4;phase++)for(int edge=0;edge<4;edge++){
            int px=pos[edge][0],py=pos[edge][1];
            if(edge==2)px=256-S/2;if(edge==3)py=ZH-S/2;
            memset(gbuf,85,256*ZH);tick=(phase&1)*8+(phase>>1)*2;cr[0].ox=1;cr[0].oy=0;
            zCrit(0,px-S/8,py,S); // neutralize the world's sub-tile move
            int spill=0,ink=0,grounded=0;
            for(int y=0;y<ZH;y++)for(int x=0;x<256;x++){
                int in=x>=px&&x<px+S&&y>=py&&y<py+S;
                if(gbuf[y*256+x]!=85){ink++;if(!in)spill++;}
                if(in&&y==py+S-1&&gbuf[y*256+x]==UIP(U_SHADOW))grounded++;
            }
            CK(ink>0,"clipped citizen disappeared");CK(spill==0,"citizen art spills beyond its world cell");
            if(edge==0)CK(grounded>0,"walking citizen boots float above the cell floor");
        }
    }
    cr[0].ox=0;sp[0].a=(u16)oldA;
}

// Snapshot of zCrit before it skipped the unused 8x8 sprite. Keep this
// independent of the live branch selection and drawing order.
static void legacyCreature(int i,int px,int py,int S){
    const Cr*c=&cr[i]; const Sp*s=&sp[c->sp]; const Arch*A=&arch[s->a]; int fam=creatureFamily(c);
    if(S<=2){ zRect(px,py,2,2,zCol(fam,0)); return; }
    int mv=(c->ox||c->oy); int fr=mv?(((tick>>3)+i)&1):0; int flip=0; if(!mv) fr=0;
    int gx=c->ox*S/8, gy=c->oy*S/8; px+=gx; py+=gy;
    u8 g[64]; for(int y=0;y<8;y++)for(int x=0;x<8;x++){
        int p=gfxSprIdx(A->shape,fr,flip?7-x:x,y);
        g[y*8+x]=(u8)(p==4?UIP(U_WHITE):p==7?UIP(U_SHADOW):
            p==2||p==6?zCol(fam,1):p==3?zCol(fam,2):p?zCol(fam,0):0);
    }
    if(S>=16){ int sh=S/8; for(int r=0;r<sh;r++){ int yy=py+S-sh+r; for(int xx=px+S/8+r;xx<px+S-S/8-r;xx++){ if((unsigned)xx<256&&(unsigned)yy<ZH){ u8 v=gbuf[yy*256+xx]; if(v<128) gbuf[yy*256+xx]=(u8)((v&~7)|((v&7)>2?(v&7)-3:0)); } } } }
    if(S>=16&&mv&&((tick>>1)&1)&&gfxCitizenRace(A->shape)<0) py-=S/16;
    if(S==4){ for(int dy=0;dy<4;dy++) for(int dx=0;dx<4;dx++){ int c2=g[(dy*2)*8+dx*2]; if(!c2) c2=g[(dy*2)*8+dx*2+1]; if(!c2) c2=g[(dy*2+1)*8+dx*2]; if(!c2) c2=g[(dy*2+1)*8+dx*2+1]; if(c2) zPut(px+dx,py+dy,c2); } }
    else if(S>=16&&gfxCitizenRace(A->shape)>=0){
        int race=gfxCitizenRace(A->shape),k=S/16;
        for(int y=0;y<16;y++)for(int x=0;x<16;x++){
            int p=gfxCitizenPix(race,fr,(int)(crId[i]&3u),x,y);if(!p)continue;
            int c2=p==4?UIP(U_WHITE):p==7?UIP(U_SHADOW):p==2?zCol(fam,1):
                p==3?128+race:p==8?PX_ROOFL+race:p==9?PX_ROOFD+race:
                p==6?zCol(fam,1):zCol(fam,0);
            zRect(px+x*k,py+y*k,k,k,c2);
        }
    }
    else { int k=S/8; for(int y=0;y<8;y++) for(int x=0;x<8;x++){ int c2=g[y*8+x]; if(c2) zRect(px+x*k,py+y*k,k,k,c2); } }
    if((c->rk||(crFl[i]&FL_EVOLVED))&&S>=16){ int cc=c->rk==2?UIP(U_RED):c->rk?UIP(U_GOLD):UIP(U_CYAN); zRect(px+S/2-S/8,py-S/8,S/4,S/8,cc); zRect(px+S/2-S/4,py-S/4+1,S/8,S/8,cc); zRect(px+S/2+S/8,py-S/4+1,S/8,S/8,cc); }
    if((DISEASE(&cr[i])==1||DISEASE(&cr[i])==3)&&S>=16&&((tick>>2)&1)) zRect(px+S*5/8,py-S/8,S/4,S/4,UIP(DISEASE(&cr[i])==3?U_PURPLE:U_GREEN));
    if(S>=16&&c->wep){ zRect(px+(flip?0:S-S/8),py+S/4,S/8,S/2,UIP(U_LGREY)); }
}

static void creatureBackground(void){
    // Terrain darkens under the shadow, while higher palette colors stay put.
    memset(gbuf,85,128*ZH);
    memset(gbuf+128*ZH,141,128*ZH);
    memset(gbuf+256*ZH,173,sizeof gbuf-256*ZH);
}

static void testCreatureRendering(void){
    // All eight citizen races, and animals with old two-frame, mirrored-row,
    // and fixed-row art (deer, wolf, crab). The ghoul uses detailed human art.
    static const struct { int archetype,detailedArt; } kinds[]={
        {0,1},{1,1},{2,1},{3,1},{4,1},{5,1},{6,1},{7,1},
        {10,0},{12,0},{39,0},{ARCH_A+1,1}
    };
    static const struct { int tick,ox,oy,rk,flags,sick,wep; } phases[]={
        {0,0,0,0,0,0,0},
        {12,1,-1,1,0,1,1},
        {6,-1,1,2,0,3,0},
        {10,0,1,0,FL_EVOLVED,1,1}
    };
    unsigned fixtures=0;
#ifdef GG_ZOOM_COUNT_SAMPLES
    unsigned detailed=0,oldDetailedSamples=0,newDetailedSamples=0;
    unsigned fallback=0,oldFallbackSamples=0,newFallbackSamples=0;
    int exactSampling=1;
#endif
    for(unsigned a=0;a<sizeof kinds/sizeof *kinds;a++){
        int ai=kinds[a].archetype;
        int species=ai<8?ai:8+(ai-8)*16+5;
        for(int S=4;S<=32;S*=2)for(unsigned phase=0;phase<sizeof phases/sizeof *phases;phase++){
            cr[0]=(Cr){.sp=(u16)species,.alive=1,.ox=phases[phase].ox,.oy=phases[phase].oy,
                       .rk=phases[phase].rk,.sick=phases[phase].sick,.wep=phases[phase].wep};
            tick=phases[phase].tick; crFl[0]=phases[phase].flags; crId[0]=16+phase;
            // Interior, left/top corner, right edge, bottom edge.
            const int pos[4][2]={{96,48},{-S/3,-S/3},{256-S/2,48},{96,ZH-S/2}};
            for(int edge=0;edge<4;edge++){
                int px=pos[edge][0]-cr[0].ox*S/8,py=pos[edge][1]-cr[0].oy*S/8;
                creatureBackground();
#ifdef GG_ZOOM_COUNT_SAMPLES
                unsigned before=spriteSamples;
#endif
                legacyCreature(0,px,py,S);
#ifdef GG_ZOOM_COUNT_SAMPLES
                unsigned oldSamples=spriteSamples-before;
                before=spriteSamples;
#endif
                memcpy(zoomExpected,gbuf,sizeof gbuf);
                creatureBackground();
                zCrit(0,px,py,S);
#ifdef GG_ZOOM_COUNT_SAMPLES
                unsigned newSamples=spriteSamples-before;
                int detail=kinds[a].detailedArt&&S>=16;
                exactSampling&=oldSamples==64&&newSamples==(detail?0u:64u);
                if(detail){ detailed++; oldDetailedSamples+=oldSamples; newDetailedSamples+=newSamples; }
                else { fallback++; oldFallbackSamples+=oldSamples; newFallbackSamples+=newSamples; }
#endif
                if(memcmp(zoomExpected,gbuf,sizeof gbuf)){
                    fprintf(stderr,"ZOOM FAIL: %s (%d pixels, phase %u, edge %d) differs from the old renderer\n",
                            arch[ai].nm,S,phase,edge);
                    errors++;
                }
                fixtures++;
            }
        }
    }
    printf("zoom creatures: %u pixel comparisons\n",fixtures);
#ifdef GG_ZOOM_COUNT_SAMPLES
    printf("zoom creature samples: %u -> %u (%u detailed draws), %u -> %u (%u legacy draws)\n",
           oldDetailedSamples,newDetailedSamples,detailed,oldFallbackSamples,newFallbackSamples,fallback);
    CK(exactSampling,"only detailed art draws must skip the 64 legacy sprite samples");
#endif
}
int main(void){
    mapPtr=(u16*)bgGetMapPtr(0);
    mapPtr1=(u16*)bgGetMapPtr(bgInit(1,BgType_Text8bpp,BgSize_T_256x256,4,1));
    planetSize=192; rs=43897; makeSpecies(); makeItems(); newWorld();
    // Isolate terrain so exact image equivalence is testable; sprite overlays
    // are tested via the complete VRAM-vs-framebuffer check below.
    nCr=0; memset(occ,0,sizeof occ); for(int b=0;b<8;b++) boat[b].on=0;
    camX=WW*4; camY=WH*4; zl=Z_NORMAL; zKey=-1;
    testZoomMinimum();
    testNear(Z_CLOSE);
    testNear(Z_MICRO);
    // Move the view, edit the ground and draw a creature to exercise the
    // partial-tile edges and upload signatures after scene changes.
    zcx+=13; zcy+=8; zClamp(); zSyncCam();
    {int tx=zcx/8,ty=zcy/8; world[ty][tx]=T_SAND;
     Cr*c=&cr[0]; memset(c,0,sizeof *c); c->sp=0; c->x=(coord_t)tx; c->y=(coord_t)ty; c->alive=1; nCr=1; occ[ty][tx]=1;}
    tick+=2; zForce=1; CK(zDraw()==1,"moving camera / changing world must repaint");
    zFlush();checkTiles();
    zSet(Z_FAR);tick+=4;CK(zDraw()==1,"far view failed");zFlush();checkTiles();
    testLegacyGlobeSave();
    testCitizenBounds();
    testCreatureRendering();
    printf(errors?"ZOOM PERF FAIL (%d errors)\n":"ZOOM PERF OK\n",errors);
    return errors?1:0;
}
