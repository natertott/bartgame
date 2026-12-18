"""Pixel camera, cast and light shared across the opening shots."""
from math import cos, pi, sin

from PIL import Image, ImageColor, ImageDraw

import reboot_bloom
import reboot_folk

SUN = '#f8e078'
LIGHT = '#f8f8d8'
INK = '#100818'


def step(t, start, end):
    return max(0, min(1, (t-start)/(end-start)))


def ease(t, start, end):
    u = step(t, start, end)
    return u*u*(3-2*u)


def camera(im, x, y, zoom):
    return im.transform((240, 160), Image.Transform.AFFINE,
                        (1/zoom, 0, x-120/zoom, 0, 1/zoom, y-80/zoom))


def sprite(indexed, inks):
    src = indexed.copy()
    src.putpalette([v for c in inks for v in ImageColor.getrgb(c)])
    src.info['transparency'] = 0
    return src.convert('RGBA')


def star(d, x, y, r, color=SUN):
    if r > 0:
        d.line((x-r, y, x+r, y), color)
        d.line((x, y-r, x, y+r), color)
        d.point((x, y), LIGHT)
        if r > 2:
            d.rectangle((x-1, y-1, x+1, y+1), LIGHT)


def wizard(im, t, x, feet, scale):
    """The very same hood, flame and lifted arm seen at the moon rug."""
    casting = 4.65 <= t <= 7 or t >= 21.1
    pose = 'kindle' if casting else ('idle' if int(2*t) % 2 else 'breath')
    pal = reboot_folk.GATEKEEPER
    body = sprite(reboot_folk.wizard(pose), pal)
    body.alpha_composite(sprite(reboot_folk.flame('w%d' % (int(t*10) % 4)), pal), (22, 0))
    d = ImageDraw.Draw(body)
    if casting:
        # Lower the brow, then flare the coals under it.
        d.rectangle((11, 13, 18, 15), INK)
        for x0, direction in ((11, 1), (18, -1)):
            d.line((x0, 13, x0+2*direction, 15), '#f85830')
            d.line((x0, 14, x0+direction, 15), SUN)
            d.point((x0+direction, 14), LIGHT)
    shadow = ImageDraw.Draw(im)
    shadow.ellipse((x-13*scale, feet-3*scale, x+13*scale, feet+scale), '#181830')
    if scale != 1:
        body = body.resize((32*scale, 32*scale), 0)
    im.paste(body, (x-16*scale, feet-32*scale), body)
    for i in range(4):
        u = (t*1.4 + i*.27) % 1
        shadow.point((x+scale*10+round(3*sin(u*6+i)), feet-scale*round(30+u*9)), SUN if u < .5 else '#e88820')


# Striped sunflower hull. The gold outline stays visible over the black ash.
SEED = sprite(reboot_bloom.tile("""
...11111...
..1556331..
.156324331.
.163224231.
16232242231
15232242231
.123224221.
.152324221.
..1232421..
..1523421..
...12341...
...15231...
....121....
.....1.....
"""), ['#000000', '#f0a838', INK, '#605058', '#e8d8a8', SUN, LIGHT])


def seed(im, t, x, y, angle=0, size=1):
    x, y = round(x), round(y)
    d = ImageDraw.Draw(im)
    # Two bands of reflected light on the grate and passing brickwork.
    if size >= .7:
        r = round((12+sin(8*t))*size)
        crop = (x-r, y-r, x+r+1, y+r+1)
        light = Image.new('L', (2*r+1, 2*r+1))
        glow = ImageDraw.Draw(light)
        glow.ellipse((0, 0, 2*r, 2*r), 28)
        inset = r//3
        glow.ellipse((inset, inset, 2*r-inset, 2*r-inset), 64)
        im.paste('#ffc040', crop, light)
    # Light on the hull, then a ring of sparks drifting out into the dark.
    hull = SEED.resize(tuple(max(1, round(side*size)) for side in SEED.size), 0)
    hull = hull.rotate(angle, expand=True)
    im.paste(hull, (x-hull.width//2, y-hull.height//2), hull)
    if size < .5:
        return
    for i in range(12):
        u = (t*1.2+i*.27) % 1
        a = i*2.4+t*.6
        r = (9+u*10)*size
        px, py = x+round(r*cos(a)), y+round(r*sin(a))
        d.point((px, py), LIGHT if u < .5 else SUN)
        if i%3 == 0 and .2 < u < .8:
            star(d, px, py, round(size*1.3*sin(u*pi)))
    star(d, x-round(5*size), y-round(5*size), round((1.2+1.2*sin(t*9))*size))
