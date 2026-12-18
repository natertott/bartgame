"""Readable gilt, enamel and carved wood at the 16-pixel chamber scale."""
from reboot_terrain import canvas, rows


def lectern(d):
    # The two facing pages, central crease and bookmark survive at native size.
    d.ellipse((1, 12, 14, 15), fill=1)
    d.rectangle((5, 7, 10, 14), fill=3, outline=1)
    d.line((6, 11, 6, 13), fill=9)
    d.line((4, 14, 11, 14), fill=6)
    d.polygon([(1, 2), (14, 2), (15, 9), (14, 11), (1, 11), (0, 9)], fill=4, outline=1)
    d.line((2, 10, 13, 10), fill=8)
    for x, sign in ((7, -1), (8, 1)):
        d.polygon([(x, 3), (x+2*sign, 1), (x+5*sign, 1), (x+6*sign, 9),
                   (x+2*sign, 9), (x, 10)], fill=10, outline=2)
        d.polygon([(x, 3), (x+2*sign, 2), (x+4*sign, 2), (x+5*sign, 8),
                   (x+2*sign, 8), (x, 9)], fill=12 if sign == -1 else 11)
        d.line((x+2*sign, 4, x+3*sign, 4), fill=6)
        d.line((x+2*sign, 6, x+4*sign, 6), fill=8)
    d.line((8, 3, 8, 8), fill=9)
    d.line((9, 7, 9, 11), fill=15)


def dais(d):
    # A shallow, empty setting for the chest with four directional leaves.
    rim = [(4, 4), (11, 4), (15, 7), (15, 10), (11, 13), (4, 13), (0, 10), (0, 7)]
    d.polygon(rim, fill=2)
    d.polygon([(x, y-1) for x, y in rim], fill=3, outline=8)
    d.ellipse((2, 4, 13, 11), fill=13, outline=2)
    d.arc((2, 5, 13, 11), 25, 150, fill=14)
    for x, y in ((7, 3), (7, 12), (1, 7), (13, 7)):
        d.line((x, y, x+1, y), fill=10)
    d.line((5, 7, 7, 9, 8, 9, 10, 7), fill=8)


def sealed_pot(d):
    d.ellipse((2, 12, 13, 15), fill=1)
    d.polygon([(4, 4), (11, 4), (14, 8), (13, 12), (10, 14),
               (5, 14), (2, 12), (1, 8)], fill=4, outline=1)
    d.ellipse((2, 5, 11, 12), fill=6)
    d.line((3, 10, 3, 8, 5, 6), fill=9)
    d.line((4, 8, 4, 9), fill=11)
    d.ellipse((2, 1, 13, 6), fill=9, outline=1)
    d.ellipse((4, 2, 11, 4), fill=2)
    d.line((4, 2, 7, 2), fill=12)
    d.line((5, 5, 10, 5), fill=10)
    d.polygon([(7, 5), (8, 5), (12, 9), (8, 13), (7, 13), (4, 9)], fill=15, outline=2)
    d.line((6, 9, 9, 9), fill=10)
    d.line((8, 7, 8, 11), fill=11)
    d.point((8, 9), fill=12)


def chest(d, opened=False, locked=False):
    # Same iron-bound box whether locked, won or looted. The red strap and
    # padlock only belong to the latch puzzle. Ordinary chests can also be
    # drawn by the larger interactive sprite when a slot is available.
    d.ellipse((0, 11, 15, 15), fill=1)
    d.rounded_rectangle((0, 2 if opened else 3, 15, 14), radius=3, fill=3, outline=1)
    d.rectangle((1, 6, 14, 12), fill=5)
    d.line((2, 11, 13, 11), fill=4)
    d.line((1, 8, 14, 8), fill=2)
    d.line((2, 13, 13, 13), fill=7)
    for x in (2, 12):
        d.rectangle((x, 5, x+1, 13), fill=8)
        d.line((x, 5, x, 12), fill=10)
        d.point((x, 10), fill=12)
    if opened:
        d.rectangle((1, 3, 14, 7), fill=2)
        d.rectangle((2, 5, 13, 7), fill=1)
        d.line((3, 3, 12, 3), fill=7)
        d.line((1, 8, 14, 8), fill=8)
        return
    d.line((2, 4, 13, 4), fill=10)
    d.line((1, 5, 14, 5), fill=6)
    d.line((1, 7, 14, 7), fill=9)
    for x in (2, 12):
        d.line((x, 5, x+1, 5), fill=12)
    if locked:
        d.rectangle((6, 4, 9, 13), fill=15)
        d.rounded_rectangle((5, 5, 10, 10), radius=2, outline=1)
        d.line((6, 6, 9, 6), fill=11)
        d.rectangle((4, 7, 11, 12), fill=9, outline=1)
        d.line((5, 8, 10, 8), fill=12)
        d.rectangle((7, 9, 8, 10), fill=2)
    else:
        d.rectangle((6, 6, 9, 10), fill=10, outline=2)
        d.line((7, 7, 8, 7), fill=12)


def pressure_plate(d, pressed=False):
    # Distinguish the lowered switch by height, hue and a lit front edge.
    rim = [(0, 7), (3, 3), (12, 3), (15, 7), (15, 11), (12, 14), (3, 14), (0, 11)]
    d.polygon(rim, fill=4, outline=1)
    shift = 1 if pressed else 3
    d.polygon([(x, y-shift) for x,y in rim], fill=10 if pressed else 6, outline=1)
    y = 9-shift
    d.ellipse((2, y-4, 13, y+3), fill=13 if pressed else 2, outline=8)
    d.line((3, y-2, 5, y-3, 10, y-3), fill=14 if pressed else 9)
    d.line((5, y-1, 7, y+1, 8, y+1, 10, y-1), fill=12 if pressed else 10)
    d.line((5, 13, 10, 13), fill=14 if pressed else 3)


def spring(d, phase):
    # Let the pool underneath carry the water out to the four edges.
    d.ellipse((2, 5, 13, 12), fill=3)
    d.arc((1, 4-phase, 14, 13+phase), 20, 149, fill=6)
    d.arc((1, 4-phase, 14, 13+phase), 170, 244, fill=5)
    d.line((5+phase, 12, 8+phase, 12), fill=7)
    d.line((3, 9, 6, 10, 11, 10, 13, 8), fill=5)
    d.line((3, 8, 7, 8, 10, 9, 12, 8), fill=7)
    # A glowing lily cradles the droplet that marks the healing point.
    y = 7 - phase
    d.polygon([(2, y-2), (5, y-2), (8, y), (10, y-2), (13, y-2),
               (11, y+1), (8, y+2), (4, y+1)], fill=6)
    d.line((3, y-2, 5, y, 7, y+1, 9, y+1, 12, y-2), fill=8)
    d.polygon([(8, y-5), (10, y-2), (8, y+1), (6, y-2)], fill=8)
    d.line((8, y-3, 8, y-1), fill=15)
    d.point((2 if phase else 13, 3), fill=8)
    d.point((12 if phase else 3, 12), fill=15)


def grate(d):
    d.rectangle((0, 2, 15, 13), fill=1)
    for x in (2, 7, 12):
        d.rectangle((x, 3, x+1, 12), fill=3)
        d.line((x, 3, x, 12), fill=6)
    for y in (3, 10):
        d.rectangle((0, y, 15, y+2), fill=4)
        d.line((0, y, 15, y), fill=8)
        for x in (2, 7, 12):
            d.point((x, y+1), fill=11)


def aisle(d, east=False):
    x, sign = (14, -1) if east else (1, 1)
    d.line((x, 0, x, 15), fill=3)
    d.line((x+sign, 0, x+sign, 15), fill=7)
    d.line((x+sign, 3, x+4*sign, 6, x+sign, 9), fill=8)
    d.point((x+sign, 6), fill=10)
    d.point((x+2*sign, 6), fill=9)


def jewel(d, lit=False, phase=0):
    d.ellipse((2, 6, 13, 14), fill=2, outline=1)
    d.ellipse((2, 5, 13, 12), fill=13, outline=8 if lit else 4)
    d.line((5, 5, 10, 5), fill=10 if lit else 6)
    d.polygon([(4, 8), (7, 4), (8, 4), (11, 8), (8, 11), (7, 11)],
              fill=9 if lit else 3, outline=2)
    d.line((6, 8, 7, 6, 8, 6), fill=12 if lit else 7)
    if lit:
        d.line((7, 8, 9, 8), fill=11)
        d.point((8, 6+phase), fill=12)
        d.point((10 if phase else 5, 3), fill=11)


def tile(name, paint, pal='gold', animated=False, speed=14):
    mt = dict(name='myst_' + name, type='FLOOR', pal=pal, coll=0)
    im, d = canvas()
    if animated:
        paint(d, 0)
        alt, d = canvas()
        paint(d, 1)
        mt.update(frames=[rows(im), rows(alt)], anim_speed=speed)
    else:
        paint(d)
        mt['art'] = rows(im)
    return mt


def repaint(tiles):
    """Replace art on existing IDs and retain their physical contracts."""
    art = {mt['name']: mt for mt in (
        tile('switch', pressure_plate),
        tile('switch_down', lambda d: pressure_plate(d, True)),
        tile('chest', chest),
        tile('chest_open', lambda d: chest(d, opened=True)),
        tile('spring', spring, pal='water', animated=True, speed=12),
    )}
    for mt in tiles:
        if mt['name'] in art:
            painted = art[mt['name']]
            key = 'frames' if 'frames' in mt else 'art'
            mt[key] = painted[key]
            mt['pal'] = painted['pal']
            mt.pop('qpals', None)
    return set(art)


METATILES = [
    tile('lectern', lectern),
    tile('reward_dais', dais),
    tile('sealed_pot', sealed_pot),
    tile('latched_chest', lambda d: chest(d, locked=True)),
    tile('exit_grate', grate),
    tile('progress_dark', jewel),
    tile('aisle_west', aisle),
    tile('aisle_east', lambda d: aisle(d, True)),
    tile('progress_lit', lambda d, phase: jewel(d, True, phase), animated=True),
]
