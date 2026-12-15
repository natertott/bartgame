"""Native pressure-plate, seal, and shutter art for the Cream trial rooms."""
from PIL import Image, ImageDraw


SIGILS = (
    ('sun', ((4, 1), (4, 7)), ((1, 4), (7, 4)), ((2, 2), (6, 6)), ((2, 6), (6, 2))),
    ('fork', ((2, 1), (2, 4), (4, 6), (4, 7)), ((6, 1), (6, 4), (4, 6)), ((4, 1), (4, 5))),
    ('coil', ((2, 2), (6, 2), (6, 6), (2, 6), (2, 4), (4, 4))),
    ('peak', ((1, 6), (4, 2), (7, 6), (1, 6)), ((4, 4), (4, 5))),
)

METATILES = []


def tile(name, *images, solid=False):
    rows = [
        [''.join(format(pixel, 'x') for pixel in image.crop((0, y, 16, y + 1)).tobytes())
         for y in range(16)]
        for image in images
    ]
    entry = {'name': 'myst_cream_' + name, 'pal': 'stone',
             'type': 'SOLID' if solid else 'FLOOR', 'coll': 15 if solid else 0}
    if len(rows) == 1:
        entry['art'] = rows[0]
    else:
        entry.update(frames=rows, anim_speed=10)
    METATILES.append(entry)


def marker(symbol, ink, lit):
    im = Image.new('P', (16, 16))
    d = ImageDraw.Draw(im)
    d.polygon([(3, 2), (12, 2), (14, 4), (14, 12), (12, 14),
               (3, 14), (1, 12), (1, 4)], fill=1)
    d.polygon([(3, 3), (12, 3), (13, 4), (13, 11), (11, 13),
               (4, 13), (2, 11), (2, 4)], fill=11 if lit else 4)
    d.rectangle((3, 4, 12, 11), fill=2)
    d.line((4, 3, 11, 3), fill=14 if lit else 6)
    for run in symbol:
        d.line([(x + 3, y + 3) for x, y in run], fill=ink)
    return im


for name, *lines in SIGILS:
    tile('rune_' + name, marker(lines, 7, False))
for name, *lines in SIGILS:
    tile('rune_' + name + '_lit', marker(lines, 15, True))

signal = (((4, 1), (6, 4), (6, 6), (4, 7), (2, 6), (2, 4), (4, 1)),)
tile('signal_off', marker(signal, 5, False))
tile('signal_active', marker(signal, 13, False), marker(signal, 14, True))
tile('signal_lit', marker(signal, 15, True))


def shutter(side):
    im = Image.new('P', (16, 16), 3)
    d = ImageDraw.Draw(im)
    d.line((0, 0, 15, 0), fill=6, width=2)
    d.line((0, 14, 15, 14), fill=2, width=2)
    for x in (3, 8, 13):
        d.rectangle((x, 2, x + 2, 13), fill=2)
        d.line((x, 3, x, 12), fill=5)
    d.line((0, 10, 15, 10), fill=11, width=2)
    d.rectangle((side * 11 + 2, 8, side * 11 + 4, 12), fill=13)
    d.point((side * 11 + 2, 8), fill=14)
    return im


tile('shutter_l', shutter(1), solid=True)
tile('shutter_r', shutter(0), solid=True)


def threshold():
    im = Image.new('P', (16, 16))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 5, 15, 11), fill=3)
    d.line((0, 5, 15, 5), fill=6)
    d.line((0, 7, 15, 7), fill=5)
    d.line((0, 11, 15, 11), fill=2)
    return im


tile('threshold', threshold())

tablet = Image.new('P', (16, 16))
d = ImageDraw.Draw(tablet)
d.polygon([(2, 11), (2, 5), (4, 2), (11, 2), (13, 4), (13, 11), (11, 13),
           (4, 13)], fill=1)
d.polygon([(3, 10), (3, 5), (5, 3), (11, 3), (12, 5), (12, 10),
           (10, 12), (5, 12)], fill=8)
for y, lit in ((5, 15), (7, 6), (9, 6)):
    d.line((5, y, 10, y), fill=lit)
tile('tablet', tablet)
