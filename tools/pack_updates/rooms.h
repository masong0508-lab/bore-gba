#define COUNT 12
static const char rooms[COUNT][71]={
  "###########        ##      # ##  #  #  ## @B   . ###     # ###########",
  "###########        ##      @.##      B ##   #    ##        ###########",
  "###########    . # ##   B # ####       ##   B@   ##  .     ###########",
  "###########  #  # ###.#      ##  # #   ## B      ##@B .    ###########",
  "########### #   #  ###   @B  ##  # #   ##  #   B.##   .#   ###########",
  "###########.  @B  .###       ##     #B ## #   #  ##    #   ###########",
  "###########      # ##   . #  ## #    B ###    ## ##. B  .B@###########",
  "############     @.##    # B ## #   # B##        ##   .#   ###########",
  "###########   B. # ##.       ##     B# ##     @  ## ## #.B ###########",
  "###########     #@ ##   B# B ##  #.#   ##    ## .## .    B ###########",
  "###########.   #   ##B   #   ##  # # B ### ## .  ##@B.     ###########",
  "###########  #   B.## B #   ###    ##  ##  B@  . ## #  .#  ###########",
};
static const int pars[COUNT]={4,2,4,5,6,7,7,8,8,9,10,11};
static const char *const titles[COUNT]={"CLOCK IN","DOG LEG","TWO FOR ONE","SIDE DOOR","SPLIT LEVEL","FAR CORNERS","FORKLIFT","RUSH ORDER","THREE DEEP","THE MEZZANINE","LAST TRUCK","DAYBREAK"};
#ifdef HOST
static const char *const paths[COUNT]={"rrrr","ldrdru","luulurlddd","rruldluu","lddrrruullulddd","drrullllrrrrrrdddluulur","lruullldluddll","ddulullddrdrdrrullluldrrrruu","udrrdlruuullllllrur","dldrdrdllllluluururdllddrrdrrruuurd","rrrrurrruldlldllluulurdddrrrurrdlllrrruuuld","ulldrurdldrlulluuurddldrurrdrrruulurdddlllulldrrrr"};
#endif
