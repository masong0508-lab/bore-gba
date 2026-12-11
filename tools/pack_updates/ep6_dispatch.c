/* A read-only report beside the retail caravan's eight sale choices. The
   lives of the realm and the current receipt are owned by kpTrade. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef struct {
    u8 header[12];
    u32 day, rng;
    u16 goods[8];
} Realm;
typedef struct {
    const char *name;
    int first, second, premium, day, target;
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
enum { A=1, B=2, START=8, RIGHT=16, LEFT=32, R=256, L=512 };
enum { INK=RGB(2,5,12), PANEL=RGB(5,12,20), MINT=RGB(16,30,21),
       GOLD=RGB(31,26,6), WHITE=RGB(31,31,31), DIM=RGB(20,24,28) };
static const char *const goods[] = {"WOOD","STONE","WOOL","CRYSTAL","PLANKS","CUT STONE","CLOTH","POLISHED"};
enum { COUNT=sizeof orders / sizeof orders[0] };

static char *append(char *out, const char *source) {
    while ((*out = *source++))
        ++out;
    return out;
}

static void stock_line(int y, const Realm *realm, int item) {
    char line[48];
    int have = realm->goods[item];
    char *end = append(line, goods[item]);
    end = NUMBER(append(end, "  HAVE "), have);
    if (have < 10)
        NUMBER(append(end, "  NEED "), 10-have);
    else
        append(end, "  READY");
    TEXT(13,y,line,have < 10 ? GOLD : MINT,1);
}

static void draw(const Order *order, int index, const Realm *realm, const int *receipt) {
    char line[56];
    RECT(0,0,240,160,INK);
    RECT(0,0,240,16,PANEL);
    TEXT(9,4,"ROYAL DISPATCH",MINT,1);
    char *end = NUMBER(line,index+1);
    NUMBER(append(end," / "),COUNT);
    TEXT(200,4,line,DIM,1);
    TEXT(9,22,order->name,WHITE,2);
    end = append(line,"TARGET  20 GOODS  +");
    NUMBER(end,order->target);
    TEXT(10,43,line,WHITE,1);
    RECT(7,57,226,47,PANEL);
    TEXT(13,61,"FRESH LOAD  /  10 OF EACH",DIM,1);
    stock_line(77,realm,order->first);
    stock_line(90,realm,order->second);
    end = append(line,goods[order->premium]);
    unsigned elapsed = (realm->day - (unsigned)order->day) & 63;
    if (elapsed < 4) {
        append(end," PREMIUM TODAY");
    } else {
        end = NUMBER(append(end," PREMIUM IN "),64-(int)elapsed);
        append(end,elapsed==63 ? " DAY" : " DAYS");
    }
    TEXT(10,111,line,elapsed < 4 ? MINT : GOLD,1);
    end = NUMBER(append(line,"THIS RECEIPT  "),receipt[0]);
    NUMBER(append(end," GOODS  +"),receipt[1]);
    TEXT(10,126,line,WHITE,1);
    RECT(0,143,240,17,PANEL);
    TEXT(9,148,"LEFT/RIGHT ORDER     A/B BACK",DIM,1);
    PRESENT();
}

static void preview(const Realm *realm, const int *receipt) {
    int index = 0;
    for (int i=0; i<COUNT; ++i)
        if (((realm->day - (unsigned)orders[i].day) & 63) < 4)
            index = i;
    u16 previous = KEYS();
    draw(&orders[index],index,realm,receipt);
    for (;;) {
        WAIT();
        u16 keys = KEYS();
        u16 pressed = keys & ~previous;
        previous = keys;
        if (pressed & (A|B|START))
            return;
        if (pressed & (RIGHT|R))
            index = (index+1)%COUNT;
        else if (pressed & (LEFT|L))
            index = (index+COUNT-1)%COUNT;
        else
            continue;
        draw(&orders[index],index,realm,receipt);
    }
}

__attribute__((section(".entry")))
int stock_menu(const char *title, const char *const *rows, const Realm *realm, const int *receipt) {
    const char *choices[9];
    for (int i=0; i<8; ++i)
        choices[i] = rows[i];
    choices[8] = "ROYAL DISPATCH";
    for (;;) {
        int selected = MENU(title,choices,9);
        if (selected != 8)
            return selected;
        preview(realm,receipt);
        RECT(0,0,240,160,INK);
        RECT(0,0,240,13,RGB(5,12,22));
        TEXT(8,3,"THE LAND BOREFORE TIME",GOLD,1);
    }
}
