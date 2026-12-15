"""Native Drain for profile 9. Letter stamps and material planes at 240×160.

The room's two 480×320 layers are built in one shared ink vocabulary. Each
8×8 quarter gets one fixed 4bpp bank across its entire animation. Existing
cell IDs, layer occupancy, animation clocks and physical flags stay intact.
"""
from functools import lru_cache
from math import atan2, hypot, pi

from PIL import Image, ImageDraw

import sewer_concepts_terrain as T
from sewer_final_contracts import parse_name

RECIPE = {'style': 1, 'floor': 1, 'masonry': 3, 'water': 2, 'metal': 2,
          'bridge': 5, 'market': 1, 'sanctum': 2, 'props': 3}

# RGB555 ink IDs. In the drawings 1–8 are blue stone through warm limestone,
# 9–15 are tarnished brass through the light in the lanterns.
INKS = (
    '000000', '080818', '181830', '283050', '404860', '586070', '707078', 'a8a090', 'e0d0a8',
    '381828', '683020', 'a85020', 'e88820', 'f8b838', 'f8e078', 'f8f8d8',
    '082038', '003848', '005860', '008880', '08b890', '40e8b8', 'a0f8d8',  # water
    '103830', '387038', '80a828', 'c0e838',  # moss
    '301048', '502078', '7830a0', 'b058d0', 'e090e0',  # amethyst
    '581028', '981828', 'd83030', 'f86838', 'f89858',  # vermilion
    '482028', '783820', 'a85828', 'd88840', 'f8b068',  # timber
    'f878a0',  # lotus
    '383048', '585060', '786860', 'b88858',  # flagstones in lamplight
)
INKS = tuple('#' + c for c in INKS)
WATER = tuple(range(16, 23))
MOSS = tuple(range(23, 27))
WOOD = tuple(range(37, 42))


def rail_sprite():
    """Small foreground OBJ remains in its separate FX bank."""
    image = T.rail_sprite(2)
    ImageDraw.Draw(image).line((11, 3, 14, 3), fill=8)
    return image


def frame_spec(layer, x, y):
    original = T.ROOM[layer][y][x]
    spec = T.TILES.get(original, {})
    if layer == 'ground' and ((1 <= x <= 3 and 9 <= y <= 11) or
                              (4 <= x <= 5 and 2 <= y <= 3) or
                              (14 <= x <= 15 and 3 <= y <= 5)):
        return 8, 8
    return spec.get('frames', 1), spec.get('anim_speed', 0)


def stamp(d, x, y, drawing, extra=()):
    """Draw an indexed pixel cluster. A dot leaves the previous layer alone."""
    inks = dict(zip('123456789abcdef', range(1, 16)))
    inks.update(zip('GHIJKLMNOPQRSTUVWXYZ', extra))
    for v, row in enumerate(drawing.strip().splitlines()):
        for u, ch in enumerate(row.strip()):
            if ch != '.':
                d.point((x + u, y + v), inks[ch])


def moss(d, x, y):
    stamp(d, x, y, """
    ......GHIIH......
    ....GHIIIJHG..G..
    ..GHIJJIHGHIIHHG.
    .GHIIHHHHHHGGG...
    ..GGG..HGG.......
    """, MOSS)


def ivy(d, x, y):
    """A heavy leaf mass at the lip, tapering into two trails."""
    moss(d, x, y)
    stamp(d, x + 3, y + 4, """
    GHIHGG.GHHG
    .GHIG..GHIG
    ..GHG...GG.
    ..GIG..IH..
    .HHG...GH..
    .GIG....G..
    ..HG.......
    ..G........
    """, MOSS)


def masonry(g):
    # Four complete courses, with the worn edge turning beneath each stone.
    course = Image.new('P', (96, 48), 3)
    d = ImageDraw.Draw(course)
    for row, widths in enumerate(((21, 16, 26, 18, 15), (13, 18, 19, 23, 23),
                                  (19, 25, 17, 16, 19), (26, 13, 20, 25, 12))):
        y = row * 12
        x = (4, -3, 2, -8)[row]
        for i, w in enumerate(widths):
            for a in (x - 96, x, x + 96):
                b = a + w - 2
                if b < 0 or a >= 96:
                    continue
                base = (5, 5, 5, 4, 5, 5, 5)[(3 * row + i) % 7]
                d.rectangle((a, y, b, y + 10), fill=base)
                d.line((a + 1, y, b - 1, y), fill=6)
                d.line((a, y + 1, a, y + 5), fill=6)
                d.line((a, y + 10, b, y + 10), fill=4)
                d.line((b, y + 8, b, y + 10), fill=4)
                d.point((a, y), fill=4)
                d.point((b, y + 10), fill=3)
                k = (i * 7 + row * 3) % (w - 7)
                d.line((a + k + 2, y + 3, a + k + 4, y + 3), fill=base - 1)
                d.point((a + k + 1, y + 5), fill=base - 1)
                if (i + row) % 3 == 0:
                    d.line((b - 5, y + 8, b - 2, y + 8), fill=6)
                    d.line((b - 4, y + 7, b - 3, y + 7), fill=6)
            x += w
    for y in range(64, 272, 48):
        for x in range(0, 480, 96):
            g.paste(course, (x, y))
    # The herringbone repair beside the floor grate stays flush with the floor.
    repair = Image.new('P', (16, 16), 5)
    p = repair.load()
    for y in range(16):
        for x in range(16):
            u, v = x, y
            if ((x // 8 + y // 8) & 1):
                u, v = y, x
            if not (u % 4) or not (v % 8):
                p[x, y] = 4
            elif u % 4 == 1 and v % 8 < 6:
                p[x, y] = 6
    for y in range(208, 256, 16):
        for x in range(288, 384, 16):
            g.paste(repair, (x, y))
    # Moss follows broken joints. Its placement has no repeating interval.
    d = ImageDraw.Draw(g)
    for x, y in ((24, 106), (119, 96), (168, 108), (235, 105), (292, 94),
                 (388, 117), (432, 104), (106, 211), (118, 248),
                 (182, 248), (264, 249), (308, 213), (379, 235)):
        moss(d, x, y)
    # Cool wall behind all the fittings. Top-facing caps on the side walls.
    d = ImageDraw.Draw(g)
    d.rectangle((0, 0, 479, 63), fill=1)
    for y in range(0, 64, 8):
        for x in range((y // 8 % 2) * -8, 480, 16):
            v = 2 if y < 8 else 3
            d.rectangle((x, y, x + 14, y + 6), fill=v)
            d.line((x + 1, y, x + 13, y), fill=v + 1)
            d.line((x + 2, y + 6, x + 14, y + 6), fill=v - 1)
            d.line((x + 11, y + 4, x + 13, y + 4), fill=v - 1)
    d.rectangle((0, 64, 479, 67), fill=3)
    d.line((0, 64, 479, 64), fill=1)
    for x in (16, 32, 80, 96, 176, 368, 416, 448):
        d.line((x + 1, 16, x + 8, 16), fill=5)
        d.line((x + 1, 16, x + 2, 16), fill=6)
    for x in (48, 208, 352, 416):
        ivy(d, x, 0)
    for x in (0, 464):
        d.rectangle((x, 0, x + 15, 271), fill=1)
        for y in range(0, 272, 24):
            d.rectangle((x + 1, y, x + 13, y + 22), fill=3)
            d.rectangle((x + 2, y, x + 10, y + 21), fill=4)
            d.line((x + 2, y, x + 2, y + 19), fill=5)
            d.line((x + 2, y, x + 10, y), fill=6)
            d.line((x + 7, y + 14, x + 9, y + 14), fill=3)
        for y in (42, 127, 193, 240):
            ivy(d, x, y)


def arch(d, cx, top, radius, foot):
    """Keystone arch. Lit planes turn at the spring line, with a second
    brass moulding on the recessed side, above a dark throat."""
    cy = top + radius
    for y in range(top, foot + 1):
        for x in range(cx - radius, cx + radius):
            dx, dy = x + .5 - cx, min(0, y + .5 - cy)
            r = hypot(dx, dy)
            if r >= radius:
                continue
            depth = int(radius - r)
            joint = (y - cy) % 12 if y >= cy else (atan2(-dy, dx) * 9 / pi % 1) * 12
            if depth >= 9:
                color = 1
            elif depth == 0 or joint < .72:
                color = 1
            elif depth >= 6:
                color = (10, 13, 9)[depth - 6]
            else:
                color = (6 if dx < 0 else 5) if depth == 1 or joint < 1.7 else 4
                if depth == 5 or joint > 11:
                    color = 3
                if dx < -radius * .3 and dy < -radius * .36 and depth == 1:
                    color = 8
            d.point((x, y), fill=color)
    for x in (cx - radius, cx + radius - 10):
        for y in (cy, foot - 4):
            d.rectangle((x, y, x + 9, y + 4), fill=1)
            d.rectangle((x + 1, y + 1, x + 8, y + 3), fill=10)
            d.line((x + 1, y + 1, x + 8, y + 1), fill=12)
            d.line((x + 2, y + 1, x + 4, y + 1), fill=14)
    ivy(d, cx - radius + 3, top + 8)
    moss(d, cx + 5, top + 3)


def ladder(g, o):
    d = ImageDraw.Draw(g)
    arch(d, 152, 1, 24, 71)
    for x in (142, 159):
        for i, c in enumerate((9, 13, 11, 9)):
            d.line((x + i, 28, x + i, 71), fill=c)
    for y in range(31, 72, 6):
        d.rectangle((144, y, 160, y + 2), fill=10)
        d.line((144, y, 160, y), fill=13)
        d.line((145, y, 149, y), fill=14)
        d.point((158, y + 1), fill=12)
    d.polygon([(151, 14), (157, 20), (153, 20), (153, 25),
               (149, 25), (149, 20), (145, 20)], fill=13)
    d.line((147, 19, 151, 15, 155, 19), fill=15)
    d.rectangle((140, 70, 163, 73), fill=3)
    d.line((141, 70, 162, 70), fill=7)
    d.line((142, 70, 151, 70), fill=8)
    d.line((140, 71, 163, 71), fill=6)
    # The game copies these exact cells, with their occlusion, for Cream.
    for box in ((128, 16, 176, 27), (128, 27, 144, 48), (160, 27, 176, 48)):
        o.paste(g.crop(box), box)


def lantern(d, x, y, phase=0, chain=0):
    # Fixed, terraced amber light against the cold wall.
    for r, color in ((8, 9), (6, 10), (5, 11)):
        d.ellipse((x - r, y + 7 - r, x + r - 1, y + 6 + r), fill=color)
    for k in range(y - chain, y, 4):
        d.rectangle((x - 2, k - 1, x + 1, k + 2), fill=1)
        d.line((x - 1, k - 1, x - 1, k + 1), fill=12)
        d.point((x, k + 2), fill=11)
    stamp(d, x - 6, y, """
    ....1991....
    ...1dcba1...
    ..1ecbcba1..
    .1fdccbbba1.
    .199aaaa991.
    .1ceeeedd91.
    .1bdeffed91.
    .1bdefffd91.
    .1befffed91.
    .1ceeeeed91.
    .1999999991.
    .1edccbbba1.
    ..1baaaaa1..
    ...11bc11...
    .....1......
    """)
    if phase % 3:
        d.point((x + 1, y + 5), fill=15)
        d.point((x - 1, y + 9), fill=15)


def banner(d, x, base, mark):
    """Scalloped sun and crescent banners flanking the reservoir."""
    for u in range(16):
        h = 31 - abs(u - 7)
        d.line((x + u, 20, x + u, 20 + h), fill=1)
        if u in (0, 15):
            continue
        d.line((x + u, 21, x + u, 18 + h), fill=base + (0, 1, 2, 2, 1, 1)[u % 6])
        if u in (1, 14):
            d.line((x + u, 21, x + u, 18 + h), fill=12)
        d.point((x + u, 19 + h), fill=13)
    d.line((x, 19, x + 15, 19), fill=10, width=3)
    d.line((x + 1, 18, x + 13, 18), fill=14)
    if mark == 'sun':
        d.ellipse((x + 4, 30, x + 11, 37), outline=14, width=2)
        d.line((x + 7, 26, x + 7, 30), fill=14)
        d.line((x + 7, 37, x + 7, 41), fill=14)
        d.line((x + 2, 33, x + 5, 33), fill=13)
        d.line((x + 10, 33, x + 13, 33), fill=13)
    else:
        d.ellipse((x + 4, 29, x + 11, 38), fill=14)
        d.ellipse((x + 7, 28, x + 12, 36), fill=base + 1)
        d.point((x + 10, 32), fill=15)


def cistern(g):
    d = ImageDraw.Draw(g)
    arch(d, 240, 11, 32, 76)
    for x in range(222, 262, 7):
        top = 25 + int(((x - 240) / 8) ** 2)
        d.line((x, top, x, 67), fill=3, width=3)
        d.line((x, top, x, 67), fill=5)
        d.line((x, 48, x, 66), fill=19)
    d.line((218, 44, 261, 44), fill=3, width=3)
    d.line((218, 43, 261, 43), fill=6)
    d.ellipse((192, 61, 287, 105), fill=2)
    d.ellipse((192, 61, 287, 101), fill=4, outline=1)
    d.arc((193, 63, 286, 100), 152, 245, fill=7, width=2)
    d.arc((194, 62, 285, 100), 18, 157, fill=6)
    d.ellipse((197, 64, 282, 96), fill=17, outline=1)
    d.ellipse((198, 65, 281, 95), fill=18)
    for x, y in ((197, 82), (209, 90), (224, 93), (256, 93), (269, 88)):
        d.line((x, y, x + 3, y + 5), fill=2)
    for x, y in ((206, 84), (210, 89), (266, 79), (259, 91), (214, 75),
                 (232, 68), (242, 92), (235, 88), (267, 82)):
        d.line((x, y, x + 5, y), fill=20)
        d.line((x + 4, y + 1, x + 7, y + 1), fill=19)
    d.arc((203, 68, 275, 93), 25, 158, fill=20)
    d.arc((212, 68, 264, 91), 10, 161, fill=19)
    ivy(d, 195, 86)
    moss(d, 259, 94)
    banner(d, 176, 17, 'sun')
    # The right-hand bay has room for one hanging lamp above the flag.
    flag = Image.new('P', (16, 56))
    banner(ImageDraw.Draw(flag), 0, 27, 'moon')
    flag = flag.crop((0, 20, 16, 52))
    g.paste(flag, (272, 32), flag.point(lambda i: 255 if i else 0, '1'))


def falls(d, phase):
    for x0, y0, n in ((226, 52, 0), (242, 49, 4)):
        d.rectangle((x0 - 1, y0 - 3, x0 + 12, y0), fill=9)
        d.line((x0, y0 - 3, x0 + 11, y0 - 3), fill=13)
        d.line((x0 + 1, y0 - 3, x0 + 4, y0 - 3), fill=15)
        for u in range(12):
            x = x0 + u
            for y in range(y0, 84):
                v = y - y0
                flow = (v + n + (u * 11) % 13 - 3 * phase) % 24
                c = (18, 20, 19, 20, 21, 19, 19, 20, 18, 19, 20, 18)[u]
                if flow < 7:
                    c += 1
                if v < 4:
                    c = 22 if (u + v) % 4 else 21
                d.point((x, y), fill=c)
        for i in range(6):
            x, y = x0 + 2 * i - 1, 82 + ((phase + 5 * i) % 3)
            d.ellipse((x, y - 1, x + 3, 86), fill=21)
            d.line((x + 1, y - 1, x + 2, y), fill=15)
            if (i + phase) % 4 == 0:
                d.point((x + 1, y - 4), fill=22)
        d.line((x0 + 2, 87, x0 + 9, 87), fill=22)
        k = (phase + n) % 4
        d.line((x0 + k, 88 + k, x0 + 11, 88 + k), fill=20)


def pipe(d, x, y, length, vertical=False):
    # A narrow interrupted specular follows the cylinder's left shoulder.
    colors = (1, 10, 11, 12, 13, 12, 11, 11, 10, 10, 9, 9, 10, 1)
    for i, c in enumerate(colors):
        line = (x + i, y, x + i, y + length) if vertical else (x, y + i, x + length, y + i)
        d.line(line, fill=c)
    for k in range(4, length - 3, 20):
        d.line((x + 4, y + k, x + 4, y + k + 3) if vertical
               else (x + k, y + 4, x + k + 3, y + 4), fill=14)
    for k in range(7, length - 3, 24):
        if vertical:
            d.point((x + 3, y + k - 1), fill=14)
            d.line((x + 4, y + k, x + 4, y + k + 1), fill=15)
            d.point((x + 5, y + k + 2), fill=14)
        else:
            d.point((x + k - 1, y + 3), fill=14)
            d.line((x + k, y + 4, x + k + 1, y + 4), fill=15)
            d.point((x + k + 2, y + 5), fill=14)
    for k in range(10, length - 4, 27):
        for v, c in enumerate((1, 12, 11, 10, 9, 1)):
            d.line((x - 1, y + k + v, x + 14, y + k + v) if vertical
                   else (x + k + v, y - 1, x + k + v, y + 14), fill=c)
        d.point((x + 4, y + k + 1) if vertical else (x + k + 1, y + 4), fill=15)


def plumbing(d):
    pipe(d, 16, 27, 56)
    pipe(d, 90, 27, 37)
    d.ellipse((67, 27, 80, 40), fill=12, outline=1)
    d.ellipse((71, 29, 79, 38), fill=1, outline=9)
    d.arc((68, 28, 79, 39), 165, 290, fill=14)
    d.polygon(((90, 27), (87, 31), (90, 35), (87, 40), (94, 39), (92, 35), (94, 31)), fill=9)
    d.line((89, 28, 93, 28), fill=12)
    d.ellipse((71, 46, 86, 49), fill=17)
    d.line((74, 47, 83, 47), fill=20)
    pipe(d, 418, 0, 64, True)
    pipe(d, 336, 1, 81)
    pipe(d, 443, 0, 65, True)
    pipe(d, 17, 0, 48, True)
    ivy(d, 446, 36)
    ivy(d, 55, 2)
    ivy(d, 400, 2)
    ivy(d, 98, 12)


def outlet(d, phase):
    pipe(d, 0, 151, 26)
    d.ellipse((22, 151, 31, 165), fill=12, outline=1)
    d.ellipse((26, 153, 31, 163), fill=1)
    d.arc((23, 152, 30, 164), 178, 258, fill=14)
    d.polygon([(29, 155), (35, 156), (41, 160), (46, 166), (50, 176),
               (42, 176), (39, 169), (35, 165), (29, 163)], fill=18)
    d.polygon([(29, 156), (35, 157), (40, 161), (44, 167), (48, 176),
               (43, 176), (40, 169), (35, 163), (29, 161)], fill=20)
    d.line((30, 156, 36, 158, 41, 163, 45, 171), fill=21)
    path = ((30, 158), (33, 159), (36, 160), (39, 163), (41, 166),
            (43, 169), (44, 172), (45, 175))
    for k in (phase, phase + 4):
        x, y = path[k % 8]
        d.line((x, y, x + 1, y + 1), fill=22)
    d.ellipse((39, 174, 55, 180), fill=20)
    for i in range(5):
        x, y = 40 + 3 * i, 174 + (phase + i) % 3
        d.ellipse((x, y, x + 4, y + 2), fill=22)
        d.point((x + 1, y), fill=15)
    r = phase % 4
    d.arc((37 - r, 173, 57 + r, 181 + r), 12, 161, fill=20)


def crate(d, x, y):
    stamp(d, x, y, """
    ..11111111111111
    .1KKJJJJJJJJJJH1
    1JHHHHHHHHHHHIH1
    1KKJJJJJJJJJJHH1
    1JIIIIIIIIIIHGH1
    1JHGGGGGGGJJHGH1
    1JHGHHHHGJIHIGH1
    1JHGHHHGJIHHIGH1
    1JHGHIGJIHGHHGH1
    1JHGHGJIHGGHHGH1
    1JHGGJIHGGGHHGH1
    1JHGJIHGGGGHHGH1
    1JHJIHGGGGGHHGH1
    1JIIIIIIIIIIHGG1
    1IHHHHHHHHHHHG1.
    11111111111111..
    """, WOOD)


def barrel(d, x, y):
    stamp(d, x, y, """
    ...11111111...
    .11KKJJJJJI11.
    .1JGGHHHHGGI1.
    1IJHHHHHHHHII1
    1JJJJIIIIHHHG1
    17666555544331
    14333333322221
    1JKIJHIHIIHHG1
    1JKIJHIHIIHHG1
    1JJIIHIHIIHHG1
    1IJIIHIHIHHHG1
    17666555544331
    14333333322221
    .1IJIIHHHHHG1.
    .1HHHHHHHGGG1.
    ..1111111111..
    """, WOOD)


def market(g, o):
    d = ImageDraw.Draw(g)
    d.rectangle((20, 60, 123, 105), fill=1)
    for x in (21, 118):
        d.rectangle((x, 59, x + 5, 106), fill=37)
        d.line((x + 1, 62, x + 1, 105), fill=40)
        d.line((x + 2, 62, x + 2, 105), fill=39)
        for y in (78, 98):
            d.line((x, y, x + 5, y), fill=12, width=2)
    # Each scallop follows the curve of the hanging canopy.
    for u in range(108):
        x, k = 18 + u, u % 12
        y = 47 + int(5 * (1 - ((u - 54) / 54) ** 2))
        foot = y + 12 + min(k, 11 - k, 4)
        d.line((x, y, x, foot), fill=1)
        c = (32, 33, 34, 34, 34, 34, 34, 34, 33, 33, 33, 32)[k]
        d.line((x, y + 1, x, foot - 1), fill=c)
        d.line((x, y + 6, x, y + 9), fill=min(35, c + 1))
        d.point((x, y + 10), fill=13)
        d.point((x, y + 11), fill=32)
        if k in (5, 6):
            d.point((x, foot), fill=12)
    # Interlocking casks, glass, brass lids and a deep shelf behind the keeper.
    for x in (41, 84):
        d.line((x, 79, x + 18, 79), fill=39)
        d.line((x, 80, x + 18, 80), fill=37)
        for i in range(3):
            xx = x + i * 6
            ink = (18, 12, 34)[i]
            d.rectangle((xx, 74 + i % 2, xx + 3, 78), fill=ink)
            d.line((xx, 74, xx + 1, 74), fill=ink + 1)
            d.point((xx + 1, 73), fill=13)
            d.point((xx, 75 + i % 2), fill=15)
            d.point((xx + 3, 78), fill=1)
    for x in (33, 111):
        lantern(d, x, 68, chain=5)
    crate(d, 26, 87)
    barrel(d, 105, 88)
    d.rectangle((37, 89, 107, 106), fill=1)
    d.rectangle((39, 90, 104, 94), fill=39)
    d.line((39, 94, 104, 94), fill=41)
    for x in (44, 49, 53, 86, 91):
        y = 90 + x % 3
        d.ellipse((x, y - 2, x + 4, y), fill=12, outline=10)
        d.line((x + 1, y - 2, x + 3, y - 2), fill=14)
    stamp(d, 94, 81, """
    ..111..
    ..bca..
    ..1I1..
    ..1H1..
    .1KJI1.
    1fKJIH1
    1KJIIH1
    1JIIHG1
    .1IHG1.
    ..111..
    """, WATER)
    # Counter front occludes only the merchant's feet.
    od = ImageDraw.Draw(o)
    od.rectangle((36, 95, 107, 106), fill=1)
    for y in (96, 101):
        od.rectangle((37, y, 106, y + 3), fill=38)
        od.line((37, y, 106, y), fill=40)
    for x in (39, 99):
        od.rectangle((x, 95, x + 4, 105), fill=37)
        od.line((x, 96, x, 104), fill=39)
        od.point((x + 2, 97), fill=13)
    for x in range(48, 96):
        od.line((x, 95, x, 104), fill=(33, 34, 35, 34, 34, 34, 33, 33)[x % 8])
        od.point((x, 105), fill=12 if x % 2 else 13)
    od.line((66, 99, 71, 95, 76, 99, 71, 103, 66, 99), fill=14)
    od.ellipse((70, 98, 72, 100), fill=13)


def shrine(d):
    # Recessed worn carpet. The moon is offset from the wizard's feet.
    d.rounded_rectangle((310, 77, 375, 112), radius=5, fill=27, outline=1)
    d.rounded_rectangle((312, 79, 373, 109), radius=3, fill=28, outline=12)
    d.rounded_rectangle((314, 81, 371, 107), radius=2, outline=29)
    for y in range(80, 110, 3):
        d.line((308, y, 310, y), fill=12)
        d.line((375, y, 377, y), fill=12)
    for x in range(316, 372, 5):
        d.point((x, 108), fill=13)
        d.point((x, 107), fill=12)
    d.ellipse((325, 83, 358, 98), outline=30)
    d.ellipse((326, 84, 357, 97), fill=27, outline=29)
    d.ellipse((333, 95, 351, 104), fill=13)
    d.ellipse((336, 94, 352, 102), fill=28)
    for x, y in ((320, 86), (320, 102), (364, 86), (364, 102)):
        d.line((x - 1, y, x + 1, y), fill=13)
        d.line((x, y - 2, x, y + 2), fill=14)
    # Narrow hanging shelf, clear of the actual Cream ladder replica.
    d.rectangle((336, 26, 397, 64), fill=1)
    for y in (27, 44, 60):
        d.rectangle((337, y, 396, y + 3), fill=37)
        d.line((337, y, 396, y), fill=40)
    for x in range(340, 394, 4):
        for y in (43, 59):
            top = y - 7 - (x // 4 + y) % 5
            c = (29, 34, 12, 19, 38)[(x // 4 * 3 + y) % 5]
            d.rectangle((x, top, x + 2, y), fill=c)
            d.line((x, top, x, y), fill=c + 1)
            d.line((x, top + 2, x + 2, top + 2), fill=13)
    for x in (339, 394):
        d.line((x, 29, x, 59), fill=39)
    for x in (337, 361):
        d.rectangle((x, 60, x + 16, 64), fill=38)
        d.line((x, 60, x + 16, 60), fill=41)
    crate(d, 410, 71)
    crate(d, 426, 71)
    crate(d, 418, 57)
    barrel(d, 442, 73)
    stamp(d, 418, 46, """
    ...1111......
    ..144321.....
    .1e43321.....
    ab1212321....
    ..12343321...
    ..123443321..
    ..1233433221.
    ..12223321121
    ...122221..11
    .....aba.....
    ....1a.aa....
    """)


def candles(d, phase):
    for i, x in enumerate((339, 346, 363, 370)):
        y = 51 + (i % 2) * 2
        d.rectangle((x - 1, y, x + 3, 59), fill=9)
        d.rectangle((x, y, x + 2, 58), fill=7)
        d.line((x, y, x, 57), fill=15)
        k = (i + phase) % 3
        d.ellipse((x - 1, y - 4, x + 3, y - 1), fill=12)
        d.line((x + k, y - 5, x + 1, y - 2), fill=14)
        d.point((x + 1, y - 2), fill=15)


def grate(d):
    # Walkable flush grille with two transverse iron straps and wet recess.
    d.ellipse((204, 222, 275, 255), fill=3)
    d.ellipse((205, 222, 274, 252), fill=6, outline=2)
    d.arc((206, 223, 273, 251), 173, 241, fill=8)
    d.arc((207, 223, 272, 251), 23, 158, fill=4)
    for x, y, dx in ((211, 229, 4), (220, 225, 3), (239, 223, 0),
                     (258, 225, -3), (268, 229, -4)):
        d.line((x, y, x + dx, y + 5), fill=3)
        d.line((x, 474 - y, x + dx, 470 - y), fill=4)
    d.ellipse((211, 226, 268, 248), fill=2, outline=4)
    d.ellipse((213, 229, 266, 247), fill=1)
    d.arc((215, 232, 264, 245), 6, 178, fill=18)
    for x in range(216, 265, 6):
        top = int(7 * ((x - 240) / 24) ** 2)
        d.line((x, 228 + top, x, 246 - top), fill=3, width=3)
        d.line((x - 1, 228 + top, x - 1, 245 - top), fill=5)
        d.point((x - 1, 233 + top), fill=7)
    for y in (234, 240):
        d.line((214, y, 265, y), fill=4, width=2)
        d.line((215, y, 264, y), fill=6)
        for x in range(216, 265, 6):
            d.point((x - 1, y), fill=7)
    moss(d, 205, 244)
    moss(d, 254, 224)


def banks(g, o):
    d = ImageDraw.Draw(g)
    od = ImageDraw.Draw(o)
    for x0, x1, y in ((16, 464, 144), (16, 464, 192), (0, 480, 272)):
        for x in range(x0, x1, 16):
            d.rectangle((x, y, x + 15, y + 15), fill=1)
            d.rectangle((x, y, x + 14, y + 5), fill=5)
            d.line((x + 1, y, x + 12, y), fill=7)
            d.line((x, y + 5, x + 14, y + 5), fill=3)
            d.rectangle((x, y + 6, x + 14, y + 13), fill=3)
            d.line((x, y + 7, x + 12, y + 7), fill=4)
            d.line((x + 1, y + 12, x + 13, y + 12), fill=2, width=2)
            if x in {144: (48, 144, 304, 368, 432), 192: (80, 176, 336, 416),
                     272: (32, 80, 144, 240, 320, 368, 432)}[y]:
                ivy(d, x, y + 3)
    # Brass navigation lights bracket the two bridge landings.
    for x in (208, 256):
        for y in (126, 179):
            d.rectangle((x + 4, y + 13, x + 11, y + 21), fill=1)
            d.rectangle((x + 5, y + 14, x + 10, y + 19), fill=3)
            d.line((x + 6, y + 14, x + 6, y + 19), fill=5)
            d.line((x + 4, y + 20, x + 11, y + 20), fill=11)
            d.line((x + 5, y + 20, x + 6, y + 20), fill=13)
    # The top of each heavy post uses the original occluding overlay cell.
    for x in range(16, 464, 32):
        if x < 208 or x >= 272:
            stamp(od, x + 3, 131, """
            ..111111..
            .1dfecc91.
            1becbbba91
            1baaa99991
            .11111111.
            .16544321.
            .15544321.
            .15544321.
            .15444321.
            .15444321.
            .1cbbaa91.
            .1a999991.
            .13333221.
            """)
    for a, b in ((18, 222), (257, 461)):
        d.line((a, 137, b, 137), fill=1, width=4)
        for x in range(a, b):
            d.point((x, 136), fill=13 if x % 32 in (16, 17, 18) else 12)
            d.point((x, 137), fill=11)
            d.point((x, 138), fill=10)
    for x in range(16, 432, 32):
        od.line((x, 265, x + 31, 265), fill=1, width=4)
        od.line((x, 264, x + 31, 264), fill=11)
        od.line((x, 265, x + 31, 265), fill=10)
        od.line((x + 4, 264, x + 9, 264), fill=12)
        stamp(od, x + 11, 258, """
        ..111111..
        .1decbba1.
        1bdbbaaa91
        1ba9999991
        .11111111.
        .15444321.
        .15444321.
        .15444321.
        .15444321.
        .15444321.
        .1cbbaa91.
        .1a999991.
        .13333221.
        .11111111.
        """)

    # Tie off at the wall, within the existing overlay footprint.
    od.line((432, 265, 444, 265), fill=1, width=4)
    od.line((432, 264, 444, 264), fill=11)
    od.rectangle((440, 259, 447, 271), fill=1)
    od.rectangle((441, 260, 446, 270), fill=3)
    od.line((441, 260, 446, 260), fill=13)
    od.line((441, 261, 446, 261), fill=11)
    for x in (160, 288):
        lantern(od, x, 257)


def bridge(d):
    d.rectangle((224, 144, 255, 207), fill=1)
    for i in range(8):
        y = 144 + i * 8
        d.rectangle((225, y, 254, y + 6), fill=39)
        d.line((225, y, 254, y), fill=40)
        d.line((225, y + 6, 254, y + 6), fill=38)
        k = 232 + (i * 7) % 11
        d.line((k, y + 2, k + 5, y + 2), fill=38)
        d.line((k - 2, y + 4, k + 1, y + 4), fill=40)
        for x in (225, 251):
            d.rectangle((x, y, x + 3, y + 7), fill=9)
            d.line((x + 1, y, x + 1, y + 7), fill=12)
            d.line((x + 2, y, x + 2, y + 7), fill=10)
            d.point((x + 1, y + 2), fill=14)
            d.point((x + 1, y + 3), fill=9)
    d.line((228, 161, 239, 172), fill=37, width=5)
    d.line((228, 160, 239, 171), fill=40, width=3)
    for y in (138, 208):
        d.rectangle((224, y, 255, y + 5), fill=3)
        d.rectangle((225, y, 254, y + 3), fill=6)
        d.line((226, y, 253, y), fill=7)
        d.line((228, y, 233, y), fill=8)


@lru_cache(maxsize=8)
def _waves(phase):
    """Two bands of overlapping ripples, broken by short moving glints."""
    tile = Image.new('P', (64, 32), 18)
    d = ImageDraw.Draw(tile)
    d.rectangle((0, 0, 63, 2), fill=16)
    for x in range(64):
        d.line((x, 2, x, (6, 4, 5, 4, 3, 4, 3, 6)[x // 8]), fill=17)
        d.line((x, 27 + (x // 10) % 3, x, 31), fill=17)
    for i, (x0, y, w) in enumerate(((4, 3, 14), (27, 4, 6), (44, 3, 11), (15, 7, 9),
                                    (37, 7, 5), (51, 10, 13), (4, 14, 9), (23, 12, 7),
                                    (40, 16, 12), (12, 19, 13), (35, 22, 6), (58, 20, 9),
                                    (3, 25, 8), (24, 27, 6), (47, 26, 11))):
        p = (phase + i * 5) % 8
        x = x0 + (0, 1, 2, 2, 1, 0, -1, -1)[p]
        for j in range(w):
            u = (x + j) % 64
            v = y + int(j > w // 2)
            d.point((u, v + 1), fill=17 if y > 6 else 18)
            c = 19 if j >= 3 else 20
            if j < 2 and p in (2, 3):
                c = 21
            d.point((u, v), fill=c)
            if j < 3 or j > w - 3:
                d.point((u, v - 1), fill=19)
        if p == 3:
            d.point(((x + 1) % 64, y - 1), fill=22)
    return tile


def river(g, phase):
    water = _waves(phase % 8)
    for y in (160, 288):
        for x in range(0, 480, 64):
            g.paste(water, (x, y))
    d = ImageDraw.Draw(g)
    for x in (0, 464):
        d.rectangle((x, 160, x + 15, 191), fill=2)
        d.rectangle((x, 288, x + 15, 319), fill=16)
    # Break the current at the two landings. Reflected light meanders
    # across the darker troughs, with no abrupt change at a tile edge.
    for x, y in ((207, 163), (257, 163)):
        for i, w in enumerate((16, 12, 8, 4)):
            k = (i + phase) % 8
            u = x + (18 - w) // 2 + (0, 1, 2, 1, 0, -1, -1, 0)[k]
            v = y + 3 * i
            d.line((u, v, u + w, v), fill=19)
            d.line((u + 3, v + 1, u + w - 1, v + 1), fill=20)
            d.line((u + 5, v + 1, u + w - 3, v + 1), fill=21 if i < 2 else 19)
    for x, y in ((81, 175), (145, 173), (337, 175), (401, 171),
                 (49, 303), (177, 299), (369, 303)):
        stamp(d, x, y, """
        .....HHIIH....
        ...HIJJIIIH...
        ..HIJIHHHHHG..
        ..HIHHHHGG....
        ..HHHHHHHGGG..
        ...GGHHHGGG...
        .....GGGG.....
        """, MOSS)
        if x in (145, 401, 369):
            stamp(d, x + 4, y - 4, """
            ...f...
            .fGfGf.
            .GGGGG.
            ..GeG..
            """, (42,))


def spout(d, x, phase):
    stamp(d, x - 7, 274, '''
        ....111111....
        ..11edcbba11..
        .1deccbbbba91.
        1cebbaaaaaaa91
        1dcba99999ab91
        1cb91111119b91
        1ba11111111a91
        1ba11111111a91
        .1a9111111991.
        ..1b911119b1..
        ...11aaaa11...
        .....1111.....
    ''')
    for u in range(7):
        for y in range(281, 295):
            c = (18, 20, 19, 21, 19, 20, 18)[u]
            if (y - phase * 4 + u * 5) % 8 < 2:
                c += 1
            d.point((x - 4 + u, y), fill=c)
    d.ellipse((x - 6, 293, x + 5, 296), fill=20)
    for j in range(3):
        u = x - 5 + 3 * j
        d.line((u, 294 - (phase + j) % 2, u + 2, 294), fill=22)
    r = 4 + phase % 4
    d.arc((x - r, 292, x + r, 295 + r // 2), 0, 180, fill=21)


@lru_cache(maxsize=1)
def _static():
    g = Image.new('P', (480, 320), 1)
    o = Image.new('P', g.size, 0)
    d = ImageDraw.Draw(g)
    masonry(g)
    banks(g, o)
    plumbing(d)
    market(g, o)
    cistern(g)
    ladder(g, o)
    shrine(d)
    grate(d)
    for x, y in ((20, 237), (36, 237), (432, 237), (448, 237)):
        crate(d, x, y)
    barrel(d, 28, 222)
    barrel(d, 440, 222)
    # Warm, stepped pools of light preserve the mortar inside the patch.
    p = g.load()
    for cx, cy in ((216, 136), (264, 136), (160, 262), (288, 262)):
        for y in range(cy - 15, min(cy + 7, 270)):
            for x in range(cx - 20, cx + 20):
                r = (x - cx) ** 2 + 1.7 * (y - cy) ** 2
                if p[x, y] in (3, 4, 5, 6) and r < 245:
                    p[x, y] = 43 + min(3, p[x, y] - 3 + (r < 80))
    return g, o


@lru_cache(maxsize=32)
def complete_layers(phase=0, period=8):
    g, o = _static()
    g = g.copy()
    d = ImageDraw.Draw(g)
    river(g, phase)
    outlet(d, phase)
    bridge(d)
    falls(d, phase)
    for x in (200, 280):
        lantern(d, x, 16, phase, chain=16)
    for x in (216, 264):
        for y in (126, 179):
            lantern(d, x, y)
    candles(d, phase)
    for x in (120, 360):
        spout(d, x, phase)
    y = 40 + phase % 8
    d.line((76, y, 76, y + 1), fill=21)
    d.point((76, y), fill=22)
    return g, o


# One 4bpp bank per material transition, including the inks shared by the
# neighbors in each 8px piece. Slot 0 always remains transparent.
BANKS = {
    'drain': tuple(range(1, 16)),
    'wet_flags': (*range(1, 9), 18, 19, 20, *MOSS),
    'leaf_stone': (*range(1, 7), 9, 10, 12, 13, 14, *MOSS),
    'pool': (1, 3, 9, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 8),
    'lotus': (1, 3, 14, 15, *WATER, 23, 24, 25, 42),
    'valance': (1, 2, 3, 4, 9, 10, 12, 13, 14, 17, 32, 33, 34, 35, 37),
    'moon': (1, 2, 3, 4, 5, 6, 12, 13, 14, 15, 27, 28, 29, 30, 37),
    'workshop': (1, 3, 4, 5, 6, 12, 23, 24, 25, 26, *WOOD),
    'library': (1, 2, 3, 12, 13, 14, 15, 19, 20, 29, 30, 34, 35, 37, 39),
    'copper': (1, 2, 3, 9, 10, 11, 12, 13, 14, 15, *WOOD),
    'spill': (1, 2, 3, 4, 5, 6, 9, 10, 12, 14, 17, 18, 19, 20, 21),
    'lamplit': (1, 2, 3, 4, 5, 6, 7, *MOSS, 43, 44, 45, 46),
}
PALETTES = {name: [INKS[0]] + [INKS[i] for i in bank] for name, bank in BANKS.items()}
assert all(len(set(bank)) == 15 for bank in BANKS.values())


def palette():
    return PALETTES['drain']


@lru_cache(maxsize=None)
def _distance(i, j):
    return sum((int(INKS[i][k:k+2], 16) - int(INKS[j][k:k+2], 16)) ** 2
               for k in (1, 3, 5))


@lru_cache(maxsize=None)
def _bank(inks):
    # A mixed-material edge may require a neighboring value. Choose the
    # closest shared tones once over all frames, never on a flicker clock.
    best = None
    for name, bank in BANKS.items():
        remap = {i: min(bank, key=lambda j: _distance(i, j)) for i in inks.difference(bank)}
        cost = sum(_distance(i, j) for i, j in remap.items())
        if best is None or cost < best[0]:
            best = cost, name, {i: bank.index(remap.get(i, i)) + 1 for i in inks}
        if cost == 0:
            break
    return best[1], best[2]


@lru_cache(maxsize=None)
def _cell(name):
    layer, x, y = parse_name(name)
    count, _ = frame_spec(layer, x, y)
    rect = (x * 16, y * 16, x * 16 + 16, y * 16 + 16)
    frames = [complete_layers(t, count)[layer == 'overlay'].crop(rect) for t in range(count)]
    qpals = []
    for u, v in ((0, 0), (8, 0), (0, 8), (8, 8)):
        bounds = u, v, u + 8, v + 8
        pieces = [frame.crop(bounds) for frame in frames]
        inks = frozenset().union(*(piece.tobytes() for piece in pieces))
        assert layer == 'overlay' or 0 not in inks, (name, u, v)
        material, indexes = _bank(inks - {0})
        qpals.append(material)
        lut = [indexes.get(i, 0) for i in range(256)]
        for frame, piece in zip(frames, pieces):
            frame.paste(piece.point(lut), bounds)
    return qpals, frames


def quarter_palettes(name):
    return _cell(name)[0]


def paint(name, phase=0):
    if name.startswith('swh_f_'):
        frames = _cell(name)[1]
        return frames[phase % len(frames)]
    return T.paint(name, phase, RECIPE)


def full_layers(phase=0):
    """Native 4bpp composition expanded into the shared ink IDs for review."""
    layers = []
    for layer in ('ground', 'overlay'):
        dst = Image.new('P', (480, 320))
        dst.putpalette([int(ink[k:k+2], 16) for ink in INKS for k in (1, 3, 5)])
        for y, row in enumerate(T.ROOM[layer]):
            for x, name in enumerate(row):
                if not name:
                    continue
                key = f'swh_f_{layer[0]}_{x:02}_{y:02}'
                tile = paint(key, phase)
                for q, material in enumerate(quarter_palettes(key)):
                    u, v = q % 2 * 8, q // 2 * 8
                    piece = tile.crop((u, v, u + 8, v + 8))
                    dst.paste(piece.point([0, *BANKS[material]] + [0] * 240), (x * 16 + u, y * 16 + v))
        layers.append(dst)
    return tuple(layers)
