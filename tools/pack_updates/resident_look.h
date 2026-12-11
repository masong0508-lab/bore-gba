/* Shared read-only projection of the December 9 native BORE look.
 * These indices and tables are inherited from EP5's original resident
 * importer. The adapter never writes the native look or battery save.
 * This is an intentionally limited sprite representation, not a new Sim. */
#ifndef BORE_RESIDENT_LOOK_H
#define BORE_RESIDENT_LOOK_H
typedef struct { unsigned char v[6]; } BoreResidentLook;
static BoreResidentLook boreResidentLook(const unsigned char *l){
 static const unsigned char hair[15]={0,1,2,3,4,5,1,6,7,2,6,6,4,0,5};
 static const unsigned char build[30]={1,2,3,3,0,2,0,2,1,0,2,3,2,2,0,2,1,2,1,0,2,2,0,2,3,0,1,3,2,1};
 static const unsigned char skin[24]={1,2,3,4,5,5,5,1,0,1,2,2,3,3,4,4,0,1,2,5,5,5,3,0};
 BoreResidentLook a={{skin[l[1]%24],hair[l[5]%15],l[15]%6,
          l[24]?2:l[17]?3:l[2]%2,build[l[0]%30],l[18]%5}};
 return a;
}
#endif
