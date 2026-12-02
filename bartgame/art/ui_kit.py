"""Pixel tiles for the dialogue, shop, pause pages, and HUD.

The engine mirrors frame corners and edges. Palette letters are kept in
the same order for the text canvases, map, and the HUD's sprite marks.
"""

PAL = [
    ('o', (24, 32, 48)),      # indigo ink and text outline
    ('1', (32, 40, 64)),      # deep indigo
    ('2', (40, 56, 80)),      # panel leather
    ('3', (64, 80, 104)),     # raised leather
    ('4', (96, 128, 144)),    # blue stitching
    ('y', (128, 80, 64)),     # copper in shadow
    ('Y', (192, 128, 88)),    # copper
    ('G', (240, 192, 136)),   # brass
    ('W', (248, 240, 200)),   # ivory glint
    ('c', (248, 240, 224)),   # body text
    ('s', (176, 192, 200)),   # secondary text
    ('h', (248, 224, 152)),   # highlighted text
    ('r', (248, 136, 128)),   # warning and map position
    ('p', (240, 216, 168)),   # parchment
    ('b', (64, 48, 64)),      # parchment ink
]
INDEX = {k: i + 1 for i, (k, _) in enumerate(PAL)}
RGB = dict(PAL)
TEXT = {'cream': 'c', 'dim': 's', 'high': 'h', 'red': 'r', 'gold': 'G', 'ink': 'b', 'dark': 'o'}

TILES = {}


def tile(name, *rows):
    assert len(rows) == 8 and all(len(row) == 8 and set(row) <= set(INDEX) | {'.'} for row in rows), name
    TILES[name] = rows


def frame(name, corner, edge, side):
    tile(name + '_tl', *corner)
    tile(name + '_t', *edge)
    tile(name + '_l', *([side] * 8))


def band(pixels):
    """An edge or fill with a single ink across each scanline."""
    return tuple(ink * 8 for ink in pixels)


# Copper wrapped corners with a small diagonal ivory stitch.
frame('panel', (
    '....oooo',
    '...oYYYY',
    '..oYGGGG',
    '.oYWo222',
    'oYGW2222',
    'oYG22222',
    'oYG22222',
    'oYG22222',
), band('oYG22222'), 'oYG22222')
tile('fill', *band('22222222'))

tile('div_t',
     'oooooooo',
     'YYYWoYYY',
     'GGGYyGGG',
     '222Yo222',
     '222Yy222',
     '222Yo222',
     '222Yy222',
     '222Yo222')
tile('div_m', *(['222Yy222'] * 8))


def plate(name, left_top, left_bottom, top, bottom):
    tile(name + '_l_top', *left_top)
    tile(name + '_l_bot', *left_bottom)
    tile(name + '_m_top', *band(top))
    tile(name + '_m_bot', *band(bottom))


name_top = (
    '....oooo',
    '...oGGGG',
    '..oYWWWW',
    '.oYW3333',
    'oYG33333',
    'oYG33333',
    'oYG33333',
    'oYG33333',
)
name_bottom = (
    'oYG33333',
    'oYG33333',
    'oYG33333',
    'oYG33333',
    '.oYy3333',
    '..oYYYYY',
    '...oyyyy',
    '....oooo',
)
plate('plate', name_top, name_bottom, 'oGW33333', '33333Yyo')

# Leather-lined wells. The selected item has an ivory corner stitch.
idle_corner = (
    '...ooooo',
    '..o44444',
    '.o433333',
    'o4333333',
    'o4333333',
    'o4333333',
    'o4333333',
    'o4333333',
)
idle_edge = band('o4333333')
idle_side = 'o4333333'
frame('slot', idle_corner, idle_edge, idle_side)
tile('slot_fill', *band('33333333'))
frame('sel', (
    '...ooooo',
    '..oGGGGG',
    '.oGWyyyy',
    'oGW33333',
    'oGy33333',
    'oGy33333',
    'oGy33333',
    'oGy33333',
), band('oGy33333'), 'oGy33333')

tile('empty_tl',
     '........',
     '...ss.ss',
     '..s.....',
     '.s......',
     '.s......',
     '........',
     '.s......',
     '.s......')
tile('empty_t',
     '........',
     'ss.ss.ss',
     '........',
     '........',
     '........',
     '........',
     '........',
     '........')
tile('empty_l',
     '........',
     '.s......',
     '.s......',
     '........',
     '.s......',
     '.s......',
     '........',
     '.s......')

# The open page is a brass tab. Inactive tabs have the wells' blue rim.
plate('tab', idle_corner, idle_corner[::-1], 'o4333333', '3333334o')
plate('tabon', (
    '...ooooo',
    '..oWWWWW',
    '.oWGGGGG',
    'oWGGGGGG',
    'oWGGGGGG',
    'oGGGGGGG',
    'oGGGGGGG',
    'oGGGGGGG',
), (
    'oGGGGGGG',
    'oGGGGGGG',
    'oGGGGGGG',
    'oYGGGGGG',
    'oYGGGGGG',
    '.oYYYYYY',
    '..oyyyyy',
    '...ooooo',
), 'oWGGGGGG', 'GGGGGYyo')

# The badges are ivory enamel with dark glyphs for legibility at 1x.
tile('badge_a',
     '.oooooo.',
     'oWWWWWGo',
     'oGGoGGGo',
     'oGoGoGGo',
     'oGoooGGo',
     'oGoGoGGo',
     'oGYYYyYo',
     '.oooooo.')
tile('badge_b',
     '.oooooo.',
     'oWWWWWGo',
     'oGooGGGo',
     'oGoGoGGo',
     'oGooGGGo',
     'oGoGoGGo',
     'oGooYyYo',
     '.oooooo.')
tile('badge_l',
     '.oooooo.',
     'oWWWWWGo',
     'oGoGGGGo',
     'oGoGGGGo',
     'oGoGGGGo',
     'oGoooGGo',
     'oGYYYyYo',
     '.oooooo.')
tile('badge_r',
     '.oooooo.',
     'oWWWWWGo',
     'oGooGGGo',
     'oGoGoGGo',
     'oGooGGGo',
     'oGoGoGGo',
     'oGoYoYYo',
     '.oooooo.')

frame('row', idle_corner, idle_edge, idle_side)
frame('srow', (
    '....oooo',
    '...oGGGG',
    '..oYyyyy',
    '.oYW3333',
    'oYW33333',
    'oGy33333',
    'oGy33333',
    'oGy33333',
), band('oGy33333'), 'oGy33333')

# Speech on warm paper with a dark outline and one bright cut edge.
frame('bub', (
    '....oooo',
    '...oWWWW',
    '..oWpppp',
    '.oWppppp',
    'oWpppppp',
    'oWpppppp',
    'oWpppppp',
    'oWpppppp',
), band('oWpppppp'), 'oWpppppp')
tile('bub_fill', *band('pppppppp'))
tile('bub_tail',
     '.......o',
     '.....ooW',
     '...ooWpp',
     '.ooWpppp',
     'oWpppppp',
     '.ooopppp',
     '....oooo',
     '........')
tile('bub_join',
     'pppppppp',
     'pppppppp',
     'pppppppp',
     'pppppppp',
     'pppppppp',
     'pppppppp',
     'oWpppppp',
     'oWpppppp')

tile('coin',
     '........',
     '..oooo..',
     '.oWGGYo.',
     'oWGYGGYo',
     'oGGYGGyo',
     'oGGYGYyo',
     '.oYYYyo.',
     '..oooo..')
tile('rule', *band('2222Y222'))
tile('rule_end',
     '22222222',
     '22222222',
     '22222222',
     '22222Y22',
     'YYYYYG22',
     '22222Y22',
     '22222222',
     '22222222')

# Two pixels of world outside each HUD card. The borders stay beneath
# the large item icons and the map and carry the same trim as the panels.
frame('hud', (
    '........',
    '........',
    '.....ooo',
    '....oYYY',
    '...oYWGG',
    '..oYG222',
    '..oWG222',
    '..oYG222',
), band('..oYG222'), '..oYG222')
tile('key',
     '........',
     '.oooo...',
     'oGWGoo..',
     'oGooYGoo',
     'oGGGGGYo',
     '.ooooGY.',
     '.....o.o',
     '........')

# Hearts and R's glove have a BG palette sharing the kit's panel fill.
HUD_PAL = [
    ('o', RGB['o']),
    ('2', RGB['2']),
    ('3', RGB['3']),
    ('4', RGB['4']),
    ('R', (144, 48, 72)),
    ('r', (224, 80, 96)),
    ('q', (248, 152, 136)),
    ('W', RGB['W']),
    ('c', RGB['c']),
    ('s', RGB['s']),
]
HUD_INDEX = {k: i + 1 for i, (k, _) in enumerate(HUD_PAL)}
HUD_TILES = {
    'heart_full': (
        '22o22o22',
        '2oWoqqo2',
        'oWqrrrRo',
        'oqrrrrRo',
        '2orrrRo2',
        '22orRo22',
        '222oo222',
        '22222222',
    ),
    'heart_half': (
        '22o22o22',
        '2oWo43o2',
        'oWqr333o',
        'oqrr333o',
        '2orr33o2',
        '22or3o22',
        '222oo222',
        '22222222',
    ),
    'heart_empty': (
        '22o22o22',
        '2o4o43o2',
        'o443333o',
        'o433333o',
        '2o3333o2',
        '22o33o22',
        '222oo222',
        '22222222',
    ),
    'hand': (
        '222o2o22',
        '22ococoo',
        '2oococco',
        'ocooccoo',
        'occcccso',
        '2occcsso',
        '22osssso',
        '222oooo2',
    ),
}
for _name, _rows in HUD_TILES.items():
    assert len(_rows) == 8 and all(len(row) == 8 and set(row) <= set(HUD_INDEX) for row in _rows), _name

# Map colors are shared with the rooms' jade, water, and violet families.
MAP_PAL = [
    ('o', RGB['o']),
    ('n', RGB['1']),
    ('N', RGB['2']),
    ('k', (32, 72, 72)),
    ('g', (64, 136, 112)),
    ('G', (120, 192, 152)),
    ('L', (184, 224, 168)),
    ('w', (48, 112, 168)),
    ('W', (120, 184, 216)),
    ('b', (160, 112, 80)),
    ('v', (144, 72, 136)),
    ('V', (216, 136, 176)),
    ('U', (80, 96, 128)),
    ('y', RGB['G']),
    ('c', RGB['c']),
]
for _palette in (PAL, HUD_PAL, MAP_PAL):
    assert all(v % 8 == 0 for _, col in _palette for v in col)
MAP_INDEX = {k: i + 1 for i, (k, _) in enumerate(MAP_PAL)}
MAP_RGB = dict(MAP_PAL)

# The HUD's OBJ mini-map uses the two parchment indices for visited tiles.
OBJ_PAL = [(k, MAP_RGB['g'] if k == 'p' else MAP_RGB['G'] if k == 'b' else c) for k, c in PAL]
OBJ_MARKS = {
    'next': (
        '........',
        '.oo..oo.',
        '.oGooGo.',
        '..oWGo..',
        '...oo...',
        '........',
        '........',
        '........',
    ),
    'pick': (
        '..o.....',
        '..oo....',
        '..oGo...',
        '..oWGo..',
        '..oGo...',
        '..oo....',
        '..o.....',
        '........',
    ),
    'corner': (
        '.ooooo..',
        'oWGGGo..',
        'oGoooo..',
        'oGo.....',
        'oGo.....',
        'ooo.....',
        '........',
        '........',
    ),
}
for _name in ('badge_a', 'badge_b', 'badge_l'):
    OBJ_MARKS[_name] = TILES[_name]


def obj_rows(rows):
    return [''.join('.' if ch == '.' else '%x' % INDEX[ch] for ch in row) for row in rows]
