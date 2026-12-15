"""BARTGAME dialogue portraits, drawn at the 48 by 48 display size.

The colour keys are local to each speaker. Dots let earlier layers show
through. # is the contour ink, also used for eyes and deep occlusion.
The order of FACES is shared with the renderer and the NPC dialogue.
"""


def _portrait(keys, inks, *layers):
    """Compose native pixel drawings and add a single-pixel silhouette."""
    palette = [(key, tuple(bytes.fromhex(rgb))) for key, rgb in zip(keys, inks.split())]
    assert len(set(keys)) == len(inks.split()) == 15 and '#' in keys
    assert all(len(rgb) == 3 and all(c % 8 == 0 for c in rgb) for _, rgb in palette)
    pixels = [['.'] * 48 for _ in range(48)]
    for left, top, drawing in layers:
        for y, row in enumerate(drawing.strip().splitlines(), top):
            for x, ink in enumerate(row, left):
                if ink != '.':
                    assert ink in keys and 0 <= x < 48 and 0 <= y < 48, (x, y, ink)
                    pixels[y][x] = ink
    for y, row in enumerate(pixels):
        for x, ink in enumerate(row):
            if ink in '.#':
                continue
            for i, j in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                if 0 <= i < 48 and 0 <= j < 48 and pixels[j][i] == '.':
                    pixels[j][i] = '#'
    return palette, [''.join(row) for row in pixels]


# The Bloom. Five veined petals around a warm, pale disk. The trailing
# leaf and the raised glove frame the three-quarter turn towards the text.
BLOOM = _portrait(
    '#rbROyWpCsGLgBf',
    '180818 901838 783020 e82838 f86830 f8a848 f8f8e0 f88070 f8e098 e89860 609820 b0d838 306020 103030 f8d058',
    (1, 30, """
...............gGGGGGgggg
..........gggGGGGGgBBBBBBBBggg
........gGGGLLGGggBBbbbbbbBBggg
.......gGLLLGGggBBbbrr###bbBgGGgg
.....gGLLLGGggBBbbggggBBBBbbBGGGGg
....gGLLGGggBBbbGGLLGGGGGgBbgggGGGGg
...gLLGGggBBbbGGLLggLLLGGGgBbggggGGGg
..gLLGGgBBbbGGGGgggggLLLGGGgBbgggggGGGg
..gLGGgBBbbGGgggBBBBggLLLLGgBbgBBggggGGg
.gGGggBBbbGGgBBBbb##BggLLLGgBbgBBgggggGGg
.gGggBBbbGGgBBbbbsb##BggLLGgBbbBBbsbb#GGg
gGGggBbbGGgBbsssbb##BBgggLGgBbbb#sssb#gg
gGggBBbGGg#bssWssb#BBBGgggGgBbbbr#ssb#gg
gGggBbbGg#bsWWsbb#BGGgggbbbbbbrr#bsb#ggg
GggBBbGg#bssWsb##BGGGggbbfffffbr#bb##gg
ggBBbbg#bsWssb#BGGggbbbbybrrbybb##BGgg
gBBbbgg#bsWsb#BGgbbbbbrbybrrbybbbrBgg
BBBbbg#bsssb#BgggbrrrbbbyyyyyybbrrBg
"""),
    (1, 18, """
.gggg...............
gGLLLGgg............
.gGGLLLGg...........
..ggGGGGGg..........
..gGggggBBg.........
.gGGGLLLGGgg........
.gGGLGGGGGgg........
.gLGGGggggBBg.......
gLGgggBBggg.........
gggBBBgg............
"""),
    (16, 1, """
.........rrr
........rRRRr
......rrRROORr
....rrRROOORORr
...rRROOOOOROORr
..rRROOyOOOROOORr
.rRROyyOOOOROOORr
.rROyyOOOOOROOOORr
rRROOOOOOOOROOOORr
rROOOOOOOOyROOOORr
rROOOOyyOOOROOOORr
rROOOyyOOOOOOOOORr
rROOyyOOOOOOOOORRr
rROOOOOOOOOOOORRr
.rROOOOOROOOORRr
..rRROOOROOORRr
...rrRROrRRRrr
.....rrr#rrr
"""),
    (3, 6, """
..rrr.....rrrr
.rRRRrrrrrRRRRrr
rRRRRRRRRROOOOORr
.rRRROOOOOOyyOOORr
.rRRROOOOOOOyyOOORr
.rRROORROOOOyyOOOORr
.rRROOOORROOOOOOOORr
rRROOyOOOORROOOOOORr
rROOyyOOOOOORROOORRr
rROOOyOOOOOOOORRORr
rROOOOOOOOOOOOOORRr
rRROOOOOOOOOOOOOORr
.rRROOOOOOOOOOORRr
..rRRROOOOOOORRrr
...rrRRRRRRRRrr
.....rrrrrrrr
"""),
    (31, 7, """
..........rrrr
......rrrrRRRr
....rrRRRRRRRr
..rrRROOOORRr
.rRROyyOOORRr
.rROyyOOORORr
rROOOOORROORr
rROOOOROOOORRr
rROOOROOOOORRr
rRORROOOOOORRr
.rROOOOOOORRr
.rRROOOOORRr
..rrRRRRRrr
....rrrrr
"""),
    (3, 21, """
.........rrrrrr
......rrrRROOOOrrr
.....rRRROOOOOOOORr
....rRROOOOOOOOOORRr
...rROOOyyOOOOOOOORr
..rROOOyOOOOOORROORr
.rRROOOOOOORRROOOORr
.rROOOOORRROOOOOORRr
rRRRRRRROOOOOOOOORr
rRRRRROOOOOOOOOORRr
.rrRRRROOOOOOORRRr
...rrRRRROOOORRrr
.....rrRRRRRRRr
.......rrrrrrr
"""),
    (30, 21, """
.rrrrrrr
rRROOOOORrr
rROOOOOOORRr
rROOOOOOOOORr
rROOOOOOOOOORr
rRROORROOOOORr
rRROOOORROOORRr
rRROOOOOORRROORr
rRROOOOOOOOORRRr
..r.............r
..rRROOOORRrr
...rrRRRRrr
.....rrrr
"""),
    (14, 13, """
........########
......##ssssssss##
....##ssCCCWWCCCss##
...#ssCCWWWWWWWWCCss#
..#sCCWWWWWWWWWWWCCCs#
..#sCWWWWWWWWWWWWWWCs#
.#sCWWWWWWWWWWWWWWWWCs#
.#sCWWWWWWWWWWWWWWWWCs#
#sCWWWWWWWWWWWWWWWWWWCs#
#sCWWWWWWWWWWWWWWWWWWCs#
#sCWWWWWWWWWWWWWWWWWWCs#
#sCWWWWWWWWWWWWWWWWWWCs#
#sCWWWWWWWWWWWWWWWWWWCs#
#sCCWWWWWWWWWWWWWWWWWCs#
.#sCWWWWWWWWWWWWWWWWCs#
.#sCCWWWWWWWWWWWWWWWCs#
..#sCCWWWWWWWWWWWWWCs#
..#ssCCWWWWWWWWWWWCCs#
...#ssCCCWWWWWWWCCss#
....##ssCCCCCCCCss##
......##ssssssss##
........########
"""),
    (17, 17, """
...rr.........rr
..r.............r

...##.........##
..#WW#.......#W#
..#W##.......###
..####.......###
..####.......###
..#b##.......#b#
...##.........##
.pppp....###...ppp
ppWppp..#rrr#..pWp
.pppp...#rpp#...p
.........###
"""),
    (16, 35, """
...##ggggggg##...##ggggg##
.##LLGGGGGgggg###gGGGGGGGg#
#GLLGGggggGGGGg#gGGLLGGGgg#
#LGgggBB#ggGLGGgGGLLgggggg#
gggBBB##.BggGLGGGLLggBB#B#
BB##......BggGLLGLggB
...........BggGLGggB
............BggGggB
.............BgggB
"""),
    (35, 37, """
...#####
..#bbssb#
.#bsbbbbb#
.#bb##rbb#
#ssbrr#rb#
#bbbbb#rr#
#brrr#rr#
.#rr#rrr#
..#rrrr#
..#####
"""),
)


# The Peddler. His jaw is broad and the nearer eye a little larger. Warm
# eyelights repeat in the gilt fastenings of a plum shop apron.
PEDDLER = _portrait(
    '#dbgmLGcWtYPpvh',
    '100820 103838 185840 389858 78c048 b0e850 e8f888 f8d878 f8f8d8 d09040 f8b020 a860c0 683888 382048 f8a060',
    (1, 19, """
..tttttttt
.YYcccYYYYt
YcWYt...Ytt
YcYt
Ytt
Yttt
ttYYYtt
tYcWccYYttt
YcWcYYYYYYtt
YcYtttYYYYYt
YctdddttYYtt
Yctdddtttttt
YctttttYtttt
YcYYccYYtttt
Yctttttttttt
Yctttttttttt
YcttYttttttt
YctYcYtttttt
YctYcYtttttt
YcttYttttttt
tttttttttttt
.tttttttttt
"""),
    (3, 28, """
...........ddbbbbbbbbbbdddddddddd
.........ddbbgggmmGGGGGmmggbbbbbddd
.......ddbgmmGGmmccGGGGGGGmmggggbbbdd
......dbgmLGmmggbcccccGGGGGGmgggggbbbd
.....dbgmLGmgppddtttcccccccGGmgggbvggbd
....dbgLLmmppPPvvtttttcccccccmggbvppmgbd
...dbgmLmmppPPpvbtttttttcccccmgdbpPPpmgbd
..dbgmLmmppPPppvbddtttttttcccbddvpPppvmgbd
..bgmLmgppPPppvbbggbbbbbbbbbbbddvppppvmgbd
.bgmLLmgpPPppvbbgmGGGcccccGGmmmdvppppvmmbd
.bgmLmgpPPppvvvpppppppppppppppppvppppvmgbd
bggmmggpPPppvpppPPPPPPPpppppppppvppppvmgbd
bgmmggbppppvppppppppppppppppppppvvppvvbgbd
bggggbbpppvvppppppppppvvppppppppvvppvvbbbd
bbgggbdppvvppppppppppppvvppppppppvvppvvbbbd
bbbgdbdppvpppppppppppppvvpppppppppvvppvbgdd
bbbdgddpvpppppppppppppppvvpppppppppvvppvddd
bdbgbddvvpppppppppppppppvvpppppppppvvppvdd
ddgbbd#vpppppppppppppppppvvpppppppppvvppvd
dbbbbd#vpppppppppppppppppvvpppppppppvvppvd
"""),
    (3, 12, """
.........bbggggmmmmmmmmmmggbbbbb
......bbggmmmmLLLLLLLLLLLmmmmggbbbd
.....bgmmmLLLGGGGGGGGGGLLLmmmmggbbbd
...bbgmmLLGGGGLLLmmmmmmmmmmmgggggbbd
..bgmmLLGGGLLmmmmmmmmmmmmmmmmggggbbbd
.bgmLLLGLLmmmmmgggmmmmmmmmmmgggggbbbbdd
.bgmLGLLmmmmmmggggggggmmmmgggggggbbbbdd
bgmLLLmmmmmmgggggggbbgggggggbbggggbbbbbd
bgmLLmmmmmgggggggggbdgggggggbdggggbbbbbd
bgmLLmgggggggmmgggggggggggggggggggbbbbbd
bgmmmbbbgggggggggggggggggggggggggggbbbbd
bgmmgbddbbggggggggggggggggggggggbbdddbbd
bgmgggggdddbbbbbbbbbbbbbbbbbbbbbddddbbdd
.bgggggggggddddddddddddddddddddddddbbbd
.bbggggggggGcccGGGGGGGGGcccccccttthbbbd
..bbgggggmGccWWWWWWWWWWWWWccccctttbbbd
...bbgggmmGccWWWWWWWWWWWcccccttttbbbd
.....bbbbmmGcccccccccccccctttttbbbd
.......ddbbmmGGccccccccccttttbbbd
..........dddbbgggmmmmmmmggbbdd
.............dddddddddddddd
"""),
    (6, 2, """
......bbbbbb
....bbmmmLLLbb
...bmLLGGGGGmgb
..bmLGGLLLLmmggb
.bmLGmmgggggmmggb
.bmLgbb#####bbmgb
bmLgb##WWWWc##bggb
bmmb#WWWWWWWcc#bgb
bmm#WWW#####Wcc#gb
bgm#WW##WW###Wc#bb
bgm#WW##W####Wc#bb
bgg#WW#######cc#bd
.bgb#WW##bb#cc#bbd
.bbgb#WWcccc##bgd
..bbgb######bggbd
...bbgmmmmmmggbd
.....bbbbggbbbd
"""),
    (28, 3, """
.....bbbbb
...bbmLLLmbb
..bmLGGGLLmgb
.bmLGmmggmmggb
.bmgb#####bggb
bmg#WWWWWcc#bgb
bg#WWW####Wc#gb
bg#WW##WW##c#gb
bg#WW##W###c#gb
bg#WW######c#bb
bbg#WW#bb#c#bbd
.bbgb#ccc##bgd
..bbg####bggbd
...bbgmmggbbd
.....bbbbbd
"""),
    (10, 22, """
hhhhhh....................hhhh
.hhhh......................hh
....#######################
.....d###################d
......cdhhhhhhhhhhhhhhdcc
......cccddddddddddddccc
"""),
    (7, 19, """
.gG.......mm
.G..c
...c
"""),
    (6, 34, """
......ppp
....ppPPp
...pPPppp
..pPPpppp
.pPPppppv
pPPppppv
PPppppvv
Pppppvv
ppppvv
pppvvv
ppvvv
pvvv
vvv
"""),
    (9, 38, """
..###...................###
.#tYt#.................#tYt#
#YWcYt#...............#YWcYt#
#cYYtt#...............#cYYtt#
#ttttv#...............#ttttv#
.#####.................#####
"""),
    (18, 42, """
#tttttttttt#
tYcWWYYYYYYt
#ttYcYYtttt#
..#tYcYt#
...#tYt#
....###
"""),
)


# The Drain Wizard. Eyes like twin lanterns. The filigree and a single
# amethyst clasp pick up the light from the staff.
WIZARD = _portrait(
    '#dpuvVtbYGWfFOa',
    '100818 201038 381858 582890 8040c8 c080f8 583028 a05820 e89828 f8d858 f8f8c8 d03830 f87818 f8b830 f8d090',
    (1, 27, """
...........dppuuuuvvvvuuuuuuuppdd
........dpuuuuvVVvvvvvvvvvuuupuppd
......dpuuvvvvVvuuuuuuuupppppuuuupd
.....dpuuvVVvuupddddddddddpuuvvuuupd
....dpuvvVvuupddpuuuvvvvuppdpuvvvuppd
...dpuvVVvupdpuuupddddddpppddpuuvvupd
...puvVvupdpddpppbbbbbbbbbpdpppuuvvupd
..puvVvuppppbbbbYYGGGYYYbbtddpppupupdd
..puvVuppbYGGYYbbttddttbbbYbdpppupupd
.puvvvupbYGbbtdppppddpppptbYbpupuuppd
.puvvupbYGbtdpuuuupddppupptbtupuupuupd
.puvvupYGbtdpuvvupdpppuvupdtpuuuupppud
puvvupbYbtpuuvvvpdpppuuvuuupuvvvupppud
puvvupYbtpuuvvvpdpupuuvvvvupuvvvuupppud
puvupbYtpuuvvvpdpupuuvvuvvupuvvvupuppud
puvupYbtpuuvvupdpuuuvvuppupuvvvuppupppd
puupbYtpuuvvupdpvuuvvupppupuvvuppuupppd
puupYbtpuvvupdpuuuvvupdpupuvvuppuuppppd
pupbYtpuuvvpdpuuuvvupdpupuvvuppuuvupppd
pupYbtpuvvpdpuuuvvupdpupuvvuppuuvuppppd
ppbYtpuvvpdpuuuvvupdpupuvvuppuuvupppppdd
"""),
    (3, 1, """
................dd
...............duvp
..............duvVup
.............duvVVvup
............duvVvvvuup
...........duvVvvvuuupp
..........duvVVvvuuuuupd
.........puvVVvvuuuuuuupd
........puvVVvvuuuuuupuuud
.......puuvVvvuuuYtppuuuvud
......puuvVvvuuuYGbtppuuuvud
.....puuvVvvuuubYWYbtpuuuuuud
.....puvVVvuuuuubYbtpppuuvvupd
....puvVVvuuuppuubtppdpupuuvupd
...puuvVvvuuupupdddppbbtppuuupp
...puvVvvuuupbbtttbbYGYbbtppuppd
..puvvvvuupbYGGGYYYYbbttYbpppuud
..puvvvuupYGbbtttdddddddttbYbpuud
.puvvvuupYGbtd############ttYbpuud
.puvvuupYGbtd##############dtYbpuud
.puvvupYGbtd################dtbppud
puvvupbYbtdd#################dtbppd
puvvupYbtd#####################bppd
puvvupYbt######################bppd
puvvupGYbt####################btppd
puvvuubGYt###################bYbppd
puuvvuubGYbt###############tbYbuppd
puuuvvuubYGYtt###########ttYYbuppd
.puuuvvuuubYGYbbtttttttbbYYbupppd
.dpuuuvvuupbbYYGGYYYYYYYYbuppppd
..dppuuuuuuuppbbbYYYYYbbpppuppd
....ddppupppupddbbbbbbdpuuppd
......ddppppppppddddpuupppd
.........ddddpppppppppdd
"""),
    (17, 21, """
.YG.......GY
YWWG.....GWWY
YWWG.....GWWY
YWWG.....GWWY
YGGY.....YGGY
.YY.......YY
"""),
    (19, 33, """
...ttt
..tYGYt
.tYbtbYt
tGtvVutYt
tYtVvptYt
.tbupdbt
..tbYbt
...tYt
....t
"""),
    (7, 27, """
..Y
.GGY
..Y
"""),
    (39, 16, "Ybt\n" * 32),
    (34, 1, """
.....f
.....ff
.....fFf
....fFOFf
....fFOOFf
...fFOOOFf
..fFOOGOOFf
.fFOOGGOOFf
.fFOGGWGOOFf
fFOGGWWGOOFf
fFOGWWWGGOFf
bfOGWWWGGFft
bYfOGGWGOFbt
tYGbFOOObYGt
.tYGbFFbYbt
..tbYGGYbt
...tYGGYt
....tbYt
...bGWGYb
....tYbt
"""),
    (32, 33, """
....pp##bbbt
...pbb#YaYYbb
..pYbt#aYbbYb
.pGYbt#YaaYYb
.pYbtp#Ybttbt
.pYbtpp#YGYb
puYbtppd#tt
puubtppd
.upbppd
..pppd
"""),
)


# Snail hermit. The raised eye stalks flank the shell's warm spiral.
SNAIL = _portrait(
    '#dgbtMSWycYGrRp',
    '101028 182840 185058 208088 50b8a8 80e0b8 c0f8c8 f8f8e0 703028 b85828 f8a838 f8d870 601830 c83048 f87858',
    (16, 7, """
...........yyyyyyyy
.........yyccYYYYYYccyy
.......yycYYGGGGGGGYYYcy
.....yycYYGGGWWWWGGGGYYcy
....ycYYGGWWGGGGGGGGGGYYcy
...ycYYGGGGGGYYYYYYYGGGYcy
..ycYYGGGYYYcccccccccYGYYcy
.ycYYGGGYYccyyyyyyyyccYYGYYy
.ycYGGGYYcyyddddddddyycYYGYcy
ycYYGGYYcydyyccYYYYYccycYYYcy
ycYGGYYcydycYYYGGGGGYYcycYYcy
ycYGGYcydycYGGGGYYYYYYcycYYcy
ycYGYcydycYGGYYccccccYYcycYcy
ycYGYcydycYGYccyyyyyccYcycYcy
ycYYYcydycYYcyydddyycYYcycYcy
ycYYYcydycYcydyycYcycYcyycYcy
ycYYYcydycYyydycYcyycYcyycYcy
ycYYYcydyccyyddcyyycYYcycYccy
ycYYYcyydyccyyddyycYYcyycYccy
ycYYYccydyyccyccYYYYcyycYYccy
.ycYYccyydyyccYYYYccyycYYccy
.ycYYYccyyddyyccccyyycYYYccy
..ycYYYcccyyddyyyyyycYYYccy
..ycYYYYcccyyyccccccYYYccyy
...ycYYYYYYcccyYYYYYYcccyy
....yyccYYYYYYYYYYYccccyy
......yycccccccccccccyy
........yyyyyyyyyyyyy
"""),
    (26, 13, """
#
.##
...#
....#
.....#
.....#
......#
......#
.......#
.......#
.......#
.......#
......#
......#
.....#
.....#
....#
...#
..#
"""),
    (2, 24, """
...........ggggggg
..........bttttttbb
.........bttttttttbb
........gttttttttttbg
.......gbbtttttttttbbg
.......ggbbtttttttttbbg
......gdbbbttttttttttbbg
.....ggdgbbbtttttttttbbbg
.....ggddgbbbttttttttttbbg
....ggbdddgbbbbtttttttttbbg
...ggbbggddggggbbbbbbbbbbggg
..ggbbbgtggdddddgggggggggddg
..gbbttgbttgggggdddddddddggbg
.gbbtttgbbbbtttttgggggggbttbg
.gbbttgbbbbbtttttttttttttttbbgggg
gbbtttggggbbbbbtttttttttttbbbbbbbggggg
gbbttgbbbgggggbbbbbbttttttbbbbbbbbbttbbggg
gbbtggbtttbbggggggggggbbbbbbbbbbbbbttttbbbg
gbbggbbttttttbbbbbbgggggggggggggggggggggbbbg
gbggbbbtttttgggbbbbbbbbbbggggggggbbbgggggggg
gggbbbtttttgggbbbbbbbbbbbbbbbbbggbbbbbbbbbbgg
gbbtttttttggggbbbbbbbbbbbbbbbbbbbbttttbbggggg
gbbttttttggggbbbbbbbbbbbbbbbbbbbbtttbbggggggg
gbttttttggggbbbbbbbbbbbbbbbbbbbttttbbgggggggd
"""),
    (6, 13, """
........gggggggggg
......ggbtMSSSMMMttgg
.....gbtMSSSSMMMMMMttg
....gbtSSSMtttttMMMMttg
...gbtSSMtttttttttMMMttg
..gbtSMttttttttttttMMttbg
..gtSMtttttttttttttttttbg
.gbtMttttttttttttttttttbbg
.gbtMtttttttttttttttttttbg
gbtMtttbbtttttttttttttttbg
gbtMtttrppptttttttttttpptbg
gbtMttppppttttttttttttttbbg
gbtMtttttttttttttttttttbbg
gbbtMtttttttddtttttttdtbbg
.gbbttttttttttdddddddtbbg
.ggbbttttttttttttttttbbg
..ggbbtttttttttttttbbbg
....ggbbbbbbbbbbbbbbgg
......gggggggggggggg
"""),
    (4, 2, """
....gggg
..ggtMMtgg
.gbtMSSMttg
.gMSSSSSMtg
gbSWWWWWStbg
gtSWW###WStg
gtSW##W##Stg
gbSW#####Stg
.gbSW###Stg
.gbtSSSSMbg
..ggbtttbg
....ggbMtg
.....gbMtg
.....gbMtg
......gtMtg
......gtMtg
......gbttg
.......gbb
"""),
    (22, 1, """
....gggg
..ggtMMtgg
.gbtMSSMttg
.gMSSSSSMtg
gbSWWWWWStbg
gtSWW###WStg
gtSW##W##Stg
gbSW#####Stg
.gbSW###Stg
.gbtSSSSMbg
..ggbtttbg
...gtMbbg
...gtMbg
..gtMbbg
..gtMbg
.gtMbbg
.gtMbg
.gbbg
"""),
    (6, 35, """
..##########........##########
.#GGWWWWWWGG##....##GWWWWWWWGG#
.#GWWWWWWWWWWG#..#GWWWWWWWWWGG#
.#YYGGGGWWWWWWG##GWWWWWGGGGGYY#
.#rryyyyyyyGGGG##GGGGyyyyyyyrr#
#RppRRRRRRRyyyy##yyyyRRRRRRRppR#
#RRRRRRRRRRRRRRrrRRRRRRRRRRRRRR#
#RRrYYYYYYrrrr#GG#rrrrYYYYYYrRR#
#RRrYrrrrrrrrr#YY#rrrrrrrrrYrRR#
#RRrYrrrrrrrrr#YY#rrrrrrrrrYrRR#
#RRrrrrrrrrrrr#YY#rrrrrrrrrrrRR#
#rrrgggrrrrrrr#cc#rrrrrrrrrrrrr#
#rrgbbgrrrrrrr#cc#rrrrrrrrrrrrr#
"""),
    (4, 39, """
....ggg.......................ggg
...gtMtg.....................gtMtg
..gtMttg.....................gttMtg
..gtMttbg...................gbttMtg
.gbbttttg...................gttttbbg
gbttbbtbg...................gbtbbttbg
gbbttbbbgg.................ggbbbttbbg
.gbbttbbbg.................gbbbttbbg
..gggbbbg...................gbbbggg
"""),
)


# Moth sister. Paired wing markings echo the teardrop. The larger
# near wing and the tilt of the lashes make her look down at the relic.
MOTH = _portrait(
    '#dpuvVmMcWTtyrG',
    '100820 201840 383070 5048a0 8880d0 c0b0f0 208098 50d8e8 f8d890 f8f8e0 e89870 f8b8a0 b06048 a03058 f8b838',
    (2, 10, """
....ppp..............................pp
...pvVVpp...........................pVvp
..pvVVvuvpp.......................ppVvvup
..pvVvuuuuvp.....................puvvvvup
.pvVvuppppuvp...................puvuuuuup
.pvVupmmmmuuvp................ppuvupmmupp
.pvupmMMmmmuvp...............ppuvupmMMmpup
pVVupmMWMmmuvup.............puuvupmMWMmpup
pVvupmmMMmppuup.............puuvupmmMmppup
pVvuupmmmppppup.............puuvuppmmpppup
pVvuuuuppppppup.............puuvupppppppup
pVvuuuuuuppppup.............puuuvuppppppup
pVvuvvvuuuppppup...........puuuuuuppuuupup
pVvuuvvvuuupppup...........puuuuuppuuupdup
pVvupuuuvvupppup...........puuuppuuuupdpup
pVvppuupuuvuppup...........puupppuuupdpup
pvuppuppppvuppup...........pupppuuuuppup
pvuupVvpuuvuppup...........puppuuupVvpuup
pvuppVvuppvuppup...........puppuppuVvpuup
pupppuupppupppup...........puppupppuuppup
pupppppppupuppup...........puppupppppppup
pppppppuvpupppup...........puppupuvuppppp
.pppuuuvuppuppup...........puppupuvuuuppp
.ppuvvvuppuuppup...........puppuppuvvvupp
.ppuVVupuuupppup...........pupppuupuvVupp
..ppvvupuuupduup...........puupduupuvupp
..puuuppuuppduup...........puupdpuuuppup
...pppuuuppdpuup...........puupddpuuupp
....puuuppdpuuup...........puuupddpuup
....puvuppdpuvup...........puvupddpup
....pvVupdpuuvup...........puvupddpup
....pvvudpppuvup...........puvupddpup
.....puupdpupuup...........puuupdpup
.....pppppppuup.............puuppppp
......puuvuppp...............ppuuup
.......pvvupp.................pvvup
........pppp...................ppp
"""),
    (9, 30, """
........dddddddddddd
......dpvVVvvvvvvvuvpd
.....dpvVcWWWWWWWWcVupd
....dpvvcWcWWWWWWcWcvupd
....dpuvcWccWWWWccWcuupd
...dpuucWcccWWWWcccWcuupd
..dpuuvcccccWWWcccccvuuppd
..dpuuvvcTccccccccTvvuuupd
.dpuuuvpvcTTccccTTcvpuuuppd
.dpuuuppvvVcTTTTcVvppuuuppd
dpuuuupdpvvcGyyGcvpdpvvupppd
dpuuuppddpvGyWWyGpdppvvupppd
dpuuuppddpGyWMMWyGpdpvvupppd
dpuvuppddpvGyWMyGvpdpvvupppd
dpuvuppddpvvGyyGvvpdpvuupppd
dpuvuppdppvvcGGcvvpppvuupppd
dpuuuppdpuvvvccvvvupuvuupppd
dpvuppdpuuuvvvvvvuupupvupppd
"""),
    (11, 9, """
...........vvvvvv
.........vvVWWWWWVv
.......vvVWWWWWWWWVv
......vVWWWWWccWWWWWVv
.....vVWWWcccTTcccWWWVv
....vVWWccTTccccTTccWWVv
...vVWWcTTccWWWWccTTcWWVv
...vVWcTccWWWWWWWWccTcWVv
..vVWcTcWWWWWWWWWWWWcTcWVv
..vVWcTcWWWWWWWWWWWWcTcWVv
.vVWcccWWWWWWWWWWWWWWcccWVv
.vVWccWWWWWWWWWWWWWWWWccWVv
.vVWccWWWWWWWWWWWWWWWWccWVv
vVWWccWWWWWWWWWWWWWWWWccWVv
vVWWccWWWWWWWWWWWWWWWWccWVv
vVWWccWWWWWWWWWWWWWWWWccWVv
uVWWcccWWWWWWWWWWWWWWcccWVu
uVWVcccWWWWWWWWWWWWWWcccWVu
uVWWVcccWWWWWWWWWWWWcccVWWu
uVWWVvcccWWWWWWWWWWcccVvWWu
puVWWVvcccccWWWWcccccVvWWVp
puVVWVVvccccccccccccvVVWVVp
.puVVVvvTttccccccTtTvvVVup
..puvvuvvcTTTTTTTTcvvuvup
...puupuvvcWWWWWWcvvupup
....pppppvvccWWccvvpppp
......pdpvvvvccvvvvpdp
"""),
    (10, 1, """
.pvvv...................vvvp
pVVvvvp...............pvvVVpp
vVvppvvp.............pvvppvVv
vvp..pvvp...........pvvp..pvv
.p....pvvp.........pvvp....p
.......pvvp.......pvvp
........pvp.......pvp
.........pvp.....pvp
.........puvp...pvup
..........pvp...pvp
..........pup...pup
...........dp...pd
"""),
    (18, 18, """
...yy........yy
.yy............yy

#.....#....#.....#
.#####......#####
..#............#
tttMtt......ttMtt
.ttMW........WMt
...mM........Mm
...m..........
..mMm..rrr
..mWM.r...r
...m
"""),
    (22, 12, """
...G
..yWy
.GWGWG
..yWy
...G
"""),
)


# Blind gardener. The antennae end in new shoots. One hand rests on
# the copper rose of a patinated watering can.
BEETLE = _portrait(
    '#duvWcTrRhoGmML',
    '100820 202038 383858 686088 f8f8d8 f8d890 d88858 881838 e82830 f86848 f8a848 206050 309888 50c8b0 b0f880',
    (2, 19, """
..............################
..........##rrRRRRRRRRRRRRRRRrr##
........##rRRRhooooooohhhhhhRRRRr##
......##rRRhooWWooooooohhhhhhRRRRRr#
.....#rRhooWWWoohhRRRRRRRhhhhhRRRRRr#
....#RhoWWoohhRRRRRRRRRRRRRhhhhRRRRRr#
...#RhWWoohhRRRRRRRRRRRRRRRRRhhhhRRRRr#
..#RhoWohhRRRRRRRRRRRRRRRRRRRRRhhhRRRRr#
..#RhoohRRRRRrrrrrrrrrrrrrRRRRRRRhhhRRr#
.#RhoohRRRrrr#############rrrRRRRRhhhRRr#
.#RhohRRRrr#ddddddddddddddd#rrrRRRRhhRRr#
#RhohRRRrr#duuuuuuuuuuuuuuud#rrRRRRRhhRRr#
#RhohRRrr#duuuuvvvvvvvvvuuuud#rrRRRRRhRRr#
#RhohRrr#duvvuudddddddddduvvud#rrRRRRhRRr#
#RhohRr#duvudd###########dduvud#rRRRRRRRr#
#RhhhRr#duudd#ddddddddddd#dduud#rRRRRRRRr#
#RhhRRr#dudd#duuuvvvvvuuud#ddud#rRRRRRRRr#
#RhhRRr#dudd#duuuuuuuuuuud#ddud#rRRRRRRrr#
#RhhRRr#dudd#dduuuuuuuuudd#ddud#rRRRRRRrr#
#RhhRRr#duudd#ddddddddddd#dduud#rRRRRRRrr#
#RhRRRr#duvudd###########dduvud#rRRRRRrrr#
#RRRRRr#duuvvuuudddddddduuvvuud#rRRRRRrrr#
#RRRRRrr#duuvvvvuuuuuuuuvvvuud#rrRRRRrrr#
#RRRRRRrr#duuuuvvvvvvvvvuuuud#rrRRRRRrrr#
.#RRRRRrrr#dduuuuuuuuuuuuudd#rrRRRRRrrr#
.#RRRRRRrr#ddddddddddddddddd#rrRRRRRrrr#
.#rRRRRRrr#ddduuuuuuuuuuudd#rrrRRRRrrr#
..#rrRRRrr#dddddddddddddddd#rrRRRRRrr#
...#rrrRrr#dddddddddddddddd#rrRRRRrr#
"""),
    (8, 9, """
..........###########
.......###uvvvvvvvuud###
.....##uvvWvvvvvvvuuuuud##
....#uvvWWvvvvuuuuuuuuuuud#
...#uvWvvvuuuudddddddduuuud#
..#uvWvvuuudd#########ddduud#
..#uWvvuuud#TcccccccccTT#dud#
.#uvvvuuud#cWWWWWWWWWWWcc#dud#
.#uvvuuud#cWWWWWWWWWWWWWcc#dd#
#uvvuudd#cWWWWWWWWWWWWWWWWc#dd#
#uvvudd#cWWWWWWWWWWWWWWWWWWc#d#
#uvuudd#cWWWWWWWWWWWWWWWWWWc#d#
#uvvud#cWWWWWWWWWWWWWWWWWWWcc##
#uvvud#cWWWWWWWWWWWWWWWWWWWcc##
#uuuudd#cWWWWWWWWWWWWWWWWWWc#d#
#duuudd#cWWWWWWWWWWWWWWWWWWc#d#
#duuudd#ccWWWWWWWWWWWWWWWWcc#d#
.#duuudd#ccWWWWWWWWWWWWWWcc#dd#
.#dduuudd#ccWWWWWWWWWWWWcc#dd#
..#dduuuud#ccWWWWWWWWWWcc#ddd#
...#dduuudd#TccccccccccT#ddd#
....#ddddddd#TTTTTTTTTT#ddd#
.....##dddddd##########ddd#
.......##ddddddddddddddd##
.........###############
"""),
    (10, 18, """
..######...........#######
##vvvvuu###########uuvvvvu###
#uuuuuuuuvvvvvvvvvvuuuuuuuud#
#ddddddddduuuuuuuuuddduudddd#
d########ddddddddddd#########
ddd######################dd#
.dddddddddddddddddddddddd##
..########dddddd#########
"""),
    (18, 26, """
TT..............TT
"""),
    (24, 26, """
..r...r
...rrr
"""),
    (6, 3, """
.GGGGG
.GLLMMGG
.GMLLmmMG
.GmMLLmmG
..GmmMLLMG
...GGGGGMud
.........dvu
..........dvu
...........du
...........dud
"""),
    (28, 1, """
.......GGGGG
.....GGMLLLG
....GmMLLMMG
....GMLLMmG
...GMLMmmG
...GmGGGG
..ud
.du
.ud
.du
du
du
"""),
    (10, 33, """
.......#####
......#MMMMM#
.....#MLGGGmM#
.....#MG...GM#
.....#MG...GM#............#####
..####G#####G####........#oWoT#
.#MLLLLLLLLLLLLMM#......#oWocT#
#MLmmmmmmmmmmmmmmM#....#MTTrrr#
#MLmMMMMMMMMMmmmmm#...#LMm#..#
#MLMMMMMMmmmmmGGGG####LMm#
#MLLMMMmGGGGGGmmGmmMMLMm#
#MLLMMMmGGGGGGmmGmMMmmm#
#MLMMMmmGGGGGGmmGmmmmG#
#MLMmmmmGGGGGGmmGGGGG#
#MmGGGGGGGGGGGGGGG###
"""),
    (5, 36, """
...####
..#uvvu#####
.#uvuuuvvvuu#
#uvvvuuuuddd#
#uvvuuuuu###d
#uvvuudduuuud#
#uvuuuddddddd#
#uvuuud####d#
#uuduuduuuudd
#duuuudddddd#
.#duud######
..####
"""),
)
