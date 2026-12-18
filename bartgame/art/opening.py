"""The last toast. Stage coordinates are native pixels. Camera moves
are sampled at the same 20 exposures a second as the falling particles.
"""
from math import pi, sin
from random import Random

from PIL import ImageDraw

import opening_king
import opening_palace
import opening_rot
import opening_drain
from opening_fx import LIGHT, camera, ease, seed, star, step, wizard

FPS = 20
SECONDS = 24


def spill(im, t):
    """The cup spins free. The last wine follows a shallower arc."""
    d = ImageDraw.Draw(im)
    u = step(t, 3.25, 4.15)
    bounce = step(t, 4.15, 4.6)
    x = 101 - round(22*u + 11*bounce)
    y = 113 + round(68*u*u - 50*bounce*(1-bounce))
    d.ellipse((x-15, 189, x+14, 193), '#181830')
    rng = Random(331)
    for _ in range(18):
        a = step(t, 3.25+rng.random()*.2, 4+rng.random()*.35)
        dx = 96-round(a*rng.randrange(10, 52))
        dy = 102+round(a*a*rng.randrange(85, 100)-a*(1-a)*rng.randrange(30, 96))
        d.ellipse((dx-2, dy-1, dx+2, dy+1), '#981828', '#581028')
        d.point((dx-1, dy-1), '#f85830')
    cup = opening_king.grail().rotate(15 + 225*u + 30*bounce)
    im.paste(cup, (x-16, y-16), cup)


def court(t):
    im = opening_palace.palace(t)
    # Step out from behind the chair as the king starts to pitch forward.
    wizard(im, t, 145+round(64*ease(t, 3.25, 4.2)), 141, 2)
    throne = opening_palace.throne()
    im.paste(throne, (0, 0), throne)
    if t >= 3.25:
        spill(im, t)

    fall = step(t, 3.25, 4.6)
    rebound = step(t, 4.6, 4.95)
    x = 140+round(55*ease(t, 3.25, 4.68))
    y = 122+round(74*fall**2 - 24*rebound*(1-rebound))
    angle = 90*ease(t, 3.28, 4.6) + 6*sin(pi*rebound)
    d = ImageDraw.Draw(im)
    if 3.7 < t < 8:
        w = round(37*ease(t, 3.7, 4.6)*(1-ease(t, 6.5, 8)))
        d.ellipse((x-w, 211, x+w, 218), '#181830')
    if t < 6.5:
        king = opening_king.king(min(t, 4)).rotate(-angle)
        im.paste(king, (x-64, y-64), king)
    else:
        opening_rot.decay(im, t)

    if 2.5 <= t < 2.85:
        # Sharp white marks at the temples on the first missed breath.
        for side in (-1, 1):
            for i in range(3):
                x0 = 140 + side*(23+round((t-2.5)*24))
                y0 = 94 + i*6
                d.line((x0, y0, x0+side*6, y0+i*4-5), LIGHT, 2)
    if 4.6 <= t < 5.25:
        u = step(t, 4.6, 5.25)
        for i in range(18):
            px = 195 + (-1)**i * round(20+u*(20+2*i))
            py = 213 - round((45+i*3)*u*(1-u)) + i%5
            d.point((px, py), '#e0d0a8' if i%3 else '#707078')

    if 11.35 <= t < 13.45:
        lift = ease(t, 11.35, 12.05)
        drop = step(t, 12.9, 13.45)**2
        seed(im, t, 195, 206-9*lift+14*drop, 16*sin(t*4)*(1-drop),
             (.4+.85*lift)*(1-.9*drop))
        star(d, 195, 203, round(13*max(0, 1-abs(t-11.65)*7)))

    reveal = ease(t, 3.08, 4.55)
    pan = ease(t, 5.15, 6.85)
    close = ease(t, 10.7, 12.35)
    dive = step(t, 13.06, 13.5)**3
    shake = round(4*sin(49*t)*(1-rebound)) if t >= 4.6 else 0
    cx = 134+26*reveal+35*pan
    cy = 119+34*reveal+44*pan+5*close+9*dive+shake
    zoom = 1.8-.8*reveal+.8*pan+1.2*close+6*dive
    return camera(im, cx, cy, zoom)


def frame(t):
    if t < 13.5:
        return court(t)
    return opening_drain.below(t)
