/* EP7 handheld housing. Both the linked game and the original-ROM overlay
 * use the same 240x160 coordinates. The LCD owns [52,188) x [46,118).
 * No extra framebuffer, RNG, save fields or animated full-screen pass. */
#ifndef BORE_GOTCHI_CASE_H
#define BORE_GOTCHI_CASE_H

#define GO_INK   RGB(3,4,9)
#define GO_PANEL RGB(5,7,13)
#define GO_MINT  RGB(8,30,25)
#define GO_CORAL RGB(31,10,15)
#define GO_GOLD  RGB(31,25,9)
#define GO_PEARL RGB(29,31,31)

/* One fill per span, so corner rounding does not triple the fill cost. */
static void goInset(int x,int y,int w,int h,u16 color){
    rect(x+2,y,w-4,1,color);
    rect(x+1,y+1,w-2,1,color);
    rect(x,y+2,w,h-4,color);
    rect(x+1,y+h-2,w-2,1,color);
    rect(x+2,y+h-1,w-4,1,color);
}

/* Light from upper left. The lower rim and right edge are in shadow.
 * Draw only the two exposed shoulders alongside the LCD assembly. */
static void goHousing(void){
    static const u8 shoulder[]={31,25,21,18,16,14,12,11,10,9,8,7,7,6,6,5,5,4,4,4,4,3};
    rect(0,0,240,160,GO_INK);
    for(int row=0;row<145;row++){
        int y=10+row,edge=row<=72?row:144-row;
        int x=edge<22?shoulder[edge]:3;
        int shade=row>>4;
        u16 body=RGB(31-shade,14-shade,19+shade/2);
        if(row==0)body=RGB(31,22,21);
        else if(row<3)body=RGB(31,27,25);
        else if(row>139)body=RGB(13,4,12);
        else if(row>136)body=RGB(19,5,16);
        if(y<17||y>=151)rect(x,y,240-2*x,1,body);
        else{
            rect(x,y,45-x,1,body);
            rect(195,y,45-x,1,body);
        }
        if(row>=3&&row<=139){
            rect(x,y,2,1,RGB(31,21-shade,23));
            rect(236-x,y,4,1,RGB(18,5,15));
        }
    }
    for(int side=0;side<2;side++){
        int x=side?198:14;
        goInset(x,45,28,74,RGB(31,19,21));
        goInset(x,43,28,74,GO_INK);
        goInset(x+2,45,24,70,GO_PANEL);
        for(int j=0;j<3;j++){
            int y=125+4*j;
            rect(x+5,y+1,18,2,RGB(31,15,20));
            rect(x+5,y,18,2,RGB(10,3,12));
        }
    }
    goInset(45,16,150,136,RGB(31,20,23));
    goInset(45,15,150,136,GO_INK);
    rect(47,17,146,132,GO_PANEL);
    rect(49,17,142,1,RGB(13,16,21));
    goInset(50,44,140,76,GO_INK);
    goInset(51,45,138,74,RGB(12,17,19));
    rect(52,46,136,72,RGB(17,26,21));
    for(int i=0;i<2;i++){
        int x=i?205:21;
        /* A bite and a heart identify the two four-step meters. */
        static const u8 badge[2][8]={{48,12,54,127,63,127,62,20},
                                    {54,127,127,127,62,28,8,0}};
        for(int y=0;y<8;y++)for(int col=0;col<7;col++)
            if((badge[i][y]>>col)&1)rect(x+2*col,52+2*y,2,2,i?GO_CORAL:GO_MINT);
    }
}

/* Dynamic area is disjoint from the icons, captions and LCD. The birth
 * progress strip is always cleared, including the first frame after hatch. */
static void goMeters(int hunger,int happy,int egg,unsigned age){
    for(int side=0;side<2;side++){
        int x=side?203:19;
        int level=side?happy:hunger;
        for(int i=0;i<4;i++){
            int y=102-i*9;
            int filled=i<level;
            rect(x,y,18,6,filled?(side?GO_CORAL:GO_MINT):RGB(8,10,17));
            rect(x+1,y,16,1,filled?GO_PEARL:RGB(12,14,20));
        }
    }
    rect(62,41,116,2,GO_PANEL);
    if(egg&&age)rect(62,41,age<20?age*116/20:116,2,GO_GOLD);
}
#endif
