/* Royal Dispatch beside the retail caravan's eight sale choices. The realm
   simulation stays paused for the whole visit, including the sale menus. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef struct {
    u8 header[12];
    u32 day, rng;
    u16 goods[8];
} Realm;
/* The bridge passes native SP+52 on both engine versions. The original
   frame spans [SP, SP+516). Only the new 532-byte frame owns opening[]. */
typedef struct {
    int units, paid;
    u8 native_local[4];
    long long *purse;  /* native SP+64 */
    u8 native_locals[448];
    u16 opening[8];
} Receipt;
_Static_assert(__builtin_offsetof(Receipt,opening) == 516-52, "trade frame layout");
typedef struct {
    Realm *realm;
    u8 native_fields[32];
    int made[8];
} Sim;
typedef struct {
    Sim *sim; /* native SP+24 */
    u8 native_locals[24];
    Receipt receipt;
} TradeFrame;
_Static_assert(__builtin_offsetof(TradeFrame,receipt) == 52-24, "frame argument");
_Static_assert(__builtin_offsetof(Receipt,purse) == 64-52, "purse pointer");
_Static_assert(__builtin_offsetof(Sim,made) == 36, "simulation ledger");
enum { STANDARD, EXPRESS, GUILD };
typedef struct { int quantity[3], pay; } Batch;
typedef struct {
    int item[3], goal[3], count, quote, target, mode;
} Load;
typedef struct {
    const char *name;
    int first, second, premium, day, target, extra;
} Order;
#include "dispatches.h"

#define MENU ((int (*)(const char *, const char *const *, int))0x0804870d)
#define KEYS ((u16 (*)(void))0x080279c5)
#define WAIT ((void (*)(void))0x08027e09)
#define PRESENT ((void (*)(void))0x08027fa9)
#define RECT ((void (*)(int, int, int, int, u16))0x03000420)
#define TEXT ((int (*)(int, int, const char *, u16, int))0x0300072d)
#define NUMBER ((char *(*)(char *, int))0x080029e9)
#define RGB(r,g,b) ((r) | ((g)<<5) | ((b)<<10))
enum { A=1, B=2, SELECT=4, START=8, RIGHT=16, LEFT=32, R=256, L=512 };
enum { INK=RGB(2,5,12), PANEL=RGB(5,12,20), MINT=RGB(16,30,21),
       GOLD=RGB(31,26,6), WHITE=RGB(31,31,31), DIM=RGB(20,24,28) };
static const char *const goods[] = {"WOOD","STONE","WOOL","CRYSTAL","PLANKS","CUT STONE","CLOTH","POLISHED"};
enum { COUNT=sizeof orders / sizeof orders[0] };

static char *append(char *out, const char *source) {
    while ((*out = *source++))
        ++out;
    return out;
}

static void stock_line(int y, const Realm *realm, int item, int goal, const u16 *opening) {
    char line[48];
    int have = realm->goods[item];
    char *end = append(line, goods[item]);
    if (opening) {
        int sold = opening[item] - have;
        end = NUMBER(append(end, "  SOLD "),sold);
        end = NUMBER(append(end, "/"),goal);
        NUMBER(append(end,"  HAVE "),have);
        TEXT(13,y,line,sold == goal ? MINT : sold > goal || sold+have < goal ? GOLD : WHITE,1);
        /* One crate per unit. Green shipped, blue in store, gold missing. */
        for (int i=0; i<goal; ++i)
            RECT(186+i*4,y+1,3,5,i<sold ? MINT : i<sold+have ? RGB(9,20,30) : GOLD);
        return;
    }
    end = NUMBER(append(end, "  HAVE "), have);
    if (have < 10)
        NUMBER(append(end, "  NEED "), 10-have);
    else
        append(end, "  READY");
    TEXT(13,y,line,have < 10 ? GOLD : MINT,1);
}

static int quote(int item, u32 day, int quantity) {
    const u16 *prices = (const u16 *)0x08fa7c48;  /* kpTrade's eight prices */
    int price = prices[item]*quantity;
    return (int)(((day>>3)*3+1)&7) == item ? price + price/2 : price;
}

/* Quote each line as one retail sale. A partial receipt can still match
   when the remaining cargo and payout add up to these same totals. */
static void plan(const Order *order, int mode, u32 day, Load *load) {
    load->item[0] = order->first;
    load->item[1] = order->second;
    load->item[2] = order->extra;
    load->mode = mode;
    load->count = mode == GUILD ? 3 : 2;
    load->quote = load->target = 0;
    for (int i=0; i<load->count; ++i) {
        int item = load->item[i];
        int n = mode == EXPRESS ? (item == order->premium ? 4 : 2) : 10;
        load->goal[i] = n;
        load->quote += quote(item,day,n);
        load->target += quote(item,order->day,n);
    }
    if (mode == STANDARD)
        load->target = order->target; /* The campaign's printed receipt. */
}

/* Describe one paused visit. A nonzero batch is ready to sell in full. */
static const char *order_state(const Order *order, const Load *load, const Sim *sim,
                               const Receipt *receipt, Batch *batch, char *line) {
    const Realm *realm = sim->realm;
    batch->pay = 0;
    int units = 0, next = -1;
    for (int i=0; i<load->count; ++i) {
        int item = load->item[i];
        int sold = receipt->opening[item] - realm->goods[item];
        if (sold < 0 || sold > load->goal[i])
            return "EXTRA CARGO  /  REOPEN WAGON TO RESET";
        units += sold;
        batch->quantity[i] = load->goal[i] - sold;
        if (next < 0 && batch->quantity[i])
            next = i;
    }
    if (receipt->units != units)
        return "EXTRA CARGO  /  REOPEN WAGON TO RESET";
    if (next < 0)
        return receipt->paid == load->target ? "ORDER MATCHED  /  B AT WAGON TO CLOSE"
                                            : "PAYOUT MISSED  /  RETRY ON PREMIUM DAYS";
    if (((realm->day - (unsigned)order->day) & 63) >= 4)
        return "WAIT FOR THE PREMIUM VISIT";
    int pay = 0;
    for (int i=0; i<load->count; ++i) {
        int item = load->item[i], need = batch->quantity[i];
        int available = realm->goods[item];
        if (sim->made[item] < available)
            available = sim->made[item];
        if (available < need) {
            char *end = NUMBER(append(line,"SHORT "),need-available);
            append(append(end," "),goods[item]);
            return line;
        }
        pay += quote(item,realm->day,need);
    }
    if (receipt->paid + pay != load->target)
        return "PAYOUT MISSED  /  RETRY ON PREMIUM DAYS";
    if (*receipt->purse > 999999999999LL-pay) {
        NUMBER(append(line,"PURSE NEEDS ROOM FOR +"),pay);
        return line;
    }
    char *end = NUMBER(append(line,"NEXT SALE  "),batch->quantity[next]);
    append(append(end," "),goods[load->item[next]]);
    batch->pay = pay;
    return line;
}

static int fill_order(const Order *order, const Load *load, Sim *sim, Receipt *receipt, const Batch *batch) {
    char title[28], sale[56], message[56];
    NUMBER(append(title,"FILL ORDER +"),batch->pay);
    char *end = append(sale,"SELL ");
    int listed = 0;
    for (int i=0; i<load->count; ++i) {
        if (!batch->quantity[i]) continue;
        if (listed++) end = append(end," + ");
        end = NUMBER(end,batch->quantity[i]);
        end = append(append(end," "),goods[load->item[i]]);
    }
    const char *choices[] = {"CANCEL",sale};
    if (MENU(title,choices,2) != 1)
        return 0;
    Batch fresh;
    order_state(order,load,sim,receipt,&fresh,message);
    if (fresh.pay != batch->pay)
        return 0;
    for (int i=0; i<load->count; ++i)
        if (fresh.quantity[i] != batch->quantity[i])
            return 0;
    for (int i=0; i<load->count; ++i) {
        int item = load->item[i], n = fresh.quantity[i];
        sim->realm->goods[item] -= n;
        sim->made[item] -= n;
        receipt->units += n;
    }
    *receipt->purse += fresh.pay;
    receipt->paid += fresh.pay;
    return 1;
}

static void draw(const Order *order, const Load *load, int index, const Realm *realm, const Receipt *receipt,
                 const u16 *opening, const char *status, const char *controls) {
    char line[56];
    RECT(0,0,240,160,INK);
    RECT(0,0,240,16,PANEL);
    TEXT(9,4,"ROYAL DISPATCH",MINT,1);
    static const char *const modes[] = {"STANDARD", "EXPRESS", "GUILD"};
    if (opening)
        TEXT(122,4,modes[load->mode],load->mode == STANDARD ? DIM : GOLD,1);
    char *end = NUMBER(line,index+1);
    NUMBER(append(end," / "),COUNT);
    TEXT(200,4,line,DIM,1);
    TEXT(9,22,order->name,WHITE,2);
    static const char *const sizes[] = {"10 EACH  QUOTE +", "6 GOODS  QUOTE +", "30 GOODS  QUOTE +"};
    end = NUMBER(append(line,sizes[load->mode]),load->quote);
    NUMBER(append(end,"  TARGET +"),load->target);
    TEXT(10,40,line,WHITE,1);
    RECT(7,52,226,42,PANEL);
    if (load->count == 2)
        TEXT(13,55,opening ? "THIS WAGON VISIT" : "FRESH LOAD  /  10 OF EACH",DIM,1);
    for (int i=0; i<load->count; ++i)
        stock_line(94-13*(load->count-i),realm,load->item[i],load->goal[i],opening);
    end = append(line,goods[order->premium]);
    unsigned elapsed = (realm->day - (unsigned)order->day) & 63;
    if (elapsed < 4) {
        append(end," PREMIUM TODAY");
    } else {
        end = NUMBER(append(end," PREMIUM IN "),64-(int)elapsed);
        append(end,elapsed==63 ? " DAY" : " DAYS");
    }
    TEXT(10,100,line,elapsed < 4 ? MINT : GOLD,1);
    end = NUMBER(append(line,"THIS RECEIPT  "),receipt->units);
    NUMBER(append(end," GOODS  +"),receipt->paid);
    TEXT(10,114,line,WHITE,1);
    if (opening)
        TEXT(10,129,status,WHITE,1);
    RECT(0,143,240,17,PANEL);
    TEXT(9,148,controls,DIM,1);
    PRESENT();
}

static int due_order(const Realm *realm) {
    /* Prefer an active commission. Otherwise open the next premium
       window rather than always falling back to the first order. The
       market cycle wraps every 64 days; the player's receipt stays intact. */
    int index = 0;
    unsigned best = 64;
    for (int i=0; i<COUNT; ++i) {
        unsigned elapsed = (realm->day - (unsigned)orders[i].day) & 63;
        unsigned until = elapsed < 4 ? 0 : 64 - elapsed;
        if (until < best) {
            best = until;
            index = i;
        }
    }
    return index;
}

static int preview(const Realm *realm, Receipt *receipt, const u16 *opening) {
    int due = due_order(realm), index = due, filled = 0, mode = STANDARD;
    Sim *sim = opening ? ((TradeFrame *)((char *)receipt-__builtin_offsetof(TradeFrame,receipt)))->sim : (Sim *)0;
    u16 previous = KEYS();
    for (;;) {
        const Order *order = &orders[index];
        Load load;
        plan(order,mode,realm->day,&load);
        Batch batch;
        batch.pay = 0;
        char message[56];
        const char *status = opening ? order_state(order,&load,sim,receipt,&batch,message) : "";
        const char *controls = !opening ? "L/R ORDER  SEL DUE  B BACK"
                            : batch.pay ? "L/R ORDER  SEL DUE  START SIZE  A FILL  B BACK"
                                        : "L/R ORDER  SEL DUE  START SIZE  B BACK";
        if (filled) {
            status = "ORDER MATCHED  /  B CLOSES THIS RECEIPT";
            controls = "B CLOSE RECEIPT";
        }
        draw(order,&load,index,realm,receipt,opening,status,controls);
        u16 pressed;
        do {
            WAIT();
            u16 keys = KEYS();
            pressed = keys & ~previous;
            previous = keys;
        } while (!(pressed & (A|B|START|SELECT|RIGHT|R|LEFT|L)));
        if (pressed & B || (!opening && (pressed & (A|START))))
            return filled;
        if (filled) continue;
        if (pressed & START)
            mode = mode == GUILD ? STANDARD : mode+1;
        else if (pressed & SELECT)
            index = due;
        else if (pressed & (RIGHT|R))
            index = (index+1)%COUNT;
        else if (pressed & (LEFT|L))
            index = (index+COUNT-1)%COUNT;
        else if ((pressed&A) && batch.pay) {
            filled = fill_order(order,&load,sim,receipt,&batch);
            previous = KEYS();
        }
    }
}

__attribute__((section(".entry")))
int stock_menu(const char *title, const char *const *rows, const Realm *realm, Receipt *receipt) {
    u16 *opening = (u16 *)0;
    /* The older bridge calls this same ABI. Its frame ends before opening,
       so it gets the original stock-only view. Use the retail receipt's
       zero-unit state to start a fresh snapshot on each wagon entry. */
    if (*(const volatile int *)0x0806d87c == -532 &&
        *(const volatile u16 *)0x0806dc82 == 0x2385) {
        opening = receipt->opening;
        if (!receipt->units)
            for (int i=0; i<8; ++i)
                opening[i] = realm->goods[i];
    }
    const char *choices[9];
    for (int i=0; i<8; ++i)
        choices[i] = rows[i];
    choices[8] = "ROYAL DISPATCH";
    for (;;) {
        int selected = MENU(title,choices,9);
        if (selected != 8)
            return selected;
        if (preview(realm,receipt,opening))
            return -1; /* Issue the original merchant receipt, closing the sale. */
        RECT(0,0,240,160,INK);
        RECT(0,0,240,13,RGB(5,12,22));
        TEXT(8,3,"THE LAND BOREFORE TIME",GOLD,1);
    }
}
