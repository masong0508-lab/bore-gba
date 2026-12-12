/* Sample input independently of render and physics cadence. An unconsumed
 * combat press survives a skipped simulation step or impact freeze.
 * The most recent press replaces a pending one, preserving its own held
 * modifiers rather than OR-ing unrelated presses into a throw. */
#ifndef BORE_FIGHT_INPUT_H
#define BORE_FIGHT_INPUT_H
#include <stdint.h>
typedef struct {uint16_t press,held;} FightInput;
static inline void fight_input_clear(FightInput *p){p->press=0;}
static inline void fight_input_latch(FightInput *p,uint16_t held,uint16_t pressed,uint16_t mask){
    uint16_t edge=pressed&mask;
    if(edge){p->press=edge;p->held=held;}
}
static inline uint16_t fight_input_take(FightInput *p,uint16_t held,uint16_t *stepHeld){
    uint16_t edge=p->press;
    *stepHeld=edge?p->held:held;p->press=0;return edge;
}
#endif
