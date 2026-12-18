"""The last toast. All poses share a 128px page centred on the king's
round middle. The Grail turns about its stem, the head about the chin.
"""
from math import cos, radians, sin
from PIL import Image, ImageDraw


# Cloth and gold from the Wizard portrait. The Bloom's vermilion
# and cream in his curls and cheeks. Moth blues through the crystal.
INK = {
    'o': '#100818',
    '1': '#201038', '2': '#381858', '3': '#582890', '4': '#8040c8', '5': '#c080f8',
    'i': '#686088', 'j': '#c0b0f0', 'k': '#d8c8e8', 'W': '#f8f8e0',
    'z': '#583028', 'y': '#a05820', 'Y': '#e89828', 'G': '#f8d858', 'L': '#f8f8c8',
    'r': '#901838', 'R': '#e82838', 'P': '#f88070',
    'a': '#383070', 'b': '#5048a0', 'c': '#208098', 'd': '#50d8e8', 'e': '#c0f8f8',
    'h': '#783020', 'H': '#b84820', 'F': '#f86830', 'f': '#f8a848',
    's': '#b06048', 'S': '#e89870', 'K': '#f8c888', 'U': '#f8e098',
    'm': '#d03830', 'M': '#f88070',
}
RGB = {k: (*bytes.fromhex(v[1:]), 255) for k, v in INK.items()}


PALLOR = dict(zip((RGB[c] for c in 'sSKUmM'),
                  [(104, 88, 112, 255), (152, 152, 120, 255),
                   (200, 208, 144, 255), (232, 232, 184, 255),
                   (136, 96, 104, 255), (192, 152, 128, 255)]))
COLD = {k: PALLOR.get(v, v) for k, v in RGB.items()}


def stamp(im, x, y, rows, inks=RGB):
    pixels = im.load()
    for j, line in enumerate(rows.strip().splitlines()):
        for i, ink in enumerate(line):
            if ink != '.':
                pixels[x+i, y+j] = inks[ink]


def oval(im, xy, ink, edge=None):
    ImageDraw.Draw(im).ellipse(xy, RGB[ink], RGB.get(edge))


def glint(im, x, y, t):
    if abs(t) < .14:
        stamp(im, x-1, y-1, '.e.\neWe\n.e.')
        if abs(t) < .05:
            stamp(im, x-3, y-3, '...e\n...W\n..eWe\neWWWWWe\n..eWe\n...W\n...e')


def grail(full=False):
    """Gold with a ruby sunburst, like the cup over the wood on the title."""
    im = Image.new('RGBA', (32, 32))
    stamp(im, 4, 1, '''
.....oooooooooooooo.....
..oooGLLLLLLLLLLGGYooo..
.oLGGYYyyyyyyyyyyYYGGYo.
oLGYYyyyyyyyyyyyyyyYYGYo
oWLLLLLLLLLLLLLLLLLLLGYo
.oyYGGGGGGGGGGGGGGYYyyo.
.oLLGYYYYYYYYYYYYyyYYyo.
..oWLGYYYYYGGYYYYyyYyo..
..oWLGYYYYGrrGYYYyyYyo..
...oWLGYYGrWPrGYYyyYo...
...oWLGYGzrRRrzGYyyYo...
....oGLGYYGrrGYYyyYo....
....oYLLGYYGGYYyyYYo....
.....oYGLGYYYYyyYYo.....
......oYGLLYYYyyYo......
.......oyYYGGYyyo.......
........ooGLLYoo........
..........oGYo..........
.........oLGYYo.........
.........oGGYyo.........
..........oGYo..........
..........oGYo..........
..........oGYo..........
..........oGYo..........
.........oLGYyo.........
.......ooLGGYYyoo.......
.....ooGLGGYYYYyyoo.....
....oWLLLLLLLLLLLGYo....
....oyyyyyyyyyyyyyyo....
.....oooooooooooooo.....
''')
    if full:
        stamp(im, 7, 3, '''
..rrRRRrRRRRRRrr..
rRPPPRRRrrrrrrrrRr
..rrrRrrrrrrrrrr..
''')
    return im


def crown(im, t):
    # Crystal spires growing through the gold circlet, faceted on both sides.
    for x, y in [(54, 28), (69, 28)]:
        stamp(im, x-3, y, '''
...o...
..odo..
.oecco.
oddbbao
occbbao
.obbao.
.obbao.
.oaabo.
..ooo..
''')
    stamp(im, 44, 30, '''
oo.................................oo
odo..............ooo..............odo
oeco.......ooooooGGGoooooo.......ocdo
odeco...oooGGGYYYYYYYYYGGGooo...ocdco
.oddcoooYYyyyyyyyyyyyyyyyyyYYooocdco.
.occboYYyyYYYYGGGGGGGGGYYYYyyYYobbao.
.oabaoGGGGGGGGGGGGGGGGGGGGGGGGGoaaao.
..oLGLLGGGLLGGGGGGGGGGGGGGGGGGGYYyo..
..oGGYYYYYYYYYYYYYYYYYYYYYYYYYyyyyo..
..oyGydoYYyGGGYYYYYYYYYGGGyYYydyyyo..
..oyYYayYYYyyyYYGGGGGYYyyyYYYyayyyo..
...ozzyYGGGGGGGGGGGGGGGGGGGGGYYyzo...
.....oozzzzyyyyyyyyyyyyyyyzzzzoo.....
.........ooooooooooooooooooo.........
''')
    for x in (50, 74):
        stamp(im, x-4, 30, '''
....o....
...oeo...
..oWddo..
.oeedbbo.
.oddcbao.
..occao..
..obbao..
...oao...
....o....
''')
    stamp(im, 56, 24, '''
......o......
.....oeo.....
....oWddo....
...oWeedco...
..oWeeddcco..
.oeWdddccbao.
oWWeeedcbbbbo
.oeeddcbbbao.
..odddcbbao..
...occbbao...
....obbao....
...YGzazGY...
..yGGGzGGGy..
..yLLGrGYYy..
...yGrPrGy...
...yGrRrGy...
....yGrGy....
.....yGy.....
......y......
''')
    glint(im, 60, 28, t-.48)
    glint(im, 73, 32, t-1.68)


def face(t):
    """Looking into the wine, gulping, startled awake, then gone."""
    im = Image.new('RGBA', (128, 128))
    gulp = 1.18 <= t < 2.5
    shock = 2.5 <= t < 3.37
    dead = t >= 3.37
    oval(im, (43, 35, 84, 65), 'h', 'o')
    for x in (42, 76):
        stamp(im, x, 41, '''
...ooooo..
..oFFFFHo.
.ofFHHHFHo
.oFHFFHHHo
.oFFHHhhho
..oHHhhho.
.ooohhho..
oUKSoohho.
oKSsSoHHo.
oKsKSoHho.
oSKSsohho.
.oSSsoHHho
..oooHHhho
...oHhHhho
...ohhhho.
....oooo..
''')
    oval(im, (46, 37, 80, 68), 's', 'o')
    oval(im, (47, 40, 78, 66), 'S')
    oval(im, (47, 42, 76, 64), 'K')
    # A double chin
    stamp(im, 54, 64, '''
..SSSSssssssSSS
....SKKKKKKS
''')
    for x in (49, 70):
        if 1.6 < t < 1.91 or 2.06 < t < 2.39:
            # A mouthful pushes his cheeks out into his whiskers.
            x += -1 if x < 60 else 2
            oval(im, (x-5, 49, x+6, 62), 'S', 's')
            oval(im, (x-4, 50, x+5, 61), 'K')
        oval(im, (x-4, 51, x+5, 60), 'S')
        oval(im, (x-3, 51, x+4, 58), 'M')
        stamp(im, x-2, 52, 'PPK\nP')
    stamp(im, 73, 41, '''
.FFFFHHhho
.fFFHHHhho
..HFHHhho
..HFHHhho
...Hhhho
...Hhho
....hho
....ho
''')
    brow = 43 if shock else 44
    stamp(im, 49, brow, '.HHHHh.\nHFhhhhh\nh.....h')
    stamp(im, 64, brow, '..hHHHHh\n.hhhhhhFh\nh.......h')
    if dead:
        stamp(im, 49, 48, 'o.....o.....o......o\n.ooooo.......oooooo')
    elif shock:
        for x in (48, 61):
            stamp(im, x, 45, '''
...ooooo...
..oWWWWWo..
.oWWWWWWWo.
oWWWWWWWWWo
oWWWWoWWWWo
oWWWWoWWWWo
ojWWWWWWWjo
.okWWWWWko.
..ojkkkjo..
...ooooo...
''')
    elif gulp or .76 <= t < .89:
        stamp(im, 49, 48, '''
....oo..........oo
..ooooo.......oooooo
.oo...oo.....oo....oo
''')
    else:
        for x, y in ((49, 47), (63, 46)):
            stamp(im, x, y, '''
..oooo..
.oWWWWo.
oWWWWWWo
oWoooWWo
oWoWoWWo
ojooojjo
.oooooo.
''')
            if t < .4 and x == 63:
                stamp(im, x+2, y+3, 'WWooo\nWWoWo\njjooo')
    if shock:
        stamp(im, 55, 56, '''
....ooo....
..ooooooo..
.ooooooooo.
.oorrrrrro.
.orrRRRRro.
..omMPPMo..
...ooooo...
''')
    elif dead:
        stamp(im, 54, 58, '''
.oooooooooo..
........ooooo
''')
    elif gulp:
        stamp(im, 56, 56, '''
..sssss..
.smmmmms.
.mooooom.
.mmmmmmm.
..sssss..
''')
    else:
        stamp(im, 53, 56, '''
o.............o
.ooooooooooooo.
.ooWWoWWoooooo.
..oWWoWWooooo..
...oorrrrrro...
....oRPPPRo....
.....ooooo.....
''')
    # A waxed moustache splits around the red nose.
    stamp(im, 46, 53, '''
.oo.......................oo.
oFo......ohhh...hhho......oFo
oFHo..oohFFFFhohFFFFhoo..oHFo
ohFFHHFFffFFHhohHFFffFFHHFFho
.ohHFFFFFHHho...ohHHFFFFFHho.
..oohhhhhoo.......oohhhhhoo..
....oooo.............oooo....
''')
    stamp(im, 55, 50, '''
...sssss...
..sSSSSSs..
.sSKKMMMMs.
.sKKMMMMMs.
.sMMMMMMMmo
.omMMMMMmmo
..ommmmmmo.
...oooooo..
''')
    if t >= 1.74:
        # A last trickle of wine caught in his moustache.
        stamp(im, 54, 58, 'rrr\nRr')
        if t > 2.22:
            stamp(im, 53, 60, '.Rr\n.r\nRr')
        if t > 2.72:
            stamp(im, 53, 63, 'r\nRr\nrr')
    crown(im, t)
    # The blood drains from his face from the brow down.
    if t > 2.72:
        pixels = im.load()
        for y in range(43, min(69, 43 + round((t-2.72)*52))):
            for x in range(42, 86):
                pixels[x, y] = PALLOR.get(pixels[x, y], pixels[x, y])
    return im


def velvet(im, x, y, w, h):
    oval(im, (x-w, y-h, x+w, y+h), '1', 'o')
    oval(im, (x-w+1, y-h+1, x+w-2, y+h-3), '2')
    oval(im, (x-w+1, y-h+1, x+w-6, y+h-5), '3')
    oval(im, (x-w+2, y-h+2, x-1, y-2), '4')
    stamp(im, x-w+3, y-h+3, '.55\n5')


def body(im, breath):
    # Purple mantle spreading out over the seat.
    oval(im, (34, 58, 95, 96), '1', 'o')
    for x in (51, 78):
        oval(im, (x-12, 79, x+12, 97), '2', 'o')
    for x in (43, 71):
        stamp(im, x, 89, '''
...oooooooo....
...oYYYYYyo....
...oGGYyyyo....
...ozzzzzzo....
...oHHHhhho....
..ohFFHhhhoo...
.ohFFFFHHHHho..
ohFffFFHHhhhho.
oHffFFFHHhhhhho
oHFFHHHHhhhhhho
ohhhhhhzzzzzzzo
oYYYYYYYyyyyyyo
.oyyyyyyyyyyyo.
..ooooooooooo..
''')
    belly = Image.new('RGBA', im.size)
    velvet(belly, 64, 76, 24, 19)
    # A wide plane of lit cloth disappearing under the pelt.
    oval(belly, (43, 65, 61, 82), '4')
    stamp(belly, 45, 76, '.5555\n555\n55')
    stamp(belly, 41, 77, '''
.....55........
......................
.............5.......G..........4..
....................GGL...............
.....................G...........G...
.........4......................YGY....
.G..............4................Y...
YGY...G......G.......................Y......
.Y...................Y...............G....
...G....................................Y...
....LG................................G......
.....YLG............................GY......
......YLGG........................GYY........
........YLGGG..................GYYY.........
..........YYLLGGGGGGGGGGGGGGGGYYY..........
.............YYYYYYYYYYYYYYYYY..........
''')
    # Ermine stole and central ruby.
    for x, y in ((46, 62), (51, 66), (56, 69), (61, 71),
                 (82, 62), (77, 66), (72, 69), (67, 71)):
        oval(belly, (x-5, y-6, x+6, y+4), 'i', 'o')
        oval(belly, (x-4, y-5, x+5, y+2), 'k')
        oval(belly, (x-4, y-4, x+3, y), 'W')
    for x, y in ((47, 63), (53, 68), (76, 67), (82, 62)):
        stamp(belly, x-1, y, '.1.\n111')

    stamp(belly, 57, 66, '''
......o......
.....oGo.....
....oGLGo....
...oGLGYGo...
..oGLGzYYYo..
.oGLGrPrYYyo.
oGLGrWPRrYYyo
.oGYrPRRrYyo.
..oGYrRrYyo..
...oGYrYyo...
....oGYyo....
.....oyo.....
......o......
''')
    im.alpha_composite(belly, (0, breath))


def sleeve(im, elbow, wrist):
    """Satin sleeve ending in a white cuff."""
    x, y = elbow
    u, v = wrist
    velvet(im, x, y, 9, 9)
    velvet(im, (x+u)//2, (y+v)//2, 8, 8)
    x = round(u*.75 + x*.25)
    y = round(v*.75 + y*.25)
    oval(im, (x-7, y-6, x+7, y+6), 'i', 'o')
    oval(im, (x-6, y-5, x+6, y+4), 'k')
    oval(im, (x-6, y-5, x+4, y+2), 'W')
    stamp(im, x-5, y-3, 'o.......o\noo.....ooo\n...o\n...oo')


CLASP = '''
.....ooooo....
..oooUUUKKoo..
.oUUUSSSSUKKo.
oUKKKKKKKKSso.
oKSSSSSKKKKSo.
.oKKGyYKKSSso.
oKKGLrGYKKKSo.
oSSSYGySSSsso.
.oKKKKKKKSSo..
..ooooooooo...
'''

GRIP = '''
...ooooooo...
..oKKKSoUUoo.
.oUUUUKoUKKSo
oUKKKKSsSKKSo
oSSSSssSKKSso
oUKKKKKSsSsso
oSSSSssSKSso.
.oKKKKKSsooo.
..ooooooo....
'''

OPEN = '''
...oo.....oo..
..oKSo...oKSo.
...oKSo.oKSo..
oo.oKKooKSo...
oKooKKKKKSo...
.oKKKKKKKKoo..
..oKKKSSSKKSo.
.oKKKSssSKKSo.
oKKSSSKKKoo...
oSSooSSSo.....
.oo..ooo......
'''


def pose(t, keys):
    """Interpolate between hand-drawn extremes, snapping to whole pixels."""
    for start, end in zip(keys, keys[1:]):
        if t <= end[0]:
            a = max(0, (t-start[0])/(end[0]-start[0]))
            return [round(x+(y-x)*a) for x, y in zip(start[1:], end[1:])]
    return keys[-1][1:]


def king(t):
    im = Image.new('RGBA', (128, 128))
    breath = round(-sin(t*5)) if t < 2.5 else (0 if t < 3.3 else 2)
    body(im, breath)
    # Nod, toss back the wine, gulp twice, recoil and finally slump.
    dx, dy, tilt = pose(t, [
        (0, 0, 0, 0), (.38, 0, -1, 0), (.75, -1, 0, 2),
        (1.2, -2, 2, 6), (1.42, -2, 1, 5), (1.77, 0, -2, -6),
        (1.97, 0, -1, -5), (2.2, 1, -3, -9), (2.48, 1, -2, -8),
        (2.5, 3, -5, -10), (2.66, 2, -2, -6), (2.95, 1, -2, -4),
        (3.12, -1, 0, 3), (3.25, 0, 1, 0), (3.6, 1, 2, -8)])
    head = face(t)
    im.alpha_composite(head.rotate(tilt, center=(64, 65)), (dx, dy))

    # The free hand flies up to his throat.
    u, v = pose(t, [(0, 81, 80), (1.5, 79, 79), (2.48, 80, 80),
                    (2.54, 93, 66), (2.77, 71, 68), (3.26, 70, 69),
                    (3.66, 88, 84)])
    sleeve(im, (87, 74), (u+3, v+1))
    skin = COLD if t >= 3.25 else RGB
    stamp(im, u-6, v-5, OPEN if 2.5 <= t < 2.72 else CLASP, skin)

    # Cup centre and angle, elbow anchored near the left of the throne.
    x, y, angle, ex, ey = pose(t, [
        (0, 28, 60, 0, 40, 78), (.36, 28, 59, 0, 40, 78),
        (.8, 30, 52, 0, 38, 72), (1, 34, 53, -12, 36, 71),
        (1.2, 41, 60, -38, 39, 76), (1.4, 43, 59, -49, 36, 74),
        (1.77, 47, 51, -71, 33, 68), (1.97, 46, 53, -66, 33, 69),
        (2.2, 49, 48, -78, 34, 65), (2.48, 48, 50, -75, 34, 66),
        (2.56, 25, 54, 5, 38, 73), (2.72, 28, 57, 7, 39, 75),
        (3.12, 27, 56, 8, 38, 73), (3.25, 25, 55, 15, 37, 73),
        (3.68, 34, 80, 0, 41, 78)])
    wrist = x+round(6*sin(radians(angle))), y+round(6*cos(radians(angle)))
    sleeve(im, (ex, ey), wrist)
    if t < 3.25:
        cup = grail(t < 1.45)
        glint(cup, 7, 6, t-.95)
        stamp(cup, 10, 17, GRIP)
        im.alpha_composite(cup.rotate(angle), (x-16, y-16))
    else:
        stamp(im, wrist[0]-7, wrist[1]-6, OPEN if t < 3.57 else CLASP, skin)
    return im
