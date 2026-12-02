"""Original indexed terrain for the woods and their hidden rooms.

The painters use a single light direction and opaque, low-contrast ground.
Edges and objects use larger clusters and deeper shadows so their silhouettes
show at 240x160. The tile definitions retain their types and collision data.
"""
from PIL import Image, ImageDraw


def palette(colors):
    return ['#000000'] + ['#' + color for color in colors.split()]


GROVE = 'refresh_grove'
TRAIL = 'refresh_trail'
WATER = 'refresh_water'
STONE = 'refresh_stone'
BLIGHT = 'refresh_blight'
CAVE = 'refresh_cave'
HOLLOW = 'refresh_hollow'
THICKET = 'refresh_thicket'
RELIC = 'refresh_relic'

PALETTES = [
    (GROVE, palette('27304a 174b48 24675a 318269 52a372 82bf83 6d9b61 92b775 acc988 694438 996045 c28454 e4b96d f8e3a6 e06e6b')),
    (TRAIL, palette('27304a 174b48 24675a 318269 52a372 82bf83 6d9b61 92b775 acc988 856451 a98056 c7a26a e0bd80 f8e3a6 c26870')),
    (WATER, palette('27304a 234564 286581 3989a1 5caeb4 8bcdca c6ebe0 846958 b49165 d8b579 286554 458761 81b979 f8e3a6 e06e6b')),
    (STONE, palette('27304a 45435a 696477 8e8790 aaa29a c6b7a0 e1cab0 f8e3a6 87584a bb7851 e2a865 365f54 6d9b61 92b775 acc988')),
    (BLIGHT, palette('27304a 3d304d 533553 734261 965574 be6b83 e28a96 f4bdaf 755054 9a6860 c78c73 f4d2ae 6d9b61 92b775 acc988')),
    (CAVE, palette('27304a 393e63 515878 646f87 858ca0 acabb0 4c506a 686984 808099 286581 3989a1 8bcdca c6ebe0 e2a865 f8e3a6')),
    (HOLLOW, palette('27304a 4f383e 71463d 995f48 b27653 d09662 87624b a77953 b8875d 385c52 528267 82bf83 bbd995 e2a865 f8e3a6')),
    (THICKET, palette('27304a 234744 286052 39795b 5e9769 82af75 6d9b61 92b775 acc988 6d4d50 965c64 d3787c f5a68a e2a865 f8e3a6')),
    (RELIC, palette('27304a 3b4659 6a7482 9aa0a2 c6b7a0 f8e3a6 6f413a af6350 da9060 f3ba72 286581 3989a1 8bcdca c6ebe0 e06e6b')),
]


def image(color=0, width=16, height=16):
    return Image.new('L', (width, height), color)


def rows(pic):
    width, height = pic.size
    pixels = pic.load()
    return [''.join(format(pixels[x, y], 'x') for x in range(width)) for y in range(height)]


def tiles(pic):
    width, height = pic.size
    return [pic.crop((x, y, x + 16, y + 16)) for y in range(0, height, 16) for x in range(0, width, 16)]


def paper(color, swatches):
    """A quiet surface with small, spaced pieces of modeling."""
    pic = image(color)
    d = ImageDraw.Draw(pic)
    for x, y, shade in swatches:
        d.line((x, y, x + 2, y), fill=shade)
    return pic


MEADOW_MARKS = (
    ((2, 5, 7), (10, 12, 9)),
    ((11, 3, 7), (4, 11, 9)),
    ((3, 2, 9), (11, 8, 7)),
)


def tuft(d, x, y, shadow=7, light=9):
    d.line((x - 2, y - 1, x, y, x + 2, y - 2), fill=shadow)
    d.line((x, y - 2, x, y - 1), fill=light)


def flower(d, x, y, pink=False):
    d.line((x - 1, y + 2, x, y + 3, x + 1, y), fill=4)
    d.line((x - 2, y, x + 2, y), fill=15 if pink else 13)
    d.line((x, y - 1, x, y + 1), fill=14 if pink else 13)
    d.point((x, y), fill=14)


def grass(variant=0):
    pic = paper(8, MEADOW_MARKS[variant % len(MEADOW_MARKS)])
    d = ImageDraw.Draw(pic)
    if variant in (1, 2):
        tuft(d, 9, 8)
    return pic


def grass_details(name):
    pic = grass({'moss1': 1, 'moss2': 2}.get(name, 0))
    d = ImageDraw.Draw(pic)
    if name in ('moss_flowers', 'moss_flowers2'):
        flower(d, 4, 7, name.endswith('2'))
        flower(d, 10, 10, not name.endswith('2'))
        flower(d, 12, 5)
    elif name == 'tall_grass':
        for x, y in ((5, 7), (11, 7), (9, 13), (3, 12)):
            d.line((x - 2, y - 2, x, y, x + 1, y - 4), fill=5, width=2)
            d.point((x + 1, y - 4), fill=6)
    elif name == 'bones':
        for x, y, sign in ((4, 5, 1), (9, 11, -1)):
            d.line((x - 1, y + 2 * sign, x + 3, y - 2 * sign), fill=11, width=3)
            d.line((x - 1, y + 2 * sign, x + 3, y - 2 * sign), fill=14)
            d.point(((x - 2, y + sign), (x + 4, y - sign)), fill=13)
    elif name == 'moss_shade':
        d.polygon(((0, 0), (15, 0), (15, 2), (12, 5), (8, 4), (4, 6), (0, 5)), fill=7)
        tuft(d, 5, 12)
    return pic


def grass_landmarks():
    meadow = image(8, 48, 48)
    d = ImageDraw.Draw(meadow)
    for x, y in ((6, 22), (13, 13), (20, 30), (11, 37), (23, 19), (28, 10), (33, 30),
                 (35, 16), (38, 37), (21, 39), (44, 25), (31, 42), (8, 29), (17, 24)):
        flower(d, x, y, (x + y) % 3 == 0)
    for x, y in ((5, 11), (16, 8), (16, 34), (26, 27), (35, 25), (7, 43), (41, 32), (30, 5), (38, 45)):
        tuft(d, x, y)
    clover = image(8, 32, 32)
    d = ImageDraw.Draw(clover)
    for x, y in ((8, 9), (18, 7), (15, 17), (24, 18), (7, 23), (21, 27)):
        d.line((x + 1, y + 6, x, y), fill=3)
        for dx, dy in ((-2, 0), (0, -2), (2, 0)):
            d.ellipse((x + dx - 2, y + dy - 2, x + dx + 2, y + dy + 2), fill=5, outline=4)
        d.point((x - 1, y - 2), fill=6)
    mushrooms = image(8, 32, 32)
    d = ImageDraw.Draw(mushrooms)
    for x, y, size in ((7, 10, 2), (15, 6, 3), (24, 10, 3), (26, 18, 2), (19, 23, 3), (9, 23, 2), (5, 17, 2)):
        d.line((x, y, x, y + 4), fill=14, width=2)
        d.polygon(((x - size, y), (x - size + 1, y - 2), (x, y - 3), (x + size - 1, y - 2), (x + size, y)), fill=15, outline=10)
        d.point((x - 1, y - 1), fill=14)
    return meadow, clover, mushrooms


# Each bank returns to the same depth at the ends, so neighboring cells join.
STRAIGHT_EDGE = (0,) * 16
BANK_EDGE = (0, 0, -1, -1, 0, 0, 1, 1, 1, 0, 0, 0, -1, -1, 0, 0)
TRAIL_EDGE = (0, 0, 1, 1, 2, 2, 1, 0, -1, -1, -1, 0, 1, 1, 0, 0)


def side_distance(x, y, mask, contour):
    distances = (y - contour[x], 15 - x - contour[y], 15 - y - contour[x], x - contour[y])
    return min((v for bit, v in enumerate(distances) if mask & (1 << bit)), default=32)


def corner_distance(x, y, mask):
    return min((v for bit, v in enumerate((x + y, 15 - x + y, 30 - x - y, x + 15 - y))
                if mask & (1 << bit)), default=32)


def edge_mask(pic, side, corner, colors, contour=STRAIGHT_EDGE):
    pixels = pic.load()
    for y in range(16):
        for x in range(16):
            dist = min(side_distance(x, y, side, contour), corner_distance(x, y, corner))
            if dist < len(colors):
                pixels[x, y] = colors[max(0, dist)]
    return pic


def grass_boundary(kind, side=0, corner=0):
    if kind == 'shore':
        return edge_mask(grass(), side, corner, (11, 12, 13, 9), BANK_EDGE)
    if kind == 'verge':
        return edge_mask(grass(), side, corner, (3, 5, 7), BANK_EDGE)
    pic = paper(12, ((3, 5, 11), (10, 10, 13)))
    return edge_mask(pic, side, corner, (8, 8, 7, 11), TRAIL_EDGE)


def grass_stain(variant):
    marks = tuple((x, y, 13 if color == 7 else 15) for x, y, color in MEADOW_MARKS[variant])
    pic = paper(14, marks)
    d = ImageDraw.Draw(pic)
    cx, cy = ((7, 7), (10, 8))[variant]
    d.polygon(((cx - 5, cy), (cx - 2, cy - 3), (cx + 2, cy - 3), (cx + 5, cy + 1), (cx + 1, cy + 4), (cx - 4, cy + 3)), fill=13)
    d.polygon(((cx - 3, cy), (cx + 1, cy - 2), (cx + 3, cy + 1), (cx, cy + 2), (cx - 2, cy + 2)), fill=4)
    d.line((cx - 3, cy + 1, cx, cy, cx + 2, cy - 1), fill=6)
    return pic


def water(phase, side=0, corner=0, lily=False):
    pic = image(4)
    d = ImageDraw.Draw(pic)
    for x, y, length in ((1, 3, 5), (9, 9, 5), (2, 13, 3)):
        x += phase
        d.line((x, y, x + length, y), fill=5)
        d.line((x + 1, y + 1, x + length + 1, y + 1), fill=3)
        d.line((x + 1, y, x + 2, y), fill=6)
    # Rock ledge, shallows, then a pale seam where the water meets the bank.
    edge_mask(pic, side, corner, (9, 5, 6 if phase == 0 else 5), BANK_EDGE)
    if lily:
        lily_pad(d, 8, 8, 5, True)
    return pic


def lily_pad(d, x, y, radius, bloom=False):
    for layer, dx, dy, reduction in ((11, 0, 1, 0), (12, 0, 0, 1), (13, -1, -1, 2)):
        r = radius - reduction
        d.ellipse((x - r + dx, y - r // 2 + dy, x + r + dx, y + r // 2 + dy), fill=layer)
    d.polygon(((x, y), (x + radius, y - 3), (x + radius, y - 1)), fill=4)
    if bloom:
        d.line((x - 2, y - 1, x + 2, y - 1), fill=15)
        d.point((x, y - 2), fill=14)


def waterfall(phase, foam=False):
    pic = water(phase % 2, 0 if foam else 10)
    d = ImageDraw.Draw(pic)
    if foam:
        for x, y, width in ((4, 3, 3), (12, 6, 3), (6, 8, 4), (10, 12, 2)):
            d.arc((x - width, y + phase, x + width, y + phase + 2), 180, 360, fill=7)
    else:
        d.rectangle((3, 0, 12, 15), fill=5)
        for x, y, length in ((4, 1, 5), (7, 0, 4), (10, 5, 6), (6, 10, 3), (8, 13, 5)):
            for j in range(length):
                d.point((x, (y + j + phase * 3) % 16), fill=6 if x % 2 else 7)
    return pic


def water_raft(phase):
    pic = image(4, 32, 32)
    for x in (0, 16):
        for y in (0, 16):
            pic.paste(water(phase), (x, y))
    d = ImageDraw.Draw(pic)
    for x, y, size, bloom in ((10, 7, 6, True), (21, 10, 7, False), (13, 16, 8, False), (21, 23, 7, True), (8, 24, 5, False)):
        lily_pad(d, x, y, size, bloom)
    return tiles(pic)


def bridge(vertical):
    pic = image(3)
    d = ImageDraw.Draw(pic)
    d.rectangle((0, 2, 15, 13), fill=8)
    for x in range(0, 16, 4):
        d.rectangle((x, 3, x + 2, 11), fill=9)
        d.line((x, 3, x, 10), fill=10)
    d.line((0, 2, 15, 2), fill=10)
    d.line((0, 12, 15, 12), fill=10)
    d.line((0, 13, 15, 13), fill=1)
    return pic.transpose(Image.Transpose.TRANSPOSE) if vertical else pic


def leaf_fan(d, x, y, r, shades=(2, 3, 4, 5, 6)):
    """One rounded spray, lit on the left, with a scalloped lower edge."""
    rim, shade, body, sun, glint = shades
    h = max(2, (r * 2) // 3)
    contour = ((x - r, y + 1), (x - r + 1, y - h + 1), (x - r // 2, y - h),
               (x - 1, y - h - 1), (x + r // 2, y - h), (x + r, y - 1),
               (x + r - 1, y + h - 1), (x + r // 2, y + h), (x, y + h - 1),
               (x - r // 2, y + h), (x - r + 1, y + h - 1))
    d.polygon(contour, fill=shade, outline=rim)
    d.polygon(((x - r + 1, y), (x - r + 2, y - h + 1), (x - 1, y - h),
               (x + r // 2, y - h + 1), (x + r - 2, y - 1), (x + r - 2, y + 1),
               (x + 1, y + h - 2), (x - r // 2, y + h - 1)), fill=body)
    d.line((x - r + 2, y - 1, x - r // 2, y - h + 2, x, y - h + 1, x + 1, y - h + 1), fill=sun, width=2)
    if r >= 5:
        d.line((x - r // 2, y - h + 1, x - 1, y - h + 1), fill=glint)


def bark(d, x, y, width, height, tones=(10, 11, 12, 13)):
    rim, shadow, body, sun = tones
    d.polygon(((x - width // 2, y), (x + width // 2, y), (x + width // 2, y + height - 5),
               (x + width // 2 + 5, y + height), (x + 1, y + height - 2),
               (x - width // 2 - 6, y + height), (x - width // 2 - 1, y + height - 5)), fill=shadow, outline=rim)
    d.polygon(((x - 2, y), (x + 2, y), (x + 1, y + height - 4), (x - width // 2 - 3, y + height - 1),
               (x - width // 2 + 1, y + height - 5)), fill=body)
    d.line((x - 3, y + 2, x - 4, y + height - 5), fill=sun)


def lantern(d, x, y, phase, hook=10):
    d.line((x, y - 5, x, y - 2), fill=hook)
    d.polygon(((x - 2, y - 2), (x + 2, y - 2), (x + 3, y), (x + 2, y + 4),
               (x - 2, y + 4), (x - 3, y)), fill=13, outline=hook)
    d.rectangle((x - 1, y, x + 1, y + 2), fill=14 if phase == 0 else 12)
    d.point((x - 1, y), fill=14)


def canopy(name, phase=0):
    if name == 'canopy_s':
        pic = image(10)
        d = ImageDraw.Draw(pic)
        for x in (3, 11):
            bark(d, x, 0, 5, 15)
        for x, y, r in ((2, 2, 6), (9, 3, 6), (15, 0, 5)):
            leaf_fan(d, x, y, r)
        return pic
    pic = image(3)
    d = ImageDraw.Draw(pic)
    if name == 'canopy_n':
        d.rectangle((0, 0, 15, 3), fill=7)
        d.polygon(((0, 3), (5, 1), (8, 2), (12, 1), (15, 3), (15, 7), (0, 7)), fill=2)
    accents = ((-1, 12, 6), (7, 13, 7), (16, 11, 6), (4, 6, 7), (12, 5, 6), (0, 0, 5), (17, 0, 5))
    if name == 'canopy2':
        accents = ((2, 12, 6), (11, 13, 8), (-1, 6, 5), (7, 4, 7), (15, 5, 6), (2, -1, 6))
    if name == 'canopy_n':
        accents = ((3, 12, 8), (12, 13, 8), (0, 6, 6), (9, 7, 7), (16, 6, 6))
    for x, y, r in accents:
        leaf_fan(d, x, y, r)
    if name == 'canopy_lantern':
        lantern(d, 8, 9, phase)
    if name == 'canopy_glint':
        x, y = ((4, 4), (11, 11))[phase]
        d.point((x, y), fill=14)
        d.point((x - 1, y + 1), fill=13)
    return pic


def tree(width, height, alternate=False, with_lantern=False, sick=False):
    pic = image(0, width, height)
    trunk_y = height - 16
    center = width // 2
    ground = 4 if sick else 8
    d = ImageDraw.Draw(pic)
    d.rectangle((0, trunk_y, width - 1, height - 1), fill=ground)
    d.ellipse((4, height - 13, width - 5, height - 3), fill=3 if sick else 7)
    trunk = (9, 10, 11, 12) if sick else (10, 11, 12, 13)
    bark(d, center, trunk_y - 10, 9 if width == 32 else 13, 22, trunk)
    branch = 10 if sick else 11
    d.line((center, trunk_y + 1, center - 4, trunk_y - 9, center - 10, trunk_y - 13), fill=branch, width=3)
    d.line((center, trunk_y - 3, center + 6, trunk_y - 9, center + 11, trunk_y - 16), fill=branch, width=3)
    clusters = ((-8, -4, 7), (8, -4, 7), (1, -9, 9), (-10, -13, 6), (10, -14, 6),
                (-6, -20, 7), (5, -22, 7), (0, -16, 8))
    if width > 32:
        clusters = ((-14, -6, 8), (0, -5, 10), (13, -8, 9), (-15, -15, 8), (15, -17, 8), (-2, -16, 13),
                    (-9, -24, 10), (9, -26, 10), (0, -34, 10), (0, -24, 10))
    if alternate:
        clusters = tuple((-x + (i % 3) - 1, y - (i % 2) * 2, r - (i % 2)) for i, (x, y, r) in enumerate(clusters))
    for dx, dy, radius in clusters:
        leaf_fan(d, center + dx, trunk_y + dy, radius)
    if with_lantern:
        lantern(d, center + 10, trunk_y - 4, 0)
    return tiles(pic)


def bush(name):
    pic = grass()
    d = ImageDraw.Draw(pic)
    if name == 'thorn':
        d.ellipse((1, 5, 14, 14), fill=2)
        for x, y, sign in ((4, 6, -1), (8, 10, 1), (10, 5, -1), (12, 10, 1)):
            d.line((x - 2, y + 3, x, y, x + 3, y - 2), fill=10, width=2)
            d.polygon(((x, y), (x - 2, y + sign * 3), (x + 2, y - 1)), fill=15)
    else:
        d.ellipse((1, 8, 14, 14), fill=7)
        for x, y, r in ((5, 9, 4), (10, 9, 5), (7, 6, 4)):
            leaf_fan(d, x, y, r)
        d.point(((4, 7), (11, 9), (8, 4)), fill=15)
    return pic


def wood_debris(name):
    if name == 'hlog':
        pic = image(8, 32, 16)
        d = ImageDraw.Draw(pic)
        d.ellipse((1, 6, 30, 14), fill=7)
        d.polygon(((5, 4), (21, 2), (28, 4), (30, 8), (27, 12), (6, 12), (3, 8)), fill=11, outline=10)
        d.line((7, 4, 23, 3, 26, 4), fill=12, width=2)
        d.line((10, 9, 22, 7, 27, 8), fill=10)
        d.ellipse((2, 4, 11, 12), fill=12, outline=10)
        d.ellipse((4, 6, 9, 11), fill=10)
        d.line((15, 4, 21, 3), fill=5, width=2)
        return tiles(pic)
    pic = grass()
    d = ImageDraw.Draw(pic)
    d.ellipse((1, 8, 14, 14), fill=7)
    if name == 'stump':
        bark(d, 8, 5, 7, 8)
        d.ellipse((3, 3, 12, 7), fill=13, outline=10)
        d.arc((5, 4, 10, 6), 0, 270, fill=11)
    else:
        d.polygon(((2, 8), (11, 3), (14, 5), (14, 9), (6, 13), (2, 12)), fill=11, outline=10)
        d.line((5, 8, 10, 5, 12, 5), fill=12, width=2)
        d.ellipse((1, 8, 6, 13), fill=13, outline=10)
        d.point((3, 11), fill=11)
    return pic


def single_lantern(phase):
    pic = grass()
    d = ImageDraw.Draw(pic)
    d.ellipse((4, 11, 12, 14), fill=7)
    d.line((5, 13, 5, 3, 10, 3, 10, 5), fill=10, width=2)
    d.line((5, 12, 5, 4, 9, 4), fill=12)
    lantern(d, 10, 7, phase)
    return pic


def rock_shape(d, x, y, w, h, face=4):
    d.polygon(((x, y + h - 3), (x + 2, y + h // 3), (x + w // 3, y), (x + w - 4, y + 1),
               (x + w - 1, y + h // 2), (x + w - 1, y + h - 2), (x + w // 2, y + h - 1)), fill=3, outline=1)
    d.polygon(((x + 2, y + h // 3), (x + w // 3, y + 1), (x + w - 4, y + 2),
               (x + w - 3, y + h // 2), (x + w // 2, y + h // 2 + 1), (x + 2, y + h - 4)), fill=face)
    d.line((x + 2, y + h // 3, x + w // 3, y + 1, x + w - 5, y + 2), fill=6)
    d.line((x + w // 2, y + h - 2, x + w // 2 + 2, y + h // 2 + 1, x + w - 3, y + h // 2), fill=2)


def stone_rock(name):
    pic = image(14)
    d = ImageDraw.Draw(pic)
    x, y, w, h = {
        'rock': (2, 3, 12, 11), 'rock2': (4, 4, 11, 10), 'rock3': (2, 5, 12, 9),
        'rock_small': (4, 6, 8, 7), 'boulder': (1, 2, 14, 13),
    }[name]
    d.ellipse((x - 1, y + h - 5, x + w + 1, y + h + 1), fill=13)
    rock_shape(d, x, y, w, h, 5 if name == 'boulder' else 4)
    d.line((x + 1, y + h - 2, x + 3, y + h - 4, x + 4, y + h - 3), fill=12)
    return pic


def towering_rocks(with_tree):
    pic = image(14, 32, 32)
    d = ImageDraw.Draw(pic)
    d.ellipse((2, 18, 30, 29), fill=13)
    rock_shape(d, 2, 11, 27, 17, 5)
    if with_tree:
        d.line((14, 20, 13, 10, 16, 3), fill=9, width=5)
        d.line((13, 18, 12, 10, 15, 4), fill=10, width=2)
        for x, y, r in ((9, 8, 5), (18, 6, 8), (20, 12, 5), (13, 3, 5)):
            leaf_fan(d, x, y, r, (12, 12, 13, 14, 15))
    else:
        d.line((5, 17, 8, 14, 13, 15, 18, 13), fill=12, width=2)
        d.line((7, 24, 14, 25, 22, 23), fill=12, width=2)
        d.point(((8, 16), (10, 16), (6, 24)), fill=15)
    return tiles(pic)


def stone_courses(pic, y0=0, y1=15, shift=0, colors=(1, 3, 4, 5)):
    d = ImageDraw.Draw(pic)
    deep, shade, body, sun = colors
    d.rectangle((0, y0, 15, y1), fill=deep)
    for y in range(y0, y1 + 1, 6):
        for x in range(-8 + (shift + (y - y0) // 6 * 5) % 9, 16, 9):
            bottom = min(y + 4, y1)
            d.rectangle((x, y, x + 7, bottom), fill=body)
            d.line((x, y, x + 5, y), fill=sun)
            d.line((x + 1, bottom, x + 7, bottom), fill=shade)
    return pic


def masonry(name):
    pic = image(14)
    d = ImageDraw.Draw(pic)
    if name in ('pit', 'pit_inner'):
        if name == 'pit_inner':
            return image(1)
        d.rectangle((0, 0, 15, 15), fill=3)
        d.rectangle((1, 2, 14, 15), fill=2)
        d.rectangle((2, 5, 13, 15), fill=1)
        d.line((0, 0, 15, 0), fill=6)
        d.line((1, 1, 14, 1), fill=4)
    elif name.startswith('ledge_'):
        stone_courses(pic, 4, 13)
        d.line((0, 3, 15, 3), fill=7)
        d.line((0, 4, 15, 4), fill=5)
        d.line((0, 14, 15, 14), fill=12)
        d.line((0, 15, 15, 15), fill=13)
        if name.endswith(('_w', '_e')):
            d.rectangle((0, 3, 2, 15), fill=14)
            d.line((2, 3, 2, 13), fill=5)
            if name.endswith('_e'):
                pic = pic.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if name == 'ledge_n':
            pic = pic.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    elif name == 'ruin_wall':
        stone_courses(pic, 3, 14, 1)
        d.line((0, 2, 14, 2), fill=7)
        d.line((3, 13, 10, 13), fill=12, width=2)
    elif name == 'mossy_stone':
        d.polygon(((1, 5), (6, 2), (13, 4), (14, 11), (9, 14), (2, 12)), fill=13)
        d.polygon(((2, 5), (6, 3), (13, 4), (13, 10), (9, 12), (3, 11)), fill=5)
        d.line((3, 5, 6, 4, 11, 5), fill=7)
        d.line((7, 9, 11, 8), fill=4)
    elif name in ('pillar', 'statue'):
        d.ellipse((0, 10, 15, 15), fill=13)
        d.rectangle((3, 11, 12, 14), fill=3, outline=1)
        d.line((4, 11, 11, 11), fill=7)
        d.rectangle((5, 3, 10, 11), fill=4, outline=2)
        d.line((6, 4, 6, 10), fill=6)
        if name == 'pillar':
            d.polygon(((3, 2), (6, 0), (10, 1), (13, 3), (11, 5), (4, 5)), fill=5, outline=3)
            d.line((5, 2, 8, 1, 10, 2), fill=7)
        else:
            d.polygon(((4, 3), (7, 0), (10, 1), (11, 4), (10, 7), (5, 7), (4, 5)), fill=5, outline=2)
            d.line((6, 2, 8, 1, 9, 2), fill=7)
            d.point(((6, 4), (9, 4)), fill=1)
    else:
        for y in range(1, 16, 3):
            d.polygon(((3 + y // 5, y), (12 - y // 5, y), (13 - y // 5, y + 2),
                       (2 + y // 5, y + 2)), fill=2)
            d.line((3 + y // 5, y, 12 - y // 5, y), fill=6 if y < 9 else 4)
    return pic


def chest(d, opened):
    d.ellipse((1, 11, 14, 15), fill=2)
    d.rectangle((2, 7, 13, 13), fill=8, outline=1)
    d.line((3, 12, 12, 12), fill=9)
    if opened:
        d.polygon(((2, 7), (3, 3), (12, 3), (14, 7), (13, 9), (2, 9)), fill=7, outline=1)
        d.line((4, 4, 11, 4), fill=10)
        d.line((3, 8, 12, 8), fill=10)
        d.rectangle((6, 10, 9, 11), fill=5)
    else:
        d.polygon(((2, 7), (3, 5), (5, 4), (11, 4), (13, 6), (13, 9), (2, 9)), fill=9, outline=1)
        d.line((4, 5, 11, 5), fill=10)
        d.line((3, 9, 12, 9), fill=10)
        d.rectangle((6, 8, 9, 11), fill=10, outline=7)
        d.point((7, 10), fill=1)


def plate(d, down):
    y = 8 if down else 6
    d.polygon(((2, y + 2), (5, y - 2), (10, y - 2), (14, y + 2), (13, y + 5), (3, y + 5)), fill=2, outline=1)
    d.polygon(((3, y + 2), (5, y - 1), (10, y - 1), (13, y + 2), (10, y + 4), (5, y + 4)), fill=11 if down else 4)
    d.line((5, y, 10, y), fill=12 if down else 5)
    d.polygon(((8, y), (10, y + 2), (8, y + 3), (6, y + 2)), fill=13 if down else 3)


def pot(d):
    d.ellipse((2, 11, 13, 15), fill=2)
    d.polygon(((4, 6), (11, 6), (13, 9), (12, 12), (9, 14), (6, 14), (3, 12), (2, 9)), fill=9, outline=1)
    d.line((4, 8, 3, 10, 5, 12), fill=10)
    d.line((4, 11, 11, 11), fill=8)
    d.ellipse((4, 4, 11, 7), fill=10, outline=7)
    d.line((6, 5, 9, 5), fill=1)


def spring(d, phase):
    d.ellipse((0, 3, 15, 14), fill=2, outline=1)
    d.ellipse((1, 3, 14, 12), fill=5)
    d.ellipse((3, 5, 12, 11), fill=11)
    d.ellipse((4, 5, 11, 9), fill=12)
    d.line((6, 4, 6, 2, 7, 1, 9, 1, 10, 3, 10, 5), fill=13)
    d.line((7, 5, 7, 3, 9, 3, 9, 5), fill=14)
    d.line((3 + phase, 9, 6 + phase, 9), fill=14)
    d.point((11 - phase, 7), fill=14)


def relic(name, phase=0):
    pic = image()
    d = ImageDraw.Draw(pic)
    if name in ('myst_switch', 'myst_switch_down'):
        plate(d, name.endswith('_down'))
    elif name == 'myst_pot':
        pot(d)
    elif name == 'myst_spring':
        spring(d, phase)
    else:
        chest(d, name.endswith('_open'))
    return pic


def forest_chest(name):
    # Match the original ground around a foreground chest to the grass ramp.
    pic = image(14)
    d = ImageDraw.Draw(pic)
    d.ellipse((1, 11, 14, 15), fill=13)
    d.rectangle((2, 7, 13, 13), fill=9, outline=1)
    d.line((3, 12, 12, 12), fill=10)
    if name == 'chest_open':
        d.polygon(((2, 7), (3, 3), (12, 3), (14, 7), (13, 9), (2, 9)), fill=2, outline=1)
        d.line((4, 4, 11, 4), fill=11)
        d.line((3, 8, 12, 8), fill=11)
        d.rectangle((6, 10, 9, 11), fill=7)
    else:
        d.polygon(((2, 7), (3, 5), (5, 4), (11, 4), (13, 6), (13, 9), (2, 9)), fill=10, outline=1)
        d.line((4, 5, 11, 5), fill=11)
        d.line((3, 9, 12, 9), fill=11)
        d.rectangle((6, 8, 9, 11), fill=11, outline=9)
        d.point((7, 10), fill=1)
    return pic


def brazier(lit, phase):
    pic = image(14)
    d = ImageDraw.Draw(pic)
    d.ellipse((3, 11, 13, 15), fill=13)
    d.rectangle((6, 8, 9, 13), fill=9, outline=1)
    d.line((7, 9, 7, 12), fill=11)
    d.line((4, 13, 11, 13), fill=9, width=2)
    d.polygon(((3, 6), (12, 6), (10, 9), (5, 9)), fill=10, outline=1)
    d.line((4, 6, 11, 6), fill=11)
    if lit:
        d.polygon(((5, 6), (4, 3), (6, 4), (8 - phase, 0), (11, 3), (10, 6)), fill=11, outline=9)
        d.line((7, 5, 8, 2 + phase, 9, 5), fill=8)
    else:
        d.line((6, 6, 9, 6), fill=1)
    return pic


def gate(name):
    pic = image(2)
    stone_courses(pic, 0, 15, 2)
    d = ImageDraw.Draw(pic)
    arch = ((1, 15), (1, 7), (4, 2), (7, 0), (10, 1), (14, 6), (14, 15))
    d.polygon(arch, fill=5, outline=2)
    d.line((2, 12, 2, 7, 5, 3, 8, 2, 11, 3, 13, 7), fill=7)
    inner = ((4, 15), (4, 7), (7, 4), (10, 5), (12, 8), (12, 15))
    d.polygon(inner, fill=1)
    if name == 'door_locked':
        d.polygon(inner, fill=9, outline=1)
        for x in (6, 8, 10):
            d.line((x, 7, x, 15), fill=10)
        d.rectangle((6, 9, 10, 13), fill=11, outline=1)
        d.point((8, 11), fill=1)
    elif name == 'web':
        for x, y in ((4, 6), (11, 6), (12, 13), (4, 15), (8, 4)):
            d.line((8, 10, x, y), fill=6)
        d.polygon(((6, 8), (9, 7), (10, 10), (10, 12), (6, 13), (5, 11)), outline=7)
    elif name == 'crack':
        d.polygon(inner, fill=4)
        d.line((10, 4, 8, 7, 10, 8, 5, 12, 6, 13, 5, 15), fill=1)
        d.line((8, 8, 6, 8, 4, 9), fill=2)
        d.line((7, 12, 10, 12, 12, 14), fill=2)
    else:
        d.line((4, 14, 11, 14), fill=4)
        d.line((4, 15, 11, 15), fill=6)
    return pic


def entrance(name):
    pic = grass()
    d = ImageDraw.Draw(pic)
    d.ellipse((0, 7, 15, 15), fill=7)
    if name == 'mouth_cave':
        d.polygon(((1, 13), (2, 7), (5, 2), (9, 1), (13, 5), (15, 13)), fill=5, outline=2)
        d.line((2, 8, 5, 3, 9, 2, 12, 5), fill=6)
    elif name == 'mouth_hollow':
        bark(d, 8, 1, 9, 12)
        d.line((5, 3, 7, 2, 11, 4), fill=13)
    else:
        for x, y, r in ((4, 9, 5), (12, 9, 5), (8, 5, 6)):
            leaf_fan(d, x, y, r)
    d.polygon(((3, 13), (4, 8), (7, 6), (10, 6), (12, 9), (13, 13)), fill=1)
    d.line((4, 13, 12, 13), fill=13)
    d.point((7, 12), fill=11)
    return pic


def spark(phase, white=False):
    pic = image()
    d = ImageDraw.Draw(pic)
    x, y = ((5, 7), (10, 11), (12, 3))[phase]
    d.point((x, y), fill=14)
    if phase != 1:
        d.line((x - 1, y, x + 1, y), fill=14 if white else 13)
        d.line((x, y - 2, x, y + 2), fill=14 if white else 13)
        d.point((x, y), fill=14)
    return pic


def blight_ground(name, phase=0):
    if name in ('blight_ground0', 'blight_ground1', 'blight_ground2'):
        pic = image(14)
        d = ImageDraw.Draw(pic)
        d.polygon(((0, 1), (4, 1), (7, 0), (15, 0), (15, 13), (10, 15), (4, 14), (0, 15)), fill=5)
        d.polygon(((0, 3), (5, 3), (7, 1), (9, 3), (13, 2), (15, 2), (15, 11), (10, 13), (6, 12), (0, 13)), fill=4)
        d.line((2, 10, 5, 8, 8, 9, 12, 6), fill=6 if phase else 5)
        return pic.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if name.endswith('1') else pic
    pic = paper(4, ((3, 5, 3), (10, 11, 5), (5, 12, 3)))
    d = ImageDraw.Draw(pic)
    if name == 'blight_floor2':
        d.polygon(((6, 5), (9, 4), (12, 6), (13, 9), (10, 11), (7, 10), (5, 8)), fill=3)
        d.line((7, 6, 9, 6, 11, 8), fill=6 if phase else 5)
    elif name == 'blight_vein':
        d.line((0, 10, 4, 10, 7, 8, 12, 9, 15, 10), fill=5, width=4)
        d.line((6, 0, 7, 4, 6, 6, 8, 9, 5, 13, 6, 15), fill=5, width=3)
        d.line((4, 10, 6, 8, 7, 8, 10, 9), fill=6)
        if phase:
            d.line((7, 5, 6, 6, 7, 8), fill=6)
    elif name == 'blight_pool':
        d.ellipse((0, 1, 15, 14), fill=3, outline=5)
        d.ellipse((2, 3, 13, 12), fill=6, outline=7)
        d.arc((3 + phase, 4, 11 + phase, 10), 160, 350, fill=8)
        d.point((9 - phase, 6 + phase), fill=8)
    return pic


def blight_object(name, phase=0):
    pic = blight_ground('blight_floor')
    d = ImageDraw.Draw(pic)
    if name == 'blight_crystal':
        d.ellipse((1, 9, 15, 14), fill=3)
        for x, y, h in ((5, 5, 7), (9, 1, 12), (12, 7, 7)):
            d.polygon(((x - 2, y + h - 2), (x - 2, y + 2), (x, y), (x + 2, y + 4), (x + 2, y + h - 1), (x, y + h)), fill=6, outline=3)
            d.line((x - 1, y + 2, x - 1, y + h - 3), fill=8)
    elif name == 'dead_tree':
        bark(d, 8, 4, 6, 9, (3, 9, 10, 11))
        d.line((7, 9, 5, 6, 3, 5, 2, 3), fill=9, width=2)
        d.line((8, 8, 10, 5, 13, 4, 14, 1), fill=9, width=2)
        d.line((6, 8, 10, 4, 10, 2), fill=10)
    else:
        pic = image(3)
        d = ImageDraw.Draw(pic)
        shades = (2, 3, 4, 5, 6)
        if name.startswith('canopy'):
            for x, y, r in ((2, 11, 6), (10, 13, 7), (6, 4, 7), (14, 4, 6), (-1, 2, 5)):
                leaf_fan(d, x, y, r, shades)
        else:
            stone_courses(pic, 0, 15, 3 if name.endswith('2') else 0, (2, 3, 4, 5))
            d.line((0, 13, 5, 13, 8, 12, 11, 14, 15, 14), fill=2, width=2)
        if name in ('canopy_blight2', 'blight_wall_lit'):
            d.line((2, 4, 5, 5, 5, 8, 8, 7, 10, 11, 15, 12), fill=6 if phase else 5)
            d.point((8, 7), fill=7 if phase else 6)
    return pic


def blight_mist(phase):
    pic = image()
    d = ImageDraw.Draw(pic)
    d.line((1, 7 + phase, 4, 6 + phase, 8, 6 + phase, 11, 7 + phase, 15, 7 + phase), fill=5)
    d.line((3, 12 - phase, 7, 12 - phase, 10, 11 - phase), fill=5)
    return pic


def mystery_floor(style, marked=False):
    pic = paper(8, ((2, 6, 7), (11, 11, 9)))
    if marked:
        d = ImageDraw.Draw(pic)
        for x, y in ((5, 6), (11, 9), (8, 13)):
            if style == 'cave':
                d.line((x - 1, y + 1, x, y, x + 2, y + 1), fill=9)
            elif style == 'hollow':
                d.arc((x - 2, y - 1, x + 3, y + 2), 20, 180, fill=7)
            else:
                tuft(d, x, y, 7, 9)
    return pic


def mystery_wall(style, edge):
    pic = image(2)
    d = ImageDraw.Draw(pic)
    if style == 'cave':
        if edge == 'wall':
            return stone_courses(pic, 0, 15, 0, (2, 3, 4, 5))
        if edge == 'crown':
            d.rectangle((0, 0, 15, 2), fill=3)
        d.polygon(((0, 4), (4, 2), (8, 4), (11, 2), (15, 4), (15, 12), (12, 13),
                   (9, 11), (5, 14), (0, 12)), fill=4)
        d.line((0, 5, 4, 3, 7, 5, 11, 3, 15, 5), fill=5, width=2)
        d.polygon(((3, 5), (5, 3), (7, 7), (6, 13), (4, 13)), fill=3)
        d.polygon(((11, 4), (12, 4), (15, 7), (15, 11), (13, 13)), fill=3)
    elif style == 'hollow':
        d.rectangle((0, 1, 15, 12), fill=3)
        for x in (3, 11):
            bark(d, x, 0, 6, 14, (2, 3, 4, 5))
            d.line((x - 2, 1, x + 1, 4, x, 7), fill=5)
        if edge == 'crown':
            d.arc((2, 2, 13, 10), 20, 180, fill=6)
    else:
        for x, y, radius in ((-1, 11, 6), (6, 12, 7), (14, 11, 7), (3, 4, 7), (12, 4, 6)):
            leaf_fan(d, x, y, radius, (2, 3, 4, 5, 6))
        if edge == 'face':
            for x, y in ((3, 8), (10, 9), (13, 6)):
                d.point((x, y), fill=12)
    if edge == 'face':
        d.line((0, 15, 15, 15), fill=1)
    return pic


def mystery_thing(style, kind):
    pic = mystery_floor(style)
    d = ImageDraw.Draw(pic)
    d.ellipse((2, 9, 13, 14), fill=7)
    if kind == 'glow':
        d.ellipse((3, 9, 12, 13), fill=10)
        if style == 'cave':
            for x, y, h in ((6, 6, 5), (9, 3, 9), (12, 7, 4)):
                d.polygon(((x - 2, y + 2), (x, y), (x + 2, y + 3), (x + 1, y + h), (x - 1, y + h)), fill=11, outline=10)
                d.line((x, y + 1, x, y + h - 2), fill=12)
        else:
            for x, y in ((5, 7), (9, 5), (11, 8)):
                d.line((x, y, x - 1, y + 4), fill=13)
                d.ellipse((x - 2, y - 2, x + 2, y + 1), fill=12, outline=10)
                d.point((x - 1, y - 1), fill=15)
    elif style == 'cave':
        rock_shape(d, 2, 3, 12, 11, 4)
        d.line((5, 6, 7, 4, 11, 6), fill=5)
    elif style == 'hollow':
        bark(d, 8, 5, 7, 8, (2, 3, 4, 6))
        d.ellipse((3, 3, 12, 7), fill=5, outline=2)
        d.arc((5, 4, 10, 6), 5, 320, fill=6)
    else:
        for x, y, r in ((5, 10, 4), (10, 9, 4), (8, 6, 5)):
            leaf_fan(d, x, y, r, (2, 3, 4, 5, 6))
        d.point(((4, 7), (9, 5), (12, 8)), fill=12)
    return pic


def mystery_exit(style):
    pic = mystery_floor(style)
    d = ImageDraw.Draw(pic)
    d.polygon(((0, 2), (2, 8), (4, 15), (11, 15), (13, 8), (15, 2), (15, 15), (0, 15)), fill=3)
    d.line((0, 3, 4, 15), fill=5)
    d.line((15, 3, 11, 15), fill=4)
    d.polygon(((5, 5), (10, 5), (9, 15), (6, 15)), fill=7)
    for y in (7, 11, 14):
        d.line((6, y, 9, y), fill=9)
    return pic


def apply(metatiles):
    """Replace the pixels without altering the maps, tile IDs or physics."""
    art = {}

    def still(key, pal, pic):
        art[key] = (pal, [rows(pic)], 0)

    def animation(key, pal, painter, count, duration):
        art[key] = (pal, [rows(painter(phase)) for phase in range(count)], duration)

    def stamp(prefix, pal, pieces):
        for i, pic in enumerate(pieces):
            still(f'{prefix}_{i}', pal, pic)

    for key in ('moss0', 'moss1', 'moss2', 'moss_shade', 'moss_flowers', 'moss_flowers2', 'tall_grass', 'bones'):
        still(key, GROVE, grass_details(key))
    for i, key in enumerate(('moss_blight', 'moss_blight2')):
        still(key, BLIGHT, grass_stain(i))
    for name, pic in zip(('meadow', 'clover', 'shroomring'), grass_landmarks()):
        stamp(name, GROVE, tiles(pic))
    still('black', GROVE, image(1))
    still('path', TRAIL, grass_boundary('pedge'))
    still('path_edge_n', TRAIL, grass_boundary('pedge', side=1))
    for kind in ('shore', 'verge', 'pedge'):
        for mask in range(1, 16):
            still(f'{kind}_{mask:x}', TRAIL, grass_boundary(kind, side=mask))
            still(f'{kind}_c{mask:x}', TRAIL, grass_boundary(kind, corner=mask))
    # The legacy rot edge IDs are retained in the table. Current rooms use
    # blight_ground0..2 for this transition.
    for tile in metatiles:
        key = tile['name']
        if key.startswith('rot_'):
            still(key, BLIGHT, blight_ground('blight_ground0'))
    for name in ('canopy', 'canopy2', 'canopy_s', 'canopy_n'):
        still(name, GROVE, canopy(name))
    for name, duration in (('canopy_glint', 28), ('canopy_lantern', 10)):
        animation(name, GROVE, lambda phase: canopy(name, phase), 2, duration)
    for name, pic in zip(('tree_top_nw', 'tree_top_ne', 'tree_mid_w', 'tree_mid_e', 'tree_trunk_w', 'tree_trunk_e'), tree(32, 48)):
        still(name, GROVE, pic)
    stamp('tree2', GROVE, tree(32, 48, alternate=True, with_lantern=True))
    stamp('gtree', GROVE, tree(48, 64))
    stamp('gtree2', GROVE, tree(48, 64, alternate=True))
    stamp('btree', BLIGHT, tree(32, 48, sick=True))
    for i in range(6, 12):
        still(f'btree_{i}', GROVE, grass())
    for name in ('bush', 'thorn'):
        still(name, GROVE, bush(name))
    for name in ('stump', 'log'):
        still(name, GROVE, wood_debris(name))
    stamp('hlog', GROVE, wood_debris('hlog'))
    animation('lantern_post', GROVE, single_lantern, 2, 10)
    fence = grass()
    d = ImageDraw.Draw(fence)
    d.rectangle((0, 5, 15, 10), fill=10)
    d.line((0, 5, 15, 5), fill=12)
    for x in (3, 11):
        d.polygon(((x, 2), (x + 2, 4), (x + 2, 13), (x, 14), (x - 1, 13), (x - 1, 4)), fill=11, outline=10)
        d.line((x, 4, x, 11), fill=13)
    still('fence', GROVE, fence)
    still('relic', STONE, masonry('mossy_stone'))
    for name in ('mouth_cave', 'mouth_hollow', 'mouth_thicket'):
        still(name, GROVE, entrance(name))
    for name in ('rock', 'rock2', 'rock3', 'rock_small', 'boulder'):
        still(name, STONE, stone_rock(name))
    stamp('gboulder', STONE, towering_rocks(False))
    stamp('treerock', STONE, towering_rocks(True))
    for name in ('mossy_stone', 'pit', 'pit_inner', 'ledge_s', 'ledge_s_w', 'ledge_s_e', 'ledge_n',
                 'ruin_wall', 'pillar', 'statue', 'stairs_down'):
        still(name, STONE, masonry(name))
    for name in ('crack', 'web', 'door_locked', 'door_open'):
        still(name, STONE, gate(name))
    for name in ('chest', 'chest_open'):
        still(name, STONE, forest_chest(name))
    still('torch', STONE, brazier(False, 0))
    animation('torch_lit', STONE, lambda phase: brazier(True, phase), 2, 6)
    animation('sparkle', GROVE, spark, 3, 14)
    animation('sparkle_white', GROVE, lambda phase: spark(phase, True), 2, 16)
    still('bridge', WATER, bridge(False))
    still('bridge_v', WATER, bridge(True))
    animation('water', WATER, water, 2, 20)
    for mask in range(1, 16):
        animation(f'water_{mask:x}', WATER, lambda phase: water(phase, side=mask), 2, 20)
        animation(f'water_c{mask:x}', WATER, lambda phase: water(phase, corner=mask), 2, 20)
    animation('water_lily', WATER, lambda phase: water(phase, lily=True), 2, 20)
    animation('waterfall', WATER, waterfall, 3, 6)
    animation('water_foam', WATER, lambda phase: waterfall(phase, True), 2, 10)
    raft = [water_raft(phase) for phase in range(2)]
    for i in range(4):
        animation(f'raft_{i}', WATER, lambda phase: raft[phase][i], 2, 20)
    for name in ('blight_ground0', 'blight_ground1', 'blight_floor'):
        still(name, BLIGHT, blight_ground(name))
    for name, duration in (('blight_ground2', 12), ('blight_floor2', 20), ('blight_vein', 12), ('blight_pool', 16)):
        animation(name, BLIGHT, lambda phase: blight_ground(name, phase), 2, duration)
    for name in ('canopy_blight', 'blight_wall', 'blight_wall2', 'blight_crystal', 'dead_tree'):
        still(name, BLIGHT, blight_object(name))
    for name, duration in (('canopy_blight2', 18), ('blight_wall_lit', 16)):
        animation(name, BLIGHT, lambda phase: blight_object(name, phase), 2, duration)
    animation('blight_mist', BLIGHT, blight_mist, 2, 16)
    for style, pal in (('cave', CAVE), ('hollow', HOLLOW), ('thicket', THICKET)):
        for kind in ('wall', 'face', 'crown'):
            still(f'{style}_{kind}', pal, mystery_wall(style, kind))
        for kind in ('prop', 'glow'):
            still(f'{style}_{kind}', pal, mystery_thing(style, kind))
        for kind in ('floor0', 'floor1', 'floor_lift', 'floor_chest', 'floor_switch', 'spring'):
            still(f'{style}_{kind}', pal, mystery_floor(style, kind in ('floor1', 'floor_lift')))
        for mask in range(1, 16):
            still(f'{style}_edge_{mask:x}', pal, edge_mask(mystery_floor(style), mask, 0, (3, 7, 7)))
        still(f'{style}_exit', pal, mystery_exit(style))
    for name in ('myst_switch', 'myst_switch_down', 'myst_pot', 'myst_chest', 'myst_chest_open'):
        still(name, RELIC, relic(name))
    animation('myst_spring', RELIC, lambda phase: relic('myst_spring', phase), 2, 12)

    target = {tile['name'] for tile in metatiles if not tile['name'].startswith(('sw_', 'swh_'))}
    if target != set(art):
        raise ValueError(f'invalid terrain art keys: {sorted(target ^ set(art))}')
    for tile in metatiles:
        if tile['name'] not in art:
            continue
        pal, frames, speed = art[tile['name']]
        tile['pal'] = pal
        tile.pop('qpals', None)
        if speed:
            tile.pop('art', None)
            tile['frames'] = frames
            tile['anim_speed'] = speed
        else:
            tile.pop('frames', None)
            tile['art'] = frames[0]
