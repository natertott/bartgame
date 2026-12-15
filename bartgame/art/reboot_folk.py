"""Native hand-inked character sprites. One letter per pixel at GBA resolution."""
from PIL import Image


def _frame(w=32, h=32):
    return Image.new('P', (w, h), 0)


def _paint(image, x, y, drawing):
    for j, line in enumerate(drawing.strip().splitlines()):
        for i, ink in enumerate(line.strip()):
            if ink != '.':
                image.putpixel((x + i, y + j), int(ink, 16))


# Leaf, mint and lime skin, pale jaw, plum apron, rose cheeks and gilt.
PEDDLER = [
    '#000000', '#100818', '#103038', '#187048', '#58b848', '#b8e858',
    '#d8c870', '#f8f0a8', '#301850', '#682888', '#b060c8', '#f06858',
    '#803018', '#d87818', '#f8c838', '#f8f8e0',
]

_FROG = """
..1111....1111..
.155541..154441.
1544444115444431
1444444554444431
1444444554444431
1444444554444431
.14444555444431.
.15555554444431.
1555442442444431
1544bb44444bb431
1466677776666631
1677111111111661
.16777777777661.
..166777776661..
...12366666321..
....111111111...
"""

_EYES = {
    'open':  '21112/1ff71/1f111/27112',
    'left':  '21112/17ff1/111f1/21172',
    'down':  '21112/1fff1/1ff71/21172',
    'blink': '44444/55444/21112/34543',
    'grin':  '44444/21112/14441/54444',
}


def peddler_head(name):
    im = _frame(16, 16)
    _paint(im, 0, 0, _FROG)
    for x in (1, 10):
        _paint(im, x, 2, _EYES[name].replace('/', '\n'))
    if name == 'grin':
        _paint(im, 2, 10, """
            116777777611
            .1ffffffff1.
            ..11bbbb11..
            ....1111....
        """)
    return im

# The two feet and the satchel stay at ground level. A double row behind
# the jaw keeps the head joint hidden at either endpoint of the head bob.
_FEET = """
...11111111.....11111111...
..1344433221...1223334431..
.14543343321...12334345441.
154325423421...124324324531
111.111.111.....111.111.111
"""
_APRON = """
.......1111111111.......
.....11999888888811.....
....1a99e99888889881....
...1aa99de998889d9881...
..1a99998cdeeedc899881..
..199988992cfc28999881..
.1a89a9888ebbbe88899881.
.1989999988cec888889981.
.19889999888d8899988991.
..18888999888889988881..
...1119deedcccded9881...
......18889988888111....
.......1111111111.......
"""
_PACK = """
.....111..11.
..11.1fe11fe1
.1ee11ed1cdd1
.1de14331cc1.
..1c14421ddd1
.1344441dffe1
.1443331deed1
.1deeeecccc1.
.1cdfecccd1..
1deecddcd1...
1ee11fe1c1...
1ed14331c1...
1cd15521c1...
1de44533d1...
1cc43322c1...
.1dddddc1....
..111111.....
"""
_COINS = {
    '9':  '.11111./1effed1/1fddde1/1ed1de1/1edddc1/1cdddc1/.11111.',
    '7':  '.111./1fed1/1ede1/1dec1/1edc1/1ddc1/.111.',
    '5':  '.11./1fe1/1ed1/1de1/1de1/1cd1/.11.',
    '3':  '.1./1f1/1e1/1e1/1d1/1c1/.1.',
    '5b': '.11./1df1/1de1/1cd1/1cd1/1cc1/.11.',
    '7b': '.111./1def1/1cde1/1ccd1/1cdd1/1ccc1/.111.',
    '9b': '.11111./1ddeef1/1dcdde1/1dcddd1/1dcccd1/1ccccd1/.11111.',
}


def peddler_body(name):
    im = _frame()
    dy = int(name in ('breathe', 'tap2', 'slap', 'rub1'))
    _paint(im, 2, 27, _FEET)
    _paint(im, 2, 10, _PACK)
    # The fold below the brooch compresses on the in-breath. The hem
    # and all three toe rows stay put while the shoulders come down.
    folds = _APRON.split()
    if dy:
        del folds[9]
    _paint(im, 4, 17 + dy, '\n'.join(folds))
    if name.startswith('rub'):
        shift = 1 if name == 'rub1' else 0
        _paint(im, 6, 21 + shift, """
            .1a9811......
            1aa991111....
            1a9e15554111.
            199d154444431
            .18813343331.
            ..111111111..
        """)
        _paint(im, 15, 22 - shift, """
            ......19881
            .11111d9981
            154441e9981
            14434413881
            .111111111.
        """)
    else:
        lift = name == 'lift' or name.startswith('spin')
        _paint(im, 4, 21 + dy - 2 * lift, """
            ..11111...
            .1aee9a1..
            1a9dd9941.
            1998111111
            .198155441
            ..11343431
            ....11111.
        """)
        if name == 'lift':
            _paint(im, 8, 22, '15541\n13431\n.111.')
        if lift or name == 'slap':
            turn = name[4:] if name.startswith('spin') else '9'
            coin = _COINS[turn].split('/')
            _paint(im, 6 - len(coin[0]) // 2, 23, '\n'.join(coin))
            if name == 'slap':
                _paint(im, 3, 24, '1111111\n15544431\n14343431\n.111111')
        _paint(im, 20, 21 + dy, """
            .1111...
            198991..
            198ee91.
            188dc91.
            .1554411
            .1434431
            ..11111.
        """)
        if name == 'tap':
            _paint(im, 24, 25, '511\n113')
        elif name == 'tap2':
            _paint(im, 22, 25, '513\n131')
    return im


# Cloak's dark folds through the saffron edge, gold jewellery, pale gloves,
# and the last four inks for living flame (d/e animated in hardware).
GATEKEEPER = [
    '#000000', '#100818', '#281038', '#481878', '#7828b8', '#b058e0',
    '#e890f8', '#703018', '#c06820', '#f8b830', '#f8e890', '#f8c098',
    '#b03020', '#f09028', '#f8e888', '#f8f8e0',
]

_HOOD = """
........1111........
.......154431.......
......155443311.....
.....15544433891....
....155494333341....
....154494433331....
...15449433333321...
...1544433a944321...
..15444382a8983321..
..1544398211198331..
.154439821111198331.
.154498211111119831.
.144982111111111931.
1454811111111111921.
1449811111111111921.
1449811111111111821.
.13491811111111831..
.12338981111118931..
..122388988889321...
...112339a998321....
.....1122332211.....
.......111111.......
"""

_ROBE = """
.....1111111111.....
....143222222231....
...15443333332331...
..1544398339833331..
..14439839a3983321..
.154438328982833321.
.154498321128433321.
.144498329128432321.
.144983329128432321.
154498329a928439231.
154983328982849a9231
14498332912843393231
14898332912843899231
19833999811899838981
188998321..123899881
.1111111....1111111.
"""

# The flared cuff tracks the planted staff. For the kindle pose the
# elbow rises and the hand wraps the same shaft six pixels higher.
_ARM = """
11.....11.
141..11981
14311ab91.
143312bb1.
134398811.
.133321...
..1111....
"""
_RAISED = """
.....1111
....1ab91
....12bb1
...18911.
...13421.
..134321.
.1344321.
.134321..
134321...
12211....
"""
_STAFF = """
1.....1
191.1a1
1a98981
.18381.
..191..
.18a81.
..171..
..191..
..181..
..181..
..181..
..181..
..181..
..191..
..181..
..181..
..181..
..181..
..181..
..181..
..181..
..181..
.18981.
..171..
..111..
"""


def wizard(name):
    im = _frame()
    dy = int(name.startswith('breath'))
    _paint(im, 5, 16, _ROBE)
    _paint(im, 4, 1 + dy, _HOOD)
    # The candle-like glints contract to a thread in the blink poses.
    if name.endswith('blink'):
        _paint(im, 10, 15 + dy, '1299119921')
    else:
        _paint(im, 10, 13 + dy, '''
            12fa11af21
            11aa11aa11
            1198118911
        ''')
    _paint(im, 23, 7, _STAFF)
    if name.startswith('kindle'):
        _paint(im, 19, 14, _RAISED)
    else:
        _paint(im, 19, 20 - dy, _ARM)
    _paint(im, 4, 18 + dy, """
        .14321...
        15443111.
        15491bbb1
        14491aba1
        14893111.
        138321...
        .1821....
        ..11.....
    """)
    return im


# Flame curls independently in an 8×8 sprite, crystal socket stays planted
# at (26,8) on the 32×32 body. Hardware cycles inks d/e on the same clock.
_FLAMES = {
    'w0': '..c...../..dc..../..cdc.../.cdecc../.ddefdc./.defedc./..efed../...ed...',
    'w1': '....c.../...dc.../..cddc../..defc../.cdefdc./.defedc./..efed../...ed...',
    'w2': '.....c../....dc../...cdc../..cdcc../.cdeedc./.deffdc./..efed../...ed...',
    'w3': '...c..../...dc.../...cdc../.ccddc../.cdeedc./.deffdc./..efed../...ed...',
}


def flame(name):
    im = _frame(8, 8)
    _paint(im, 0, 0, _FLAMES[name].replace('/', '\n'))
    return im



# Shared Forest OBJ bank. Deep indigo, lined pearl, mint, red and amber.
FOREST = [
    '#000000', '#100818', '#301840', '#583080', '#8858b0', '#c0a0d8',
    '#f8d890', '#f8f0c8', '#105050', '#189078', '#60d8a0', '#a03038',
    '#e85838', '#983818', '#e08828', '#f8e868',
]

# The Snail Sage peers over a red, brass-cornered book.
_SHELL = """
.....111111.....
...11ffeeee11...
..1f76eeeeddee1.
.1f6eddeeeeede1.
1ffeedefffeeded1
1feeedefbbededb1
1eeddeefbebeddb1
1eddeeefeeeedbb1
1edeeeedbbbddbb1
1deeeeeeeeeebb1.
.1ddeeedddebb1..
.1bddeeeeeebb1..
..11bbddddbb1...
....11111111....
"""
_SNAIL = """
..111.......111..
.1aa91.....1aa91.
.1a991.....19991.
..181......1811..
..1a1......191...
...19111111191...
..18aaaaaaa891...
.19a77777aaa891..
.1a7aa77aaaa991..
1aa7aa7aaaaa9981.
1aaa11aaaa11a991.
1aaa11aaaa11a991.
1aa9aa9aa9aa9981.
.1aaa88118aa981..
.18aa77777a981...
..18977776681....
...187775681.....
...189755581.....
..18899558981....
.18999a9999981111
189a9998988888888
19988888828999999
18888888888888888
11111111111111111
"""
_BOOK = """
.111111.111111.
1f776661f776661
1ce7ff6e7ff6fc1
1bcbbbeebbbccb1
1fbcbbeebbcbef1
.1111111111111.
"""


def _snail():
    im = _frame()
    _paint(im, 14, 12, _SHELL)
    _paint(im, 13, 22, '1898811.\n18888881\n199988881\n1999988881')
    _paint(im, 4, 8, _SNAIL)
    _paint(im, 19, 27, '..11111\n889999911\n9aaa99981\n888888881\n11111111')
    _paint(im, 6, 25, _BOOK)
    _paint(im, 5, 27, '1a91\n1981\n.11.')
    _paint(im, 19, 27, '1a91\n1981\n.11.')
    return im


# The Moth Sister's paired wings frame a downturned mouth and one tear.
_MOTH_WING = """
...1111....
..175541...
.17544541..
.175333421.
1753433421.
1543aa3321.
1543a93321.
1533332321.
1433232321.
1433332221.
1434332321.
.143432321.
.122332221.
..1232221..
.15422221..
.15433221..
.14344221..
.14333221..
..122221...
...1111....
"""
_MOTH = """
.11.........11.
1471.......1741
.141..111..141.
..12115551121..
...157777751...
..15766666651..
..17677777761..
..17627777261..
..17611771161..
..17611771161..
..15777777951..
...1577117a1...
....15555a71...
...127575721...
..13427772431..
..14521712541..
..14366666341..
..12222322221..
...1232f2321...
...143efe341...
..14332e23341..
..12223232221..
...171111171...
...111...111...
"""


def _moth():
    im = _frame()
    left = _MOTH_WING.split()
    _paint(im, 3, 10, '\n'.join(left))
    _paint(im, 18, 10, '\n'.join(row[::-1] for row in left))
    _paint(im, 8, 8, _MOTH)
    return im


# The blind Compost Beetle carries a can, with polished metal catching
# the light on the left. A dark sash ties behind its leaf antennae.
_BEETLE = """
....1111........1111....
...1fa991......19aa91...
...1aa891......198891...
....18821......12881....
.....11111111111111.....
......1889aaaa9981......
.....189aa7777aa981.....
....189a76666667a881....
...112327677777674211...
..12b21111111111112bb1..
.1bcbbb2222222222bbbcb1.
.1cffcb17677777761bccb1.
1cf6cccb176111761bcccb21
1c6cccbba1766671abbccb21
1ccccbbba9effe89abbcbb21
1cccbbbba98ee889abbbbb21
1ccbbb2b889989988b2bbb21
.1bbbb22b8998998b22bb21.
..1bb2212b89898b212b21..
..1b221.128999821.1221..
..111.111111111111.111..
.....12221....12221.....
....143321....123341....
....11111......1111.....
"""
_CAN = """
...1111.....
..1a7981....
..198891..11
.11111111171
1aa77998991.
1799998981..
179999881...
1a9999881...
.1888881....
..11111.....
"""


def _beetle():
    im = _frame()
    _paint(im, 4, 8, _BEETLE)
    _paint(im, 2, 20, _CAN)
    _paint(im, 7, 20, '1111\n1761\n.11.')
    _paint(im, 21, 24, '1111\n1761\n1661\n.11.')
    return im


FOREST_FRAMES = {
    'hermit': _snail, 'brother_mark': _snail,
    'nun': _moth, 'sister_mary_grace': _moth,
    'gardener': _beetle,
}


# Curdled Cream retains the shared iron bank. Its silver and bronze
# ramps separate a riveted hat, a broad felt cap and a soft curd cowl.
_POT = """
....1111111111....
..118fff88887611..
.186766666654431..
.16ff76555545431..
.186655555544431..
.18655ccddc44331..
.1765cfefedc4331..
.1655cf8fecb4331..
.16554cdddcb4331..
1fededccbbcbcbdc1.
1cbbbbbbbbbbba991.
.111111111111111..
"""
_POT_FACE = """
..11111111111..
.13976666667a1.
1567f11fff11751
1557f11fff11751
.167fffd6fff61.
..1677f7777661.
...1767767651..
....11576511...
......151......
"""
_SPOON = """
..111..
.17861.
17f4561
1f65671
1f56761
1867751
.17541.
..1d1..
..1c1..
..1c1..
..1b1..
..1c1..
..1b1..
..1c1..
..1c1..
..1b1..
..1b1..
..1a1..
...1...
"""
_HIKER = """
.....1111111111111.....
...1166565555444431....
..178761c544c144431....
.1786751cdccb145443111.
.17655417dfe71456617f61
1865611478ef71456516761
17f6111446dc614451.111.
.161.14ccccbbbba41.....
..1..15ddddeeedc31.....
.....177544d454431.....
.....16554d3454321.....
.....1334334333221.....
......11111111111......
"""


def _climber(im, dy, talking):
    _paint(im, 23, 8, _SPOON)
    _paint(im, 5, 17, _HIKER)
    _paint(im, 9, 13 + dy, _POT_FACE)
    _paint(im, 8, 2 + dy, _POT)
    if talking:
        _paint(im, 15, 18, '111\n.d.')


_CAP = """
.........11111111........
.......11feeeeedd11......
......1feefeeeeeddd1.....
.....1feeeeddeeeedcd1....
....1fedeeeddededdccb1...
...1fededcdbdbddccbbb1...
...1dcbbbbaaabbaaaabb1...
..1abcccccdeedccbbbbaa1..
.1deeedeeefeeddeedddcdc1.
1feedddddddcccccbbbbbbaa1
1cbbbbbbbbbaaaaaaa9999991
.11111111111111111111111.
"""
_CAP_FACE = """
..111111111111..
.15eddddddddd51.
1567fff777777651
1567f11fff11f651
.167f11fff11f61.
..17edfffffdd61.
..117796669771..
....167777761...
.....1111111....
"""
_SHAWL = """
........1111111........
......11ddccccb11......
.....1ddcbdbabdcc1.....
....1edcbbaeeabbcb1....
...1edcbbbcddcbbbbb1...
..1cdbbbbcceccbbaabb1..
11cbbaaabbbdaaaabbaad11
1f71aaaccbceccbbaaa17f1
1861.1cccbbdbbbbaa11761
.11.1ccdbba9aabbbba111.
....1dddcccccccccbb1...
.....11111111111111....
"""


def _pilgrim(im, dy, talking):
    _paint(im, 4, 18, _SHAWL)
    _paint(im, 8, 12 + dy, _CAP_FACE)
    _paint(im, 3, 2 + dy, _CAP)
    if talking:
        _paint(im, 15, 18, '111\n.1.')


_COWL = """
......111111....
....11fffee71...
...1ff88eef761..
..1ff8f8ee8761..
..1f888f8876761.
.1f877887765561.
.18776555543661.
.17653111234361.
176531111111451.
18641ef111ef351.
18751de111de341.
176431111111341.
.17643111113451.
.18764433344651.
..176666566651..
...1178edc611...
.....11cc11.....
"""
_LANTERN = """
...111...
..1d1d1..
..1cbc1..
.1dcddb1.
1dedeedc1
1acfeec91
1acfefc91
1acfefc91
1aceedc91
1dcbbbdc1
.11cdc11.
...1c1...
...1d1...
...1c1...
...1c1...
...1b1...
...1c1...
...1c1...
...1b1...
...1c1...
...1b1...
...1b1...
...1a1...
...1b1...
...1a1...
...1c1...
...1a1...
....1....
"""
_WRAP = """
......11111111111......
.....1877777666551.....
....1f8777666655661....
...1f877765656556651...
..1f8766554544455665111
..18765cddcdcbbbc1651f71
.1875ccbdeedcbbbcc66761
.176111565dc4555411111.
.1c1.1666dc6654421.....
1f71.1876dc7565441.....
171.18776bc65554441....
.1..18765dc65555441....
....1edccbccccbbbc1....
.....1111111111111.....
"""


def _lamplighter(im, dy, talking):
    _paint(im, 21, 4, _LANTERN)
    _paint(im, 4, 16, _WRAP)
    _paint(im, 8, 4 + dy, _COWL)
    if talking:
        _paint(im, 14, 16, 'ee')


def cream(style, phase):
    """Anchor at least one foot on the baseline during the short staggered step."""
    im = _frame()
    for x, lifted in ((9, phase == 1), (17, phase == 2)):
        _paint(im, x, 28 - lifted, '.1aa1.\n1cbb91\n1ba991\n111111')
    (_climber, _pilgrim, _lamplighter)[style](im, int(phase in (1, 2)), phase == 3)
    return im
