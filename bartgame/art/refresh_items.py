"""Keepsakes, tools, map symbols, and action effects for BARTGAME."""

from collections.abc import Callable

from PIL import Image, ImageDraw


# Shared inks let the same design read at shop, pickup, and HUD scales.
INK, SHADE, STEEL, SILVER, IVORY = range(1, 6)
RUST, COPPER, GOLD, CORAL, PINK = range(6, 11)
PINE, JADE, MINT, VIOLET, LILAC = range(11, 16)
COLORS = [
    '#000000', '#27304a', '#465375', '#6e88ad', '#afc9d4', '#fff1d2',
    '#803e47', '#c1784c', '#f5c570', '#d75057', '#ff9691',
    '#24594f', '#33877b', '#8ed8b2', '#674983', '#c8a5ed',
]
PALETTES = {name: COLORS for name in ('gear', 'items', 'pick', 'icons', 'lift', 'fx', 'ui')}


def render(size: int, draw: Callable, *, master: int = 32, angle=0):
    image = Image.new('P', (master, master))
    draw(ImageDraw.Draw(image))
    if angle:
        image = image.rotate(angle, resample=Image.Resampling.NEAREST)
    if size != master:
        image = image.resize((size, size), Image.Resampling.NEAREST)
    data = list(image.getdata())
    return [''.join(format(ink, 'x') if ink else '.' for ink in data[y:y + size])
            for y in range(0, len(data), size)]


def leaf_blade(d):
    d.polygon([(23, 4), (28, 3), (27, 10), (22, 16), (15, 22),
               (12, 20), (17, 12)], fill=STEEL, outline=INK, width=2)
    d.polygon([(23, 7), (25, 6), (23, 12), (15, 20), (14, 19)], fill=IVORY)
    d.line([(10, 16), (17, 23)], fill=INK, width=6)
    d.line([(10, 16), (17, 23)], fill=GOLD, width=2)
    d.line([(12, 21), (6, 27)], fill=INK, width=6)
    d.line([(12, 21), (6, 27)], fill=COPPER, width=3)
    d.ellipse((3, 24, 9, 30), fill=GOLD, outline=INK, width=2)


def leaf_shield(d, face='front'):
    d.polygon([(16, 3), (24, 6), (27, 11), (24, 20), (16, 29),
               (8, 24), (5, 17), (6, 9)], fill=PINE, outline=INK, width=2)
    d.polygon([(16, 6), (23, 8), (24, 11), (20, 21), (16, 26),
               (10, 22), (8, 17), (9, 10)], fill=JADE)
    d.line([(10, 20), (11, 12), (16, 8), (21, 9)], fill=MINT, width=2)
    if face == 'back':
        d.line([(12, 11), (13, 22), (19, 20), (20, 12)], fill=RUST, width=5)
        d.line([(12, 11), (13, 22)], fill=COPPER, width=2)
    else:
        d.line([(15, 23), (18, 11), (14, 14), (18, 17), (22, 14)], fill=GOLD, width=2)
        d.rectangle((15, 15, 18, 18), fill=IVORY)


def seed(d, x=16, y=17, hot=False):
    d.polygon([(x - 11, y + 3), (x - 8, y - 5), (x + 2, y - 9), (x + 8, y - 5),
               (x + 9, y + 3), (x + 3, y + 9), (x - 6, y + 9)],
              fill=VIOLET, outline=INK, width=2)
    d.line([(x - 7, y + 2), (x - 3, y - 3), (x + 3, y - 5)], fill=LILAC, width=3)
    d.line([(x - 1, y + 7), (x + 3, y + 2), (x + 6, y - 3)], fill=RUST, width=3)
    d.line([(x + 1, y - 7), (x + 3, y - 11), (x + 6, y - 12)], fill=PINE, width=4)
    d.point((x + 6, y - 13), fill=IVORY if hot else MINT)
    d.line([(x + 4, y - 13), (x + 8, y - 13)], fill=GOLD if hot else MINT, width=2)


def lamp(d):
    d.arc((10, 2, 22, 13), 180, 360, fill=INK, width=4)
    d.arc((10, 2, 22, 13), 180, 360, fill=GOLD, width=2)
    d.polygon([(12, 8), (20, 8), (25, 14), (23, 26), (9, 26), (7, 14)],
              fill=GOLD, outline=INK, width=2)
    d.polygon([(11, 14), (21, 14), (19, 24), (13, 24)], fill=RUST, outline=COPPER)
    d.polygon([(12, 22), (13, 18), (17, 14), (17, 20), (19, 19), (20, 22), (18, 24),
               (14, 24)], fill=IVORY)
    d.line([(9, 27), (23, 27)], fill=INK, width=4)
    d.line([(12, 26), (20, 26)], fill=COPPER, width=2)


def cloak(d):
    d.polygon([(12, 5), (17, 3), (21, 7), (20, 11), (27, 23), (24, 28),
               (18, 24), (14, 28), (11, 24), (4, 26), (10, 12)],
              fill=CORAL, outline=INK, width=2)
    d.polygon([(12, 11), (16, 11), (13, 22), (9, 24)], fill=PINK)
    d.polygon([(16, 12), (19, 12), (24, 24), (18, 20)], fill=RUST)
    d.line([(12, 8), (16, 6), (19, 8)], fill=PINK, width=2)
    d.ellipse((14, 8, 18, 12), fill=GOLD, outline=INK)


def key(d):
    d.polygon([(18, 13), (23, 17), (12, 28), (9, 27), (6, 29), (3, 26),
               (8, 21), (10, 22)], fill=COPPER, outline=INK, width=2)
    d.line([(18, 16), (8, 25)], fill=GOLD, width=2)
    d.polygon([(14, 9), (19, 3), (25, 3), (29, 7), (29, 13), (24, 19), (18, 18)],
              fill=GOLD, outline=INK, width=2)
    d.polygon([(19, 9), (22, 6), (26, 9), (23, 13), (20, 13)], fill=0, outline=COPPER)
    d.line([(17, 10), (20, 6)], fill=IVORY, width=2)


HEART = [(5, 11), (8, 7), (13, 7), (16, 11), (19, 7), (24, 7), (27, 11),
         (27, 16), (24, 21), (16, 27), (8, 21), (5, 16)]


def heart(d, piece=False, container=False):
    if container:
        d.polygon([(16, 1), (30, 11), (30, 19), (16, 31), (2, 19), (2, 11)],
                  fill=GOLD, outline=INK, width=2)
    d.polygon(HEART, fill=CORAL if not piece else SHADE, outline=INK, width=2)
    if piece:
        d.polygon([(6, 12), (9, 9), (12, 9), (15, 12), (15, 17), (7, 17)], fill=CORAL)
    else:
        d.line([(25, 15), (22, 20), (16, 24), (11, 20)], fill=RUST, width=2)
    d.line([(8, 14), (9, 11), (12, 11)], fill=PINK, width=2)


def gilt(d, big=False):
    if big:
        d.ellipse((3, 11, 19, 28), fill=COPPER, outline=INK, width=2)
        d.ellipse((7, 14, 16, 24), outline=GOLD, width=2)
    x, y = (19, 13) if big else (16, 16)
    d.ellipse((x - 9, y - 10, x + 9, y + 10), fill=COPPER, outline=INK, width=2)
    d.ellipse((x - 6, y - 8, x + 7, y + 6), fill=GOLD, outline=RUST, width=2)
    d.polygon([(x, y - 5), (x + 3, y), (x, y + 4), (x - 3, y)], fill=COPPER)
    d.line([(x - 4, y - 4), (x - 5, y)], fill=IVORY, width=2)


def relic(d):
    d.polygon([(16, 2), (26, 9), (27, 17), (23, 23), (19, 24), (19, 28),
               (13, 28), (13, 24), (9, 23), (5, 17), (6, 9)], fill=GOLD, outline=INK, width=2)
    d.polygon([(16, 6), (23, 12), (22, 18), (16, 22), (10, 17), (10, 12)],
              fill=VIOLET, outline=RUST, width=2)
    d.polygon([(16, 8), (21, 12), (16, 17), (12, 12)], fill=LILAC)
    d.line([(14, 10), (16, 9), (18, 11)], fill=IVORY, width=2)


def grail(d):
    d.polygon([(5, 6), (27, 6), (26, 14), (23, 18), (19, 20), (19, 24),
               (24, 26), (24, 29), (8, 29), (8, 26), (13, 24), (13, 20),
               (8, 17), (6, 12)], fill=COPPER, outline=INK, width=2)
    d.rectangle((8, 7, 24, 10), fill=GOLD)
    d.polygon([(10, 11), (21, 11), (20, 14), (16, 18), (13, 16)], fill=GOLD)
    d.line([(10, 11), (11, 13), (15, 15)], fill=IVORY, width=2)
    d.line([(16, 21), (16, 25), (12, 27), (20, 27)], fill=GOLD, width=2)


def gauntlet(d):
    d.polygon([(8, 26), (7, 14), (9, 10), (12, 10), (12, 5), (16, 4),
               (19, 7), (21, 6), (24, 9), (25, 17), (22, 23), (22, 29), (10, 29)],
              fill=COPPER, outline=INK, width=2)
    d.line([(11, 14), (14, 14), (14, 8), (18, 9), (20, 11), (22, 10), (22, 15)],
           fill=GOLD, width=3)
    d.polygon([(10, 24), (16, 17), (22, 19), (20, 24), (14, 25)], fill=PINE)
    d.line([(12, 25), (18, 20), (21, 21)], fill=MINT, width=2)


def bow(d):
    d.line([(10, 5), (24, 23)], fill=SILVER, width=2)
    points = [(10, 5), (6, 8), (6, 12), (10, 18), (11, 22), (15, 26), (21, 27), (24, 23)]
    d.line(points, fill=INK, width=6, joint='curve')
    d.line(points, fill=COPPER, width=3, joint='curve')
    d.line([(7, 8), (8, 13), (13, 20), (14, 24), (20, 25)], fill=GOLD, width=2)
    d.line([(9, 17), (14, 15)], fill=PINE, width=4)
    d.line([(9, 16), (13, 14)], fill=MINT, width=2)


def drain_cap(d):
    d.ellipse((3, 7, 29, 26), fill=STEEL, outline=INK, width=2)
    d.ellipse((5, 5, 27, 23), fill=SILVER, outline=INK, width=2)
    d.ellipse((10, 9, 22, 19), fill=SHADE, outline=STEEL, width=2)
    for x in (13, 17, 21):
        d.line([(x, 10), (x - 3, 18)], fill=IVORY, width=2)
    d.line([(8, 20), (14, 23), (22, 21)], fill=COPPER, width=2)


def scroll(d):
    d.polygon([(6, 8), (28, 5), (26, 23), (22, 26), (4, 27)],
              fill=IVORY, outline=INK, width=2)
    d.line([(7, 25), (10, 19), (14, 18), (15, 13), (22, 11)], fill=JADE, width=2)
    d.line([(20, 17), (24, 21), (19, 22)], fill=GOLD, width=2)
    d.line([(8, 8), (5, 25)], fill=COPPER, width=4)
    d.line([(8, 8), (6, 24)], fill=GOLD, width=2)


def astrolabe(d):
    d.ellipse((5, 6, 27, 28), fill=JADE, outline=INK, width=2)
    d.ellipse((7, 7, 25, 25), outline=GOLD, width=3)
    d.line([(12, 22), (20, 10)], fill=IVORY, width=2)
    d.line([(10, 12), (22, 20)], fill=COPPER, width=2)
    d.ellipse((13, 13, 18, 18), fill=GOLD, outline=INK)
    d.rectangle((14, 3, 17, 7), fill=GOLD, outline=INK)


def arrow_icon(d, count=1):
    offsets = {1: (0,), 5: (-4, 4), 10: (-5, 0, 5)}
    for shift in offsets[count]:
        d.line([(6 + shift, 25), (23 + shift, 7)], fill=INK, width=5)
        d.line([(6 + shift, 25), (23 + shift, 7)], fill=GOLD, width=2)
        d.polygon([(23 + shift, 11), (26 + shift, 4), (19 + shift, 7)], fill=SILVER, outline=INK)
        d.polygon([(5 + shift, 27), (5 + shift, 21), (10 + shift, 20), (11 + shift, 23),
                   (9 + shift, 27)], fill=JADE, outline=INK)


def twinkle(d, x, y, r, core, edge):
    d.polygon([(x, y - r), (x + 1, y - 1), (x + r, y), (x + 1, y + 1),
               (x, y + r), (x - 1, y + 1), (x - r, y), (x - 1, y - 1)], fill=edge)
    d.point((x, y), fill=core)


ITEM = {
    'none': lambda d: None, 'bombs': seed, 'lamp': lamp, 'cloak': cloak, 'key': key,
    'heart_piece': lambda d: heart(d, piece=True),
    'heart_container': lambda d: heart(d, container=True),
    'gilt_big': lambda d: gilt(d, big=True), 'relic': relic, 'heart': heart,
    'gilt': gilt, 'bomb_pickup': seed, 'spark': lambda d: twinkle(d, 15, 15, 10, IVORY, GOLD),
    'grail': grail, 'gauntlet': gauntlet, 'bow': bow, 'hubcap': drain_cap,
    'map': scroll, 'astrolabe': astrolabe, 'sword': leaf_blade, 'shield': leaf_shield,
    'arrow1': arrow_icon, 'arrow5': lambda d: arrow_icon(d, 5), 'arrow10': lambda d: arrow_icon(d, 10),
}


def effect(d, name, frame):
    if name == 'bomb':
        seed(d, hot=frame == 2)
        return
    if name == 'puff':
        for i, (x, y) in enumerate(((5, 20), (20, 22), (16, 9), (24, 13))):
            offset = (frame - 1) * (1 if x > 15 else -1)
            radius = max(2, 5 - frame + i % 2)
            d.ellipse((x + offset - radius, y - frame - radius,
                       x + offset + radius, y - frame + radius), fill=(SILVER, STEEL, SHADE)[frame - 1])
        return
    if name == 'firefly':
        twinkle(d, 15, 15, 4 if frame == 1 else 6, IVORY, GOLD)
        return
    if name == 'flame':
        d.polygon([(9, 27), (6, 22), (9, 14), (13, 17), (13 + frame * 3, 5),
                   (19, 16), (23, 12), (26, 21), (24, 26), (18, 29)],
                  fill=CORAL, outline=RUST, width=2)
        d.polygon([(11, 24), (17, 16), (17, 22), (22, 20), (21, 26), (16, 27)], fill=GOLD)
        d.line([(14, 24), (17, 21), (18, 25)], fill=IVORY, width=2)
        return
    radius = 9 + frame if name == 'clang' else 8 + frame * 2
    if name == 'blast':
        d.polygon([(15, 15 - radius), (15 + radius - 2, 10), (15 + radius, 18),
                   (17, 15 + radius), (15 - radius + 2, 22), (15 - radius, 12)],
                  fill=CORAL if frame == 1 else None, outline=RUST, width=3)
    twinkle(d, 15, 15, radius - 2, IVORY, GOLD if name == 'clang' else CORAL)
    twinkle(d, 15, 15, radius - 6, IVORY, IVORY if frame == 1 else GOLD)
    for x, y in ((6, 5), (25, 7), (5, 24), (24, 25)):
        twinkle(d, x, y, 2 + frame, IVORY, GOLD)


def projectile(d, kind):
    fill = {'seed': VIOLET, 'spore': JADE, 'shard': CORAL}[kind]
    d.polygon([(4, 0), (6, 2), (7, 4), (6, 6), (3, 7), (1, 6), (0, 3), (2, 1)],
              fill=fill, outline=INK)
    d.line([(2, 3), (3, 2), (4, 2)], fill=IVORY)
    d.line([(2, 5), (4, 6)], fill=GOLD if kind == 'shard' else MINT)


def arrow_shot(d):
    d.line([(1, 7), (13, 7)], fill=INK, width=3)
    d.line([(1, 7), (12, 7)], fill=GOLD)
    d.polygon([(12, 4), (15, 7), (12, 10), (11, 7)], fill=SILVER, outline=INK)
    d.polygon([(0, 5), (4, 5), (6, 7), (3, 9), (0, 9), (2, 7)], fill=JADE, outline=INK)


def carried(d, kind):
    if kind == 'pot':
        d.polygon([(6, 9), (25, 9), (27, 14), (24, 26), (19, 29), (12, 29),
                   (7, 26), (4, 14)], fill=COPPER, outline=INK, width=2)
        d.ellipse((4, 5, 27, 14), fill=GOLD, outline=INK, width=2)
        d.ellipse((8, 7, 23, 11), fill=RUST)
        d.line([(7, 17), (15, 20), (23, 17)], fill=GOLD, width=3)
        return
    if kind == 'bush':
        d.polygon([(3, 25), (3, 17), (6, 13), (8, 7), (13, 9), (17, 3), (21, 9),
                   (25, 9), (28, 16), (29, 24), (24, 27), (8, 27)], fill=PINE, outline=INK, width=2)
        d.polygon([(6, 21), (9, 14), (12, 15), (17, 8), (21, 12), (24, 12), (25, 20), (15, 24)],
                  fill=JADE)
        d.line([(9, 20), (13, 17), (16, 17), (19, 12)], fill=MINT, width=2)
        return
    d.polygon([(4, 24), (3, 17), (8, 8), (20, 4), (27, 10), (29, 22), (26, 27),
               (12, 29)], fill=STEEL if kind == 'rock' else COPPER, outline=INK, width=2)
    d.polygon([(7, 17), (11, 10), (20, 7), (24, 11), (21, 17), (12, 20)],
              fill=SILVER if kind == 'rock' else GOLD)
    d.line([(8, 22), (16, 24), (20, 20), (24, 21)], fill=SHADE if kind == 'rock' else RUST, width=2)


def sink(d, frame):
    for i, ink in enumerate((INK, STEEL, MINT)):
        ry = max(3, 9 - frame + i * 2)
        rx = min(15, 5 + frame * 2 + i * 3)
        d.arc((15 - rx, 16 - ry, 15 + rx, 16 + ry), 19 + 31 * i, 315 + 31 * i, fill=ink, width=2)
    for i, (x, y) in enumerate(((10, 4), (23, 11), (9, 24), (19, 29))):
        d.point((x + (frame - 2) * (-1 if i % 2 else 1), y), fill=IVORY)


# Compact, high-contrast glyphs for both map scales.
MARKER = {
    'here': (CORAL, ('..#.#..', '.#####.', '##.#.##', '.#####.', '...#...')),
    'door': (SILVER, ('..###..', '.##.##.', '.#...#.', '.#...#.', '.#...#.')),
    'folk': (MINT, ('..###..', '..###..', '...#...', '..###..', '.#####.')),
    'quest': (GOLD, ('..###..', '...##..', '..##...', '.......', '..##...')),
    'relic': (LILAC, ('...#...', '..###..', '.#####.', '..###..', '...#...')),
    'chest': (GOLD, ('..####.', '.#####.', '.##.##.', '.#####.', '.......')),
    'heart': (PINK, ('.##.##.', '#######', '.#####.', '..###..', '...#...')),
    'boss': (PINK, ('#.....#', '#######', '##.#.##', '.#####.', '..#.#..')),
    'crack': (IVORY, ('...##..', '..##...', '...##..', '....##.', '...##..')),
    'web': (SILVER, ('#..#..#', '.#.#.#.', '#######', '.#.#.#.', '#..#..#')),
    'lock': (GOLD, ('..###..', '..#.#..', '.#####.', '.##.##.', '.#####.')),
    'chasm': (LILAC, ('##...##', '##..##.', '##...##', '.##..##', '##...##')),
    'thorn': (MINT, ('#.....#', '.#.#.#.', '..###..', '.#.#.#.', '#..#..#')),
}


def marker(d, name):
    ink, rows = MARKER[name]
    for y, row in enumerate(rows, start=1):
        for x, ch in enumerate(row):
            if ch == '#':
                d.point((x + 1, y + 1), fill=INK)
    for y, row in enumerate(rows, start=1):
        for x, ch in enumerate(row):
            if ch == '#':
                d.point((x, y), fill=ink)


def cursor_cell(d):
    for x, y, dx, dy in ((1, 1, 1, 1), (30, 1, -1, 1), (1, 30, 1, -1), (30, 30, -1, -1)):
        arm = [(x, y + 6 * dy), (x, y), (x + 6 * dx, y)]
        d.line(arm, fill=INK, width=3)
        d.line(arm, fill=IVORY, width=1)


def frames(names, size):
    return {name: render(size, ITEM[name]) for name in names.split()}


def turn(rows, quarter_turns):
    for _ in range(quarter_turns):
        rows = [''.join(row) for row in zip(*rows[::-1])]
    return rows


def shield_edge(d):
    d.polygon([(19, 5), (23, 8), (24, 17), (20, 25), (15, 29), (13, 26),
               (17, 20), (18, 11), (16, 6)], fill=JADE, outline=INK, width=2)
    d.line([(21, 9), (21, 17), (17, 25)], fill=GOLD, width=2)


def marker_frame(name, size):
    dots = render(8, lambda d: marker(d, name), master=8)
    if size == 8:
        return dots
    doubled = [''.join(ink * 2 for ink in row) for row in dots]
    return [row for row in doubled for _ in range(2)]


ARROW_E = render(16, arrow_shot, master=16)
FRAMES = {
    'sword': {name: render(16, leaf_blade, angle=angle)
              for name, angle in (('blade_s', -135), ('blade_e', -45), ('blade_se', -90))},
    'shield': {'front': render(16, leaf_shield), 'side': render(16, shield_edge),
               'back': render(16, lambda d: leaf_shield(d, 'back'))},
    'items': frames('none bombs lamp cloak key heart_piece heart_container gilt_big relic heart '
                    'gilt bomb_pickup spark grail gauntlet bow arrow1 arrow5 arrow10 hubcap', 16),
    'pick32': frames('heart gilt bomb_pickup gilt_big key relic grail arrow1 arrow5 arrow10', 32),
    'icon32': frames('none bombs lamp cloak key heart_piece heart_container gilt_big relic gauntlet '
                     'bow hubcap map astrolabe sword shield', 32),
    'fx': {'%s%d' % (name, frame): render(16, lambda d: effect(d, name, frame))
           for name, count in (('puff', 3), ('blast', 3), ('flame', 2), ('bomb', 2), ('firefly', 2))
           for frame in range(1, count + 1)},
    'proj': {name: render(8, lambda d: projectile(d, name), master=8)
             for name in ('seed', 'spore', 'shard')},
    'lift': {name: render(16, lambda d: carried(d, name)) for name in ('bush', 'rock', 'boulder', 'pot')},
    'arrow': {'e': ARROW_E, 's': turn(ARROW_E, 1), 'n': turn(ARROW_E, 3)},
    'mouth': {'m%d' % frame: render(32, lambda d: sink(d, frame)) for frame in range(1, 4)},
    'marks': {name: marker_frame(name, 16) for name in MARKER},
    'dots': {name: marker_frame(name, 8) for name in MARKER if name != 'heart'},
    'cursor': {'cell': render(32, cursor_cell)},
}
FRAMES['fx']['clang'] = render(16, lambda d: effect(d, 'clang', 1))
