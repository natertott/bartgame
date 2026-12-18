"""Paired ivory and gilded runes, battle standards and a split portcullis for Cream."""
from reboot_terrain import canvas, rows


# Identical nine-pixel cuts on each floor seal and its matching clue tablet.
SIGILS = (
    ('sun', ((4, 0), (4, 1)), ((4, 7), (4, 8)), ((0, 4), (1, 4)), ((7, 4), (8, 4)),
     ((1, 1), (2, 2)), ((7, 1), (6, 2)), ((1, 7), (2, 6)), ((7, 7), (6, 6)),
     ((4, 2), (6, 4), (4, 6), (2, 4), (4, 2))),
    ('fork', ((1, 1), (1, 4), (3, 5), (5, 5), (7, 4), (7, 1)),
     ((4, 0), (4, 8)), ((3, 8), (5, 8))),
    ('coil', ((0, 7), (7, 7), (8, 6), (8, 2), (7, 1), (1, 1), (0, 2),
              (0, 4), (1, 5), (5, 5), (5, 3), (3, 3))),
    ('peak', ((0, 7), (4, 0), (8, 7), (0, 7)), ((3, 7), (4, 4), (5, 7))),
)
METATILES = []


def tile(name, *images, pal='gold', solid=False):
    entry = dict(name='myst_cream_' + name, pal=pal,
                 type='SOLID' if solid else 'FLOOR', coll=15 if solid else 0)
    if len(images) == 1:
        entry['art'] = rows(images[0])
    else:
        entry.update(frames=[rows(im) for im in images], anim_speed=10)
    METATILES.append(entry)


def marker(symbol, lit):
    im, d = canvas()
    d.rounded_rectangle((0, 0, 15, 15), radius=4, fill=1)
    d.rounded_rectangle((1, 1, 14, 14), radius=3, fill=7 if lit else 4)
    d.rounded_rectangle((1, 1, 14, 13), radius=3, fill=2, outline=10 if lit else 6)
    d.line((2, 3, 4, 1, 10, 1), fill=12 if lit else 8)
    d.line((6, 14, 9, 14), fill=9 if lit else 3)
    for line in symbol:
        d.line([(x + 3, y + 3) for x, y in line], fill=11 if lit else 8)
    if lit:
        d.point((13, 3), fill=12)
        d.point((2, 11), fill=10)
    return im


for lit in (False, True):
    for name, *lines in SIGILS:
        tile('rune_' + name + ('_lit' if lit else ''), marker(lines, lit),
             pal='gold' if lit else 'stone')


def battle_standard(active=False, flicker=False, complete=False):
    # Crossed blades signal combat. A gilded check replaces them on victory.
    im,d=canvas()
    d.polygon([(1,1),(14,1),(14,15),(8,13),(1,15)],fill=1)
    d.polygon([(2,2),(13,2),(13,13),(8,11),(2,13)],fill=14 if complete else 3)
    d.line((1,1,14,1),fill=10 if active or complete else 6)
    d.point((0,1),fill=1); d.point((15,1),fill=1)
    if complete:
        d.line([(4,7),(7,10),(12,4)],fill=1,width=3)
        d.line([(4,6),(7,9),(12,3)],fill=12,width=2)
    else:
        ink=(10 if flicker else 12) if active else 5
        for direction in (0,1):
            def blade(x,y):
                return (15-x if direction else x,y)
            d.line((blade(4,4),blade(11,11)),fill=7)
            d.line((blade(4,4),blade(9,9)),fill=ink,width=2)
            d.line((blade(8,11),blade(11,8)),fill=9 if active else 5)
        if active:
            for x in (2,13):
                d.line((x,3,x,11),fill=9 if flicker else 15)
    return im


tile('signal_off', battle_standard())
tile('signal_active', battle_standard(True), battle_standard(True, True))
tile('signal_lit', battle_standard(complete=True))


def shutter():
    # Draw the brass escutcheon across the join between the two solid tiles.
    im, d = canvas(1, 32, 16)
    for x in (2, 7, 12, 17, 22, 27):
        d.rectangle((x, 1, x+2, 13), fill=7)
        d.line((x, 2, x, 11), fill=10)
        d.line((x+2, 1, x+2, 12), fill=4)
        d.line((x, 12, x+1, 14, x+2, 12), fill=8)
    for y in (0, 8):
        d.rectangle((0, y, 31, y+3), fill=3)
        d.line((0, y, 31, y), fill=8)
        d.line((0, y+2, 31, y+2), fill=5)
        for x in (3, 8, 23, 28):
            d.point((x, y+1), fill=11)
    d.polygon([(15, 2), (16, 2), (21, 7), (16, 13), (15, 13), (10, 7)], fill=9, outline=1)
    d.line((11, 7, 15, 3, 16, 3), fill=11)
    d.rectangle((13, 6, 18, 9), fill=15)
    d.rectangle((14, 5, 17, 8), fill=2)
    d.line((15, 8, 15, 10), fill=2, width=2)
    return im


gate = shutter()
tile('shutter_l', gate.crop((0, 0, 16, 16)), solid=True)
tile('shutter_r', gate.crop((16, 0, 32, 16)), solid=True)


def threshold():
    im, d = canvas()
    d.rectangle((0, 5, 15, 10), fill=3)
    d.line((0, 5, 15, 5), fill=7)
    d.line((0, 7, 15, 7), fill=5)
    d.line((0, 10, 15, 10), fill=2)
    for x in (3, 8, 13):
        d.line((x-1, 7, x+1, 7), fill=1)
        d.point((x, 8), fill=8)
    return im


def tablet():
    im, d = canvas()
    d.rounded_rectangle((1, 1, 14, 15), radius=3, fill=1)
    d.rounded_rectangle((2, 2, 13, 13), radius=2, fill=7)
    d.rectangle((3, 3, 12, 11), fill=5)
    d.line((4, 2, 11, 2), fill=8)
    d.line((5, 4, 10, 4), fill=15)
    d.line((4, 6, 8, 6), fill=3)
    d.line((6, 8, 11, 8), fill=3)
    d.line((5, 10, 10, 10), fill=3)
    d.rectangle((6, 11, 9, 14), fill=10)
    d.rectangle((7, 12, 8, 13), fill=14)
    return im


tile('threshold', threshold(), pal='stone')
tile('tablet', tablet(), pal='stone')
