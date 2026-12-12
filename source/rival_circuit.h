/* Native EP4 Rival Circuit rules, shared by the 2D and BALLZ controllers.
 * Three authored cards, one full-health round against each distinct rival.
 * No career events, persistent state or automatic championship awards. */
#ifndef BORE_RIVAL_CIRCUIT_H
#define BORE_RIVAL_CIRCUIT_H
enum { BF_RULE_PRACTICE=0, BF_RULE_COMEBACK=1, BF_RULE_CIRCUIT=2 };
typedef struct { unsigned char card,bout,wins; } BfCircuit;
static const unsigned char bfCircuitLineup[3][3]={{0,1,2},{4,3,5},{6,7,8}};
static inline int bfCircuitStart(BfCircuit*c,int card){
    if(card<0||card>=3)return 0;
    c->card=(unsigned char)card;c->bout=c->wins=0;return 1;
}
static inline int bfCircuitRival(const BfCircuit*c){
    return c->card<3&&c->bout<3?bfCircuitLineup[c->card][c->bout]:-1;
}
static inline int bfCircuitResult(BfCircuit*c,int result){
    if(bfCircuitRival(c)<0||result<0||result>1)return 0;
    c->wins+=(unsigned char)result;c->bout++;return 1;
}
static inline int bfRoundsNeeded(int rival,int rule){
    return rival>=0&&rule!=BF_RULE_PRACTICE?1:2;
}
static inline int bfStartingHealth(int rival,int rule){
    return rival>=0&&rule==BF_RULE_COMEBACK?25:100;
}
#endif
