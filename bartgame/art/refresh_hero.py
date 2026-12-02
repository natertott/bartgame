"""Bloom's native 4bpp animation sheet.

The flowers, coat and equipment are drawn as filled pixel clusters. The
feet sit near (32, 31) in the 64×32 sprite, leaving room for all three
directions of the sword swing. Carry frames show the hands and let the
runtime draw the actual object over them.
"""

from PIL import Image, ImageDraw


PALETTES = {'hero': [
    '#000000', '#27304a', '#ad4d55', '#e97753', '#f6a654', '#ffd37e',
    '#fff1ce', '#eab487', '#20565d', '#328776', '#74bc86', '#8e594b',
    '#c28b64', '#87d6d0', '#e7f5e4', '#da963e',
]}

INK, RUSSET, CORAL, APRICOT, PEACH, IVORY, SHADE = range(1, 8)
DEEP, JADE, LEAF, BOOT, LEATHER, WATER, STEEL, GOLD = range(8, 16)


def canvas(size=(64, 32)):
    image = Image.new('L', size)
    return image, ImageDraw.Draw(image)


def place(image, layer, x, y):
    image.paste(layer, (x, y), layer.point([0] + [255] * 255))


def crown(facing, distress):
    """The first petal leans into the light, with small leaves underneath."""
    image, d = canvas((23, 20))
    if facing == 'e':
        d.polygon([(2, 12), (0, 13), (2, 16), (7, 16), (8, 18), (12, 17),
                   (14, 14), (11, 10)], fill=DEEP, outline=INK)
        d.line([(2, 14), (6, 13), (8, 14)], fill=LEAF)
        d.polygon([(2, 11), (5, 9), (2, 7), (6, 6), (4, 1), (8, 2),
                   (12, 5), (13, 1), (16, 4), (17, 7), (20, 4), (20, 8),
                   (21, 12), (19, 16), (15, 18), (10, 17), (7, 15),
                   (5, 15), (4, 13)], fill=RUSSET, outline=INK)
        d.polygon([(3, 11), (7, 9), (5, 8), (9, 8), (6, 3), (9, 4),
                   (13, 8), (14, 3), (16, 5), (16, 9), (19, 6), (19, 10),
                   (14, 15), (7, 14)], fill=CORAL)
        d.line([(7, 4), (9, 5), (11, 7)], fill=APRICOT, width=2)
        d.line([(13, 7), (14, 4), (15, 6)], fill=PEACH)
        d.polygon([(13, 9), (16, 8), (19, 9), (20, 11), (22, 12), (20, 13),
                   (20, 15), (17, 17), (13, 16), (11, 14), (11, 12)],
                  fill=SHADE, outline=RUSSET)
        d.polygon([(13, 10), (16, 9), (19, 10), (19, 12), (20, 13), (18, 15),
                   (15, 15), (12, 13)], fill=IVORY)
        if distress:
            d.line([(16, 11), (17, 12), (16, 13)], fill=INK)
            d.point((19, 14), fill=INK)
        else:
            d.line([(17, 10), (17, 12)], fill=INK)
            d.point((17, 10), fill=BOOT)
            d.point((19, 14), fill=BOOT)
        d.point((15, 14), fill=CORAL)
        d.point((12, 13), fill=GOLD)
        return image

    d.polygon([(1, 11), (3, 10), (6, 10), (3, 7), (7, 7), (4, 1), (7, 1),
               (10, 3), (12, 6), (13, 1), (15, 2), (17, 6), (21, 4), (21, 8),
               (19, 10), (22, 11), (21, 14), (18, 16), (15, 16), (13, 18),
               (8, 18), (5, 16), (3, 16), (0, 14)], fill=RUSSET, outline=INK)
    d.polygon([(2, 12), (6, 11), (9, 12), (6, 8), (10, 9), (6, 2), (8, 3),
               (12, 7), (13, 9), (14, 3), (16, 5), (16, 9), (20, 5), (20, 7),
               (17, 11), (21, 12), (20, 14), (16, 15), (13, 17), (8, 17),
               (5, 15), (2, 15), (1, 13)], fill=CORAL)
    d.polygon([(6, 2), (8, 3), (11, 6), (11, 8), (9, 7)], fill=APRICOT)
    d.line([(7, 3), (9, 5)], fill=PEACH)
    d.polygon([(14, 3), (16, 5), (15, 8), (13, 9)], fill=APRICOT)
    d.point((14, 4), fill=PEACH)
    d.line([(18, 7), (19, 6), (20, 6)], fill=APRICOT)
    d.line([(2, 13), (5, 12), (7, 13)], fill=APRICOT)
    d.line([(18, 12), (20, 12)], fill=APRICOT)
    if facing == 'n':
        d.polygon([(5, 14), (7, 11), (10, 12), (11, 9), (14, 11), (17, 10),
                   (18, 14), (16, 17), (12, 19), (8, 18)], fill=DEEP, outline=INK)
        d.polygon([(7, 14), (8, 12), (10, 14), (11, 11), (13, 13), (17, 12),
                   (16, 15), (12, 17), (9, 16)], fill=JADE)
        d.line([(8, 13), (10, 15), (12, 16), (14, 14), (16, 13)], fill=LEAF)
        d.point((11, 12), fill=LEAF)
        return image

    d.polygon([(6, 13), (7, 11), (9, 9), (13, 8), (16, 10), (17, 12), (17, 15),
               (15, 17), (12, 18), (8, 17), (6, 15)], fill=SHADE, outline=RUSSET)
    d.polygon([(7, 13), (9, 11), (12, 9), (14, 9), (16, 11), (16, 14),
               (14, 16), (11, 17), (8, 16), (7, 15)], fill=IVORY)
    if distress:
        d.line([(8, 12), (10, 13), (8, 14)], fill=INK)
        d.line([(15, 12), (13, 13), (15, 14)], fill=INK)
        d.line([(11, 15), (12, 15), (12, 16)], fill=INK)
    else:
        for x in (9, 14):
            d.line([(x, 11), (x, 13)], fill=INK)
            d.point((x, 11), fill=BOOT)
        d.line([(11, 15), (12, 15)], fill=BOOT)
    d.point((8, 14), fill=CORAL)
    d.point((15, 14), fill=CORAL)
    return image


HEADS = {(facing, distress): crown(facing, distress)
         for facing in ('s', 'n', 'e') for distress in (False, True)}


def boot(d, x, y, length):
    d.polygon([(x, y - 4), (x + 3, y - 4), (x + 3, y - 2),
               (x + length - 1, y - 2), (x + length - 1, y), (x, y)],
              fill=BOOT, outline=INK)
    d.line([(x + 1, y - 3), (x + 2, y - 2)], fill=LEATHER)
    d.point((x + length - 2, y - 1), fill=LEATHER)


def sleeve(d, shoulder, elbow, hand):
    d.line([shoulder, elbow, hand], fill=INK, width=5)
    d.line([shoulder, elbow, hand], fill=JADE, width=3)
    d.point(elbow, fill=LEAF)
    x, y = hand
    d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=SHADE, outline=INK)
    d.point((x, y), fill=IVORY)


def blade(d, handle, tip):
    """A gold-knuckled blade with a broad ivory-steel edge."""
    x, y = handle
    tx, ty = tip
    dx, dy = tx - x, ty - y
    side = (-1 if dy > 0 else 1, 1 if dx > 0 else -1)
    if abs(dy) > 2 * abs(dx):
        side = (side[0], 0)
    if abs(dx) > 2 * abs(dy):
        side = (0, side[1])
    nx, ny = side
    base = (x + dx // 4, y + dy // 4)
    mid = (x + dx * 3 // 4, y + dy * 3 // 4)
    bx, by = base
    mx, my = mid
    d.polygon([(bx - nx, by - ny), (mx - nx, my - ny), tip,
               (mx + nx * 2, my + ny * 2), (bx + nx, by + ny)],
              fill=WATER, outline=INK)
    d.line([base, (mx + nx, my + ny), (tx - (1 if dx > 0 else -1), ty)], fill=STEEL)
    d.line([handle, base], fill=BOOT, width=3)
    d.line([(bx - 2 * nx, by - 2 * ny), (bx + 2 * nx, by + 2 * ny)], fill=INK, width=3)
    d.line([(bx - nx, by - ny), (bx + nx, by + ny)], fill=PEACH, width=2)
    d.point(handle, fill=GOLD)


def shield(d, facing):
    """A curled leaf kite, with its stem held in the lower hand."""
    if facing == 's':
        d.polygon([(38, 15), (43, 16), (47, 20), (47, 24), (43, 29), (38, 31),
                   (34, 27), (33, 22), (35, 17)], fill=DEEP, outline=INK)
        d.polygon([(38, 16), (42, 17), (44, 20), (44, 24), (40, 28), (37, 29),
                   (35, 25), (35, 21)], fill=JADE)
        d.line([(41, 18), (40, 20), (39, 24), (38, 28)], fill=LEAF)
        d.line([(36, 22), (39, 24), (43, 22)], fill=LEAF)
        d.polygon([(40, 19), (42, 22), (39, 24), (38, 22)], fill=GOLD)
        d.point((40, 21), fill=PEACH)
    elif facing == 'e':
        d.polygon([(42, 13), (45, 16), (47, 21), (46, 26), (42, 31), (39, 27),
                   (39, 21), (40, 16)], fill=JADE, outline=INK)
        d.line([(43, 16), (44, 19), (44, 24), (42, 28)], fill=LEAF)
        d.line([(41, 21), (42, 23), (41, 25)], fill=GOLD)
    else:
        d.polygon([(18, 11), (23, 12), (26, 16), (25, 21), (21, 25),
                   (18, 22), (17, 17)], fill=JADE, outline=INK)
        d.line([(19, 13), (21, 16), (20, 21)], fill=LEAF)
        d.point((20, 17), fill=PEACH)


# Elbows and hands for the three beats of each swing. Their arcs are
# relative to the same foot origin as the runtime's sword hit box.
SWINGS = {
    's': [((39, 18), (42, 15), (52, 5)), ((38, 23), (36, 27), (24, 31)),
          ((29, 24), (25, 22), (13, 17))],
    'n': [((27, 21), (24, 20), (12, 14)), ((28, 17), (27, 14), (22, 1)),
          ((36, 17), (38, 14), (50, 9))],
    'e': [((35, 18), (35, 16), (30, 5)), ((39, 21), (42, 22), (53, 22)),
          ((41, 22), (43, 24), (51, 30))],
}


def person(facing, step=0, motion='stand', swing=0):
    image, d = canvas()
    east = facing == 'e'
    north = facing == 'n'
    leap = motion == 'jump'
    hurt = motion == 'hurt'
    attack = motion == 'attack'
    raise_item = motion == 'item'
    cx = 32 + (1 if attack and swing == 1 and east else 0)
    dy = {'duck': 3, 'recover': 1, 'jump': -2}.get(motion, -int(bool(step)))
    head_x = cx - (12 if east else 11)
    head_y = dy + (2 if raise_item else 3)

    if motion == 'guard' and north:
        shield(d, facing)

    if east:
        boot(d, cx - 5 + 2 * step, 29 - int(step > 0 or leap), 5)
        boot(d, cx + 1 - 2 * step, 30 - int(step < 0 or leap), 6)
        d.polygon([(cx - 7, 18 + dy), (cx - 12, 25), (cx - 11, 27),
                   (cx - 4, 25), (cx - 1, 23)], fill=DEEP, outline=INK)
        d.line([(cx - 11, 25), (cx - 7, 23), (cx - 5, 20 + dy)], fill=LEAF)
    else:
        boot(d, cx - 6, 30 - (2 if step > 0 else 1 if leap else 0), 5)
        boot(d, cx + 1, 30 - (2 if step < 0 else 1 if leap else 0), 5)

    if motion == 'carry':
        hands = ((24, 16), (39, 16)) if north else ((28, 17), (46, 18)) if east else ((28, 17), (44, 16))
    elif raise_item or hurt:
        hands = ((23, 9), (40, 9)) if raise_item else ((23, 16), (41, 15))
    elif leap:
        hands = ((22, 20), (40, 18))
    else:
        hands = ((cx - 8, 23 - step), (cx + 7, 23 + step))
    if attack:
        elbow, hand, tip = SWINGS[facing][swing]
    else:
        elbow, hand = ((cx + 6, 20 + dy), hands[1])

    left_shoulder = (cx - 4, 18 + dy)
    right_shoulder = (cx + 4, 18 + dy)
    sleeve(d, left_shoulder, (cx - 7, 20 + dy), hands[0])
    if attack and north:
        blade(d, hand, tip)
        sleeve(d, right_shoulder if swing == 2 else left_shoulder, elbow, hand)

    d.polygon([(cx - 5, 16 + dy), (cx + 5, 16 + dy), (cx + 6, 21 + dy),
               (cx + 7, 26), (cx + 3, 28), (cx, 26), (cx - 3, 28),
               (cx - 7, 26), (cx - 6, 21 + dy)], fill=DEEP, outline=INK)
    d.polygon([(cx - 4, 17 + dy), (cx + 3, 17 + dy), (cx + 4, 22 + dy),
               (cx + 2, 26), (cx, 24), (cx - 3, 27), (cx - 6, 25)], fill=JADE)
    d.line([(cx - 3, 21 + dy), (cx - 4, 24), (cx - 5, 25)], fill=LEAF)
    d.line([(cx + 4, 23 + dy), (cx + 4, 25), (cx + 5, 26)], fill=JADE)
    if north:
        d.line([(cx - 5, 18 + dy), (cx + 1, 20 + dy), (cx + 5, 19 + dy)], fill=GOLD, width=2)
        d.line([(cx + 1, 21 + dy), (cx, 23 + dy), (cx - 1, 24 + dy)], fill=LEAF)
        d.point((cx + 1, 20 + dy), fill=PEACH)
    else:
        d.polygon([(cx - 5, 17 + dy), (cx + 5, 17 + dy), (cx + 3, 20 + dy),
                   (cx - 1, 21 + dy), (cx - 4, 24 + dy), (cx - 4, 21 + dy)], fill=GOLD)
        d.line([(cx - 5, 17 + dy), (cx - 2, 19 + dy), (cx + 4, 18 + dy)], fill=PEACH)
        d.line([(cx - 2, 23 + dy), (cx + 4, 23 + dy)], fill=INK)
        d.point((cx + 1, 23 + dy), fill=PEACH)

    place(image, HEADS[facing, hurt], head_x, head_y)
    if not (attack and north):
        if attack:
            blade(d, hand, tip)
        sleeve(d, right_shoulder, elbow, hand)
    if raise_item:
        sleeve(d, left_shoulder, (23, 14), hands[0])
    if motion == 'guard' and not north:
        shield(d, facing)
    return image


def swing_mark(image, facing, phase):
    d = ImageDraw.Draw(image)
    # The wide stroke appears only on contact. Broken pixels stay away
    # from the hero's outline and show the motion on bright and dark tiles.
    if phase == 1:
        traces = {
            's': [(46, 23), (42, 27), (37, 29), (29, 30), (25, 29)],
            'n': [(18, 14), (19, 9), (24, 4), (30, 2), (35, 2)],
            'e': [(50, 13), (54, 17), (55, 21), (53, 25), (49, 28)],
        }
        points = traces[facing]
        d.line(points, fill=GOLD, width=3)
        d.line(points, fill=PEACH, width=2)
        d.line(points[1:4], fill=IVORY)
    elif phase == 2:
        flecks = {'s': [(13, 22), (17, 23)], 'n': [(47, 6), (51, 6)],
                  'e': [(52, 29), (55, 27)]}
        d.point(flecks[facing], fill=GOLD)
    return image


def tumble(turn):
    image, d = canvas()
    orb, grain = canvas((19, 19))
    grain.polygon([(0, 8), (2, 3), (6, 1), (10, 0), (15, 2), (18, 6), (18, 11),
                   (16, 15), (11, 18), (6, 17), (2, 14)], fill=DEEP, outline=INK)
    grain.polygon([(1, 8), (3, 4), (7, 2), (10, 1), (15, 3), (16, 6),
                   (12, 7), (8, 11), (4, 13), (2, 12)], fill=LEAF)
    grain.polygon([(3, 10), (6, 7), (10, 6), (14, 4), (15, 6), (12, 9),
                   (9, 13), (6, 15), (3, 13)], fill=JADE)
    grain.polygon([(11, 8), (14, 7), (17, 7), (17, 11), (15, 15), (11, 17),
                   (7, 15), (9, 13)], fill=RUSSET, outline=INK)
    grain.polygon([(12, 9), (15, 8), (16, 10), (14, 14), (12, 15), (9, 15),
                   (11, 13)], fill=CORAL)
    grain.line([(13, 9), (15, 9), (15, 11)], fill=APRICOT)
    grain.rectangle((12, 11, 14, 13), fill=IVORY)
    grain.point((14, 12), fill=INK)
    d.line([(20, 24), (23, 24), (25, 22)], fill=APRICOT)
    d.line([(17, 27), (19, 27)], fill=LEAF)
    d.point((22, 28), fill=LEAF)
    place(image, orb.rotate(-90 * turn), 22 + (turn & 1), 11)
    return image


def drown(phase):
    image, d = canvas()
    left, right = 19 + phase, 45 - phase
    d.ellipse((left, 23, right, 31), fill=DEEP, outline=INK)
    d.arc((left + 1, 23, right - 1, 30), 0, 190, fill=WATER)
    head = HEADS['s', True]
    height = 15 - 5 * phase
    place(image, head.crop((0, 0, head.width, height)), 21, 27 - height)
    d.line([(left + 2, 26), (left + 5, 26), (left + 8, 28), (right - 5, 28),
            (right - 2, 26)], fill=WATER)
    d.line([(left + 8, 29), (right - 8, 29)], fill=IVORY)
    d.point([(left + 2, 21 - phase), (right - 1, 19 + phase), (left - 1, 24)], fill=WATER)
    return image


def fall(phase):
    image, d = canvas()
    curled = person('s', motion='hurt').crop((20, 2, 44, 31))
    curled = curled.rotate((22, -100, -168)[phase], resample=Image.Resampling.NEAREST, expand=True)
    curled.thumbnail(((25, 28), (17, 19), (9, 11))[phase], Image.Resampling.NEAREST)
    place(image, curled, (64 - curled.width) // 2, 31 - curled.height)
    for x, y in ((24, 12), (40, 16), (23, 22), (42, 25)):
        d.point((x, y + 2 * phase), fill=GOLD if phase < 2 else CORAL)
    return image


def art_rows(image):
    pixels = image.tobytes()
    legend = '.123456789abcdef'
    return [''.join(legend[pixel] for pixel in pixels[start:start + image.width])
            for start in range(0, len(pixels), image.width)]


FRAMES = {}
for facing in ('s', 'n', 'e'):
    FRAMES[f'idle_{facing}'] = art_rows(person(facing))
    for number, step in enumerate((-1, 1), 1):
        FRAMES[f'walk_{facing}{number}'] = art_rows(person(facing, step))
        FRAMES[f'carry_{facing}{number}'] = art_rows(person(facing, step, 'carry'))
    for motion in ('carry', 'hurt', 'jump', 'guard'):
        FRAMES[f'{motion}_{facing}'] = art_rows(person(facing, motion=motion))
    for phase, suffix in enumerate(('1', '', '3')):
        FRAMES[f'atk_{facing}{suffix}'] = art_rows(swing_mark(person(facing, motion='attack', swing=phase), facing, phase))

FRAMES['itemget'] = art_rows(person('s', motion='item'))
FRAMES['roll_1'] = art_rows(person('e', motion='duck'))
for turn in range(4):
    FRAMES[f'roll_{turn + 2}'] = art_rows(tumble(turn))
FRAMES['roll_6'] = art_rows(person('s', motion='duck'))
FRAMES['roll_7'] = art_rows(person('s', motion='recover'))
for phase in range(3):
    FRAMES[f'fall_{phase + 1}'] = art_rows(fall(phase))
    FRAMES[f'drown_{phase + 1}'] = art_rows(drown(phase))
