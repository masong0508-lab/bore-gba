/* Native Expansion Packs shelf for the pinned December 9 ROM. Its display
   positions are independent of the original mission IDs and their save bits. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef struct {
    const char *title, *subtitle, *lines[3];
    const void *missions;
    u8 count, number, mode, adult;
    u16 dark, light;
    const char *mode_name;
} Pack;
_Static_assert(sizeof(Pack) == 36, "December 9 pack table");
#define DATA ((const Pack *)0x08fa80e8)
#define ICON_ROWS ((const char *const(*)[8])0x08fa1a54)
#define EX_P (*(volatile u8 *)0x0203c698)
#define EX_MODAL (*(volatile u8 *)0x0203d1b1)
#define KEYS ((u16 (*)(void))0x080279c5)
#define WAIT ((void (*)(void))0x08027e09)
#define PRESENT ((void (*)(void))0x08027fa9)
#define RECT ((void (*)(int, int, int, int, u16))0x03000420)
#define TEXT ((int (*)(int, int, const char *, u16, int))0x0300072d)
#define NEXT_GLYPH ((int (*)(const char **))0x080003d9)
#define ADVANCE ((const u8 *)0x090b9624)
#define BACKDROP ((void (*)(const char *))0x08038fed)
/* Compiler-specialized banner entries: x=3, y=3, w=234. */
#define BANNER ((void (*)(int, int, int, const char *, const char *))0x08050281)
#define LIVE_BANNER ((void (*)(int, int, int, const char *, const char *))0x080524d1)
#define PILL ((void (*)(int, int, const char *))0x0803953d)
#define HAS_PACK ((int (*)(int))0x0800b031)
#define PACK_SCREEN ((void (*)(int, int))0x080b49cd)
#define DONE ((int (*)(int))0x08037625)
#define PLAYABLE ((int (*)(int))0x08026b11)
#define NUMBER ((char *(*)(char *, int))0x080029e9)
#define MENU ((int (*)(const char *, const char *const *, int))0x0804870d)
#define NIGHT ((void (*)(int))0x099eb009)
#define RGB(r, g, b) ((r) | ((g) << 5) | ((b) << 10))
#define WHITE RGB(31, 31, 31)
#define DIM RGB(18, 20, 22)
#define MINT RGB(12, 29, 22)
#define INK RGB(2, 4, 9)
enum {
    NIGHT_ID = 8,
    TRAM_ID = 9,
    FIGHTER = 3,
    RIGHT = 16,
    LEFT = 32,
    UP = 64,
    DOWN = 128,
    R = 256,
    L = 512,
    A = 1,
    B = 2,
    SELECT = 4,
    START = 8
};
static const u8 order[] = {0, 1, 2, FIGHTER, NIGHT_ID, 7, 4, 5, TRAM_ID};
static const char *const streetcar[] = {"...XXX...", ".XXXXXXX.", ".X..X..X.", ".X..X..X.",
                                        ".XXXXXXX.", ".X.XXX.X.", ".XXXXXXX.", "..X...X.."};
static const char *const crate[] = {"XXXXXXXXX", "XX.....XX", "X.X...X.X", "X..X.X..X",
                                    "X...X...X", "X..X.X..X", "XX.....XX", "XXXXXXXXX"};
static const char shelf_name[] = "EXPANSION PACKS";
static u16 accent(void) {
    const u8 *options = (const u8 *)0x03005b38;
    return ((const u16 *)0x090c06c4)[options[20]];
}
static int width(const char *s) {
    int w = 0;
    while (*s) {
        int i = NEXT_GLYPH(&s);
        w += i < 0 ? 3 : ADVANCE[i];
    }
    return w;
}
static char *append(char *p, const char *s) {
    while ((*p = *s++))
        ++p;
    return p;
}
static void right(int y, const char *s, u16 color) { TEXT(229 - width(s), y, s, color, 1); }
static void icon(int id, int x, int y, int scale, u16 color) {
    const char *const *rows = id == TRAM_ID ? streetcar : id == NIGHT_ID ? crate : ICON_ROWS[id];
    for (int j = 0; j < 8; j++) {
        const char *row = rows[j];
        int start = 0;
        for (int i = 0; i <= 9; i++) {
            if (i < 9 && row[i] == 'X')
                continue;
            if (start < i)
                RECT(x + start * scale, y + j * scale, (i - start) * scale, scale, color);
            start = i + 1;
        }
    }
}
static int mix(int a, int b, int t) {
    int r = (a & 31) + (((b & 31) - (a & 31)) * t >> 4);
    int g = ((a >> 5) & 31) + ((((b >> 5) & 31) - ((a >> 5) & 31)) * t >> 4);
    int blue = (a >> 10) + (((b >> 10) - (a >> 10)) * t >> 4);
    return RGB(r, g, blue);
}
static void covers(int selected, int count) {
    int w = count == 9 ? 24 : 27;
    for (int i = 0; i < count; i++) {
        int id = order[i], on = i == selected, x = (count == 9 ? 4 : 5) + (w + 2) * i, y = on ? 36 : 39,
            h = on ? 46 : 40;
        int a = id == TRAM_ID ? RGB(4, 5, 18) : id == NIGHT_ID ? RGB(2, 10, 13) : DATA[id].dark;
        int b = id == TRAM_ID ? RGB(31, 17, 8) : id == NIGHT_ID ? MINT : DATA[id].light;
        int light = on ? accent() : b, shade = on ? accent() : RGB(2, 2, 4);
        int top = 0;
        for (int band = 0; band < 10; band++) {
            int bottom = ((band + 1) * h + 9) / 10;
            RECT(x, y + top, w, bottom - top, mix(a, b, band));
            top = bottom;
        }
        RECT(x, y, w, 1, light);
        RECT(x, y, 1, h, light);
        RECT(x, y + h - 1, w, 1, shade);
        RECT(x + w - 1, y, 1, h, shade);
        icon(id, x + (w - 18) / 2, y + 8, 2, on ? WHITE : mix(b, WHITE, 8));
        RECT(x + 2, y + h - 14, w - 4, 11, RGB(2, 3, 6));
        char digit[2] = {(char)('1' + i), 0};
        TEXT(x + (w - width(digit)) / 2, y + h - 12, digit, on ? accent() : DIM, 1);
    }
}
static int night_ready(void) {
    const volatile u32 *sig = (const volatile u32 *)0x099eb000;
    return (HAS_PACK(FIGHTER) != 0) | ((sig[0] == 0x45524f42u && sig[1] == 0x41424735u) << 1);
}
/* Optional EP9 resident bridge: the title detour occupies the first
   32 bytes. Only the new versioned entry is callable from a live shelf. */
#define TRAM ((void (*)(void))0x09b60029u)
#define GUEST_TRAM ((void (*)(void))0x09b60039u)
static int tram_ready(void) {
    const volatile u32 *bridge=(const volatile u32 *)0x09b60020;
    return bridge[0]==0x32525442u && bridge[1]==0x09b60029u;
}
static int guest_ready(void) {
    const volatile u32 *entry = (const volatile u32 *)0x09b60030;
    return entry[0] == 0x31544742u && entry[1] == 0x09b60039u;
}
static void tram_banner(void) {
    /* A sunset behind the elevated waterfront tracks. */
    const u16 copper = RGB(31, 17, 8), light = RGB(31, 28, 16);
    RECT(3, 3, 234, 30, INK);
    for (int i = 0; i < 8; i++)
        RECT(93, 4 + i * 3, 144, 3, mix(RGB(5, 6, 19), copper, 2 * i));
    RECT(120, 11, 13, 17, light);
    RECT(118, 13, 17, 13, light);
    for (int i = 0; i < 15; i++) {
        int x = 93 + i * 10, h = 5 + (i * 7 % 11);
        RECT(x, 29 - h, 9, h, RGB(6, 6, 15));
        RECT(x + 2, 31 - h, 2, 2, light);
    }
    RECT(93, 27, 144, 3, INK);
    RECT(93, 30, 144, 1, copper);
    for (int x = 136; x < 203; x += 34) {
        RECT(x, 16, 33, 10, copper);
        RECT(x + 1, 15, 31, 1, light);
        for (int i = 0; i < 5; i++)
            RECT(x + 2 + i * 6, 18, 5, 4, INK);
        RECT(x + 3, 25, 4, 3, INK);
        RECT(x + 26, 25, 4, 3, INK);
    }
    RECT(202, 22, 2, 2, light);
    RECT(156, 3, 81, 10, INK);
    TEXT(159, 5, shelf_name, accent(), 1);
    TEXT(11, 8, "Bore 1.5", WHITE, 2);
    TEXT(11, 23, "THE LAST TRAM", light, 1);
}
static const char *needed(int mask) {
    if (!mask)
        return "INSTALL EP4 AND EP5";
    return mask == 1 ? "INSTALL EP5" : "INSTALL EP4 BORTUA FIGHTER";
}
static void night_banner(void) {
    /* Keep a clean warehouse background in the game's off-screen buffer. */
    for (int y = 3; y < 32; y++)
        RECT(3, y, 234, 1, RGB(2 + y / 12, 6 + y / 5, 14 + y / 6));
    RECT(113, 20, 120, 12, RGB(3, 9, 14));
    for (int x = 116; x < 232; x += 12)
        RECT(x, 23, 6, 3, RGB(14, 24, 19));
    RECT(134, 4, 2, 27, RGB(6, 14, 18));
    RECT(135, 6, 83, 2, RGB(8, 20, 20));
    RECT(3, 3, 141, 29, INK);
    TEXT(11, 9, "Doin' BorverTime", WHITE, 2);
    TEXT(11, 24, "WAREHOUSE PUZZLES", MINT, 1);
    RECT(157, 3, 80, 10, INK);
    TEXT(162, 5, shelf_name, accent(), 1);
    RECT(3, 32, 234, 1, MINT);
}
#define SKY(y) RGB(2 + (y) / 12, 6 + (y) / 5, 14 + (y) / 6)
static void move_crane(int previous, int next) {
    static const u16 background[] = {SKY(8), SKY(9), SKY(10), SKY(11), SKY(12), SKY(13),
                                     SKY(14), SKY(15), SKY(16), SKY(17), SKY(18), SKY(19),
                                     RGB(3, 9, 14)};
    const u16 *back = (const u16 *)0x02027270 + 8 * 240;
    volatile u16 *front = (volatile u16 *)0x06000000 + 8 * 240;
    for (int row = 0; row < 13; row++, front += 240, back += 240) {
        int start = row < 7 ? 3 : 0, end = row < 7 ? 4 : 7;
        for (int i = start; previous >= 0 && i < end; i++)
            front[previous + i] = back[previous + i];
        for (int i = start; i < end; i++) {
            int x = next + i;
            if (x < 144 || (x >= 157 && row < 5))
                continue;
            u16 color = row < 7 ? RGB(19, 26, 22) : RGB(22, 16, 6);
            if ((row == 8 && i >= 1 && i <= 5) || (row >= 8 && row <= 11 && i == 3))
                color = RGB(30, 24, 10);
            /* The white title extends past its backplate. Its nine font
               coverage levels have distinct red values against this sky. */
            if (back[x] != background[row]) {
                int red = background[row] & 31, coverage = 1;
                while (coverage < 8 && red + ((31 - red) * coverage >> 3) != (back[x] & 31))
                    coverage++;
                color = mix(color, WHITE, 2 * coverage);
            }
            front[x] = color;
        }
    }
}
static void round_box(int x, int y, int w, int h, u16 color) {
    RECT(x + 1, y, w - 2, h, color);
    RECT(x, y + 1, w, h - 2, color);
}
/* Indexed by cover position, independent of the original mission IDs. */
static const char *const original_tips[][4] = {
    {"SURVIVAL", "Fight Modes > Survival", "Nine rivals. First loss ends it.", "25 HP earns double. Kits heal."},
    {"PRECISION SHIFT", "Bay list: Start then R", "Left/Right picks a route.", "Save pushes for the later bays."},
    {"ROYAL DISPATCH", "At the storehouse wagon", "Start changes the order size.", "Select finds the next order."},
    {"LANTERN RUSH", "Lantern Dash: press Select", "Hold A at stars. Release for gaps.", "Win three rounds for a heart."},
    {"WATCH RELAY", "Mission journal: press L+R", "Press Start in the notebook.", "Share turns across three boards."},
    {"LAST CALL", "Last Tram desk: press Select", "Finish three jobs to get paid.", "One R retry for the entire run."},
};
static const char *const new_tips[][4] = {
    {"CROSSOVER CUP", "Fight Modes > Crossover Cup", "Six bouts alternate 2D and 3D.", "Triple at 25 HP. Aim for 7 points."},
    {"STOCKROOM", "Bay preview: Start then L", "Six bays with five crates each.", "L mirrors a bay or guides a push."},
    {"CROWN RUN", "Wagon > Royal Dispatch: press Down", "Match the payout with three loads.", "Select shows Kit's hint."},
    {"TREAT TOWER", "Play > Game 9", "Stack the rings on the right peg.", "A lifts or drops. R gives a hint."},
    {"LOCKSTEP", "Watch journal: press Start", "Press Up at Watch Relay.", "Locks slide right. L+R for a hint."},
    {"NIGHT LINE", "Last Tram desk: press L", "Slide through 1, 2, 3, then H.", "A swaps gates. L undo. R hint."},
};
static const char *const guest_tip[] = {
    "THE LAST DAYS OF DANNY STEEL", "Take a guest trip from the title menu.",
    "Press Start at the Last Tram desk.", "L opens the Night Line puzzles."
};
static int tip_count(int selected) {
    /* The four bytes before a slot's CRC adjustment identify its challenges.
       EP9 is distributed together with its own shelf. */
    static const u32 tags[] = {0x099eaff8, 0x09a1fff8, 0x09b5fff8, 0x09a5fff8, 0x09a9fff8};
    if (selected < 3)
        return 0;
    if (order[selected] == TRAM_ID)
        return 2;
    u32 tag = *(const volatile u32 *)tags[selected - 3];
    return tag == 0x32504954u ? 2 : tag == 0x31504954u ? 1 : 0; /* TIP2, TIP1 */
}
static void detail(int selected, int ingame, int help, int can_travel) {
    int id = order[selected], night = id == NIGHT_ID;
    int ready = night ? night_ready() : 0;
    int installed = night ? ready == 3 : id == TRAM_ID || HAS_PACK(id);
    int pages = installed ? tip_count(selected) : 0;
    round_box(8, 86, 224, 56, RGB(10, 20, 30));
    round_box(9, 87, 222, 54, RGB(2, 6, 13));
    if (pages && help) {
        const char *const *card = help == pages ? original_tips[selected - 3] : new_tips[selected - 3];
        if (id == TRAM_ID && help == 1 && *(const volatile u32 *)0x09113000 == 0x31425344u) /* DSB1 */
            card = guest_tip;
        icon(id, 15, 96, 3, MINT);
        TEXT(48, 93, card[0], accent(), 1);
        TEXT(48, 105, card[1], MINT, 1);
        TEXT(48, 117, card[2], WHITE, 1);
        TEXT(48, 129, card[3], WHITE, 1);
    } else if (id == TRAM_ID) {
        icon(id, 15, 96, 3, RGB(31, 20, 9));
        TEXT(48, 93, "Bore 1.5", accent(), 1);
        TEXT(48, 103, "THE LAST TRAM", MINT, 1);
        TEXT(48, 116, "Work the waterfront. Catch the tram.", WHITE, 1);
        TEXT(48, 129, ingame ? "Travel as your active Bore." : "A new trip or a travel code.", DIM, 1);
    } else if (night) {
        icon(id, 15, 96, 3, MINT);
        TEXT(48, 93, "Doin' BorverTime", accent(), 1);
        TEXT(48, 103, "WAREHOUSE PUZZLES", MINT, 1);
        TEXT(48, 116, "Push each crate onto a loading pad.", WHITE, 1);
        TEXT(48, 129, ready == 3 ? (ingame ? "Play as your active Bore." : "Guest shift. Story uses your Bore.") : needed(ready),
             ready == 3 ? DIM : accent(), 1);
    } else {
        const Pack *p = &DATA[id];
        TEXT(48, 93, p->title, accent(), 1);
        TEXT(48, 102, p->subtitle, RGB(17, 29, 31), 1);
        for (int i = 0; i < 3; i++)
            TEXT(48, 113 + i * 9, p->lines[i], RGB(20, 26, 31), 1);
        icon(id, 15, 96, 3, p->light);
        if (installed) {
            char buf[32];
            char *end = append(NUMBER(buf, DONE(id)), "/");
            append(NUMBER(end, PLAYABLE(id)), " DONE");
            right(93, buf, WHITE);
            append(NUMBER(buf, p->count), " MISSIONS");
            right(102, buf, DIM);
        } else {
            right(93, "NOT INSTALLED", RGB(31, 14, 8));
            right(102, "A PATCH", DIM);
        }
        if (p->mode)
            right(113, "+ A MODE", accent());
    }
    const char *action = night ? (ready == 3 ? "A PLAY" : "A DETAILS") : id == TRAM_ID ? "A PLAY" : "A OPEN";
    int w = width(action) + 10;
    PILL(5, w, action);
    if (pages) {
        int pick = width("L/R PICK") + 10;
        const char *hint = help ? "UP BACK" : "UP TIPS";
        if (pages == 2)
            hint = !help ? "UP/DN TIPS" : help == 1 ? "UP/DN 1/2" : "UP/DN 2/2";
        PILL(9 + w, pick, "L/R PICK");
        PILL(13 + w + pick, width(hint) + 10, hint);
    } else
        PILL(9 + w, width("LEFT RIGHT PICK") + 10, "LEFT RIGHT PICK");
    if (id != TRAM_ID && can_travel)
        right(146, "SELECT EP9", MINT);
}
__attribute__((section(".entry"))) void shelf(int ingame) {
    int selected = 0, dirty = 1, crane = -1, help = 0;
    int can_travel = tram_ready() && (ingame || guest_ready());
    int count = can_travel ? 9 : 8;
    for (int i = 0; i < 8; i++)
        if (order[i] != NIGHT_ID && order[i] + 1 == EX_P)
            selected = i;
    u16 prev = KEYS();
    unsigned frame = 0;
    for (;;) {
        u16 keys = KEYS(), press = keys & ~prev;
        prev = keys;
        ++frame;
        if (press & (B | START))
            return;
        if (press & (RIGHT | R)) {
            if (++selected == count) selected = 0;
            dirty = 1;
        }
        if (press & (LEFT | L)) {
            selected = selected ? selected - 1 : count - 1;
            dirty = 1;
        }
        if (press & (RIGHT | R | LEFT | L))
            help = 0;
        else if (selected >= 3 && (press & (UP | DOWN))) {
            int pages = tip_count(selected);
            if (press & UP)
                help = help == pages ? 0 : help + 1;
            else
                help = help ? help - 1 : pages;
            dirty = 1;
        }
        int id = order[selected];
        if ((press & A) || (can_travel && (press & SELECT))) {
            if (can_travel && ((press & SELECT) || id == TRAM_ID)) {
                if (ingame) TRAM();
                else GUEST_TRAM();
            } else if (id == NIGHT_ID) {
                int ready = night_ready();
                if (ready == 3)
                    NIGHT(ingame);
                else {
                    static const char *const back[] = {"BACK TO SHELF"};
                    MENU(needed(ready), back, 1);
                }
            } else {
                PACK_SCREEN(id, ingame);
                if (ingame && EX_MODAL)
                    return;
            }
            prev = KEYS();
            help = 0;
            dirty = 1;
            continue;
        }
        if (dirty) {
            BACKDROP(shelf_name);
            if (id == TRAM_ID)
                tram_banner();
            else if (id == NIGHT_ID)
                night_banner();
            else
                BANNER(id, 30, frame, DATA[id].title, shelf_name);
            covers(selected, count);
            detail(selected, ingame, help, can_travel);
            PRESENT();
            if (id == NIGHT_ID) {
                crane = 143 + ((frame >> 2) & 63);
                move_crane(-1, crane);
            }
            dirty = 0;
        } else if (id == TRAM_ID) {
            WAIT();
        } else if (id != NIGHT_ID) {
            LIVE_BANNER(id, 30, frame, DATA[id].title, shelf_name);
        } else if (!(frame & 7)) {
            WAIT();
            int next = 143 + ((frame >> 2) & 63);
            move_crane(crane, next);
            crane = next;
        } else
            WAIT();
    }
}
