/* Native EP4 Rival Circuit rules, shared by the 2D and BALLZ controllers.
 * Five authored cards: three classic trios, a five-bout comeback cup
 * and a nine-rival grand circuit. Each bout is one round.
 * No career events, persistent state or automatic championship awards. */
#ifndef BORE_RIVAL_CIRCUIT_H
#define BORE_RIVAL_CIRCUIT_H
enum { BF_RULE_PRACTICE=0, BF_RULE_COMEBACK=1, BF_RULE_CIRCUIT=2 };
typedef struct { unsigned char card,bout,wins; } BfCircuit;
enum { BF_CIRCUITS=5, BF_CIRCUIT_MAX=9 };
static const unsigned char bfCircuitSize[BF_CIRCUITS]={3,3,3,5,9};
static const unsigned char bfCircuitLineup[BF_CIRCUITS][BF_CIRCUIT_MAX]={
    {0,1,2},{4,3,5},{6,7,8},
    {0,3,5,6,8},                  // Comeback Cup: the final rival starts ahead.
    {1,4,0,5,2,7,3,6,8}          // Grand Circuit: all nine rivals, different order.
};
static inline int bfCircuitLength(const BfCircuit*c){
    return c->card<BF_CIRCUITS?bfCircuitSize[c->card]:0;
}
static inline int bfCircuitTarget(const BfCircuit*c){return (bfCircuitLength(c)+1)/2;}
static inline int bfCircuitRule(const BfCircuit*c){
    return c->card==3&&c->bout==4?BF_RULE_COMEBACK:BF_RULE_CIRCUIT;
}
static inline int bfCircuitStart(BfCircuit*c,int card){
    if(card<0||card>=BF_CIRCUITS)return 0;
    c->card=(unsigned char)card;c->bout=c->wins=0;return 1;
}
static inline int bfCircuitRival(const BfCircuit*c){
    return c->bout<bfCircuitLength(c)?bfCircuitLineup[c->card][c->bout]:-1;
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
