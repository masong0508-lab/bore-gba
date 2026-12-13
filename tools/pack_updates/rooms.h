/* Only the original bays belong to NightProgress. Stockroom records stay
   in the current visit, with a second set for reflected layouts. */
#define COUNT 30
enum { STOCKROOM_BAYS=6, LAYOUTS=COUNT+STOCKROOM_BAYS };
static const char rooms[LAYOUTS][71]={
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
  "########### ..   B ##  ##    ###B ##   ##  . @B ### #      ###########",
  "###########@B  . . ## B  B   ### # .   ##  ### # ##        ###########",
  "########### #   #  ##   B    ### #@B   ## B # . ###.  ##  .###########",
  "###########       @##B#  B B ##..    # ## #   #  ### .    ############",
  "########### B.#    ##.       ## ##B ## ##   B # .##   #  @ ###########",
  "########### .      ##  # @#  ## # ## B ##.B #  B ###.      ###########",
  "###########        ####  B BB###  .#.B ##  .  #  ##@     #.###########",
  "###########        ## B B@.B ##  ##.   ## # ##.# ### .   B ###########",
  "############ B  .B.##     ##.## B#  # B###      .##    #  @###########",
  "########### # @ .. ## B B  B ## B  .  ###   # #. ##  ###   ###########",
  "###########   . ## ##      @.## B   #BB## B   #  ###   # ..###########",
  "###########  .   . ## .@   # ##B ##BB  ##.#   #B ##        ###########",
  /* DUAL AISLE */
  "##########"
  "#  .    @#"
  "# B # B# #"
  "#   #  B #"
  "#.#   #B #"
  "#.  .    #"
  "##########",
  /* TURNTABLE */
  "##########"
  "# ...  B #"
  "#  #  #  #"
  "#     B@ #"
  "# .# B#B #"
  "#        #"
  "##########",
  /* CROSS DOCK */
  "##########"
  "#. .     #"
  "# ##  ##.#"
  "#      B #"
  "# #  # BB#"
  "#.     B@#"
  "##########",
  /* BULK ORDER */
  "##########"
  "# ...  B #"
  "#  #. #  #"
  "#  # @ B #"
  "#   B#B  #"
  "#  .B    #"
  "##########",
  /* DEAD LETTER */
  "##########"
  "#.B      #"
  "# #B B#  #"
  "# @ #    #"
  "#B#B  #  #"
  "#. .  . .#"
  "##########",
  /* LAST DISPATCH */
  "##########"
  "#.     B@#"
  "#   ## BB#"
  "# #   B# #"
  "#   ##  .#"
  "#..B   . #"
  "##########",
  /* STOCKROOM / THE CAGE */
  "##########"
  "#        #"
  "#.B  ### #"
  "# # B#@#.#"
  "#.#B #BB #"
  "#  . .   #"
  "##########",
  /* STOCKROOM / TAILBACK */
  "##########"
  "#.  ..  .#"
  "#B  ## # #"
  "#      # #"
  "# # # BBB#"
  "#     .B@#"
  "##########",
  /* STOCKROOM / BLOCKADE */
  "##########"
  "#     . .#"
  "#  BBBB B#"
  "#   #@#  #"
  "#    ### #"
  "#   . .. #"
  "##########",
  /* STOCKROOM / BRICK BEND */
  "##########"
  "#  ..   .#"
  "#.###    #"
  "# ## #   #"
  "#BB  BB# #"
  "#.@B     #"
  "##########",
  /* STOCKROOM / FREIGHT LINE */
  "##########"
  "#    . B@#"
  "#  B B BB#"
  "#   ###  #"
  "#   # ## #"
  "# .   ...#"
  "##########",
  /* STOCKROOM / FOUR DEEP */
  "##########"
  "#.B     .#"
  "# B## # .#"
  "#@B  ## .#"
  "#BB     .#"
  "#        #"
  "##########",
};
static const int pars[LAYOUTS]={4,2,4,5,6,7,7,8,8,9,10,11,9,10,11,12,13,14,12,13,14,14,16,17,19,21,23,25,27,29,
  30,31,32,33,34,35};
static const char *const titles[LAYOUTS]={
  "CLOCK IN",
  "DOG LEG",
  "TWO FOR ONE",
  "SIDE DOOR",
  "SPLIT LEVEL",
  "FAR CORNERS",
  "FORKLIFT",
  "RUSH ORDER",
  "THREE DEEP",
  "THE MEZZANINE",
  "LAST TRUCK",
  "DAYBREAK",
  "LOCK BOX",
  "DISPATCH",
  "CHANGEOVER",
  "COUNTERWEIGHT",
  "HIGH SECURITY",
  "THE SAFE",
  "LIFT SHAFT",
  "ROOFTOP",
  "SWITCHBACK",
  "HEAVY FREIGHT",
  "SKY BRIDGE",
  "THE FINAL LOAD",
  "DUAL AISLE",
  "TURNTABLE",
  "CROSS DOCK",
  "BULK ORDER",
  "DEAD LETTER",
  "LAST DISPATCH",
  "THE CAGE",
  "TAILBACK",
  "BLOCKADE",
  "BRICK BEND",
  "FREIGHT LINE",
  "FOUR DEEP",
};
static const char *const paths[LAYOUTS]={
  "rrrr",
  "ldrdru",
  "luulurlddd",
  "rruldluu",
  "lddrrruullulddd",
  "drrullllrrrrrrdddluulur",
  "lruullldluddll",
  "ddulullddrdrdrrullluldrrrruu",
  "udrrdlruuullllllrur",
  "dldrdrdllllluluururdllddrrdrrruuurd",
  "rrrrurrruldlldllluulurdddrrrurrdlllrrruuuld",
  "ulldrurdldrlulluuurddldrurrdrrruulurdddlllulldrrrr",
  "drruuruullllrrrddddlllluluudrdrrdrrulll",
  "rrrrrllllldrrurrrddlludrruuldllur",
  "ruulldrrrlddrruruulddullllldduurrrrrddllulullddrdluuurrrddrdruuuld",
  "llllllldurrrrrdlluldrrrurrdlllldlruulddd",
  "lluuullllurldddrrrurulllrrrrrrddldlluulurrrurdd",
  "urrrddddlllllulrdrrrrruluurulllllrrrrddldrdllll",
  "rrruuuurrdlluldrrrurrdllluldldurrrrrdlrd",
  "ulldrlulldrrurrdulldrrurddrrulrdddllll",
  "llulluullurdrrurrlldllurrldddllulurrrurddldrrdrruuddllur",
  "ldddlluurlddrrurudldlluurrurrlldrurdrdrulllllldrurrdrlulldrurrdrlulldrurrrd",
  "lllllldrrrurrrdurdlulllddrulurrrllllllddrrdruuurrrddurd",
  "lldrurrrrurrddddllluuddrrruuuulllldrurrrddllulurddrrddllluurulllrrdddrrurullrddlluuurull",
  "lllddrulullldrddrrdrrruuuulllrrrddldrdlruuuullllrdddllululdrrdrruururrddllrddlruululdrrddllllrrrruulldurrddllulldl",
  "rddluruuulrdddldlludrruuddlluuddrrruuuulllrrrddllllrrrruullllddlrrrrudllluulrddrrrruullrddlllddllluuurdrrrrruulllddrudrruull",
  "llrrudlllrrruulrddllllrrrruldllllrrrruullrrddlllllrrrrudlluuddrrruulddlluuurulllrrddddrruulrddlluuurul",
  "luulldddrdrrrudlludrrurruuulrdddluruulllrrrddldldlluuddrruruurulrddddlllluuruullrrddludddrrruullrddlluuruulrddrruull",
  "luurrrrddrrddlllllluurrdullddrrrrrruulldurruulrddllulullldurrrdrddldruuululllddrrdrrurruulllldulrdddulld",
  "dullllldddldruuuulrddddrrrurrdllllllruuuurrrrrdduulldduurrdlullllddrrrdrdlllluuuurrrdddulllddrrr",
  "drdlllrrrrulldlluuluullddddrrrrrlluuluurddluullddddrrrrrurrdllllluurdldruuuulllddddrluuuurrdlulddurrrddlurull",
  "lllrrrudlludrrulldlurullluurrrddlddrrululllddrrurullrddlluuudddlluurlddrrrrurrrudllldlluurrrdrruuddlllullluurrllddrulurlddlu",
  "urullldddrdrrrruuululllldldddrrrrllluuuurrdluldddldrrrlluuurrurrdllluldddldrlluuuurrrr",
  "rrrrlllllurdrrrruurrddllllllrrurldllurrdrrudrruuluulldrrdrddlluuddllurdrrruullurdrddlluudllllludrrrrrurrulullrrddlululrdrrull",
  "ddduuulllldldlluurdrrurrdlluldddldrrrrllluuurrrurrdlllluldddldrrrlluuulddluuurrr",
  "rluurrrrrrdddlllldllurrrrrruuullllldduurrrrrdddlllldllurrrrrdrruuddllurlllulrdrrruuulllllddrddllurrrrrdrrudllurlllllluu",
};
