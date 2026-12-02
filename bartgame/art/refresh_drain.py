"""The Drain, drawn at 480×320 before the GBA tile cut.

The room keeps its existing walkable footprints. Ground carries the bridge
deck and the counter's top. Railings and the counter's face use the overlay
where they need to pass in front of the player and the shopkeeper.
"""
from functools import lru_cache
from math import isqrt

from sw_paint import Canvas
from sw_hall import (
    BASIN_Y1, BRIDGE_X0, BRIDGE_X1, COUNTER_X0, COUNTER_X1, COUNTER_Y0,
    COUNTER_Y1, CX, FE_COPE, FE_FACE, HOLE_X, NB_COPE, NB_FACE, PH, PW,
    RUG_X0, RUG_X1, RUG_Y0, RUG_Y1, SB_COPE, SIDE, STALL_X0, STALL_X1,
    WALL_Y1,
)


def _rgb(hex_color):
    return tuple(int(hex_color[i:i + 2], 16) & 248 for i in (0, 2, 4))


COLORS = {name: _rgb(hex_color) for name, hex_color in {
    'ink': '27304a',
    'slate': '46506a',
    'shade': '77758a',
    'mortar': 'aa9a87',
    'sand': 'ccba98',
    'paving': 'dbc9a6',
    'ivory': 'f2dfb7',
    'linen': 'fff2d0',
    'deep': '245674',
    'blue': '307e91',
    'aqua': '42abb0',
    'surf': '78d3c2',
    'foam': 'c0edda',
    'rust': '834959',
    'copper': 'bf6254',
    'coral': 'e28566',
    'honey': 'c1905e',
    'gold': 'efb575',
    'berry': '6a5984',
    'iris': '9282a7',
    'lilac': 'c7b2c2',
    'leaf': '507f70',
    'moss': '83a683',
}.items()}

STONE = 'ink slate shade mortar sand paving ivory linen'
WATER = 'deep blue aqua surf foam'
COPPER = 'rust copper coral honey gold'
PLANTS = 'leaf moss'
TEMPLATES = (
    ('stone', STONE),
    ('water', f'{STONE} {WATER}'),
    ('metal', f'{STONE} {COPPER}'),
    ('shop', f'{STONE} {COPPER} {PLANTS}'),
    ('keepers', f'{STONE} berry iris lilac honey gold leaf moss'),
    ('books', f'{STONE} berry iris lilac rust honey gold'),
    ('garden_water', f'{WATER} {PLANTS} ink slate shade sand ivory linen honey gold'),
)


def _line(cv, points, color):
    """A connected line for tile engravings and stepped rays."""
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for step in range(steps + 1):
            x = x0 + (x1 - x0) * step // steps
            y = y0 + (y1 - y0) * step // steps
            cv.put(x, y, color)


def _diamond(cv, x, y, rx, ry, fill):
    for dy in range(-ry, ry + 1):
        span = rx * (ry - abs(dy)) // ry
        cv.hline(x - span, y + dy, 2 * span + 1, fill)


def _arch(cv, x, spring, radius, base, fill):
    for dy in range(-radius, 0):
        span = isqrt(radius * radius - dy * dy)
        cv.hline(x - span, spring + dy, span * 2 + 1, fill)
    cv.rect(x - radius, spring, radius * 2 + 1, base - spring, fill)


def _floor(cv):
    """Broad 24×16 pavers and an inlaid border at the room's edges."""
    for y in range(WALL_Y1, PH, 16):
        course = (y - WALL_Y1) // 16
        shift = 12 * (course % 2)
        for column, x in enumerate(range(shift - 24, PW, 24)):
            base = 'paving' if (column + course) % 3 else 'sand'
            cv.rect(x, y, 24, 16, base)
            rim = 'ivory' if base == 'paving' else 'paving'
            cv.hline(x, y, 24, rim)
            cv.vline(x, y + 1, 14, rim)
            cv.hline(x + 1, y + 14, 22, 'sand' if base == 'paving' else 'mortar')
            cv.hline(x, y + 15, 24, 'mortar')
            cv.vline(x + 23, y + 1, 14, 'mortar')
            if (column + course) % 4 == 1:
                _line(cv, [(x + 8, y + 5), (x + 11, y + 5), (x + 12, y + 6)], 'ivory')
                cv.hline(x + 17, y + 10, 2, 'mortar')
    cv.rect(SIDE, WALL_Y1, PW - 2 * SIDE, 4, 'shade')
    cv.hline(SIDE, WALL_Y1 + 4, PW - 2 * SIDE, 'mortar')
    for x in (SIDE + 1, PW - SIDE - 10):
        cv.rect(x, WALL_Y1 + 5, 8, FE_COPE - WALL_Y1 - 5, 'sand')
        cv.vline(x, WALL_Y1 + 5, FE_COPE - WALL_Y1 - 5, 'mortar')
        cv.vline(x + 7, WALL_Y1 + 5, FE_COPE - WALL_Y1 - 5, 'mortar')
        for y in range(76, FE_COPE, 16):
            _diamond(cv, x + 3, y, 2, 3, 'mortar')


def _masonry(cv):
    cv.rect(0, 0, PW, WALL_Y1, 'shade')
    for y in range(4, 56, 12):
        offset = 16 if y % 24 == 16 else 0
        for x in range(offset - 32, PW, 32):
            cv.rect(x, y, 31, 11, 'mortar')
            cv.hline(x + 1, y, 30, 'sand')
            cv.hline(x + 5, y + 9, 24, 'shade')
            cv.hline(x + 7, y + 3, 6, 'sand')
    cv.rect(0, 0, PW, 4, 'slate')
    cv.rect(0, 52, PW, 12, 'sand')
    cv.hline(0, 52, PW, 'ivory')
    cv.hline(0, 55, PW, 'mortar')
    cv.hline(0, 63, PW, 'slate')
    for x in range(0, PW, 32):
        cv.vline(x, 56, 7, 'mortar')
    for x in (16, 122, 188, 282, 304, 455):
        cv.rect(x, 0, 12, 62, 'shade')
        cv.rect(x + 1, 0, 8, 61, 'sand')
        cv.vline(x + 2, 0, 59, 'ivory')
        cv.rect(x - 1, 50, 14, 4, 'ivory')
        cv.hline(x - 1, 54, 14, 'mortar')
        cv.rect(x - 2, 59, 16, 4, 'sand')
        cv.hline(x - 2, 63, 16, 'slate')
    # Narrow clerestory windows keep the platforms visually warm.
    for x in (44, 101, 174, 294, 420, 442):
        _arch(cv, x, 20, 7, 43, 'shade')
        _arch(cv, x, 20, 5, 41, 'linen')
        cv.vline(x, 15, 26, 'sand')
        cv.hline(x - 5, 28, 11, 'sand')
        cv.hline(x - 7, 41, 15, 'ivory')
        cv.hline(x - 6, 43, 13, 'slate')


def _fountain(g):
    """A dressed arch over a shell-shaped basin in the wall's center."""
    _arch(g, CX, 40, 28, WALL_Y1, 'slate')
    _arch(g, CX, 40, 26, WALL_Y1, 'sand')
    _arch(g, CX, 40, 24, WALL_Y1, 'ivory')
    _arch(g, CX, 41, 19, WALL_Y1, 'shade')
    _arch(g, CX, 42, 16, WALL_Y1, 'ink')
    _diamond(g, CX, 18, 5, 5, 'honey')
    _diamond(g, CX, 17, 3, 3, 'gold')
    for x in (CX - 24, CX + 19):
        for y in (42, 49, 56):
            g.hline(x, y, 5, 'mortar')
    for x in range(CX - 9, CX + 10, 6):
        g.vline(x, 32, 16, 'slate')
        g.vline(x + 1, 32, 16, 'shade')
    g.hline(CX - 15, 43, 31, 'slate')
    g.ellipse(CX, 91, 36, 13, 'shade')
    g.rect(CX - 33, 64, 66, 22, 'mortar')
    g.ellipse(CX, 86, 34, 15, 'sand')
    g.ellipse(CX, 85, 34, 13, 'ivory')
    g.rect(CX - 31, 63, 62, 22, 'deep')
    g.ellipse(CX, 83, 31, 12, 'deep')
    g.rect(CX - 29, 64, 58, 20, 'aqua')
    g.ellipse(CX, 82, 29, 11, 'aqua')
    for x in range(CX - 21, CX + 25, 8):
        g.hline(x, 96 - abs(x - CX) // 16, 3, 'mortar')


def _feed_pipes(g):
    """Copper supply lines routed between the windows and around the arch."""
    for x0, x1 in ((20, 200), (280, 460)):
        g.rect(x0, 3, x1 - x0, 9, 'slate')
        g.rect(x0 + 1, 4, x1 - x0 - 2, 6, 'copper')
        g.hline(x0 + 1, 4, x1 - x0 - 2, 'gold')
        g.hline(x0 + 1, 9, x1 - x0 - 2, 'rust')
        for x in range(x0 + 6, x1, 32):
            g.rect(x, 2, 5, 11, 'slate')
            g.rect(x + 1, 3, 3, 8, 'honey')
            g.put(x + 1, 3, 'linen')
    for x in (194, 286):
        g.rect(x - 4, 7, 9, 30, 'slate')
        g.rect(x - 3, 8, 7, 26, 'copper')
        g.vline(x - 2, 8, 27, 'gold')
        g.vline(x + 3, 9, 25, 'rust')
        g.rect(x - 4, 33, 9, 4, 'honey')
        g.hline(x - 3, 33, 7, 'gold')


def _woods_exit(g, overlay):
    _arch(g, HOLE_X, 34, 13, WALL_Y1 + 2, 'shade')
    _arch(g, HOLE_X, 34, 11, WALL_Y1, 'ivory')
    _arch(g, HOLE_X, 35, 8, WALL_Y1, 'ink')
    _arch(g, HOLE_X, 39, 6, WALL_Y1, 'deep')
    for y in (48, 52, 56, 60, 64):
        g.hline(HOLE_X - 7, y, 15, 'slate')
        g.hline(HOLE_X - 6, y + 1, 13, 'shade')
    g.hline(HOLE_X - 8, WALL_Y1 + 3, 17, 'sand')
    g.hline(HOLE_X - 7, WALL_Y1 + 5, 15, 'ivory')
    for x, end in ((HOLE_X - 9, 43), (HOLE_X + 8, 46)):
        _line(overlay, [(x, 24), (x + 1, 32), (x - 1, 39), (x, end)], 'leaf')
        for y in (28, 34, 39):
            _diamond(overlay, x, y, 2, 2, 'moss')
    _diamond(g, HOLE_X, 20, 4, 3, 'honey')
    g.put(HOLE_X, 19, 'linen')


def _awning(g, x0, x1, y, colors):
    dark, base, light = colors
    g.hline(x0 - 2, y - 1, x1 - x0 + 4, 'slate')
    g.hline(x0 - 1, y, x1 - x0 + 2, 'honey')
    for x in range(x0, x1):
        fold = (x - x0) % 12
        stripe = light if fold < 3 else (dark if fold >= 10 else base)
        depth = 18 + (2 if 2 <= fold <= 8 else 0)
        g.vline(x, y + 1, depth, stripe)
        g.put(x, y + 13, 'gold')
        g.put(x, y + depth, dark)
        if fold == 5:
            g.vline(x, y + depth + 1, 2, 'honey')


def _jar(g, x, y, base, light):
    g.ellipse(x, y - 1, 5, 2, 'shade')
    g.ellipse(x, y - 5, 4, 5, 'ink')
    g.ellipse(x, y - 5, 3, 4, base)
    g.hline(x - 2, y - 10, 4, 'ink')
    g.hline(x - 1, y - 9, 2, light)
    g.vline(x - 2, y - 6, 3, light)
    g.hline(x - 2, y - 3, 4, 'honey')


def _fern(g, x, y):
    _jar(g, x, y, 'copper', 'coral')
    stem_y = y - 11
    for dx, dy in ((-10, -10), (-6, -15), (0, -16), (6, -14), (10, -9)):
        start = (x + dx, stem_y + dy)
        bend = (x + dx * 2 // 3, stem_y + dy + 4)
        _line(g, [start, bend, (x, stem_y + 2)], 'leaf')
        _diamond(g, bend[0], bend[1] + 1, 2, 3, 'leaf')
        _line(g, [start, bend], 'moss')
        g.put(bend[0] - 1, bend[1], 'moss')


def _shop(g, o):
    _awning(g, STALL_X0, STALL_X1, 28, ('rust', 'copper', 'coral'))
    for x in (STALL_X0 + 2, STALL_X1 - 5):
        g.rect(x, 47, 4, 51, 'rust')
        g.vline(x, 48, 49, 'honey')
        g.hline(x - 1, 49, 6, 'gold')
    x0, x1 = COUNTER_X0, COUNTER_X1
    top = COUNTER_Y0 + 6
    g.rect(x0, COUNTER_Y0, x1 - x0, 7, 'rust')
    g.rect(x0 + 1, COUNTER_Y0 + 1, x1 - x0 - 2, 5, 'honey')
    g.hline(x0 + 2, COUNTER_Y0 + 1, x1 - x0 - 4, 'gold')
    o.rect(x0, top, x1 - x0, COUNTER_Y1 - top, 'ink')
    o.rect(x0 + 1, top + 1, x1 - x0 - 2, COUNTER_Y1 - top - 2, 'copper')
    for x in range(x0 + 3, x1 - 1, 8):
        o.vline(x, top + 2, COUNTER_Y1 - top - 4, 'coral')
    o.hline(x0 + 1, COUNTER_Y1 - 3, x1 - x0 - 2, 'honey')
    o.hline(x0 + 1, top + 1, x1 - x0 - 2, 'gold')
    _diamond(o, (x0 + x1) // 2, top + 7, 6, 4, 'gold')
    _diamond(o, (x0 + x1) // 2, top + 7, 3, 2, 'rust')
    _jar(g, 96, 82, 'leaf', 'moss')
    _jar(g, 27, 98, 'copper', 'coral')
    _fern(g, 110, 100)
    for x, y in ((45, 82), (49, 80), (51, 84)):
        g.hline(x, y, 3, 'gold')
        g.hline(x, y + 1, 3, 'rust')


def _keepers(g):
    _awning(g, RUG_X0 + 1, RUG_X1 - 1, 27, ('berry', 'iris', 'lilac'))
    g.rect(RUG_X0, RUG_Y0, RUG_X1 - RUG_X0, RUG_Y1 - RUG_Y0, 'berry')
    g.rect(RUG_X0 + 2, RUG_Y0 + 2, RUG_X1 - RUG_X0 - 4, RUG_Y1 - RUG_Y0 - 4, 'lilac')
    g.rect(RUG_X0 + 3, RUG_Y0 + 3, RUG_X1 - RUG_X0 - 6, RUG_Y1 - RUG_Y0 - 6, 'iris')
    _diamond(g, 344, 98, 16, 12, 'lilac')
    _diamond(g, 344, 98, 13, 10, 'berry')
    _diamond(g, 344, 98, 6, 5, 'honey')
    _diamond(g, 344, 98, 3, 3, 'gold')
    for x in range(RUG_X0 + 3, RUG_X1 - 2, 4):
        g.vline(x, RUG_Y1, 2, 'mortar')
    for x in (RUG_X0 + 8, RUG_X1 - 9):
        for y in (RUG_Y0 + 7, RUG_Y1 - 8):
            _diamond(g, x, y, 2, 2, 'linen')

    g.rect(376, 40, 24, 36, 'ink')
    g.rect(378, 42, 20, 32, 'rust')
    for y in (48, 62):
        g.hline(378, y + 8, 20, 'honey')
        g.hline(377, y + 9, 22, 'shade')
        for x, h, c in ((379, 8, 'berry'), (383, 7, 'iris'),
                        (388, 6, 'honey'), (392, 9, 'lilac')):
            g.rect(x, y + 8 - h, 3, h, c)
            g.put(x, y + 10 - h, 'linen')
    for x, y in ((404, 78), (417, 82)):
        _jar(g, x, y, 'copper', 'coral')
    _fern(g, 433, 88)
    _jar(g, 313, 77, 'leaf', 'moss')
    _jar(g, 367, 74, 'honey', 'linen')


def _banks(g):
    for rim, y1 in ((NB_COPE, NB_FACE), (SB_COPE, 208), (FE_COPE, FE_FACE + 10)):
        g.rect(SIDE, rim, PW - 2 * SIDE, y1 - rim, 'shade')
        for x in range(SIDE, PW - SIDE, 16):
            g.rect(x, rim, 15, 5, 'sand')
            g.hline(x, rim, 15, 'ivory')
            g.hline(x + 2, rim + 3, 12, 'mortar')
            g.hline(x, rim + 5, 16, 'slate')
            if y1 - rim > 6:
                g.rect(x, rim + 6, 14, y1 - rim - 6, 'shade')
                g.hline(x, rim + 6, 14, 'mortar')
    for x in (0, PW - SIDE):
        g.rect(x, WALL_Y1, SIDE, PH - WALL_Y1, 'slate')
        for y in range(WALL_Y1, PH, 16):
            g.rect(x + 1, y + 1, SIDE - 2, 14, 'shade')
            g.hline(x + 1, y + 1, SIDE - 2, 'sand')
            g.vline(x + (SIDE - 3 if x == 0 else 2), y + 2, 12, 'mortar')


def _rail(g, o, base, spans):
    for x0, x1 in spans:
        o.rect(x0, base - 11, x1 - x0, 3, 'slate')
        o.hline(x0, base - 11, x1 - x0, 'honey')
        for x in range(x0 + 6, x1 - 1, 24):
            g.rect(x - 1, base - 2, 5, 4, 'shade')
            g.hline(x - 1, base - 2, 5, 'sand')
            o.rect(x, base - 12, 3, 11, 'slate')
            o.vline(x, base - 12, 9, 'honey')
            _diamond(o, x + 1, base - 13, 2, 2, 'gold')
            o.put(x, base - 13, 'linen')


def _bridge(g, o):
    x0, x1 = BRIDGE_X0, BRIDGE_X1
    deck_y = NB_COPE - 6
    deck_h = SB_COPE + 12 - deck_y
    g.rect(x0, deck_y, x1 - x0, deck_h, 'slate')
    g.rect(x0 + 2, deck_y + 1, x1 - x0 - 4, deck_h - 2, 'honey')
    for y in range(deck_y + 1, deck_y + deck_h - 3, 5):
        g.hline(x0 + 2, y, x1 - x0 - 4, 'gold')
        g.hline(x0 + 2, y + 4, x1 - x0 - 4, 'rust')
        g.put(x0 + 4, y + 2, 'slate')
        g.put(x1 - 5, y + 2, 'slate')
    for x in (x0, x1 - 2):
        o.rect(x, deck_y - 3, 2, deck_h + 3, 'slate')
        o.vline(x, deck_y - 3, deck_h + 2, 'honey')
        for y in (deck_y - 3, 171, 186, deck_y + deck_h - 2):
            _diamond(o, x, y, 2, 2, 'gold')


def _drain(g):
    cy = 238
    g.ellipse(CX, cy + 3, 35, 15, 'shade')
    g.ellipse(CX, cy, 35, 15, 'mortar')
    g.ellipse(CX, cy - 2, 34, 14, 'ivory')
    g.ellipse(CX, cy, 28, 11, 'slate')
    g.ellipse(CX, cy + 1, 26, 9, 'ink')
    for x in range(CX - 21, CX + 22, 7):
        inset = ((x - CX) ** 2) // 75
        g.rect(x - 1, cy - 8 + inset, 3, 18 - 2 * inset, 'slate')
        g.vline(x - 1, cy - 8 + inset, 18 - 2 * inset, 'shade')
    g.hline(CX - 25, cy - 2, 51, 'shade')
    g.hline(CX - 24, cy - 1, 49, 'mortar')
    for x in (CX - 32, CX + 32):
        _diamond(g, x, cy, 2, 2, 'honey')
    for x in (CX - 42, CX + 42):
        _diamond(g, x, cy, 3, 2, 'mortar')
    for x, offset in ((CX - 52, -1), (CX + 52, 1)):
        g.hline(x - 2, cy, 5, 'mortar')
        g.put(x + 4 * offset, cy, 'mortar')


def _spout(g, x):
    g.rect(x - 8, FE_FACE + 1, 16, 10, 'slate')
    g.rect(x - 6, FE_FACE + 2, 12, 8, 'honey')
    g.hline(x - 6, FE_FACE + 2, 12, 'gold')
    g.rect(x - 4, FE_FACE + 5, 8, 5, 'ink')


@lru_cache(maxsize=1)
def _static():
    g, o = Canvas(PW, PH, 'deep'), Canvas(PW, PH)
    _floor(g)
    _masonry(g)
    _banks(g)
    _feed_pipes(g)
    _fountain(g)
    _woods_exit(g, o)
    _shop(g, o)
    _keepers(g)
    _bridge(g, o)
    for y in (NB_FACE - 5, SB_COPE + 3):
        _rail(g, o, y, ((SIDE + 2, BRIDGE_X0), (BRIDGE_X1, PW - SIDE - 2)))
    _rail(g, o, FE_COPE + 2, ((SIDE + 2, PW - SIDE - 2),))
    _drain(g)
    for x, y in ((44, 255), (438, 251)):
        _jar(g, x, y, 'copper', 'coral')
    for x, y in ((32, 249), (450, 254)):
        _fern(g, x, y)
    for x in (112, 368):
        _spout(g, x)
    return g, o


def _stream(g, y0, y1, tick, spans):
    """Draw repeating water clusters. A slow side drift loops every six ticks."""
    for x0, x1 in spans:
        g.rect(x0, y0, x1 - x0, y1 - y0, 'blue')
        g.hline(x0, y0, x1 - x0, 'deep')
        g.hline(x0, y0 + 1, x1 - x0, 'aqua')
        g.hline(x0, y1 - 1, x1 - x0, 'deep')
        for y in range(y0 + 5, y1 - 2, 6):
            for x in range(x0, x1):
                u = (x - tick * 8 + y * 3) % 48
                if u < 9 or 21 <= u <= 25:
                    g.put(x, y, 'surf' if u < 6 else 'aqua')
                if 32 <= u <= 35:
                    g.put(x, y + 1, 'deep')


def _fall(g, tick):
    phase = tick % 6
    for x in range(CX - 12, CX + 13):
        edge = x in (CX - 12, CX + 12)
        g.vline(x, 45, 36, 'blue' if edge else 'aqua')
        for y in range(46, 80):
            u = (x * 2 + y - phase * 4) % 24
            if u < 6 and x % 5 <= 2 and not edge:
                g.put(x, y, 'foam' if u < 2 else 'surf')
    g.ellipse(CX, 82, 20, 5, 'surf')
    g.ellipse(CX, 80, 12, 3, 'foam')
    for i, x in enumerate((CX - 23, CX - 15, CX + 15, CX + 23)):
        g.hline(x, 84 + (i + phase) % 3, 3 + (i + phase) % 3, 'foam')
    for x in (112, 368):
        g.rect(x - 3, 287, 6, 15, 'aqua')
        g.vline(x - 1 + phase % 3, 288, 11, 'foam')
        g.ellipse(x, 302, 10, 3, 'surf')
        g.hline(x - 5 + phase, 301, 7, 'foam')


def _lily_pool(g):
    for x, y in ((88, 178), (178, 299), (298, 177), (393, 304)):
        g.ellipse(x, y + 1, 9, 4, 'deep')
        g.ellipse(x, y, 8, 4, 'leaf')
        g.ellipse(x - 1, y - 1, 6, 3, 'moss')
        g.hline(x + 3, y, 5, 'blue')
        g.hline(x + 5, y + 1, 3, 'deep')
        g.put(x - 2, y - 2, 'foam')
    for x, y in ((88, 176), (393, 302)):
        _diamond(g, x, y, 3, 3, 'gold')
        g.put(x, y - 1, 'linen')


def _candle(g, x, y, tick):
    g.rect(x - 1, y - 5, 3, 6, 'linen')
    g.put(x + 1, y, 'honey')
    g.hline(x - 2, y + 1, 5, 'honey')
    g.put(x, y - 7, 'gold')
    g.put(x + tick % 3 - 1, y - 8, 'linen')


def paint(tick=0):
    ground, overlay = _static()
    g = ground.copy()
    tick //= 2
    _stream(g, NB_FACE, SB_COPE, tick, ((SIDE, BRIDGE_X0), (BRIDGE_X1, PW - SIDE)))
    _stream(g, FE_FACE + 10, PH, tick, ((SIDE, PW - SIDE),))
    _fall(g, tick)
    _lily_pool(g)
    for x, y, phase in ((323, 66, 0), (328, 70, 1), (358, 68, 2), (362, 65, 0)):
        _candle(g, x, y, tick + phase)
    return g, overlay.copy()
