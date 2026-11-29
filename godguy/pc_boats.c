// PC test: docks get built on shores and boats carry settlers to new shores, founding villages; boats survive a save, and a save without the boat trailer (an old one) still loads
#define _POSIX_C_SOURCE 200809L
#define PCTEST 1
#include <stdlib.h>
#include <unistd.h>
#include "source/main.c"
// The v11 mandatory prefix ends after the journal. This fixture also keeps
// the favorites, settings, hazards and biomes written before boats existed.
static int cutBeforeBoats(const char *path,SaveHdr *header){
    FILE *f=fopen(path,"rb");
    if(!f)return 0;
    int ok=fread(header,sizeof *header,1,f)==1&&header->ver==14&&saveHeaderValid(header);
    if(ok){
        header->ver=11;
        ok=savePreflight(f,header)&&
           saveSkip(f,8*sizeof(u32)+sizeof favVil+8+600+40)&&
           saveWord(f,0x31584747u)&&saveWord(f,sizeof gx)&&saveSkip(f,sizeof gx+2*sizeof(u32))&&
           saveWord(f,0x31484747u)&&saveWord(f,sizeof(Hz))&&saveSkip(f,sizeof hz)&&
           saveWord(f,0x31424747u)&&saveSkip(f,(u32)header->gw*header->gw/4+8*sizeof(int)+24);
    }
    long start=ftell(f);
    ok=ok&&start>0&&saveWord(f,0x31544747u)&&saveWord(f,sizeof(Boat))&&saveWord(f,0)&&
       saveWord(f,0x314C4747u);
    fclose(f);
    return ok&&truncate(path,start)==0;
}
int main(void){
  char temp[]="/tmp/gg-boats-XXXXXX";
  if(!mkdtemp(temp)||chdir(temp))return 1;
  int docks=0, launched=0, founded=0, maxv=0; planetSize=192; cShape=3; rs=77u; makeSpecies(); makeItems(); newWorld(); monOn=0;
  for(int t=1;t<=40000;t++){ tick=t; year=t/1200; int b0=0; for(int b=0;b<8;b++) b0+=boat[b].on; int v0=nVilOn; simulate(); int b1=0; for(int b=0;b<8;b++) b1+=boat[b].on; if(b1>b0) launched++; if(nVilOn>v0&&b1<b0) founded++; if(nVilOn>maxv) maxv=nVilOn; }
  for(int y=0;y<WH;y++) for(int x=0;x<WW;x++) docks+=bld[y][x]==B_DOCK;
  int ok=0; for(int i=0;i<jrN;i++) if(strstr(jr[i],"SETTLERS SAIL")) ok++;
  printf("docks %d, boats launched %d, villages founded by boats %d, journal lines %d, villages %d\n",docks,launched,founded,ok,nVilOn);
  // a boat at sea is saved with the world
  memset(boat,0,sizeof boat); boat[0].on=1; boat[0].race=2; boat[0].x=50; boat[0].y=60; boat[0].tx=70; boat[0].ty=80; boat[0].n=3; boat[0].i=1; boat[0].path[0]=1; boat[0].path[1]=2; boat[0].path[2]=3;
  int saved=saveGame("boat.sav");
  boat[0].on=0;
  int kept=saved&&loadGame("boat.sav")&&boat[0].on&&boat[0].x==50&&boat[0].y==60&&
           boat[0].tx==70&&boat[0].ty==80&&boat[0].n==3&&boat[0].i==1&&
           boat[0].path[0]==1&&boat[0].path[1]==2&&boat[0].path[2]==3&&boat[0].race==2;
  int others=0; for(int b=1;b<8;b++) others+=boat[b].on;
  printf("boat kept by save: %s\n",kept&&!others?"yes":"NO");

  memset(boat,0,sizeof boat);
  int vBefore=nVilOn,cBefore=nCr;
  u32 seedBefore=worldSeed;
  SaveHdr legacy;
  int prefix=saveGame("preboat.sav")&&cutBeforeBoats("preboat.sav",&legacy);
  boat[0].on=1;
  worldSeed^=1;
  int rejected=prefix&&!loadGame("preboat.sav")&&boat[0].on&&worldSeed==(seedBefore^1u);
  printf("v14 with missing trailers rejected before changing the world: %s\n",rejected?"yes":"NO");
  // The same prefix is a supported v11 file once its header identifies it.
  FILE *f=prefix?fopen("preboat.sav","r+b"):NULL;
  int marked=f&&fwrite(&legacy,sizeof legacy,1,f)==1;
  if(f&&fclose(f)!=0)marked=0;
  int okOld=marked&&loadGame("preboat.sav");
  int sea=0; for(int b=0;b<8;b++)sea+=boat[b].on;
  printf("v11 without the boat trailer: loads %s, villages %d -> %d, creatures %d -> %d, boats %d\n",
         okOld?"yes":"NO",vBefore,nVilOn,cBefore,nCr,sea);
  int passed=docks>0&&launched>0&&founded>0&&kept&&!others&&rejected&&okOld&&
             nVilOn==vBefore&&nCr==cBefore&&worldSeed==seedBefore&&sea==0;
  remove("boat.sav");remove("preboat.sav");
  if(chdir("/tmp")==0)rmdir(temp);
  puts(passed?"BOATS OK":"BOATS WEAK");
  return !passed;
}
