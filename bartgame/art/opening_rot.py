"""The blight takes the king in patches. Every rot spot, fruiting body
and grain has a stable birthplace and its own clock through the shot.
"""
from functools import lru_cache
from math import sin, cos, hypot
from random import Random

from PIL import Image, ImageColor, ImageDraw
import opening_king
from opening_fx import step

BLACK = '#080810'
MOLD = ('#201828', '#283828', '#586028', '#80a828', '#c0e838', '#e0e8a8')
SPORE = ('#501048', '#983070', '#d85090', '#f89898')
DUST = (BLACK, BLACK, BLACK, '#181828', '#302838')
# Centre of the prone body in palace space
X, Y = 195, 196


@lru_cache(None)
def stains():
    """Fronts race unevenly out from the mouth, heart and hem."""
    rng = Random(383)
    result = []
    king = opening_king.king(4).rotate(-90)
    for y in range(-40, 40):
        for x in range(-42, 42):
            pixel = king.getpixel((64+x, 64+y))
            if not pixel[-1]:
                continue
            depth = min(hypot(x-u, y-v) for u, v in [(14, 0), (-8, 7), (-26, -8)])
            start = 6.55 + depth*.086 + rng.random()*.29 + .09*cos(x*1.3+y*.55)
            value = int((pixel[0]+pixel[1]+pixel[2])/170)
            putrid = MOLD[min(5, value + rng.randrange(2))] if value else BLACK
            color = rng.choice(DUST)
            result.append((x, y, pixel, start, ImageColor.getrgb(putrid), ImageColor.getrgb(color)))
    return result


def fungus(d, x, y, h, lean, u, pink):
    # A crooked, striated stem uncoils before its cap pops open.
    stem = min(1, u*1.4)
    tip = x + round(lean*stem)
    top = y - round(h*stem)
    k = (tip, top, x-1, top+(y-top)//2, x, y)
    d.line(k, BLACK, 5)
    d.line(k, '#b88858', 3)
    d.line(k, '#f8e8a0')
    w = round((h*.45+1)*min(1, u*u*1.25))
    if w < 2:
        return
    rim, shade, light, spot = SPORE if pink else MOLD[1:5]
    y0 = top-round(w*.76)
    d.ellipse((tip-w, y0, tip+w, top+2), shade, BLACK)
    d.arc((tip-w+1, y0+1, tip+w-1, top+1), 170, 295, light, 2)
    d.line((tip-w+1, top, tip+w-1, top), rim)
    for i in range(tip-w+2, tip+w-1, 3):
        d.point((i, top+1), '#f8d898')
    if w > 4:
        d.rectangle((tip-2, y0+1, tip, y0+2), spot)
        d.point((tip+2, top-2), '#f8f8d8')


def infestation(im, t):
    rng = Random(712)
    d = ImageDraw.Draw(im)
    # Fuzzy colonies with loose edge spores.
    for i in range(33):
        x = rng.randrange(-31, 29)
        y = rng.randrange(-13, 17) + 2
        a = 6.9 + rng.random()*1.85
        u = step(t, a, a+.48)
        r = round(rng.randrange(3, 9)*u)
        x, y = x+64, y+64
        if r:
            d.ellipse((x-r, y-r, x+r, y+r-1), MOLD[1], BLACK)
            d.ellipse((x-r+1, y-r, x+r-1, y+r//2), MOLD[2+i%2])
        for j in range(16):
            v = rng.uniform(.45, 1.3)
            if r:
                d.point((x+round(r*v*cos(j*2.4)), y+round(r*v*sin(j*2.4))),
                        MOLD[(2+j*3)%5])
    for i, (x, y, h, lean) in enumerate([
            (-23, -6, 25, -8), (16, -9, 17, 3), (-1, 1, 33, -5),
            (25, 5, 13, 8), (-30, 6, 13, -10), (-9, 13, 16, 3),
            (8, -6, 20, 2), (24, -4, 25, 10), (-17, 3, 11, -4)]):
        a = 7.15+i*.19
        u = step(t, a, a+.43)
        if u:
            fungus(d, x+64, y+64, h, lean+round(sin(t*6+i)), u, i%3 != 1)
    # Wriggling segmented larvae with dark mouths. Bend moves tail to nose.
    for i, (x, y) in enumerate([
            (50, 67), (77, 60), (87, 73), (46, 53), (63, 74),
            (37, 78), (68, 49), (87, 51), (54, 82)]):
        if t < 7.7 + i*.13:
            continue
        k = t*10+i*3
        facing = (-1)**i
        x += round(sin(k*.38)*5)
        joints = [(x+(j-2)*3*facing, y+round(2*sin(k-j*.95))) for j in range(5)]
        d.line(joints, BLACK, 7, joint='curve')
        for u, v in joints:
            d.ellipse((u-3, v-3, u+3, v+3), BLACK)
        for u, v in joints:
            d.ellipse((u-2, v-2, u+2, v+2), '#b88858')
            d.ellipse((u-2, v-2, u+1, v+1), '#f8e8a0')
            d.line((u-1, v-1, u, v-1), '#f8f8d8')
        d.line((u+facing, v, u+2*facing, v+1), BLACK)


def decay(im, t):
    d = ImageDraw.Draw(im)
    dry = step(t, 8.75, 10.55)
    crumble = step(t, 9.8, 11.15)
    if t < 11.15:
        body = Image.new('RGBA', (128, 128))
        p = body.load()
        for x, y, pixel, start, sick, dead in stains():
            p[x+64, y+64] = (pixel if t < start else sick if t < start+1.45 else dead)
        infestation(body, t)
        # Cull the tall caps first. Char the live edge before it flakes away.
        if t > 9.35:
            rng = Random(819)
            for y in range(23, 100):
                for x in range(20, 110):
                    edge = 9.48 + .012*(y-23) + rng.random()*.61
                    if t > edge and p[x, y][3]:
                        p[x, y] = (8, 8, 16, 255) if t < edge+.44 else (0, 0, 0, 0)
        w = round(128 - 40*dry - 26*crumble)
        h = round(128 - 68*dry - 51*crumble)
        body = body.resize((w, h), 0)
        im.paste(body, (X-w//2, Y+round(12*dry)-h//2), body)

    rng = Random(39)
    # Sour green spouts. Drops burst up, split and hit the stone.
    for i in range(125):
        start = 7 + rng.random()*2.55
        u = step(t, start, start+rng.uniform(.45, 1.04))
        x = X+round(rng.randrange(-28, 25) + u*rng.randrange(-25, 26))
        y = Y+round(19*u - rng.uniform(50, 152)*u*(1-u))
        if 0 < u < 1:
            r = 1 if i%3 else 2
            d.ellipse((x-r, y-r, x+r, y+r), MOLD[3], MOLD[1])
            d.point((x-1, y-1), MOLD[5])
    # Loose black ash collects in a heap, then funnels into individual
    # slots. Offset clocks let a few late grains pass the glowing seed.
    if 9.45 <= t < 12.95:
        for i in range(920):
            x = rng.uniform(-34, 34)
            a = rng.uniform(9.45, 10.86)
            b = rng.uniform(10.91, 12.4)
            settle = step(t, a, a+.46)
            fall = step(t, b, b+.51)
            h = rng.random() * (1-abs(x)/38)
            slot = round(x/8)*8
            x = X+round(x*(1-fall)+slot*fall+sin(i+t*5)*(1-settle)*5)
            y = Y+round((1-settle)*rng.randrange(-12, 14) + settle*(18-14*h)
                        + fall*(14*h+1)-27*settle*(1-settle))
            if a <= t and fall < 1:
                d.rectangle((x, y, x+(i%2), y+int(fall < .7)), DUST[i%5])
