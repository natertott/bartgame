"""Production bestiary poses authored at their native gameplay size."""
from PIL import Image, ImageDraw

from enemy_studies_heavy import _state, path
from enemy_studies_soft import _nozzle


def canvas(size=(16, 16)):
    image = Image.new('P', size)
    return image, ImageDraw.Draw(image)


def toad(name):
    image, draw = canvas()
    face = name[5]
    first = name.endswith('1')
    for side, x in enumerate((4, 11)):
        planted = first == (side == 0)
        end_x = x + (-2 if x < 8 else 2) if planted else x
        end_y = 15 if planted else 13
        path(draw, [(x, 11), (end_x, end_y - 1), (end_x + 1, end_y)], 5)

    if face == 'e':
        draw.polygon([(1, 9), (3, 6), (7, 5), (9, 2), (12, 2), (14, 4),
                      (14, 7), (15, 9), (14, 12), (11, 14), (5, 14), (2, 12)],
                     fill=10, outline=1)
        draw.polygon([(3, 8), (8, 6), (9, 4), (12, 3), (13, 4), (13, 8),
                      (14, 9), (11, 10), (7, 9), (4, 11)], fill=11)
        draw.line([(4, 8), (8, 7), (10, 4), (12, 4)], fill=12)
        draw.line([(5, 11), (9, 12), (13, 11)], fill=9)
        draw.line((6, 13, 10, 13), fill=6)
        draw.rectangle((11, 5, 12, 7), fill=1)
        draw.point((11, 5), fill=15)
    elif face == 'n':
        draw.polygon([(1, 10), (2, 6), (4, 3), (6, 3), (7, 5), (10, 5), (11, 3),
                      (13, 4), (14, 8), (14, 12), (11, 14), (4, 14), (2, 12)],
                     fill=10, outline=1)
        draw.polygon([(3, 9), (4, 5), (6, 5), (8, 6), (11, 5), (13, 7),
                      (12, 10), (9, 11), (5, 10)], fill=11)
        draw.line([(4, 7), (6, 6), (8, 7), (10, 6)], fill=12)
        draw.line([(5, 13), (8, 12), (11, 13)], fill=9)
        draw.line((7, 9, 9, 9), fill=10)
    else:
        draw.polygon([(1, 10), (2, 6), (3, 3), (6, 3), (7, 5), (9, 5), (10, 3),
                      (13, 3), (14, 7), (15, 10), (13, 13), (10, 14), (5, 14), (2, 12)],
                     fill=10, outline=1)
        draw.polygon([(3, 8), (4, 4), (6, 4), (7, 6), (10, 6), (11, 4), (13, 5),
                      (13, 9), (11, 10), (5, 10)], fill=11)
        draw.line([(3, 8), (5, 7), (10, 7), (12, 8)], fill=12)
        draw.line([(3, 10), (6, 11), (10, 11), (13, 10)], fill=1)
        draw.line((5, 12, 11, 12), fill=6)
        for x in (4, 11):
            draw.rectangle((x, 5, x + 1, 6), fill=1)
            draw.point((x, 5), fill=15)
    return image


def moth(name):
    image, draw = canvas()
    if name == 'rest':
        edge = [(7, 6), (3, 3), (3, 8), (4, 12), (7, 15)]
        plane = [(6, 7), (4, 5), (4, 9), (6, 13), (7, 11)]
        quill = [(5, 7), (5, 9), (6, 11)]
    elif name == 'fly1':
        edge = [(7, 8), (4, 2), (1, 1), (1, 5), (0, 5), (1, 9), (4, 12), (7, 12)]
        plane = [(6, 8), (4, 4), (2, 2), (2, 7), (1, 7), (3, 10), (6, 11)]
        quill = [(3, 4), (3, 7), (5, 9)]
    else:
        edge = [(7, 7), (3, 6), (0, 9), (1, 13), (2, 11), (3, 15), (6, 13), (8, 10)]
        plane = [(6, 8), (3, 7), (1, 9), (1, 11), (3, 10), (4, 13), (6, 11)]
        quill = [(5, 9), (4, 10), (4, 12)]
    draw.polygon(edge, fill=10, outline=1)
    draw.polygon(plane, fill=12)
    draw.line(quill, fill=15)
    draw.polygon([(15 - x, y) for x, y in edge], fill=9, outline=1)
    draw.polygon([(15 - x, y) for x, y in plane], fill=11)
    draw.line([(15 - x, y) for x, y in quill], fill=12)
    draw.line([(6, 6), (5, 4), (4, 4)], fill=1)
    draw.line([(9, 6), (10, 4), (11, 4)], fill=1)
    draw.polygon([(6, 5), (9, 5), (11, 8), (10, 11), (8, 14), (6, 12), (4, 8)],
                 fill=3, outline=1)
    draw.polygon([(6, 8), (9, 8), (9, 10), (8, 12), (6, 10)], fill=5)
    draw.point((6, 7), fill=15)
    draw.point((9, 7), fill=15)
    return image


def pear(name):
    image, draw = canvas()
    if name == 'squash':
        outline = [(5, 7), (10, 7), (11, 9), (14, 10), (15, 12), (14, 14),
                   (11, 15), (3, 15), (0, 13), (1, 11), (4, 9)]
        flank = [(5, 8), (10, 8), (10, 10), (13, 11), (12, 13), (7, 14), (2, 13), (2, 12)]
        light = [(3, 12), (6, 10), (8, 9)]
        stem = [(7, 8), (7, 6), (8, 5), (10, 5)]
        eyes = ((5, 12), (10, 12))
    elif name == 'jump':
        outline = [(6, 3), (9, 3), (10, 6), (12, 8), (13, 11), (12, 14), (10, 15),
                   (5, 15), (3, 14), (2, 11), (3, 8), (5, 6)]
        flank = [(6, 4), (8, 4), (9, 7), (11, 9), (11, 12), (9, 14), (5, 13), (4, 11), (5, 8)]
        light = [(5, 10), (5, 8), (7, 6), (8, 6)]
        stem = [(7, 4), (7, 2), (8, 1), (10, 1)]
        eyes = ((5, 11), (10, 10))
    else:
        outline = [(6, 4), (9, 4), (10, 7), (13, 9), (14, 12), (13, 14),
                   (11, 15), (4, 15), (2, 14), (1, 12), (2, 10), (5, 7)]
        flank = [(6, 5), (8, 5), (9, 8), (12, 10), (12, 12), (10, 14),
                 (6, 14), (3, 13), (3, 11), (5, 9)]
        light = [(4, 11), (6, 9), (7, 7), (8, 7)]
        stem = [(7, 5), (7, 3), (8, 2), (10, 2)]
        eyes = ((5, 11), (10, 11))
    path(draw, stem, 10)
    draw.polygon(outline, fill=13, outline=1)
    draw.polygon(flank, fill=14)
    draw.line(light, fill=7)
    for eye in eyes:
        draw.point(eye, fill=1)
    draw.line((7, 13 if name != 'squash' else 14, 8, 13 if name != 'squash' else 14), fill=3)
    return image


def bellflower(name):
    image, draw = canvas()
    action, face = name.split('_')
    # Rooted stem and two alternate toes. The release mouth is at the
    # existing north, east or south projectile anchor.
    path(draw, [(7, 9), (7, 12), (4 if action == 'walk' else 3, 15)], 10)
    path(draw, [(8, 10), (9, 12), (12 if action == 'walk' else 11, 14)], 9)
    y = 4 if face == 'n' else 3 if action == 'spit' else 2
    if action == 'charge':
        edge = [(6, y), (9, y), (11, y + 3), (11, y + 7), (9, y + 10),
                (5, y + 10), (3, y + 7), (3, y + 4)]
        plane = [(6, y + 1), (8, y + 1), (10, y + 4), (10, y + 6),
                 (8, y + 8), (5, y + 8), (4, y + 6), (4, y + 4)]
    else:
        edge = [(6, y + 1), (8, y - 1), (10, y + 1), (12, y), (12, y + 3),
                (14, y + 5), (12, y + 7), (11, y + 9), (8, y + 10),
                (5, y + 9), (3, y + 10), (3, y + 7), (1, y + 5), (3, y + 2)]
        plane = [(4, y + 3), (5, y + 2), (8, y + 1), (9, y + 2), (11, y + 1),
                 (11, y + 4), (12, y + 5), (10, y + 8), (6, y + 8), (4, y + 7), (3, y + 5)]
    draw.polygon(edge, fill=12, outline=1)
    draw.polygon(plane, fill=13)
    draw.line([(4, y + 5), (5, y + 3), (7, y + 2), (8, y + 2)], fill=14, width=2)
    if face == 's':
        draw.line((5, 8, 6, 8), fill=1)
        draw.line((9, 8, 10, 8), fill=1)
    elif face == 'e':
        draw.line((9, 8, 10, 8), fill=1)
        draw.point((10, 8), fill=15)
    _nozzle(draw, face, action, 14, True)
    return image


def seed():
    image, draw = canvas((8, 8))
    draw.polygon([(3, 1), (5, 1), (6, 2), (6, 4), (4, 6), (1, 6), (2, 4), (2, 2)],
                 fill=6, outline=1)
    draw.line([(3, 3), (4, 2), (5, 2)], fill=11)
    draw.point((3, 4), fill=10)
    return image


def confessor(name):
    image, draw = canvas((16, 32))
    face, step, action = _state(name)
    lean = -1 if action in ('windup', 'hurt') else 1 if action == 'strike' else 0
    if face == 'n':
        lean = -lean
    squat = int(action in ('recover', 'hurt'))
    y = int(step > 0) + squat
    cx = 8 + lean
    left = (3 if step >= 0 else 1, 31 if step <= 0 else 29)
    right = (13 if step <= 0 else 15, 31 if step >= 0 else 29)
    path(draw, [(cx - 3, 23 + squat), (5 - lean, 27), left], 5, 2)
    path(draw, [(cx + 2, 23 + squat), (11 + lean, 27), right], 4, 2)
    path(draw, [(cx - 3, 15 + y), (cx - 5, 18 + y), (3 if face == 'e' else 1, 19 + squat)], 5, 2)

    # The folded wings form a cape. Keep the bulk in two material planes
    # so the antennae and pale collar remain the identity at the native size.
    left_fold = [(cx, 13 + y), (cx - 4, 10 + y), (cx - 6, 12 + y),
                 (max(0, cx - 8), 23 + y), (cx - 5, 22 + y), (cx - 4, 26 + y),
                 (cx - 1, 24 + y), (cx + 1, 19 + y)]
    right_fold = [(cx, 13 + y), (cx + 4, 10 + y), (min(15, cx + 7), 14 + y),
                  (min(15, cx + 6), 23 + y), (cx + 4, 22 + y), (cx + 2, 26 + y), (cx, 23 + y)]
    draw.polygon(left_fold, fill=6, outline=1)
    draw.polygon(right_fold, fill=5, outline=1)
    draw.polygon([(cx - 6, 16 + y), (cx - 4, 12 + y), (cx - 2, 14 + y), (cx - 1, 18 + y),
                  (cx - 3, 23 + y), (cx - 4, 20 + y), (cx - 6, 21 + y)], fill=7)
    draw.line([(cx - 5, 16 + y), (cx - 4, 14 + y), (cx - 3, 16 + y)], fill=8)
    draw.line([(cx + 3, 15 + y), (cx + 5, 16 + y), (cx + 4, 20 + y)], fill=6, width=2)
    if face == 'n':
        draw.line([(cx, 14 + y), (cx - 1, 18 + y), (cx, 23 + y)], fill=3, width=2)

    head = cx + int(face == 'e')
    path(draw, [(head - 2, 7 + y), (head - 4, 4 + y), (head - 5, 4 + y)], 7)
    path(draw, [(head + 2, 7 + y), (head + 4, 4 + y), (head + 5, 4 + y)], 6)
    draw.ellipse((head - 4, 5 + y, head + 3, 14 + y), fill=4, outline=1)
    draw.polygon([(head - 3,8+y),(head - 1,6+y),(head + 1,6+y),
                  (head + 1,8+y),(head - 1,9+y),(head - 3,11+y)],fill=6)
    draw.line([(head - 2, 8 + y), (head - 1, 7 + y), (head, 7 + y)], fill=7)
    if face != 'n':
        for x in ((head + 2,) if face == 'e' else (head - 2, head + 1)):
            draw.line((x, 9 + y, x, 10 + y), fill=15)
        draw.polygon([(head - 4, 12 + y), (head - 2, 11 + y), (head, 13 + y),
                      (head + 2, 11 + y), (head + 4, 13 + y), (head + 2, 16 + y),
                      (head - 2, 16 + y)], fill=8, outline=1)
        draw.line([(head - 2, 13 + y), (head, 14 + y), (head + 2, 13 + y)], fill=15)

    hand = {'n': (13, 15), 'e': (15, 16), 's': (12, 19)}[face]
    elbow = (min(14, cx + 4), (12 if action == 'windup' else 17) + y)
    path(draw, [(min(12, cx + 2), 14 + y), elbow, hand], 6, 2)
    draw.point(hand, fill=8)
    if action == 'hurt':
        draw.line([(cx - 5, 16 + y), (cx - 4, 14 + y), (cx - 3, 16 + y)], fill=15)
    return image


def frame(family, name):
    if family == 'proj':
        return seed()
    painter = {'beetle': toad, 'bat': moth, 'spitter': bellflower,
               'slime': pear, 'knight': confessor}[family]
    return painter(name)
