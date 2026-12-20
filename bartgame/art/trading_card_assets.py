"""Indexed native illustrations and field glyphs for BARTGAME's card album."""
from PIL import Image, ImageDraw

from reboot_actors import ink_rows


RARITIES = ('common', 'uncommon', 'rare', 'ultra_rare')
RARITY_RAMPS = (
    ('#103830', '#38b048', '#a8f880'),
    ('#103050', '#20b0d8', '#98f0f8'),
    ('#201850', '#5058d8', '#a8b8f8'),
    ('#602028', '#f09018', '#f8e080'),
)
OUTLINE = '#100818'
PAPER = '#f8f0c8'
GROUND_PALETTE = ('#000000', OUTLINE, PAPER, '#405048',
                  *(color for ramp in RARITY_RAMPS for color in ramp))


def ground_card(rarity):
    """A miniature illuminated card, with a white foil pip for all tiers."""
    low, mid, high = (4 + rarity * 3 + offset for offset in range(3))
    inks = str.maketrans({'d': format(low, 'x'), 'm': format(mid, 'x'),
                          'h': format(high, 'x'), 'w': '2'})
    return [row.translate(inks) for row in (
        '.111111.',
        '1whhhhm1',
        '1hmmddm1',
        '1hmdwdm1',
        '1hdwwdm1',
        '1hmddmm1',
        '1hmmmmd1',
        '.111111.',
    )]


def bubble(width, height, y):
    im = Image.new('P', (32, 32))
    d = ImageDraw.Draw(im)
    left, right = 16 - width // 2, 16 + width // 2
    bottom = y + height
    d.polygon([(left + 3,y),(right - 3,y),(right,y + 3),(right,bottom - 3),
               (right - 3,bottom),(left + 3,bottom),(left,bottom - 3),
               (left,y + 3)], fill=11, outline=1)
    d.polygon([(left + 3,y + 1),(right - 3,y + 1),(right - 1,y + 3),
               (right - 1,bottom - 4),(right - 3,bottom - 2),
               (left + 3,bottom - 2),(left + 1,bottom - 4),(left + 1,y + 3)], fill=12)
    d.ellipse((14,bottom + 1,17,bottom + 4), fill=12, outline=1)
    d.point((14,bottom + 6), fill=1)
    d.point((15,bottom + 6), fill=12)
    return ink_rows(im)


def build_sheets():
    return (
        dict(name='trading_card', w=8, h=8, pal='portrait',
             frames={name: ground_card(i) for i, name in enumerate(RARITIES)}),
        dict(name='card_bubble', w=32, h=32, pal='fx', frames={
            'pop_1': bubble(8, 6, 12), 'pop_2': bubble(14, 10, 9),
            'open': bubble(22, 16, 5), 'bob': bubble(22, 16, 4),
        }),
    )


# Each picture has a private sixteen-colour BG bank. Ink 0 cuts the
# corners, 1 inks the silhouette, 2–4 paint the landscape, 5–13 belong to
# the subject, E is its rarity, and F catches the brightest reflections.
INK = '#181028'
SHINE = '#f8f8e0'


def bank(rarity, sky, colours):
    def ramp(words):
        return tuple('#' + colour for colour in words.split())
    palette = ('#000000', INK, *ramp(sky), *ramp(colours), RARITY_RAMPS[rarity][2], SHINE)
    assert len(palette) == 16
    return palette


def glint(d, x, y, ink=15, radius=1):
    d.line((x-radius,y,x+radius,y), fill=ink)
    d.line((x,y-radius-1,x,y+radius+1), fill=ink)
    d.point((x,y), fill=15)


def frame(im, rarity):
    # Chamfered corners, reflected light along the lip, then a dark
    # recessed mount. The pips count the rarity even in monochrome.
    d = ImageDraw.Draw(im)
    end = im.width - 1
    full = end == 47
    for x, y, dx, dy in ((0,0,1,1),(end,0,-1,1),(0,end,1,-1),(end,end,-1,-1)):
        r = 3 if full else 2
        d.polygon([(x,y),(x+r*dx,y),(x,y+r*dy)], fill=0)
    for i, ink in enumerate((1,14,1) if full else (1,14)):
        r = (3 if full else 2) + i
        far = end-i
        d.polygon([(r,i),(end-r,i),(far,r),(far,end-r),(end-r,far),
                   (r,far),(i,end-r),(i,r)], outline=ink)
    if full:
        for x, y, dx, dy in ((1,1,1,1),(46,1,-1,1),(1,46,1,-1),(46,46,-1,-1)):
            d.line((x+3*dx,y+2*dy,x+2*dx,y+3*dy), fill=14)
            d.point((x+4*dx,y+2*dy),fill=1)
            d.point((x+2*dx,y+4*dy),fill=1)
        d.line((5,1,13,1), fill=15)
        d.line((1,5,1,10), fill=15)
        d.point((15,1),fill=15)
    stride = 5 if full else 3
    left = (end - rarity*stride) // 2
    right = left + rarity*stride
    if full:
        d.polygon([(left-4,end),(left-4,end-2),(left-1,end-5),(right+1,end-5),
                   (right+4,end-2),(right+4,end)],fill=1)
        for x in range(left,right+1,stride):
            d.line((x-1,end-2,x+1,end-2),fill=14)
            d.line((x,end-3,x,end-1),fill=14)
            d.point((x,end-3),fill=15)
    else:
        d.rectangle((left-1,end-3,right+2,end),fill=1)
        for x in range(left,right+1,stride):
            d.rectangle((x,end-2,x+1,end-1),fill=14)
    return im


def glade(d):
    d.polygon([(3,3),(44,3),(44,27),(38,31),(21,25),(17,32),(3,30)],fill=3)
    for x in (9,24,31,46):
        d.polygon([(x,3),(x+4,3),(x-7,24),(x-14,31)],fill=4)
    for x, y, sign in ((3,9,1),(44,14,-1),(3,29,1),(44,33,-1)):
        d.line((x,y+7,x+4*sign,y-1),fill=2,width=2)
        d.polygon([(x,y+4),(x+sign,y),(x+6*sign,y-3),(x+4*sign,y+1)],fill=2)
    for pt in ((6,24),(11,6),(35,10),(42,31),(8,35),(39,40)):
        d.point(pt,fill=14)


def arch(d):
    d.ellipse((4,2,44,46), fill=3, outline=4)
    d.ellipse((7,5,41,44), fill=4, outline=2)
    for x in (7,40):
        d.line((x,22,x,42), fill=3,width=3)
        d.line((x-2,21,x+2,21),fill=4,width=2)
    for x,y in ((6,7),(38,5),(5,15),(42,10),(43,27)):
        d.line((x,y,x+1,y),fill=4)


def aura(d):
    d.ellipse((3,3,44,44),fill=3)
    d.ellipse((7,7,40,40),fill=4)
    d.arc((4,4,43,43), 198, 263, fill=4)
    d.arc((4,4,43,43), 16, 80, fill=4)
    for pt in ((12,7),(5,23),(33,5),(39,40),(42,14),(10,38)):
        d.point(pt,fill=14)


def bloom(d):
    # The five petals, leaf collar and root arms follow reboot_bloom.
    d.polygon([(9,46),(12,40),(18,36),(28,35),(36,39),(42,46)], fill=10,outline=1)
    d.polygon([(15,37),(21,38),(27,42),(27,46),(20,43),(16,43)],fill=11)
    d.polygon([(34,39),(41,35),(44,35),(42,42),(37,45),(30,45)],fill=11,outline=1)
    d.line([(32,44),(39,38),(42,37)],fill=12,width=2)
    d.polygon([(11,31),(8,28),(7,14),(13,13),(16,11),(16,8),(20,4),(26,4),
               (31,7),(32,12),(35,11),(40,12),(43,16),(43,19),(40,23),
               (37,24),(41,28),(41,33),(38,37),(31,39),(24,36),(15,40),
               (9,38),(6,34),(6,28),(10,24),(5,21),(4,16),(6,13),(11,12)],fill=5,outline=1)
    for points in (
        [(17,14),(18,9),(22,5),(26,5),(30,8),(30,14),(27,18),(19,17)],
        [(5,16),(8,13),(12,13),(19,17),(15,22),(10,23),(6,20)],
        [(29,16),(35,12),(39,13),(42,16),(42,19),(37,23),(33,23)],
        [(8,29),(13,24),(18,25),(22,33),(17,37),(12,38),(8,35)],
        [(31,27),(36,25),(40,29),(39,33),(36,36),(29,36)],
    ):
        d.polygon(points,fill=6)
    for points in (
        [(18,14),(19,9),(22,6),(26,6),(29,9),(28,14),(25,16)],
        [(6,17),(9,14),(12,14),(17,17),(14,20),(8,20)],
        [(29,17),(35,13),(39,14),(40,17),(37,20),(32,21)],
        [(8,30),(13,25),(16,26),(17,31),(12,34),(9,33)],
        [(33,26),(36,26),(39,30),(38,32),(34,33)],
    ):
        d.polygon(points,fill=7)
    for points in ([(20,11),(23,7),(26,7)],[(7,17),(10,15),(13,16)],
                   [(32,16),(36,14),(38,15)],[(10,29),(13,27)],[(36,28),(37,29)]):
        d.line(points,fill=8,width=2)
    d.ellipse((15,16,35,36),fill=5)
    d.ellipse((16,17,34,35),fill=8)
    d.ellipse((17,18,33,32),fill=9)
    for x in (21,29):
        d.rectangle((x,22,x+2,27),fill=1)
        d.rectangle((x,22,x+1,23),fill=15)
        d.line((x-2,29,x,29),fill=8)
    d.line([(23,30),(25,31),(27,31),(29,29)],fill=5)
    d.point((22,30),fill=5)
    d.line((25,32,27,32),fill=7)
    # A raised blade crosses the lower left corner.
    d.polygon([(3,25),(6,26),(17,38),(13,41),(3,30)],fill=13,outline=1)
    d.line((4,27,14,37),fill=15,width=2)
    d.line((10,43,19,34),fill=1,width=4)
    d.line((10,43,19,34),fill=8,width=2)
    d.ellipse((14,38,20,45),fill=5,outline=1)
    d.line((16,40,18,41),fill=8,width=2)
    glint(d,6,27)
    glint(d,37,8,14)


def peddler(d):
    # The Peddler wears a violet apron and holds up his last gilt.
    d.polygon([(3,46),(5,34),(11,29),(31,29),(37,34),(42,46)],fill=8,outline=1)
    d.polygon([(10,31),(14,34),(26,36),(23,46),(16,44),(9,38)],fill=9)
    d.line([(11,36),(24,39),(30,37)],fill=12,width=2)
    d.polygon([(5,24),(7,19),(7,12),(10,8),(16,7),(20,10),(22,13),
               (26,12),(28,8),(33,6),(38,7),(41,11),(41,18),(43,22),(41,28),
               (36,32),(30,35),(16,35),(9,32),(5,28)],fill=5,outline=1)
    d.polygon([(7,23),(9,18),(9,12),(12,9),(16,9),(20,13),(25,14),
               (30,10),(34,8),(38,10),(39,17),(41,21),(38,26),(12,29),(7,26)],fill=6)
    d.polygon([(6,24),(11,20),(18,18),(27,17),(36,19),(28,19),(19,20),(8,25)],fill=7)
    d.polygon([(7,26),(13,24),(22,25),(37,23),(41,21),(40,27),(36,31),
               (30,34),(16,34),(10,31)],fill=12)
    d.polygon([(8,27),(14,25),(23,26),(37,24),(40,23),(35,28),
               (28,32),(17,33),(10,30)],fill=13)
    d.line([(10,26),(14,28),(27,28),(36,26),(39,24)],fill=1,width=2)
    d.line([(14,30),(20,31),(25,31)],fill=15)
    for x,y in ((14,14),(34,13)):
        d.ellipse((x-6,y-6,x+6,y+6),fill=7)
        d.ellipse((x-5,y-4,x+5,y+5),fill=1)
        d.ellipse((x-4,y-3,x+4,y+4),fill=13)
        d.ellipse((x-2,y-2,x+4,y+4),fill=1)
        d.rectangle((x-1,y-2,x+1,y),fill=15)
        d.point((x+3,y+2),fill=15)
    for x in (10,34):
        d.line((x,22,x+3,22),fill=10,width=2)
    d.line((20,22,21,23),fill=5,width=2)
    d.line((27,21,26,22),fill=5,width=2)
    d.ellipse((25,37,38,48),fill=6,outline=1)
    d.ellipse((32,30,43,43),fill=11,outline=1)
    d.ellipse((33,31,41,41),fill=12,outline=13)
    d.line((37,33,37,38),fill=11,width=2)
    d.line((29,42,34,39),fill=5,width=4)
    d.line((29,41,34,38),fill=7,width=2)
    glint(d,41,33)
    glint(d,6,8,12)


def blightseeds(d):
    # Lacquer, warm reflected light and a fuse which ends in a starburst.
    for x,y,r in ((11,32,8),(36,34,8),(23,26,14)):
        d.ellipse((x-r,y-r,x+r,y+r),fill=5,outline=1)
        d.ellipse((x-r+2,y-r+1,x+r-2,y+r-4),fill=6)
        d.polygon([(x-r+2,y-1),(x-r+4,y-r//2),(x-3,y-r+2),(x+1,y-r+2),
                   (x+5,y-r//2),(x,y-1),(x-r//2,y+2)],fill=7)
        d.arc((x-r+2,y-r+2,x+r-2,y+r-2),13,86,fill=8,width=2)
        d.arc((x-r+3,y-r+3,x+r-3,y+r-3),206,268,fill=9,width=2)
        d.line((x-r//2-1,y-r//2,x-r//2+1,y-r//2-2),fill=15)
    d.polygon([(17,13),(18,10),(22,9),(27,10),(28,13),(24,15),(19,15)],fill=10,outline=1)
    d.line((19,12,25,11),fill=12,width=2)
    d.line([(22,11),(25,7),(29,6),(34,9)],fill=1,width=4)
    d.line([(22,10),(25,7),(29,6),(34,9)],fill=11,width=2)
    for x,y in ((23,9),(26,6),(30,6),(33,8)):
        d.line((x,y,x+1,y+1),fill=13)
    d.polygon([(35,3),(37,8),(43,5),(40,11),(44,15),(38,14),
               (35,21),(34,15),(29,15),(32,11),(31,8),(34,8)],fill=11)
    glint(d,36,11,13,3)
    glint(d,35,11,15)
    glint(d,7,14,12)
    d.line((38,20,40,23),fill=12)
    d.point((42,9),fill=15)
    d.point((14,9),fill=12)


def tree(d, blighted):
    # Paired views of the same tree. Bright triangular sprays break up the
    # large canopy planes, with split roots and dead antlers on the sick one.
    d.ellipse((23,0,44,21),fill=4)
    d.polygon([(1,34),(8,30),(13,32),(34,31),(41,28),(46,30),(46,44),(2,44)],fill=2)
    d.ellipse((4,36,43,48),fill=5)
    d.ellipse((8,38,38,44),fill=1)
    path=[(10,41),(14,37),(18,30),(16,20),(11,13),(16,16),(21,21),(23,13),
          (27,20),(36,15),(34,20),(27,28),(29,34),(36,40),(30,39),
          (25,36),(23,42),(21,39),(20,36),(15,40)]
    d.polygon(path,fill=10,outline=1)
    d.polygon([(13,39),(19,32),(19,25),(22,28),(21,33)],fill=11)
    d.line([(22,37),(23,31),(29,23)],fill=11)
    if blighted:
        for branch in ([(17,24),(7,20),(6,13)],[(29,23),(39,19),(42,10)],
                       [(14,15),(12,8),(6,6)],[(29,16),(32,10),(29,4)]):
            d.line(branch,fill=1,width=3)
            d.line(branch,fill=11)
        d.line((37,20,43,18),fill=1,width=2)
    for x,y,r in ((24,13,9),(13,19,8),(33,18,9),(23,19,10),(12,22,6),(35,21,6)):
        d.ellipse((x-r,y-r,x+r,y+r-2),fill=5,outline=1)
        d.ellipse((x-r+1,y-r+1,x+r-1,y+r-5),fill=6)
        d.ellipse((x-r+2,y-r+2,x+3,y),fill=7)
        for dx,dy,tone in ((-3,-5,8),(3,-2,7),(-4,0,7),(0,3,6)):
            px,py=x+dx,y+dy
            d.line([(px-2,py),(px,py+2),(px+2,py-1)],fill=tone-1,width=2)
            d.line([(px-2,py-1),(px,py+1),(px+2,py-2)],fill=tone)
            if tone==8:
                d.point((px-1,py-1),fill=9)
    if blighted:
        for path in ([(21,38),(23,34),(19,28),(23,23),(22,19),(18,14),(19,10)],
                     [(23,32),(29,36),(31,40)],[(23,24),(29,21),(31,15),(36,15)]):
            d.line(path,fill=1,width=4)
            d.line(path,fill=12,width=2)
            d.line(path[1:3],fill=13)
        d.polygon([(17,24),(21,21),(27,22),(30,24),(26,28),(20,27)],fill=1)
        d.ellipse((21,22,26,26),fill=13)
        d.line((23,22,23,26),fill=1,width=2)
        d.point((25,23),fill=15)
        for pt in ((7,28),(9,33),(4,31),(40,25),(38,32),(10,12)):
            d.point(pt,fill=13)
    else:
        for x,y in ((8,23),(15,17),(22,10),(28,22),(35,16),(19,24),(12,36),(36,37)):
            d.line((x,y,x,y+2),fill=12,width=2)
            d.point((x,y),fill=15)
        for x,y in ((7,39),(10,36),(36,40),(41,37),(14,43)):
            d.line([(x-1,y-2),(x,y),(x+2,y-3)],fill=8)
    glint(d,39,8,14)


def gatekeeper(d):
    # The robe opens into the same gold-trimmed, starless hood as the NPC.
    d.polygon([(3,45),(7,34),(5,29),(7,18),(16,6),(20,4),(24,7),(28,8),
               (28,12),(31,19),(32,29),(29,33),(39,46)],fill=5,outline=1)
    d.polygon([(6,26),(9,17),(17,7),(20,5),(24,10),(27,10),(28,17),
               (16,23),(8,31)],fill=6)
    d.polygon([(7,23),(10,16),(18,7),(21,7),(22,10),(18,15),(16,21),(10,26)],fill=7)
    d.line([(10,19),(13,14),(18,9)],fill=8,width=2)
    d.line([(23,10),(25,9),(27,10)],fill=11)
    d.polygon([(8,30),(12,22),(21,15),(23,10),(25,16),(31,22),(31,30),
               (25,35),(16,35)], fill=9,outline=1)
    d.polygon([(11,29),(14,23),(23,16),(29,22),(31,27),(28,31),(22,34),
               (16,33)],fill=1)
    d.line([(9,27),(13,21),(22,14),(23,11)],fill=11,width=2)
    d.line([(23,15),(29,20),(31,24)],fill=12)
    for x in (18,26):
        d.rectangle((x,23,x+2,27),fill=10)
        d.line((x+1,23,x+1,26),fill=15)
        d.point((x,23),fill=12)
    d.polygon([(3,45),(7,34),(13,32),(18,36),(26,37),(21,42),(9,41)],fill=6,outline=1)
    d.line([(6,40),(8,35),(11,34)],fill=8,width=2)
    d.line([(8,43),(10,38),(17,39),(21,37)],fill=11,width=2)
    d.ellipse((20,33,26,39),fill=10,outline=1)
    d.rectangle((22,34,24,36),fill=12)
    d.line((34,44,38,14),fill=1,width=4)
    d.line((34,44,38,14),fill=9,width=2)
    d.line((34,42,36,27),fill=11)
    d.ellipse((31,32,38,38),fill=11,outline=1)
    d.line((34,34,37,34),fill=13,width=2)
    d.polygon([(33,17),(34,11),(37,13),(37,4),(42,10),(43,15),(39,22),(36,21)],fill=10)
    d.polygon([(34,16),(37,14),(39,8),(41,14),(40,18),(38,20)],fill=12)
    d.line([(37,17),(39,13),(39,17),(38,18)],fill=15,width=2)
    d.line([(34,20),(37,22),(41,20)],fill=11,width=2)
    glint(d,32,7,11)
    glint(d,7,10,14)


def lamp(d):
    d.arc((15,4,32,18),180,360,fill=1,width=5)
    d.arc((16,5,31,17),180,360,fill=7,width=3)
    d.arc((16,5,31,17),184,278,fill=9)
    d.polygon([(9,18),(12,14),(19,11),(20,9),(27,9),(28,11),(35,14),
               (38,18),(35,20),(35,35),(38,38),(36,41),(12,41),(9,38),
               (12,35),(12,20)],fill=5,outline=1)
    d.rectangle((14,19,33,36),fill=10)
    d.ellipse((15,20,32,37),fill=11)
    d.ellipse((17,24,30,36),fill=12)
    d.polygon([(23,35),(18,31),(18,26),(21,28),(24,24),(24,19),
               (28,25),(27,29),(30,27),(29,32),(26,35)], fill=13)
    d.polygon([(22,34),(21,30),(23,31),(25,26),(27,32),(25,34)],fill=15)
    d.polygon([(12,16),(19,12),(28,12),(35,16)],fill=7)
    for x in (18,22,26,30):
        d.line((x,14,x,15),fill=5)
    for x in (12,32):
        d.rectangle((x,19,x+3,36),fill=6,outline=1)
        d.line((x+1,22,x+1,33),fill=9)
        for y in (20,34):
            d.line((x,y,x+3,y),fill=8,width=2)
    for y in (17,37):
        d.line((11,y+1,36,y+1),fill=6,width=2)
        d.line((12,y,35,y),fill=8,width=2)
        d.line((14,y,22,y),fill=9)
        d.point((24,y),fill=15)
    d.line((21,10,26,10),fill=9,width=2)
    glint(d,11,13,9)
    glint(d,39,29,13)
    glint(d,7,32,12)
    glint(d,33,7,9)


def bow(d):
    # Drawn string and thorn limbs converge on a luminous diagonal arrow.
    d.line([(6,8),(11,36),(39,41)],fill=15)
    for path,barbs in (
        ([(6,8),(12,11),(22,11),(28,13),(31,16)],[(9,10),(10,5),(15,11),(17,12),(22,6),(22,12)]),
        ([(39,41),(36,35),(36,25),(33,19),(31,16)],[(37,38),(42,37),(36,32),(36,30),(41,25),(35,25)]),
    ):
        d.line(path,fill=1,width=7)
        d.line(path,fill=5,width=5)
        d.line(path,fill=7,width=3)
        d.line(path[:4],fill=9)
        for i in (0,3):
            d.polygon(barbs[i:i+3],fill=11,outline=1)
            d.point(barbs[i+1],fill=12)
    d.line((12,10,21,10),fill=8,width=2)
    d.line((35,26,35,35),fill=8,width=2)
    d.line((25,11,36,22),fill=1,width=8)
    d.line((25,11,36,22),fill=11,width=6)
    for x in (25,28,31,34):
        d.line((x-1,x-11,x+2,x-14),fill=8,width=2)
    d.polygon([(8,40),(7,31),(14,25),(15,32),(21,33),(15,40)],fill=10,outline=1)
    d.line((9,34,12,31),fill=12,width=2)
    d.line((14,38,17,35),fill=12,width=2)
    d.line((8,39,37,10),fill=1,width=4)
    d.line((9,38,37,10),fill=8,width=2)
    d.line((9,37,36,10),fill=9)
    d.line((7,14,9,28),fill=15)
    d.line((19,37,33,39),fill=15)
    d.polygon([(29,10),(42,5),(37,18),(34,13)],fill=13,outline=1)
    d.polygon([(31,10),(40,7),(34,12)],fill=15)
    glint(d,39,8)
    glint(d,22,38,14)


def moth(d):
    for side in (1,-1):
        def wing(points):
            return [(x if side>0 else 47-x,y) for x,y in points]
        d.polygon(wing([(22,25),(15,26),(9,31),(7,39),(12,36),(12,40),(21,34)]),fill=6,outline=1)
        d.line(wing([(11,34),(15,31),(19,30)]),fill=8,width=2)
        d.polygon(wing([(21,29),(14,30),(7,26),(4,17),(6,18),(5,6),(10,8),
                        (14,12),(17,17),(20,20)]),fill=6,outline=1)
        d.polygon(wing([(7,9),(12,12),(18,21),(19,27),(14,26),(8,21)]),fill=8 if side>0 else 7)
        d.line(wing([(8,12),(11,19),(17,25)]),fill=15 if side>0 else 8,width=2)
        d.line(wing([(8,24),(12,27),(15,28)]),fill=7)
        d.line(wing([(22,19),(19,12),(15,10)]),fill=1,width=2)
        d.line(wing([(15,10),(17,10)]),fill=8,width=2)
    d.polygon([(16,24),(20,17),(27,17),(31,24),(29,32),(24,39),(18,32)],fill=9,outline=1)
    d.polygon([(18,24),(21,19),(26,19),(29,24),(26,27),(21,27)],fill=10)
    d.polygon([(20,28),(27,28),(26,33),(24,36),(21,32)],fill=11)
    for x in (20,26):
        d.rectangle((x-1,22,x+2,26),fill=1)
        d.rectangle((x,22,x+1,24),fill=15)
    d.line((22,30,24,31),fill=12,width=2)
    d.line((22,20,25,20),fill=12)
    glint(d,24,8,14)
    glint(d,42,34,14)
    glint(d,5,30,8)


def cloak(d):
    d.polygon([(15,18),(29,15),(37,18),(44,18),(41,23),(35,26),(42,30),
               (39,35),(34,36),(36,40),(28,41),(24,39),(18,44),(13,41),(12,38),
               (5,40),(8,29)],fill=5,outline=1)
    d.polygon([(22,21),(33,19),(41,20),(34,24),(28,24),(37,28),(40,31),(37,34),
               (27,30),(31,38),(25,36)],fill=6)
    d.polygon([(16,20),(22,24),(16,29),(7,37),(10,29)],fill=8)
    d.polygon([(21,26),(25,37),(19,42),(16,40),(14,37)],fill=7)
    d.line([(21,27),(19,33),(18,38)],fill=9,width=2)
    d.line([(24,23),(30,20),(38,20)],fill=8,width=2)
    d.line([(25,25),(35,29),(37,32)],fill=7,width=2)
    d.polygon([(8,15),(10,9),(17,5),(25,6),(32,10),(30,16),(25,23),
               (16,23),(9,19)],fill=6,outline=1)
    d.polygon([(9,15),(12,9),(17,6),(24,7),(29,10),(24,10),(20,16),(14,17)],fill=8)
    d.line([(12,11),(17,8),(21,8)],fill=9,width=2)
    d.polygon([(11,17),(14,12),(19,11),(23,13),(26,17),(22,21),(16,21)],fill=1,outline=5)
    d.line([(11,19),(17,23),(23,23),(29,18)],fill=12,width=2)
    d.polygon([(17,24),(21,20),(25,24),(21,29)],fill=11,outline=1)
    d.rectangle((20,22,22,25),fill=13)
    d.point((20,22),fill=15)
    glint(d,6,23,14)
    glint(d,37,12,14)
    glint(d,41,39,13)


def heart(d):
    for path in ([(17,20),(12,13),(15,8),(20,6)],[(31,21),(36,13),(34,8),(29,6)]):
        d.line(path,fill=1,width=5)
        d.line(path,fill=5,width=3)
        d.line(path[:3],fill=7)
    d.polygon([(22,18),(18,13),(11,13),(6,17),(5,24),(12,33),(23,43),
               (21,35),(16,31),(20,26),(17,23)],fill=5,outline=1)
    d.polygon([(19,17),(14,14),(9,16),(6,22),(11,30),(16,34),(14,30),
               (18,26),(15,22)],fill=7)
    d.polygon([(8,23),(10,17),(15,16),(17,18),(13,20),(11,25)],fill=8)
    d.polygon([(26,18),(31,13),(37,13),(42,19),(42,25),(36,33),
               (26,42),(28,35),(24,31),(29,27),(24,23)],fill=5,outline=1)
    d.polygon([(28,18),(33,14),(37,15),(41,20),(39,26),(29,36),(27,31),
               (32,27),(27,23)],fill=6)
    d.line([(31,18),(35,16),(38,18),(39,21)],fill=7,width=3)
    d.line([(11,19),(13,17),(15,17)],fill=15)
    d.line([(23,17),(20,23),(24,26),(20,31),(25,35),(24,40)],fill=10,width=3)
    d.line([(23,17),(20,23),(24,26),(20,31),(25,35),(24,40)],fill=13)
    glint(d,22,24)
    glint(d,6,11,12)
    glint(d,38,34,12)


def guardian(d):
    d.polygon([(4,45),(8,35),(18,30),(17,13),(33,14),(32,26),(41,31),
               (45,37),(46,46)],fill=5,outline=1)
    d.polygon([(12,44),(19,32),(19,21),(27,20),(27,29),(25,38),(21,44)],fill=8)
    for y in (28,33,38):
        d.line((17,y,26,y+2),fill=6,width=2)
        d.line((19,y+1,24,y+2),fill=9)
    d.polygon([(9,13),(5,5),(17,10),(25,9),(34,4),(32,14),(34,20),
               (29,26),(18,29),(10,26),(7,20)],fill=5,outline=1)
    d.polygon([(8,8),(17,12),(25,11),(32,7),(29,15),(21,13),(10,17)],fill=6)
    d.polygon([(10,18),(17,12),(24,12),(30,17),(26,16),(17,15)],fill=8)
    d.line([(10,17),(17,13),(22,13)],fill=9)
    d.polygon([(8,17),(17,20),(29,16),(26,22),(19,24),(11,23)],fill=1)
    for x in (11,21):
        d.rectangle((x,19,x+3,21),fill=13)
        d.line((x+2,20,x+2,21),fill=1)
        d.point((x+1,20),fill=15)
    d.line([(12,24),(16,25),(21,25)],fill=7)
    d.polygon([(25,37),(30,28),(35,27),(42,32),(43,40),(38,44),(30,43)],fill=6,outline=1)
    d.line([(27,35),(31,29),(35,28)],fill=9,width=2)
    d.polygon([(28,37),(34,30),(40,35),(38,41),(32,42)],fill=10,outline=1)
    d.ellipse((31,33,37,39),fill=11)
    glint(d,34,35,13,2)
    glint(d,39,12,14)
    glint(d,7,31,14)


WOODS = '103038 185850 309878'
NIGHT = '181838 303060 585898'
DRAIN = '102038 184858 287880'
ROT = '501840 882050 c03068 f86898 f8b0c0 882078 d038b8 f078d0 f8c8f0'

# Order follows the cartridge save IDs. Retired IDs have no artwork.
CARDS = (
    (glade,bloom,WOODS,'881830 d82040 f85830 f89840 f8e890 104038 288848 a0d838 88b8e8'),
    (arch,peddler,DRAIN,'187048 58b848 b8e858 481868 9850c8 f06858 b05018 f8b830 f8e890'),
    (aura,blightseeds,'401848 883048 d05040','301840 603868 a05890 e86870 f898c0 883028 f07018 f8b028 f8e860'),
    (glade,lambda d:tree(d,False),'287070 60c8c8 f8f0b0','104038 187048 48a838 98d840 c8f878 602028 c87038 f85028 f8c058'),
    (arch,gatekeeper,DRAIN,'381060 581898 9040c8 e078f8 903028 f07018 f8b830 f8e890 f8c090'),
    (aura,lamp,'202040 483058 883848','582830 985028 d07820 f8b838 f8e888 b83020 e85018 f89820 f8d840'),
    (glade,bow,WOODS,'581828 a84820 e08030 f8b848 f8e880 187048 30b070 98f098 88c0d8'),
    (aura,moth,NIGHT,'482830 984820 f89030 f8d878 104048 187878 38b890 a8f0c8 f8c048'),
    (glade,lambda d:tree(d,True),'282040 583858 e890a0','201830 303848 485860 608870 98b888 502838 985048 c028a8 f880e0'),
    (glade,cloak,NIGHT,'103838 186050 189868 58c870 b8e860 803028 d07020 f8c040 f8e880'),
    None, None,
    (aura,heart,'201838 382050 683080',ROT),
    (arch,guardian,'582838 984040 e89048','301838 604058 a06868 d89868 f8d890 802058 c04898 e890b8 f8a8e0'),
    None, None,
)


def thumbnail(image, card):
    # Drop every other sample to retain hard edges on the small trade
    # screen, then re-ink the features thinner than two original pixels.
    thumb = image.resize((24,24), Image.Resampling.NEAREST)
    d = ImageDraw.Draw(thumb)
    if card == 0:
        d.point((10,11), fill=15)
        d.point((14,11), fill=15)
        d.line((10,14,15,14), fill=9)
        d.point((11,14), fill=5)
        d.point((14,14), fill=5)
    elif card == 1:
        d.line([(5,13),(8,14),(13,14),(18,12)],fill=1)
        d.point((6,13),fill=13)
        d.point((8,7),fill=1)
        d.point((18,7),fill=1)
    elif card == 2:
        glint(d,17,5,13)
        d.line((8,8,6,10),fill=9)
    elif card == 3:
        for x,y in ((5,10),(11,6),(15,11),(18,8)):
            d.line((x,y,x,y+1),fill=12)
    elif card == 4:
        d.line((16,20,18,10),fill=11)
        d.line((18,6,18,8),fill=15)
        d.point((9,11),fill=15)
        d.point((13,11),fill=15)
    elif card == 5:
        d.arc((8,2,15,9),180,360,fill=9)
        d.line((6,9,6,17),fill=8)
        d.line((16,9,16,17),fill=8)
        d.line((11,13,11,16),fill=15,width=2)
    elif card == 6:
        d.line([(3,5),(4,12),(5,14)],fill=15)
        d.line((10,18,18,20),fill=15)
        d.line((5,5,11,5),fill=8)
        d.line((17,12,17,17),fill=8)
        d.line((6,16,17,5),fill=9)
    elif card == 7:
        d.line([(10,8),(8,5),(7,5)],fill=1)
        d.line([(13,8),(15,5),(16,5)],fill=1)
        d.line((10,12,13,12),fill=9)
        d.point((11,10),fill=12)
        d.point((12,10),fill=12)
    elif card == 8:
        d.line([(9,4),(11,9),(9,12),(10,15),(7,19)],fill=12)
        d.line((11,11,11,12), fill=13)
        d.line((12,11,12,12), fill=1)
        d.line((13,11,13,12), fill=13)
    elif card == 9:
        d.line([(6,10),(10,12),(14,10)],fill=12)
        d.rectangle((9,11,11,12),fill=13)
        d.point((10,11),fill=15)
    elif card == 12:
        d.line([(11,8),(10,11),(12,13),(10,15),(12,17),(12,20)],fill=13)
        d.point((11,12),fill=15)
        d.line((14,4,17,6),fill=7)
        d.line((9,3,6,6),fill=7)
    elif card == 13:
        d.line([(4,8),(9,6),(12,7)],fill=9)
        d.line((16,16,16,18),fill=13)
        d.point((16,17),fill=15)
    return thumb


def illustrations(size):
    assert size in (24,48)
    for card, spec in enumerate(CARDS):
        if spec is None:
            yield Image.new('P',(size,size)), ('#000000',)*16
            continue
        background, subject, sky, colours = spec
        image = Image.new('P',(48,48),2)
        d = ImageDraw.Draw(image)
        background(d)
        subject(d)
        if size == 24:
            image = thumbnail(image,card)
        yield frame(image,card//4), bank(card//4,sky,colours)
