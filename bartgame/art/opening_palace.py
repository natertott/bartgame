"""The royal hall. The tall chair is a separate plane so the Wizard can
stand just behind it. All coordinates are in world pixels, before zoom.
"""
from functools import lru_cache
from math import cos, pi, sin

from PIL import Image, ImageDraw

import sewer_final

SIZE = 344, 296
# Use the Drain's own stone, brass, vermilion and water inks. The same
# sea-green that catches the light below fills the high lancets here.
_RGB = [tuple(bytes.fromhex(c[1:])) for c in sewer_final.INKS]
_PALETTE = [v for rgb in _RGB for v in rgb]
INK = _RGB[1]
S = [INK] + _RGB[2:9]
G = [INK] + _RGB[9:14] + [_RGB[13], _RGB[14], _RGB[15]]
R = [INK, _RGB[9], _RGB[32], _RGB[33], _RGB[34], _RGB[35]]
T = [INK] + _RGB[16:23]


def _bar(d, x, y, height, pal, bands):
    """Vertical moulding with each column specified in profile."""
    x -= len(bands) // 2
    for i, n in enumerate(bands):
        d.line((x + i, y, x + i, y + height - 1), pal[int(n)])


def _stamp(d, x, y, rows):
    """A brass engraving, top centre at x,y."""
    for j, row in enumerate(rows.strip().split()):
        for i, n in enumerate(row):
            if n != '.':
                d.point((x + i - len(row) // 2, y + j), G[int(n)])


_LILY = """
.......0.......
......070......
.....07640.....
.....06530.....
..00.06530.00..
.0764065307640.
076546453565430
065125454621230
.00.0335320.00.
....0765430....
.....03520.....
....0545430....
....00.40.0....
.......0.......
"""

_LION = """
..000.....000..
.0764000007640.
.0514655655310.
.0367654645430.
075543565344330
064261454161430
056412545214530
054355222543440
043664101464330
054553010353430
.0341366631420.
.0433222223320.
..02354544320..
...033343320...
....0233320....
.....00200.....
.......0.......
"""


@lru_cache(None)
def throne():
    im = Image.new('RGBA', SIZE)
    d = ImageDraw.Draw(im)
    # Gilded arched back and buttoned velvet.
    for i, c in enumerate([INK, G[3], G[4], G[4], G[4], G[3], G[1], R[2], R[3]]):
        x, y = 101 + i, 57 + i
        d.ellipse((x, y, 280 - x, 129 - i), c)
        d.rectangle((x, 93, 280 - x, 143), c)
    for y in range(66, 136):
        for x in range(109, 172):
            if y < 93 and ((x - 140) / 31) ** 2 + ((y - 93) / 28) ** 2 > 1:
                continue
            u, v = (x + y) % 16, (x - y) % 16
            val = 4
            if min(u, v) == 0:
                val = 2
            elif min(u, v) < 3:
                val = 3
            elif max(u, v) > 12:
                val = 5
            if abs(x - 140) >= 28 or y > 121:
                val -= 1
            d.point((x, y), R[max(1, val - 1)])
    for j in range(9):
        y = 72 + j * 8
        for x in range(140 + (j % 2) * 8 - 32, 171, 16):
            if abs(x - 140) < 30 and (y > 90 or abs(x - 140) < y - 55):
                d.rectangle((x - 1, y - 1, x + 1, y + 1), R[1])
                d.point((x, y), G[5])
    d.arc((103, 59, 177, 127), 180, 266, G[5], 2)
    d.arc((104, 60, 176, 126), 209, 227, G[7])
    # The sun device at the crest.
    for i in range(16):
        a = i * pi / 8
        r = 16 if i % 2 == 0 else 12
        tip = (140 + round(r * cos(a)), 64 + round(r * sin(a)))
        root = [(140 + round(6 * cos(b)), 64 + round(6 * sin(b))) for b in (a - .4, a + .4)]
        d.polygon([tip] + root, G[4], G[2])
        d.line((tip, root[0]), G[6])
    for r, c in enumerate([G[2], G[4], G[4], G[2], T[4]]):
        d.ellipse((133 + r, 57 + r, 147 - r, 71 - r), c)
    d.arc((134, 58, 146, 70), 180, 260, G[6])
    d.ellipse((137, 61, 141, 65), T[5])
    d.line((137, 63, 139, 61), G[8])
    # Seat and front apron.
    for i, c in enumerate([INK, G[2], R[5], R[4], R[3], R[3], R[3], R[2],
                           R[1], G[5], G[3], G[2], G[1], INK]):
        d.line((101, 138 + i, 179, 138 + i), c)
    for side in (-1, 1):
        x = 140 + 36 * side
        _bar(d, x, 81, 54, G, '0146543210')
        for y in (82, 87, 109, 129):
            d.rectangle((x - 6, y, x + 6, y + 3), G[2], INK)
            d.line((x - 5, y + 1, x + 4, y + 1), G[5])
            d.point((x - 3, y + 1), G[7])
        _stamp(d, x, 69, _LILY)
        _bar(d, x, 141, 23, G, '01465432210')
        _bar(d, x, 160, 7, G, '0134654432210')
        d.rectangle((x - 7, 164, x + 7, 166), G[3], INK)
        d.line((x - 6, 165, x - 2, 165), G[5])
        _bar(d, x, 120, 18, G, '01465555553210')
        _bar(d, x, 121, 11, R, '134543321')
        d.line((x - 7, 119, x + 6, 119), INK)
        _stamp(d, x, 131, _LION)
    return im


def _masonry(im):
    # Reuse the Drain's courses, picking unbroken stone for the royal
    # carpet. Moss has taken root in the joints near the grate.
    stone = Image.new('P', (480, 320))
    sewer_final.masonry(stone)
    stone.putpalette(_PALETTE)
    flags = stone.crop((32, 128, 416, 176)).convert('RGB')
    brick = stone.crop((48, 16, 432, 56)).convert('RGB')
    for y in range(0, 120, 40):
        im.paste(brick, (0, y))
    for y in range(120, SIZE[1], 48):
        im.paste(flags, (0, y))
    d = ImageDraw.Draw(im)
    for i, tone in enumerate('1443321123443211'):
        d.line((0, 105 + i, SIZE[0], 105 + i), S[int(tone)])


def _window(d, cx):
    # Gothic lancet, diamond lights. Keep a cool pool behind the Wizard.
    for i, c in enumerate([S[1], S[3], S[3], S[3], S[2], INK, G[3], T[2]]):
        r = 29 - i
        half = [(cx - r, 103 - i), (cx - r, 60), (cx - r + 2, 50),
                (cx - r + 8, 39), (cx, 20 + i)]
        d.polygon(half + [(2 * cx - x, y) for x, y in half[-2::-1]], c)
    d.line((cx - 28, 98, cx - 28, 60, cx - 26, 50, cx - 20, 39, cx, 21), S[5])
    for y in range(30, 96):
        r = min(y - 29, 13 + (y - 39) // 2, 19 + (y - 50) // 4, 21)
        for x in range(-r, r + 1):
            u, v = (x + y) % 14, (x - y) % 14
            val = 4 + (((x + y) // 14 + (x - y) // 14) % 2)
            if abs(x) > r - 3 or y < 51 or y > 90:
                val -= 1
            if min(u, v) == 0:
                val -= 2
            elif v == 1:
                val += 1
            d.point((cx + x, y), T[val])
    for x in (cx - 8, cx + 8):
        _bar(d, x, 54, 43, T, '1421')
    for r, c in enumerate([S[1], G[3], T[2], T[6], T[5]]):
        d.ellipse((cx - 10 + r, 36 + r, cx + 10 - r, 56 - r), c)
    _stamp(d, cx, 39, _LILY)
    for i, tone in enumerate('065430'):
        d.line((cx - 30, 101 + i, cx + 30, 101 + i), S[int(tone)])


def _banner(d, x, end):
    # Damask panels above the chair and hanging from the outer columns.
    for dx in range(-12, 13):
        h = end - abs(dx)
        tone = (2, 2, 3, 4, 4, 3, 2, 2)[dx % 8]
        d.line((x + dx, 0, x + dx, h), R[tone])
        if abs(dx) in (11, 12):
            d.line((x + dx, 0, x + dx, h), G[3] if abs(dx) == 11 else R[1])
        d.line((x + dx, h - 3, x + dx, h), G[3])
        d.point((x + dx, h - 1), G[5])
        d.point((x + dx, h), G[1])
    _stamp(d, x, end - 28, _LILY)
    _bar(d, x, end, 6, G, '0430')
    _bar(d, x, end + 6, 6, G, '054320')


def _carpet(d):
    for y in range(121, 179):
        r = 53 + (y - 121) // 8
        d.line((140 - r, y, 140 + r, y), R[3])
        for side in (-1, 1):
            x = 140 + side * r
            for i, c in enumerate([R[1], G[3], R[2], R[2], G[4], R[2]]):
                d.point((x - i * side, y), c)
            d.point((x - side * (10 + abs(4 - y % 8)), y), R[4])
    for x in range(81, 200):
        d.line((x, 178, x, 181 + x % 3), G[2 + x % 2])
        d.point((x, 177), G[4])
        d.point((x, 176), R[1])
        d.point((x, 174), G[3])
    d.ellipse((90, 144, 192, 170), R[1])
    d.ellipse((100, 147, 183, 165), INK)


def _drain(d):
    # Masonry socket, lip and sunken bars. The centre gap is open.
    cx, cy = 195, 211
    for r, s, c in [(58, 26, S[3]), (56, 24, S[1]), (54, 23, G[3]),
                    (53, 22, G[4]), (45, 17, G[2]), (43, 16, INK)]:
        d.ellipse((cx - r, cy - s, cx + r, cy + s), c)
    d.arc((137, 185, 253, 237), 10, 138, S[5])
    d.arc((142, 189, 248, 233), 175, 275, G[5], 2)
    d.arc((143, 190, 247, 232), 212, 238, G[7])
    d.arc((150, 194, 240, 228), 4, 107, G[5])
    d.arc((154, 197, 236, 225), 4, 169, T[3])
    for i in range(16):
        a = i * pi / 8
        x, y = cx + round(49 * cos(a)), cy + round(20 * sin(a))
        d.ellipse((x - 2, y - 1, x + 2, y + 1), G[1])
        d.line((x - 1, y, x + 1, y), G[3])
        d.point((x - 1, y - 1), G[6])
    # Cool iron slats through the more ornate bronze rim.
    for dx in range(-36, 37, 8):
        height = round(16 * (1 - (dx / 44) ** 2) ** .5)
        x, y = cx + dx, cy - height
        _bar(d, x, y, 2 * height + 1, S, '321')
        _bar(d, x, y + 2, 2 * height - 4, S, '421')
        d.line((x - 1, y + 3, x - 1, y + 5), S[6])
        d.line((x - 2, y - 1, x + 2, y - 1), G[1])
        d.line((x - 2, y + 2 * height, x + 2, y + 2 * height), G[4])
    for y in (cy - 6, cy + 6):
        d.rectangle((cx - 40, y - 1, cx + 40, y + 1), S[3])
        d.line((cx - 40, y - 1, cx + 40, y - 1), S[5])
        for dx in range(-36, 37, 8):
            d.point((cx + dx - 1, y - 1), S[7])


def _light(im, sources):
    # Warm stone in the pools of light from the floor candles. Step through
    # a second ramp to keep the light on the same grid as the masonry.
    p = im.load()
    warm = dict(zip(S[2:6], _RGB[43:47]))
    for cx, cy in sources:
        for y in range(cy - 13, cy + 14):
            for x in range(cx - 24, cx + 25):
                c = p[x, y]
                if c in warm and ((x - cx) / 24) ** 2 + ((y - cy) / 13) ** 2 <= 1:
                    p[x, y] = warm[c]


def _candles(d, x, y, tall, flames):
    d.ellipse((x - 14, y - 3, x + 17, y + 3), S[2])
    if tall:
        _bar(d, x, y - 37, 37, G, '0154320')
        for h in [0, 4, 13, 29, 37]:
            radius = 10 if h == 0 else 5
            d.rectangle((x - radius, y - h - 4, x + radius, y - h), G[3], INK)
            d.line((x - radius + 1, y - h - 3, x + radius - 1, y - h - 3), G[5])
        y -= 38
        for side in (-1, 1):
            d.line((x, y, x + side * 8, y - 3, x + side * 10, y - 9), INK, 5)
            d.line((x, y, x + side * 8, y - 3, x + side * 10, y - 9), G[4], 2)
    for dx, dy, h in ([(-10, -8, 10), (0, -11, 15), (10, -8, 9)] if tall else
                      [(-5, -1, 14), (2, -2, 20), (7, 1, 10), (-1, 2, 8)]):
        u, v = x + dx, y + dy
        d.ellipse((u - 5, v - 3, u + 5, v + 1), G[3], INK)
        d.line((u - 4, v - 2, u + 3, v - 2), G[5])
        _bar(d, u, v - h, h - 1, G, '187651')
        d.line((u + 1, v - h, u + 1, v - h + h // 3), G[7])
        d.point((u, v - h - 1), INK)
        flames.append((u, v - h - 2))


@lru_cache(None)
def _hall():
    im = Image.new('RGB', SIZE, INK)
    d = ImageDraw.Draw(im)
    _masonry(im)
    for x in (75, 205):
        _window(d, x)
    for x in (34, 109, 171, 246, 314):
        _bar(d, x, 0, 125, S, '0124543235432343210')
        for y in (30, 37, 101, 115, 122):
            _bar(d, x, y, 6, S, '0134565544345443455433210')
            d.line((x - 12, y, x + 12, y), S[1])
            d.line((x - 12, y + 5, x + 12, y + 5), S[1])
            d.line((x - 10, y + 1, x + 8, y + 1), G[4])
    for x in (34, 140, 246):
        _banner(d, x, 30 if x == 140 else 50)
    floor_lights = [(82, 166), (45, 192), (257, 182), (278, 222), (106, 236)]
    _light(im, floor_lights)
    _carpet(d)
    _drain(d)
    growth = Image.new('P', SIZE)
    growth.putpalette(_PALETTE)
    leaves = ImageDraw.Draw(growth)
    for x, y in [(142, 220), (224, 190), (76, 201), (262, 250)]:
        sewer_final.moss(leaves, x, y)
    for x, y in [(40, 99), (230, 40), (301, 118)]:
        sewer_final.ivy(leaves, x, y)
    im.paste(growth.convert('RGB'), (0, 0), growth.point(lambda i: 255 if i else 0, '1'))
    flames = []
    for x, y in [(64, 140), (256, 139)]:
        _candles(d, x, y, True, flames)
    for x, y in floor_lights:
        _candles(d, x, y, False, flames)
    # A small corona at the tip of each wick.
    p = im.load()
    for cx, cy in flames:
        for y in range(cy - 8, cy):
            for x in range(cx - 5, cx + 6):
                rr = (x - cx) ** 2 + (y - cy + 3) ** 2
                if rr < 10 or (rr < 23 and (x + y) % 2):
                    if p[x, y] not in G[2:]:
                        p[x, y] = G[3 if rr < 10 else 2]
    return im, flames


def palace(t):
    """Back layer, with independently guttering candles."""
    base, flames = _hall()
    im = base.copy()
    d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(flames):
        n = int(t * 9 + .4 * i) + i * 3
        dx = (0, 0, -1, 0, 0, 1, 1)[n % 7]
        h = (5, 4, 5, 6, 4, 5)[n % 6]
        d.polygon([(x - 1, y), (x - 2, y - 2), (x + dx, y - h), (x + 1, y - 2), (x + 1, y)], G[5])
        d.line((x - 1, y - 1, x + dx, y - h + 1), G[7])
        d.line((x, y, x, y - 2), G[8])
    return im
