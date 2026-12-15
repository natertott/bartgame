"""Quiet floor grain and connected walls for the current mystery kit."""
from reboot_terrain import canvas, canopy


STYLES = ('cave', 'hollow', 'thicket')
FLOORS = ('floor0', 'floor1', 'floor_switch', 'floor_lift', 'floor_chest', 'glow')
WALLS = ('wall', 'face', 'crown')


def owns(name):
    style, _, part = name.partition('_')
    return style in STYLES and (part in FLOORS or part in WALLS or part.startswith('edge_'))


def paint(name):
    style, _, part = name.partition('_')
    if part in WALLS:
        return mystery_wall(style, part), 'stone' if style == 'cave' else 'foliage'
    variant = part in ('floor1', 'glow')
    edge = int(part[5:], 16) if part.startswith('edge_') else 0
    return myst_floor(style, variant, edge), 'stone' if style == 'cave' else 'ground'


def myst_floor(style='cave',variant=0,edge=0):
    base, shade, light = {'cave': (3, 2, 4), 'hollow': (9, 8, 10), 'thicket': (4, 3, 5)}[style]
    im, d = canvas(base)
    if variant:
        if style == 'cave':
            # Horizontal reflections sit in a small recessed seam.
            d.line((3, 10, 7, 9, 12, 9), fill=shade)
            d.line((5, 10, 9, 10), fill=light)
        elif style == 'hollow':
            d.line((2, 5, 6, 6, 10, 5, 13, 5), fill=shade)
            d.line((5, 6, 8, 6, 10, 5), fill=light)
        else:
            d.polygon(((8, 9), (10, 7), (13, 7), (14, 9), (11, 10)), fill=light)
            d.line((8, 11, 12, 10), fill=shade)
    # Neighboring floors share the depth at each edge's endpoints. The
    # shadow can run a little deeper without creating an apparent step.
    for bit, contour in (
        (1, ((0, 0), (15, 0), (15, 2), (11, 2), (8, 3), (4, 3), (0, 2))),
        (2, ((13, 0), (15, 0), (15, 15), (13, 15), (12, 10), (13, 5))),
        (4, ((0, 13), (5, 13), (8, 12), (12, 12), (15, 13), (15, 15), (0, 15))),
        (8, ((0, 0), (2, 0), (3, 5), (3, 10), (2, 15), (0, 15))),
    ):
        if edge & bit:
            d.polygon(contour, fill=shade)
    return im


def mystery_wall(style, edge):
    if style == 'thicket':
        return canopy(1, 's' if edge == 'face' else 'n' if edge == 'crown' else None)
    if style == 'cave':
        im, d = canvas(2)
        d.polygon(((0, 3), (4, 2), (8, 3), (12, 2), (15, 3),
                   (15, 8), (12, 9), (8, 7), (5, 10), (0, 8)), fill=4)
        d.line((0, 3, 4, 2, 8, 3, 12, 2, 15, 3), fill=5)
        d.polygon(((0, 10), (4, 11), (8, 8), (12, 11), (15, 10),
                   (15, 15), (0, 15)), fill=3)
        if edge == 'face':
            d.line((0, 14, 4, 14, 8, 13, 12, 14, 15, 14), fill=2, width=2)
        return im
    im, d = canvas(8)
    for x, offset in ((3, 1), (10, 0), (15, 2)):
        d.line((x, 0, x - 1, 4, x + offset, 8, x, 12, x - 2, 15), fill=9, width=3)
        d.line((x - 1, 1, x - 2, 4, x + offset - 1, 8), fill=10)
    d.ellipse((6, 4, 11, 8), fill=8, outline=9)
    d.line((7, 5, 9, 5, 10, 6), fill=10)
    if edge != 'wall':
        d.line((0, 14, 4, 13, 9, 13, 12, 14, 15, 14), fill=1, width=2)
    return im
