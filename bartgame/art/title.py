"""The title's sunrise over an abandoned aqueduct at native screen size."""

import hashlib
import json
import struct
from pathlib import Path
from PIL import Image, ImageDraw

from ui_font import glyph, width


WIDTH, HEIGHT = 240, 160

PAL = [
    '#27304a',  # indigo ink
    '#3b4e63',  # slate shadow
    '#586d81',  # slate
    '#77959e',  # morning mist
    '#a9c3c1',  # sky
    '#eac18f',  # sunlight
    '#fff3d1',  # ivory
    '#ab654f',  # copper
    '#dc9675',  # terra-cotta
    '#675669',  # shaded limestone
    '#9c7e80',  # limestone
    '#245956',  # jade shadow
    '#447e69',  # jade
    '#8daf7e',  # sage
    '#478e9f',  # water
    '#7eb9b2',  # water lit
]

# A carved Roman face drawn directly on the logo's pixel grid.
LETTERING = {
    'B': (
        '#######..',
        '.##...##.',
        '.##....##',
        '.##....##',
        '.##...##.',
        '.######..',
        '.##....##',
        '.##....##',
        '.##....##',
        '.##...##.',
        '#######..',
    ),
    'A': (
        '...##....',
        '...##....',
        '..#.##...',
        '..#.##...',
        '.#...##..',
        '.#...##..',
        '.######..',
        '#.....##.',
        '#.....##.',
        '#......##',
        '###...###',
    ),
    'R': (
        '#######..',
        '.##...##.',
        '.##....##',
        '.##....##',
        '.##...##.',
        '.######..',
        '.##..##..',
        '.##...##.',
        '.##....##',
        '.##....##',
        '####...##',
    ),
    'T': (
        '#########',
        '#..###..#',
        '...###...',
        '...###...',
        '...###...',
        '...###...',
        '...###...',
        '...###...',
        '...###...',
        '...###...',
        '..#####..',
    ),
    'G': (
        '..######.',
        '.##....##',
        '##......#',
        '##.......',
        '##.......',
        '##...####',
        '##.....##',
        '##.....##',
        '.##....##',
        '.###..##.',
        '..#####..',
    ),
    'M': (
        '###...###',
        '.##...##.',
        '.###.###.',
        '.###.###.',
        '.##.#.##.',
        '.##.#.##.',
        '.##.#.##.',
        '.##...##.',
        '.##...##.',
        '.##...##.',
        '###...###',
    ),
    'E': (
        '#########',
        '.##.....#',
        '.##......',
        '.##...#..',
        '.##...#..',
        '.######..',
        '.##...#..',
        '.##......',
        '.##......',
        '.##.....#',
        '#########',
    ),
}


def sky(draw):
    draw.rectangle((0, 0, 239, 68), fill=4)
    draw.rectangle((0, 69, 239, 111), fill=5)
    draw.ellipse((88, 29, 151, 92), fill=6)
    draw.polygon([(0, 17), (13, 17), (17, 14), (31, 14), (35, 12),
                  (50, 12), (54, 15), (73, 15), (77, 18), (0, 18)], fill=3)
    draw.line((24, 17, 50, 17), fill=5)
    draw.polygon([(159, 10), (172, 10), (177, 7), (197, 7), (202, 9),
                  (215, 9), (219, 11), (239, 11), (239, 12), (159, 12)], fill=3)
    draw.line((196, 11, 212, 11), fill=5)
    for y, spans in (
        (63, ((12, 47), (166, 211))),
        (66, ((0, 21), (45, 78), (129, 152), (203, 238))),
        (69, ((27, 64), (80, 95), (157, 193))),
        (73, ((0, 32), (53, 90), (170, 202), (212, 238))),
        (77, ((21, 65), (151, 178), (202, 225))),
    ):
        for x0, x1 in spans:
            draw.line((x0, y, x1, y), fill=6, width=1)
    draw.polygon([(0, 52), (20, 55), (29, 57), (41, 63), (56, 65),
                  (71, 72), (86, 77), (110, 89), (0, 93)], fill=3)
    draw.polygon([(0, 58), (17, 61), (32, 61), (42, 68), (61, 72),
                  (69, 77), (85, 81), (104, 94), (0, 99)], fill=2)
    draw.polygon([(239, 47), (225, 51), (217, 55), (202, 55), (190, 62),
                  (181, 64), (168, 74), (153, 79), (137, 92), (239, 109)], fill=3)
    draw.polygon([(239, 54), (223, 55), (215, 61), (202, 61), (183, 70),
                  (179, 77), (159, 81), (147, 93), (239, 107)], fill=2)
    draw.line((28, 63, 38, 66, 43, 71, 58, 73), fill=3)
    draw.line((207, 62, 195, 65, 192, 70, 182, 72), fill=3)
    draw.line((216, 67, 221, 62, 237, 60), fill=3)


def water(draw):
    draw.rectangle((0, 87, 239, 159), fill=14)
    draw.polygon([(110, 81), (128, 81), (139, 101), (179, 131),
                  (209, 159), (35, 159), (63, 134), (97, 102)], fill=15)
    draw.polygon([(116, 86), (122, 86), (132, 100), (156, 118),
                  (115, 109), (89, 131), (105, 108)], fill=4)
    draw.polygon([(0, 111), (46, 115), (71, 126), (55, 138), (35, 143),
                  (11, 159), (0, 159)], fill=11)
    draw.polygon([(239, 110), (198, 115), (174, 129), (194, 137),
                  (201, 143), (221, 156), (239, 159)], fill=11)
    draw.polygon([(0, 108), (49, 115), (58, 120), (45, 126), (20, 128),
                  (4, 139), (0, 139)], fill=12)
    draw.polygon([(239, 107), (201, 115), (185, 127), (201, 131),
                  (218, 142), (239, 147)], fill=12)
    draw.line((5, 132, 18, 127, 34, 126, 47, 121, 57, 121), fill=13)
    draw.line((187, 126, 197, 124, 214, 129, 224, 136, 237, 137), fill=13)

    # Sunlight breaks into horizontal ribbons as it leaves the arch.
    for y, spans in (
        (93, ((107, 113), (118, 126), (131, 135))),
        (97, ((101, 112), (116, 131), (135, 141))),
        (101, ((96, 103), (113, 128), (133, 145))),
        (106, ((89, 103), (113, 125), (143, 152))),
        (111, ((73, 86), (92, 109), (131, 142), (156, 171))),
        (117, ((54, 73), (83, 107), (130, 162), (170, 186))),
        (132, ((51, 66), (174, 190))),
        (146, ((17, 42), (50, 74), (181, 202), (207, 220))),
        (153, ((9, 27), (43, 62), (196, 217), (225, 239))),
    ):
        for x0, x1 in spans:
            draw.line((x0, y, x1, y), fill=6 if y < 107 else 4)


def masonry(draw):
    # Three spans of the aqueduct. The central vault carries the warmest stone.
    for x, side in ((18, 1), (220, -1)):
        x0, x1 = sorted((x, x + side * 48))
        draw.rectangle((x0, 78, x1, 86), fill=2)
        draw.line((x0, 78, x1, 78), fill=10)
        for offset in (6, 32, 45):
            px = x + side * offset
            draw.rectangle((px - 2, 84, px + 2, 104), fill=2)
            draw.line((px - 2, 86, px - 2, 102), fill=3)
        draw.rectangle((x0, 85, x1, 88), fill=1)
        draw.line((x0, 85, x1, 85), fill=10)

    draw.polygon([(62, 105), (62, 73), (70, 73), (70, 64), (81, 64),
                  (85, 59), (99, 59), (102, 55), (137, 55), (140, 59),
                  (154, 59), (159, 64), (170, 64), (170, 73), (178, 73),
                  (178, 105)], fill=9)
    draw.polygon([(64, 103), (64, 74), (72, 74), (72, 65), (84, 65),
                  (88, 61), (101, 61), (104, 57), (136, 57), (139, 61),
                  (153, 61), (157, 65), (168, 65), (168, 74), (176, 74),
                  (176, 103)], fill=10)
    draw.line((63, 74, 73, 74, 73, 65, 83, 65, 87, 61, 101, 61,
               104, 57, 136, 57, 139, 61, 153, 61, 157, 65, 167, 65),
              fill=5, width=2)
    for y, gaps in ((79, (65, 76, 163, 174)), (87, (65, 78, 163, 174)),
                    (95, (64, 82, 159, 174))):
        left, left_end, right_start, right_end = gaps
        draw.line((left, y, left_end, y), fill=9)
        draw.line((right_start, y, right_end, y), fill=9)
        draw.line((left + 4, y - 3, left + 4, y), fill=9)
        draw.line((right_end - 3, y - 2, right_end - 3, y), fill=9)
    for x, y, length in ((73, 75, 6), (75, 91, 4), (90, 65, 7),
                         (137, 63, 6), (161, 77, 6), (162, 89, 7), (157, 98, 9)):
        draw.line((x, y, x + length, y), fill=8)
        draw.point((x + 1, y + 1), fill=9)

    draw.polygon([(82, 106), (82, 85), (88, 75), (97, 68), (109, 63),
                  (130, 63), (142, 68), (152, 75), (158, 85), (158, 106)],
                 fill=7)
    draw.line((83, 102, 83, 85, 89, 76, 98, 69, 110, 64, 129, 64,
               141, 69, 151, 76, 157, 85), fill=8, width=2)
    draw.polygon([(92, 107), (92, 88), (98, 80), (105, 75), (113, 72),
                  (127, 72), (135, 75), (142, 80), (148, 88), (148, 107)],
                 fill=0)
    draw.line((86, 101, 86, 88, 92, 78, 102, 71), fill=5)
    draw.line((138, 71, 148, 78, 154, 88, 154, 101), fill=8)
    for x0, y0, x1, y1 in ((83, 90, 91, 92), (87, 79, 95, 84),
                            (97, 70, 103, 76), (108, 64, 111, 73),
                            (131, 64, 128, 73), (142, 70, 137, 76),
                            (152, 79, 144, 84), (156, 90, 148, 92)):
        draw.line((x0, y0, x1, y1), fill=9)
    draw.polygon([(116, 58), (123, 58), (126, 64), (123, 74), (116, 74),
                  (113, 64)], fill=5)
    draw.line((116, 59, 122, 59, 124, 63), fill=6)
    draw.polygon([(119, 62), (122, 65), (119, 69), (117, 65)], fill=7)
    for x in (65, 152):
        draw.rectangle((x, 100, x + 22, 103), fill=9)
        draw.line((x, 100, x + 22, 100), fill=5)

    # The channel is visible inside the vault and runs over its sill.
    draw.polygon([(114, 82), (125, 82), (127, 90), (136, 100), (137, 107),
                  (102, 107), (103, 100), (112, 90)], fill=14)
    draw.line((116, 83, 114, 90, 106, 100, 104, 106), fill=3)
    draw.line((122, 85, 121, 91, 127, 98, 127, 102), fill=15)
    draw.line((106, 104, 115, 104), fill=4)
    draw.line((121, 106, 133, 106), fill=4)


def foliage(draw):
    # Large shapes form the banks. Leaf pairs pick out the tips of each form.
    blossoms = (((14, 83), (13, 138), (31, 147), (46, 151)),
                ((24, 71), (46, 94), (7, 122), (34, 145)))
    for (origin, sign), flowers in zip(((0, 1), (239, -1)), blossoms):
        def poly(points, colour):
            draw.polygon([(origin + sign * x, y) for x, y in points], fill=colour)

        poly([(0, 53), (10, 53), (18, 62), (29, 65), (36, 76), (48, 78),
              (56, 89), (58, 101), (46, 114), (31, 117), (13, 127),
              (0, 127)], 11)
        poly([(0, 55), (10, 57), (19, 64), (27, 66), (34, 76), (47, 80),
              (54, 90), (51, 99), (41, 96), (32, 104), (22, 101),
              (10, 109), (0, 106)], 12)
        poly([(0, 117), (12, 115), (28, 123), (33, 132), (50, 139),
              (56, 151), (71, 159), (0, 159)], 11)
        poly([(0, 134), (8, 130), (23, 134), (34, 144), (46, 144),
              (51, 152), (61, 159), (0, 159)], 12)
        for x, y in ((10, 63), (21, 70), (31, 79), (45, 86), (12, 88),
                     (26, 93), (39, 97), (7, 120), (20, 124), (28, 135),
                     (39, 141), (11, 142), (24, 148), (44, 154)):
            y += sign * (x % 3)
            poly([(x - 5, y + 4), (x - 3, y + 1), (x, y), (x + 2, y + 1),
                  (x, y + 4)], 13)
            poly([(x, y + 5), (x + 3, y + 2), (x + 6, y + 2),
                  (x + 5, y + 5), (x + 2, y + 6)], 13)
        for x, y in flowers:
            px = origin + sign * x
            draw.line((px, y - 1, px, y + 2), fill=8)
            draw.line((px - 1, y, px + 1, y), fill=5)
            draw.point((px, y), fill=6)


def wordmark(draw):
    letters = 'BARTGAME'
    step = 21
    left = (240 - (len(letters) - 1) * step - 18) // 2
    art = Image.new('1', (WIDTH, HEIGHT))
    pen = ImageDraw.Draw(art)
    for i, letter in enumerate(letters):
        x0 = left + step * i
        for j, row in enumerate(LETTERING[letter]):
            for k, pixel in enumerate(row):
                if pixel == '#':
                    x, y = x0 + 2 * k, 23 + 2 * j
                    pen.rectangle((x, y, x + 1, y + 1), fill=1)
    bit = art.load()
    pixels = [(x, y) for y in range(23, 45) for x in range(WIDTH) if bit[x, y]]

    for x, y in pixels:
        draw.rectangle((x - 2, y - 1, x + 3, y + 4), fill=7)
    for x, y in pixels:
        draw.rectangle((x - 1, y - 1, x + 1, y + 2), fill=0)
    for x, y in pixels:
        draw.point((x, y), fill=6 if y < 36 or not bit[x, y - 1] else 5)

    for x, direction in ((21, 1), (218, -1)):
        draw.polygon([(x, 30), (x + 5 * direction, 35), (x, 40),
                      (x - 5 * direction, 35)], fill=0)
        draw.polygon([(x, 32), (x + 3 * direction, 35), (x, 38),
                      (x - 3 * direction, 35)], fill=8)
        draw.point((x, 34), fill=6)
        draw.line((x - 7, 35, x - 10, 35), fill=7)
        draw.line((x + 7, 35, x + 10, 35), fill=7)


def menu_plaque(draw):
    # The title's three dynamic choices occupy y=118..149 in a separate OBJ.
    draw.polygon([(65, 112), (72, 105), (167, 105), (174, 112),
                  (174, 150), (167, 157), (72, 157), (65, 150)], fill=1)
    draw.polygon([(66, 112), (72, 106), (167, 106), (173, 112),
                  (173, 149), (167, 155), (72, 155), (66, 149)], fill=7)
    draw.polygon([(68, 113), (73, 108), (166, 108), (171, 113),
                  (171, 148), (166, 153), (73, 153), (68, 148)], fill=0)
    draw.line((73, 107, 166, 107), fill=5)
    draw.line((74, 154, 165, 154), fill=8)
    for x in (71, 168):
        for y in (112, 149):
            draw.point((x, y), fill=5)
    for x in (64, 175):
        draw.polygon([(x, 128), (x + 2, 131), (x, 134), (x - 2, 131)], fill=5)
    tagline = 'a game from the drain'
    x = (WIDTH - width(tagline)) // 2
    for letter in tagline:
        if letter == ' ':
            x += 3
            continue
        advance, rows = glyph(letter)
        for y, row in enumerate(rows):
            for dx, pixel in enumerate(row):
                if pixel == '#':
                    draw.point((x + dx, 109 + y), fill=5)
        x += advance + 1


def render_bitmap():
    canvas = Image.new('P', (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(canvas)
    sky(draw)
    water(draw)
    masonry(draw)
    foliage(draw)
    wordmark(draw)
    menu_plaque(draw)
    palette = []
    for ink in PAL:
        r, g, b = bytes.fromhex(ink[1:])
        palette.append((r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10))
    return [palette[index] for index in canvas.getdata()]


def metadata(bitmap=None):
    if bitmap is None:
        bitmap = render_bitmap()
    raw = struct.pack('<%dH' % len(bitmap), *bitmap)
    return {
        'authoring': 'Native integer pixel geometry and hand-set title lettering',
        'producer': 'art/title.py:render_bitmap',
        'target_size': [WIDTH, HEIGHT],
        'pixel_format': 'GBA Mode3 RGB555 little-endian',
        'pixel_count': len(bitmap),
        'bitmap_bytes': len(raw),
        'bitmap_sha256': hashlib.sha256(raw).hexdigest(),
        'unique_rgb555_colours': len(set(bitmap)),
        'palette_limit': len(PAL),
        'composition': 'Ivory wordmark above a sunrise aqueduct, with copper stone and a framed field for dynamic commands.',
    }


def write_metadata(path, bitmap=None):
    Path(path).write_text(json.dumps(metadata(bitmap), indent=2) + '\n')


def bitmap_image(bitmap=None):
    if bitmap is None:
        bitmap = render_bitmap()
    image = Image.new('RGB', (WIDTH, HEIGHT))
    pixels = []
    for color in bitmap:
        channels = [(color >> shift) & 31 for shift in (0, 5, 10)]
        pixels.append(tuple((value << 3) | (value >> 2) for value in channels))
    image.putdata(pixels)
    return image


if __name__ == '__main__':
    bitmap_image().resize((480, 320), Image.Resampling.NEAREST).save('/tmp/title.png')
