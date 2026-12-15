"""Native signs, reward fixtures and progress lights for Forest chambers."""
from reboot_terrain import canvas, rows


def lectern(d):
    d.ellipse((1, 12, 14, 15), fill=2)
    d.rectangle((6, 9, 9, 13), fill=4)
    d.polygon(((1, 10), (3, 2), (13, 2), (15, 10), (13, 12), (3, 12)),
              fill=6, outline=1)
    d.polygon(((3, 8), (5, 3), (11, 3), (13, 8), (12, 9), (4, 9)), fill=12)
    d.line((6, 5, 10, 5), fill=4)
    d.line((5, 7, 11, 7), fill=5)
    d.line((3, 10, 12, 10), fill=11)
    d.line((4, 13, 11, 13), fill=6)


def dais(d):
    d.polygon(((5, 3), (10, 3), (14, 7), (14, 11), (10, 14), (5, 14),
               (1, 11), (1, 7)), outline=3)
    d.line(((2, 7), (5, 4), (10, 4), (13, 7)), fill=7)
    d.line(((3, 11), (6, 13), (9, 13), (12, 11)), fill=5)
    d.line((6, 8, 9, 8), fill=8)
    d.point((7, 9), fill=9)


def sealed_pot(d):
    d.ellipse((2, 13, 13, 15), fill=2)
    d.polygon(((4, 5), (11, 5), (13, 8), (13, 11), (10, 14), (5, 14),
               (3, 12), (2, 8)), fill=6, outline=1)
    d.ellipse((3, 3, 12, 6), fill=3, outline=1)
    d.line((4, 4, 10, 4), fill=10)
    d.line(((4, 7), (4, 11), (6, 12)), fill=9)
    d.polygon(((7, 6), (10, 8), (7, 11), (5, 8)), fill=3)
    d.line(((6, 8), (7, 7), (9, 8), (7, 10), (6, 8)), fill=12)
    d.point((7, 8), fill=12)


def locked_chest(d):
    d.ellipse((1, 12, 14, 15), fill=2)
    d.polygon(((1, 12), (1, 6), (4, 3), (11, 3), (14, 6),
               (14, 12), (12, 14), (3, 14)), fill=5, outline=1)
    d.line(((3, 6), (5, 4), (10, 4), (12, 6)), fill=11)
    d.rectangle((2, 7, 13, 11), fill=4)
    d.line((2, 12, 13, 12), fill=8)
    d.rectangle((6, 8, 9, 12), fill=12, outline=2)
    d.line((7, 8, 8, 8), fill=12)
    d.point((7, 10), fill=1)


def grate(d):
    d.rectangle((0, 3, 15, 12), fill=2)
    for y in (4, 10):
        d.rectangle((0, y, 15, y + 1), fill=5)
        d.line((1, y, 14, y), fill=8)
    for x in (2, 7, 12):
        d.line((x, 4, x, 11), fill=11, width=2)
        d.point((x, 5), fill=13)


def aisle(d, east=False):
    edge = 14 if east else 1
    end = edge - 3 if east else edge + 3
    d.line((edge, 0, edge, 15), fill=3)
    d.line((edge, 2, edge, 11), fill=7)
    d.line((edge, 4, end, 4), fill=8)
    d.line((edge, 5, end, 5), fill=5)
    d.point((edge, 10), fill=9)


def jewel(d, lit=False, phase=0):
    d.ellipse((3, 6, 12, 13), fill=2)
    d.polygon(((4, 9), (7, 6), (11, 9), (7, 12)), fill=4, outline=1)
    if lit:
        d.polygon(((5, 9), (7, 7), (10, 9), (7, 11)), fill=11)
        d.point((7, 8), fill=12 if phase else 11)
    else:
        d.line(((5, 9), (7, 7), (9, 9)), fill=7)


def tile(name, paint):
    image, draw = canvas()
    paint(draw)
    return dict(name='myst_' + name, type='FLOOR', art=rows(image), pal='gold', coll=0)


METATILES = [
    tile('lectern', lectern),
    tile('reward_dais', dais),
    tile('sealed_pot', sealed_pot),
    tile('latched_chest', locked_chest),
    tile('exit_grate', grate),
    tile('progress_dark', jewel),
    tile('aisle_west', aisle),
    tile('aisle_east', lambda d: aisle(d, True)),
]
lit = tile('progress_lit', lambda d: jewel(d, True))
flash = tile('progress_lit', lambda d: jewel(d, True, 1))
lit['frames'] = [lit.pop('art'), flash['art']]
lit['anim_speed'] = 14
METATILES.append(lit)
