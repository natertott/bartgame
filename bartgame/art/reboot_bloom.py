"""The five-petalled Bloom, drawn in native pixels on a 32 × 32 OBJ.

Drawings are indexed hex with a dot for air. A dark plum silhouette
separates Bloom from the ground; wine separates planes within the flower.
Everything is placed relative to the same point between the feet (16,32).
"""
from PIL import Image, ImageDraw


# Preserve index 1 for the canopy's covered-outline filter, 8–10 for
# leaves and 11–12 for roots. The trading portrait shares these ink roles.
PALETTE = (
    '#000000', '#181820', '#982038', '#D82040',  # clear, plum, wine, crimson
    '#F85830', '#F89840', '#F8C868', '#F8F0B8',  # vermilion to cream
    '#104038', '#208848', '#80C838', '#683028',  # spruce to leaf, bark
    '#C06830', '#C8F050', '#90C8E8', '#F8F8F8',  # hide, lime, sky, light
)


def tile(source):
    rows = source.split()
    assert all(len(row) == len(rows[0]) for row in rows), rows
    img = Image.new('P', (len(rows[0]), len(rows)))
    img.putdata([int(ink, 16) if ink != '.' else 0 for row in rows for ink in row])
    return img


def flip(img):
    return img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)


def stamp(img, part, x, y):
    mask = Image.frombytes('L', part.size, part.tobytes()).point(lambda i: 255 if i else 0)
    img.paste(part, (x, y), mask)


def canvas(*layers):
    img = Image.new('P', (32, 32))
    for part, x, y in layers:
        stamp(img, part, 16 + x, y)
    return img


FRONT = tile("""
........1111........
.......134431.......
.......145541.......
......13555431......
.111112455554211111.
13444334555433443331
14555442222224454331
14655426777762445431
.134426f177f1624431.
..1326711771176231..
.134267117711762431.
14552671177117625431
14442656777765624431
13343267277276244331
.133322673376223331.
..1111526666251111..
......1b2222b1......
""")
BACK = tile("""
........1111........
.......134431.......
.......145541.......
......13555431......
.111112455554211111.
13444334555433443331
14555443555434454331
14655443554344554431
.134554435434454431.
..1334454444544331..
.134433455554334431.
14555443566534454431
14455443355334444431
13344338344383444331
.13332a918819a23331.
..111aa998899aa111..
....118888888811....
""")
# In the original five-pose attack, the wind folds the left petals
# inward as the blade passes behind them. The two exposed tip pixels
# at arm height retain the legacy contact area.
BACK_TURN = tile("""
........1111........
......1144431.......
......1455541.......
.....135555431......
..11124555554211111.
.1344334555433443331
.1455443555434454331
.1465443554344554431
...1345435434454431.
...134454445443331..
..13433455554334431.
.1455543566534454431
.1445443355334444431
.1334338344383444331
..1332a918819a23331.
...11aa998899aa111..
....118888888811....
""")
SIDE = tile("""
.......11111......
......13444311....
.....1355555431...
.....14566555431..
.111123445555431..
13334433445544431.
14555444344222221.
.14565554326777621
.13455543267f17761
..1334443277117761
...122332277117761
..1344443277117761
.14555443265577761
.14444433126772761
13333332191267721.
.1222221a9812221..
..111118881151....
""")
# A smile, a look of determination, and a wince are three different
# drawings. The dot of reflected light sits at the top of each pupil.
EXPRESSIONS = {
    'focus': (tile("""
        ...777777..
        ..65177156.
        ..7f177f177
        ..711771177
        ..711771177
        ..56777765.
        ..67777776.
        ...672276..
    """), tile("""
        .775726.
        .77f176.
        .771176.
        .771176.
        .557776.
        .677226.
    """)),
    'gasp': (tile("""
        ...........
        ..77777777.
        ..7f177f177
        ..711771177
        ..711771177
        ..56722765.
        ..67712776.
        ...672276..
    """), tile("""
        .677776.
        .77f176.
        .771176.
        .771176.
        .557226.
        .677226.
    """)),
    'wince': (tile("""
        ...........
        ..77777777.
        ..717777177
        ..771771777
        ..717777177
        ..56777765.
        ..67722776.
        ...627726..
    """), tile("""
        .677776.
        .717776.
        .771176.
        .717776.
        .557226.
        .677776.
    """)),
}

SOUTH = tile("""
...11111111...
..1aa9889aa1..
.1adaa99aa9a1.
.1a999aa99881.
..1da8ad8aa1..
..1da9889aa1..
...1aad9991...
...19a88991...
..19bb76bb91..
..1a9b6cb991..
.19a815518a91.
.181.1c21.181.
..1...11...1..
""")
NORTH = tile("""
...11111111...
..1aaa999aa1..
.1adaaaaa9991.
.1aaa999a9991.
..1aaaa99981..
..1a9aa99811..
..1daa999981..
..1999988811..
..18bbbbbb81..
..1a9aa999a1..
.198819918891.
.181.1981.181.
..1...11...1..
""")
EAST = tile("""
....11111111..
..11adaaaa991.
.1adaaa999991.
1aa9988999991.
188819a98881..
.1.199998cd1..
...199988661..
...1bbbccb1...
..19a8888a91..
..1aa9899991..
.19881881991..
.181.181.181..
..1...1...1...
""")
# Left hand on the screen, seen from the front.
SLEEVE = tile("""
...11
..1a1
.1a91
.1a91
1a981
1b1b1
17661
16c1.
.11..
""")
BOOT = tile("""
..1111
..1991
.1ccb1
.1bb11
15cb1.
1cbb1.
.111..
""")
HEEL = tile("""
..1111
..1991
.1ccb1
.1bb11
.1cb1.
.1bb1.
..11..
""")
SHOE = tile("""
1111..
1991..
15c1..
1bb11.
1c5c1.
1bbcc1
.1111.
""")


FIST = tile("""
.111.
17661
166c1
.1b1.
""")
SWING = tile("""
.....111
....1a91
...1a991
..1a881.
.1b981..
17611...
16c1....
.11.....
""")
TOE = tile("""
..1111
.1ccb1
.1bb11
1cccb1
15ccb1
1bbb1.
.111..
""")
INSTEP = tile("""
.1111..
199811.
1cccb1.
1bb1111
.1ccc51
..1bcb1
...111.
""")
KICK = tile("""
...1111
..1ccb1
.11bb11
1ccbb1.
1bb11..
.11....
""")
CLOAK = tile("""
.......1111
.....11da91
....1daaa91
..11aa99889
.1aa9888111
19981111...
1111.......
""")




def head(face, expression='smile'):
    img = {'s': FRONT, 'n': BACK, 'e': SIDE, 'w': SIDE}[face].copy()
    if face != 'n' and expression in EXPRESSIONS:
        south, east = EXPRESSIONS[expression]
        if face == 's':
            stamp(img, south, 4, 7)
        else:
            stamp(img, east, 9, 8)
    return flip(img) if face == 'w' else img


def crest(face, dx=0, dy=0, expression='smile'):
    part = head(face, expression)
    return part, dx - part.width // 2, 5 + dy


def legs(face, step):
    if face == 'e':
        if step:
            foreground = INSTEP if step < 0 else KICK
            rear = KICK if step < 0 else INSTEP
            x, y = ((0, 25), (-8, 24)) if step < 0 else ((-8, 24), (0, 25))
            rear = rear.point(lambda i: {12:11, 5:12, 10:9, 9:8}.get(i, i))
            return [(rear, *y), (foreground, *x)]
        return [(SHOE, 0, 25), (SHOE, -5, 25)]
    boot = HEEL if face == 'n' else BOOT
    if not step:
        return [(boot, -6, 25), (flip(boot), 0, 25)]
    # The leading boot grows and the trailing heel lifts two pixels.
    front, back = (HEEL, flip(TOE)) if face == 'n' else (TOE, flip(HEEL))
    if step > 0:
        return [(flip(front), -1, 25), (flip(back), -5, 23)]
    return [(front, -5, 25), (back, -1, 23)]


def body(face, step, lean=0, dy=0):
    trunk = {'s': SOUTH, 'n': NORTH, 'e': EAST}[face]
    layers = []
    if face == 'e' and step:
        layers.append((CLOAK, -12, 19 if step < 0 else 18))
    return layers + legs(face, step) + [(trunk, -7 + lean, 16 + dy)]


def standing(face, step=0):
    layers = body(face, step)
    bob = -1 if step else 0
    if face == 'e':
        if not step:
            layers.insert(0, (flip(SLEEVE), 3, 19))
            layers.append((SLEEVE, -4, 19))
        else:
            near = (SWING, -8, 19)
            far = (flip(SWING), 0, 18)
            if step > 0:
                near, far = far, near
            layers.insert(0, far)
            layers.append(near)
    else:
        layers.extend([(SLEEVE, -8 + abs(step), 19 + step),
                       (flip(SLEEVE), 3 - abs(step), 19 - step)])
    return canvas(*layers, crest(face, abs(step) if face == 'e' else 0, bob))


def reach(img, shoulder, elbow, grip):
    """A bent leafy sleeve, cuff and lighted fist on a fixed contact."""
    draw = ImageDraw.Draw(img)
    draw.line([shoulder, elbow, grip], fill=1, width=5, joint='curve')
    draw.line([shoulder, elbow, grip], fill=8, width=3)
    draw.line([shoulder, elbow, grip], fill=9, width=2)
    draw.line([(x-1, y-1) for x, y in (shoulder, elbow)], fill=10)
    stamp(img, FIST, grip[0]-2, grip[1]-1)


def lifted(face, step, stage):
    if stage == 0:
        return crouch(face, 2)
    img = canvas(*body(face, step, dy=1))
    for side in (-1, 1):
        shoulder = (16 + side*4, 24)
        elbow = (16 + side*11, 22 if stage == 1 else 15)
        grip = (16 + side*9, 18) if stage == 1 else (16 + side*5, 8)
        reach(img, shoulder, elbow, grip)
        if stage == 2:
            stamp(img, FIST, grip[0]-2-side, 6)
    # The carried object's bottom edge is y=7. The crouched crown stays
    # underneath it, including on the west-facing (mirrored) stride.
    flower, x, y = crest(face, 0, 2 if stage == 1 else 3, 'gasp')
    stamp(img, flower, 16 + x, y)
    return img


def tool(face, step, kind, phase, hand):
    lean = (-1, 1, 0)[phase] if face == 'e' and kind != 'guard' else 0
    dx = {'n': -3, 's': 0, 'e': -2 if kind in ('guard', 'bow') else lean}[face]
    dy = 3 if face == 'n' and kind == 'guard' else int(phase == 0) - abs(step)
    img = canvas(*body(face, step, lean))
    # The north-facing shield and bow are behind the flower. Leave the
    # outer rim clear by leaning opposite the leading hand.
    if kind == 'guard' and face == 's':
        hand = (16, 24)
    if face == 'n':
        reach(img, (19, 23), (23, 20), hand)
        reach(img, (13, 23), (10, 23), (9, 26))
    else:
        other = (9, 25) if face == 's' else (12, 26) if phase == 2 else (14, 24)
        if kind == 'bow':
            other = (hand[0] - (3, 6, 4)[phase], hand[1] + 1)
        reach(img, (13, 22), (12, 24), other)
        reach(img, (19, 23), (21, 24), hand)
    flower, x, y = crest(face, dx, dy, 'focus')
    if kind == 'atk' and face == 'n':
        if phase == 1:
            flower, x, y = crest(face, -4, 4)
        elif phase == 2:
            flower, x, y = BACK_TURN, -9, 10
    stamp(img, flower, 16 + x, y)
    if face != 'n':
        stamp(img, FIST, hand[0]-2, hand[1]-1)
    return img


def crouch(face, amount):
    return canvas(*body(face, 0, dy=amount),
                  (SLEEVE, -8, 20 + amount), (flip(SLEEVE), 3, 20 + amount),
                  crest(face, dy=amount+1, expression='focus'))


TUCK = tile("""
.....111111.....
...1134444311...
..135555543331..
.13565445544331.
.14554334455431.
1454433383454311
1443311998333311
143319abb9833211
1331ad9889911211
1331a988861cc111
.139aa88111bb1..
.1299aa998bcb1..
..1189999cb11...
...11188bb11....
.....11111......
""")


def roll(face, phase):
    if phase == 0:
        return crouch(face, 2)
    if phase == 5:
        return crouch(face, 4)
    if phase == 6:
        return standing(face)
    # One full quarter-turn per pose. A tight leaf curl surrounds the boots.
    ball = TUCK
    for _ in range(phase - 1):
        ball = ball.transpose(Image.Transpose.ROTATE_270)
    return canvas((ball, -ball.width // 2, 32 - ball.height))


def leap(face, phase, hurt=False):
    if phase != 1:
        return crouch(face, 2 if phase == 0 else 1)
    img = canvas((KICK, -8, 22), (flip(KICK), 1, 23),
                 ({'s': SOUTH, 'e': EAST, 'n': NORTH}[face], -7, 15))
    for side in (-1, 1):
        reach(img, (16+side*3, 22), (16+side*7, 23),
              (16+side*11, 21 + (side if hurt else 0)))
    flower, x, y = crest(face, dy=-1, expression='wince' if hurt else 'gasp')
    stamp(img, flower, 16 + x, y)
    return img


def sinking(phase):
    flower = head('s', 'gasp')
    height = (17, 12, 5)[phase]
    img = canvas((flower, -10, 31-height))
    draw = ImageDraw.Draw(img)
    # A reflected rim at the waterline, broken where the head cuts it.
    draw.line((8, 30, 22, 30), fill=14)
    draw.line((18, 30, 20, 30), fill=15)
    draw.line((11, 31, 18, 31), fill=14)
    return img


SMALL = tile("""
....1111....
..11454311..
.1454454431.
.1346776431.
.1361771631.
.1436226341.
1c11966911c1
.11a9889a11.
..1a9669a1..
..18b11b81..
...11..11...
""")
BUD = tile("""
..1111..
.134431.
14566541
13477431
.1a99a1.
..1111..
""")


def collapse(phase):
    if phase == 0:
        return canvas(*body('s', 1, dy=1),
                      (SLEEVE, -7, 21), (flip(SLEEVE), 2, 21),
                      crest('s', dy=3, expression='wince'))
    flower = head('s', 'wince').transpose(Image.Transpose.ROTATE_270)
    return canvas((flip(BOOT), -13, 24), (flip(BOOT), -10, 25),
                  (EAST.transpose(Image.Transpose.ROTATE_270), -9, 18),
                  (flower, -3, 9 if phase == 1 else 12),
                  (FIST, 0, 27))


def climb(phase):
    side = 1 if phase in (1, 2) else -1
    lean = side if phase in (1, 3) else 0
    img = canvas((HEEL, -8, 25 if side < 0 else 22),
                 (flip(HEEL), 2, 25 if side > 0 else 22),
                 (NORTH, -7 + lean, 16))
    flower, x, y = crest('n', dx=lean, dy=-abs(lean))
    stamp(img, flower, 16 + x, y)
    for sign in (-1, 1):
        grip = (16 + sign*8, 14 if sign == side else 20)
        reach(img, (16 + lean + sign*3, 24), (16 + sign*10, 23), grip)
    return img


def step_and_cut(face, phase, pose):
    """Use the selected swing's footwork and grips. Keep the live steel
    visible above the dipped crown on the three north-facing cuts."""
    cx, cy = pose['chest']
    hx, hy = pose['head']
    left, right = pose['left'], pose['right']
    stride = pose['step']
    if face in 'ew':
        if face == 'w':
            left, right = (32-right[0], right[1]), (32-left[0], left[1])
        trunk = EAST if face == 'e' else flip(EAST)
        rear, fore = KICK if stride else SHOE, INSTEP if stride else SHOE
        boots = canvas((rear, left[0]-17, left[1]-6), (fore, right[0]-21, right[1]-6))
        img = flip(boots) if face == 'w' else boots
        dx, dy = hx-8, hy-10
    else:
        sole = HEEL if face == 'n' else BOOT
        trunk = NORTH if face == 'n' else SOUTH
        img = canvas((sole, left[0]-17, left[1]-6),
                     (flip(sole), right[0]-20, right[1]-6))
        dx, dy = hx-8, hy-10
        if face == 'n':
            # The arm rises along the right side of the flower, followed
            # by a diagonal cut over the crown. Duck into the last stroke.
            dx = (-1, -2, -3, -2, 1, 3, 2, 1)[phase]
            dy = (0, 1, 2, 3, 3, 5, 4, 2)[phase]
    stamp(img, trunk, cx-7, 16 + round((cy-22)/2))
    grip = pose['hand']
    side = -1 if face == 'w' else 1
    counter, active = pose['shoulders'][::side]
    reach(img, counter, (cx-side*6, cy+2), (cx-side*6, min(28, cy+4)))
    reach(img, active, ((active[0]+grip[0])//2 + side,
                        (active[1]+grip[1])//2 + 1), grip)
    flower, x, y = crest(face, dx, dy, 'focus')
    stamp(img, flower, 16 + x, y)
    if face != 'n':
        stamp(img, FIST, grip[0]-2, grip[1]-1)
    return img


# Mantle panels. The green edge unfurls behind the shoulders, revealing
# the flame-coloured underside on the broadest part of the leap.
TRAILING_LEAF = tile("""
............111111
.........111daaa91
......111daaa99991
....11daaa99888991
..11daaa9985544381
.1aaa9985544333211
1999885433211111..
18854432111.......
12333211..........
111111............
""")
LEFT_FOLD = tile("""
.........11111
.......11dada9
.....11daa9aa9
....1daa9989a8
...1a999881898
..1aa988341189
.1aa9834432189
1aa98544332118
199843332219a8
18443222119889
13221111.18222
111......1211.
""")


def cape(face, phase):
    # Two folds flare outward and settle. The profile has a longer train.
    if face == 'e':
        return canvas((TRAILING_LEAF, (-12, -16, -14)[phase], (19, 16, 18)[phase]))
    y = (20, 18, 20)[phase] if face == 'n' else (20, 17, 19)[phase]
    inset = (4, 0, 2)[phase]
    return canvas((LEFT_FOLD, -14 + inset, y), (flip(LEFT_FOLD), -inset, y))
