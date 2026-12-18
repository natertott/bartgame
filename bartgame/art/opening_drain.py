"""Beneath the grate. The last shot pulls back from the wet flags to
show the far side of the bridge, in the same room the player wakes in.
"""
from functools import lru_cache
from math import sin, cos, pi
from random import Random

from PIL import Image, ImageDraw

import reboot_bloom as bloom
import sewer_final as hall
from opening_fx import INK, LIGHT, SUN, camera, ease, seed, sprite, star, step, wizard

WATER = hall.INKS[16:23]


def painted(g):
    g.putpalette([v for c in hall.INKS for v in bytes.fromhex(c[1:])])
    return g.convert('RGB')


@lru_cache(None)
def well():
    """Stone throat with recessed arches and exposed plumbing."""
    g = Image.new('P', (240, 840), 1)
    d = ImageDraw.Draw(g)
    rng = Random(525)
    for y in range(0, 840, 12):
        for x in range(-12 if y%24 else 0, 240, 24):
            k = 2 if 61 < x < 162 else 3
            d.rectangle((x, y, x+22, y+10), k)
            d.line((x+1, y, x+19, y), k+1)
            d.line((x+15, y+8, x+rng.randrange(17, 23), y+8), k-1)
    for x, y in [(64, 102), (171, 247), (84, 399), (147, 576)]:
        hall.arch(d, x, y, 29, y+84)
        for a in range(x-16, x+17, 8):
            d.line((a, y+16, a, y+83), 3, 3)
            d.line((a-1, y+20, a-1, y+83), 4)
        hall.pipe(d, 0, y+81, 240)
        hall.ivy(d, x-21, y+87)
        hall.lantern(d, x, y+36, chain=26)
    for x in (12, 214):
        hall.pipe(d, x, 0, 840, True)
    for y in range(56, 830, 96):
        for x in (0, 201):
            d.rectangle((x, y, x+38, y+11), 1)
            d.rectangle((x, y+1, x+37, y+8), 4)
            d.line((x, y+1, x+37, y+1), 6)
            hall.ivy(d, x+13, y+6)
    # Receding bars overhead, with a narrow, backlit gap.
    d.rectangle((0, 0, 239, 35), 10)
    for x in range(0, 240, 32):
        d.rectangle((x, 0, x+13, 39), 1)
        d.line((x+1, 0, x+1, 36), 5, 2)
    hall.pipe(d, 0, 32, 240)
    return painted(g)


def shaft(t):
    s = t-13.5
    offset = round(s*174-18*sin(2*s))
    im = well().crop((0, offset, 240, offset+160))
    d = ImageDraw.Draw(im)
    # Strings of water and loose ash, with different apparent speeds.
    rng = Random(414)
    for i in range(72):
        x = rng.randrange(240)
        y = round((rng.randrange(202)-s*rng.randrange(66, 286))%202)-25
        if i%4 == 0:
            d.rectangle((x, y, x+1, y+1), '#080810')
        else:
            d.line((x, y, x, y+rng.randrange(2, 13)), WATER[2+i%3])
            d.point((x, y), WATER[5])
    x = 120+round(19*sin(4*s)*sin(pi*s/3.5))
    y = 29+round(50*ease(s, 0, .6)+6*sin(5*s)-64*ease(s, 2.95, 3.5))
    # Short trail of golden grains follows the hull as it tumbles.
    for i in range(12):
        q = (s*2 + i*.127)%1
        dx = round(12*sin(i*14+q*2))
        d.point((x+dx, y-round(q*48)), SUN if q < .6 else '#c06830')
    seed(im, t, x, y, -54*s+26*sin(s*5), 2.05+.14*sin(s*4))
    return im


@lru_cache(None)
def drain(phase):
    g, o = hall.complete_layers(phase)
    g.paste(o, mask=o.point(lambda i: 255 if i else 0).convert('L'))
    return painted(g)


def pool(d, t, x, y):
    # A shallow puddle laps at the seams between the flagstones.
    rim = [(-30, 2), (-22, -2), (-13, -2), (-8, -6), (12, -6),
           (17, -3), (23, -2), (29, 2), (22, 5), (11, 5), (3, 8), (-18, 7)]
    d.polygon([(x+u, y+v) for u, v in rim], WATER[1], '#283050')
    for i in range(10):
        dx, dy = round(sin(i*9.8)*19), (i*7)%11-5
        w = round(2+sin(t*4+i)*2)
        d.line((x+dx-w, y+dy, x+dx, y+dy), WATER[2+i%3])
    d.line((x-16, y+6, x-6, y+6), WATER[5])
    d.line((x+8, y+5, x+16, y+5), WATER[4])
    # The splash crown is followed by two rings and individual droplets.
    for delay in (0, .21, 1.03):
        u = step(t, 17.5+delay, 18.22+delay)
        if 0 < u < 1:
            r = round(28*u**.62)
            d.ellipse((x-r, y-r//4, x+r, y+r//4), outline=WATER[6-round(4*u)])
    for i in range(22):
        u = step(t, 17.5, 17.85+(i%6)*.06)
        if 0 < u < 1:
            px = x+(-1)**i*round((8+i)*u)
            py = y-round((34+29*sin(i*4)**2)*u*(1-u))+i%4-2
            h = round(6*(1-u)**3)
            d.line((px, py, px, py+h), WATER[4], 2)
            d.point((px, py), WATER[6])


LEAF = sprite(bloom.tile("""
.11111....
1daa9911..
.1aa99981.
..18889881
....111181
"""), bloom.PALETTE)
BUD = sprite(bloom.tile("""
....11....
..114411..
.14555431.
.15454331.
1844433391
1994333981
.1a983981.
..189981..
...1881...
"""), bloom.PALETTE)


def sprout(im, t, x, y):
    d = ImageDraw.Draw(im)
    grow = ease(t, 18.42, 19.35)
    if t < 18.8:
        a = step(t, 17, 17.5)
        bounce = step(t, 17.5, 17.96)
        small = ease(t, 18.4, 18.8)
        seed(im, t, x, y-4-34*(1-a**1.5)-35*bounce*(1-bounce),
             140*(1-a)-28*bounce, .84-.62*small)
    if 18.42 < t < 19.6:
        h = round(16*grow)
        tip = x-round(sin(7*grow)*2)
        d.line((x, y, tip, y-h), INK, 4)
        d.line((x, y, tip, y-h), '#208848', 2)
        d.line((x-1, y, tip-1, y-h), '#80c838')
        for side in (-1, 1):
            w = round(10*ease(t, 18.72+side*.09, 19.25+side*.09))
            if w:
                leaf = LEAF.resize((w, max(1, w//2)), 0)
                if side == 1:
                    leaf = leaf.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                im.paste(leaf, (x-w if side < 0 else x, y-h//2-w//2), leaf)
        if t > 19:
            w = 3+round(8*ease(t, 19, 19.45))
            bud = BUD.resize((w, w), 0)
            im.paste(bud, (tip-w//2, y-h-w//2), bud)

    if t >= 19.6:
        jump = step(t, 19.6, 20.03)
        if jump < 1:
            pose = bloom.leap('s', 1)
        elif t < 20.21:
            pose = bloom.crouch('s', 2)
        elif t < 21.52:
            pose = bloom.standing('s')
        elif t < 21.77:
            pose = bloom.standing('e')
        else:
            pose = bloom.standing('n')
        hero = sprite(pose, bloom.PALETTE)
        im.paste(hero, (x-16, y-32-round(29*jump*(1-jump))), hero)
    if 19.38 <= t < 20.6:
        # The bud bursts into five petals and a shower of pollen.
        u = step(t, 19.38, 20.6)
        for i in range(20):
            a = i*2.4
            r = (23+i%8)*u**.45
            px = x+round(r*cos(a))
            py = y-15+round(r*sin(a)*.7 + 8*u*u)
            star(d, px, py, round(2*(1-u)) if i%4 == 0 else 0)
            d.point((px, py), SUN if i%3 else LIGHT)
        star(d, x, y-17, round(13*max(0, 1-abs(t-19.57)*6)), LIGHT)


def below(t):
    if t < 17:
        return shaft(t)
    im = drain(int(t*8)%8).copy()
    x, y = 194, 245
    wizard(im, t, 240, 139, 1)
    pool(ImageDraw.Draw(im), t, x, y)
    sprout(im, t, x, y)
    wide = ease(t, 20.36, 21.7)
    shake = round(2*sin(t*63)) if 17.5 <= t < 17.72 else 0
    return camera(im, x+25*wide, y-14-57*wide+shake, 3-2*wide)
