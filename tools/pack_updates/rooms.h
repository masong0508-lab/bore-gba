#define COUNT 30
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
};
static const int pars[COUNT]={4,2,4,5,6,7,7,8,8,9,10,11,9,10,11,12,13,14,12,13,14,14,16,17,19,21,23,25,27,29};
static const char *const titles[COUNT]={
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
};
static const char *const paths[COUNT]={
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
};
