/* Compute the original ROOM target without scanning out-of-bounds tiles
 * or decoding each furniture character through a long branch chain.
 * This helper has no mutable cache: building, moving, changing floors and
 * loading another lot take effect on the very next room update. */
#ifndef BORE_ROOM_SCORE_H
#define BORE_ROOM_SCORE_H
static const unsigned short simRoomKind[128]={
 ['F']=1, ['T']=2, ['S']=4, ['H']=8,
 ['C']=16, ['U']=16, ['V']=32, ['G']=32,
 ['Q']=64, ['R']=64, ['A']=64, ['v']=128, ['b']=256, ['q']=512,
 ['c']=1024, ['m']=1024, ['r']=2048, ['l']=2048, ['p']=2048,
 ['o']=2048, ['u']=2048, ['t']=4096, ['h']=4096, ['d']=4096,
 ['i']=4096, ['y']=4096
};
static int simRoomTarget(const char map[MH][MW+1],int tx,int ty){
 int x0=tx-SIM_ROOM_R,x1=tx+SIM_ROOM_R;
 int y0=ty-SIM_ROOM_R,y1=ty+SIM_ROOM_R;
 if(x0<0)x0=0;
 if(y0<0)y0=0;
 if(x1>=MW)x1=MW-1;
 if(y1>=MH)y1=MH-1;
 unsigned kinds=0;
 int distinct=0,items=0;
 for(int y=y0;y<=y1;y++){
  const char *row=map[y];
  for(int x=x0;x<=x1;x++){
   unsigned c=(unsigned char)row[x];
   unsigned kind=c<128?simRoomKind[c]:0;
   if(!kind)continue;
   if(items<5)items++;
   if(!(kinds&kind)){
    kinds|=kind;
    /* Five distinct pieces necessarily include at least five items.
       More furniture cannot change the capped score of 100. */
    if(++distinct==5)return 100;
   }
  }
 }
 return distinct*16+items*4;
}
#endif
