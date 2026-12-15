"""Weathered Curdstone, production profile 12.

Rock, rind and the hanging gardens share native indexed geometry across the
three heights. A few frames of growth change the silhouettes near the peak.
"""
from PIL import Image, ImageDraw

from cream_style_rind import PALETTES as _RIND
import cream_polish_walls_b as _WEATHERED
import cream_polish_ladders as _CLIMBS
import cream_polish_water as _WATER

# Floor inks 3–8: cast shade, chalk, worn chalk, curd highlights. Cliff inks
# 1–8: wet crevice through ivory lip. 9–11 are moss and 12–14 the blooms
# growing from it, turning from butter-yellow to infected magenta with height.
PALETTES = {name: list(bank) for name, bank in _RIND.items()}
PALETTES.update({
    'cream_floor0': ['#000000','#282038','#705068','#c09870',
                     '#e0b880','#e8c890','#f0d0a0','#f8e8b8',
                     '#f8f0d0','#405840','#789048','#a8b858',
                     '#603858','#986080','#d880b0','#f8f0d8'],
    'cream_floor1': ['#000000','#282038','#685068','#b88870',
                     '#d8b080','#e8c090','#f0d098','#f8e0b0',
                     '#f8e8c8','#306850','#609050','#a0c058',
                     '#602858','#a04890','#d870c8','#f8f0d8'],
    'cream_floor2': ['#000000','#281830','#603858','#a87070',
                     '#d89888','#e0a890','#e8b8a0','#f8d0a8',
                     '#f8e0b0','#504058','#785878','#a08880',
                     '#502050','#a03898','#e870e0','#f8e0f0'],
    'cream_cliff0': ['#000000','#101028','#202040','#383858',
                     '#504868','#706080','#a88888','#d0a878',
                     '#f0d098','#103840','#187860','#88c848',
                     '#783838','#d07830','#f8c050','#f8f0c8'],
    'cream_cliff1': ['#000000','#101028','#182840','#283858',
                     '#385070','#587880','#88a090','#c8a878',
                     '#f0d098','#103840','#188060','#90d058',
                     '#602850','#b04088','#f89898','#f8f0d0'],
    'cream_cliff2': ['#000000','#180828','#301840','#482058',
                     '#603070','#804880','#b06888','#d89080',
                     '#f0c090','#282040','#305858','#68a868',
                     '#600858','#b820a8','#f878f0','#f8e8d8'],
    'cream_water': ['#000000','#101830','#183050','#103070',
                    '#104890','#1070a8','#1098c8','#20d0d8',
                    '#70f0e8','#d8f8f8','#188070','#90e070',
                    '#402848','#a050a8','#e880d8','#f8f8e8'],
})
SPECS = tuple(dict(spec) for spec in _WEATHERED.SPECS)
STYLE_NAME = 'Weathered Curdstone / continuous strata'
LADDER_DESIGNS = (6, 7, 8)
LADDER_NAMES = ('Stone Steps', 'Carved Ascent', 'Alternating Pins')
PHASES = _WATER.PHASES
EDGE_KINDS = ('solid_left','solid_right','toe',
              'outer_left','outer_right','inner_left','inner_right',
              'cap_left','cap_mid','cap_right','narrow')


def _canvas(stage=0,size=(16,16),fill=3,floor_bank=False):
    stage=max(0,min(2,int(stage)))
    image=Image.new('P',size,fill)
    bank=PALETTES[('cream_floor' if floor_bank else 'cream_cliff')+str(stage)]
    colors=[int(c[n:n+2],16) for c in bank for n in (1,3,5)]
    image.putpalette(colors+[0]*(768-len(colors)))
    return image,ImageDraw.Draw(image)


def _ink(draw, x, y, rows):
    """Stamp one native cluster. Dots leave the material below intact."""
    for dy, row in enumerate(rows):
        for dx, value in enumerate(row):
            if value != '.':
                draw.point((x + dx, y + dy), fill=int(value, 16))


def floor(stage=0, variant=0, path=False):
    """Powder, tiny pockmarks, and thyme pressed into warm sunlit chalk."""
    image, draw = _canvas(stage, fill=4, floor_bank=True)
    v = variant % 4
    if v == 1:
        _ink(draw, 1, 8, (
            '...555..',
            '.5556555',
            '55.333.5',
            '..36655.',
            '.5..5...',
        ))
    elif v == 2:
        _ink(draw, 8, 2, (
            '...5...',
            '.5555..',
            '..53.55',
            '...6...',
        ))
        _ink(draw, 4, 10, ('33.', '.55'))
    elif v == 3:
        _ink(draw, 2, 3, (
            '.6..5.',
            '.ba.6a',
            '3.aab3',
            '.3355.',
        ))
        _ink(draw, 9, 10, ('.555.', '55.55', '.33..', '..5..'))
    if path:
        # A worn, paler trail. Feather the ends; adjacent lanes don't
        # need a particular neighbor and never gain a raised border.
        _ink(draw, 0, 4, (
            '.....55.........',
            '...55555...5....',
            '55555566555555.5',
            '5655555555555655',
            '5555655556655555',
            '5555555555555555',
            '5.55555..5555..5',
            '....5......5....',
        ))
    return image


# Hanging ferns and clusters of hanging flowers. The bulbs are enclosed on the
# dark side, and the root appears to disappear into a wet seam in the rock.
_FERN = (
    '.....9...99...',
    '....ab9.9ba.9.',
    '.99.9aa9aa.9a9',
    '9baaa9a9aaba9.',
    '..9aabaaaa999.',
    '.9ba9a9aa9a9..',
    '9a999a9a9.99..',
    '.9.9a9.99.....',
    '...99.........',
)
_FLOWER = (
    '...9...9.',
    '.99a.9aa9',
    '9ab9aa9a.',
    '..9aa9.9.',
    '.9a9a.9..',
    '9a.9..c..',
    '.9.c.ced.',
    '.cced.dc.',
    'ed.dc..c.',
    'cc.......',
)


def panel(style=3, stage=0, kind='shelf', variant=0):
    """Seat the selected Weathered silhouettes on a dark return. The stone
    faces stay shared so the area can afford a complete 128px backing."""
    image = _WEATHERED.panel(3, 0, kind, variant)
    mask = _WEATHERED.panel_mask(3, 0, kind, variant)
    draw = ImageDraw.Draw(image)
    # A broken reflected edge below the chalk and a darker, solid contact
    # underneath. Work inside the original hand-cut silhouette.
    for x in range(2, image.width - 2):
        for y in range(image.height - 3, 1, -1):
            if not mask.getpixel((x, y)):
                continue
            if not mask.getpixel((x, y + 1)):
                draw.point((x, y), fill=1)
            elif not mask.getpixel((x, y + 2)):
                draw.point((x, y), fill=2)
            elif image.getpixel((x, y)) == 6 and image.getpixel((x, y + 1)) == 2:
                draw.point((x, y), fill=5)
    # The fitted panels use individual attachment points. Wider shoulders
    # carry a second, much smaller cluster on the opposite side.
    anchors = {
        'shelf': (((9, 11), (39, 16)), ((38, 10), (10, 15))),
        'fracture': (((60, 12), (17, 13)), ((39, 11), (69, 14))),
        'arch': (((9, 21), (43, 24)),),
        'compact': (((5, 14),), ((12, 14),)),
    }
    sites = anchors[kind][variant]
    for index, (x, y) in enumerate(sites):
        _ink(draw, x, y, _FLOWER if index else _FERN)
    if stage == 2:
        # Split the root at the summit. The creeping vein and the droop
        # stay attached to the same frond, never on the open field.
        x, y = sites[0]
        _ink(draw, x + 4, y + 1, ('..d..c', '...dc.', '.ceec.', 'cdc.d.', '.d..c.', 'c...d.'))
    return image


def panel_mask(style=3,stage=0,kind='shelf',variant=0):
    return _WEATHERED.panel_mask(3,0,kind,variant)


def backing(style=3, stage=0):
    """Continuous 128×48 basalt beds. Paint each fracture once across
    cell cuts, with short mineral planes instead of long vertical seams."""
    image, d = _canvas(stage, (128, 48))
    # Cool light on the upper planes. The rows overlap each other at the
    # side returns. A few small reflected facets echo the warm near ledges.
    for top, base in (
        ([(0,6),(14,6),(18,4),(29,4),(34,6),(52,6),(56,5),(72,5),(76,7),(84,7),
          (88,5),(102,5),(107,7),(120,7),(124,6),(127,6)],
         [(127,13),(114,13),(110,15),(94,15),(90,13),(68,13),(64,12),(48,12),
          (41,15),(33,15),(26,12),(16,12),(11,13),(0,13)]),
        ([(0,29),(8,29),(13,27),(34,27),(37,25),(57,25),(63,28),(74,28),(78,27),
          (100,27),(106,29),(127,29)],
         [(127,36),(110,36),(106,37),(91,37),(88,36),(74,36),(68,34),(55,34),
          (50,35),(42,35),(35,33),(18,33),(15,36),(0,36)]),
    ):
        d.polygon(top + base, fill=4)
    for seam in (
        [(0,18),(10,18),(15,16),(24,16),(32,19),(44,19),(52,16),(69,16)],
        [(82,18),(91,18),(98,20),(105,20),(112,18),(127,18)],
        [(0,40),(18,40),(23,38),(36,38),(46,41),(54,41)],
        [(59,39),(69,39),(73,41),(92,41),(96,42),(109,42),(116,40),(127,40)],
    ):
        d.line(seam, fill=2, width=2)
    for cleft in (
        [(15,5),(13,8),(14,11),(11,14),(11,16)],
        [(46,6),(43,10),(46,13),(44,19),(47,21)],
        [(79,5),(81,7),(78,12),(81,16)],
        [(109,8),(108,11),(110,13),(106,19)],
        [(26,28),(29,32),(27,36),(23,38)],
        [(61,28),(62,31),(59,35),(59,39)],
        [(93,27),(89,30),(92,35),(91,41)],
        [(120,27),(122,33),(119,37),(119,39)],
    ):
        d.line(cleft, fill=2, width=2)
        x,y = cleft[0]
        d.line((x - 4, y, x - 1, y), fill=5)
    for x, y, length in ((4,9,5),(29,10,9),(49,9,7),(70,12,3),(88,9,11),(112,11,5),
                         (8,32,5),(32,30,8),(47,28,5),(71,31,5),(99,33,7)):
        d.line((x, y, x + length, y), fill=5)
        d.line((x + 2, y + 1, x + length - 2, y + 1), fill=5)
        d.point((x - 2, y), fill=5)
    # Broken crystal lines follow the dampest parts of the horizontal seam.
    d.line([(17,17),(23,17),(32,20),(40,20)], fill=1)
    d.line([(66,40),(74,42),(84,42)], fill=1)
    _ink(d, 21, 13, _FERN)
    _ink(d, 30, 17, _FLOWER)
    _ink(d, 71, 36, _FERN)
    _ink(d, 106, 13, ('..aaa..', '.a99ab9', '999..99', '...9.9.'))
    if stage == 2:
        _ink(d, 84, 35, ('...c..', '...dc.', '..cecc', '...dc.', '.cdc..', 'dc....'))
    assert [image.getpixel((0,y)) for y in range(48)] == [image.getpixel((127,y)) for y in range(48)]
    return image


def filler(style=3,stage=0,kind='mid',variant=0):
    """Opaque small remnants with short material returns, never long poles."""
    if kind=='mid':return _canvas(stage)[0]
    if kind=='top':return edge(stage,'cap_mid',variant)
    if kind in ('base','bottom'):return edge(stage,'toe',variant)
    if kind=='left':return edge(stage,'solid_left',variant)
    if kind=='right':return edge(stage,'solid_right',variant)
    raise ValueError('unknown dynamic cliff filler '+kind)


def cave(stage=0):
    """Carved chapel with an inset dark threshold. Leave the full 16px
    opening clear for the actual barrier or stairs drawn by the engine."""
    image, d = _canvas(stage, (32, 48), fill=0)
    d.polygon([(0,47),(0,19),(3,14),(4,11),(10,6),(13,2),(18,2),(21,6),
               (27,11),(31,19),(31,47)], fill=1)
    # Individually cut voussoirs. The top of each block catches warm light;
    # the lower-right plane is in the shadow of the keystone above.
    blocks = (
        [(1,20),(4,13),(8,16),(6,22),(2,22)],
        [(5,12),(10,7),(13,13),(9,17)],
        [(11,7),(15,3),(15,12),(13,12)],
    )
    for side in range(2):
        for points in blocks:
            if side:
                points = [(31-x,y) for x,y in points]
            d.polygon(points, fill=4 if side else 5)
            d.line(points[:2], fill=6 if side else 8)
            d.line(points[2:4], fill=2)
            x,y = points[1]
            d.line((x, y+1, x, y+2), fill=5 if side else 7)
    for x in (1,25):
        for y in (23,30,37):
            d.rectangle((x,y,x+5,y+5), fill=4 if x==1 else 3)
            d.line((x,y,x+3,y), fill=6)
            d.line((x,y+1,x,y+4), fill=5)
            d.line((x+5,y+1,x+5,y+5), fill=2)
        for y in (20,42):
            d.rectangle((x-1,y,x+6,y+3), fill=2)
            d.line((x-1,y,x+5,y), fill=7)
            d.line((x,y+1,x+4,y+1), fill=5)
            d.line((x,y+2,x+1,y+2), fill=4)
    d.line([(7,42),(7,24),(9,19),(15,13),(16,13),(22,19),(24,24),(24,42)], fill=2)
    d.line([(8,43),(9,42),(13,42)], fill=2)
    d.line((6,45,25,45), fill=7)
    d.line((3,46,27,46), fill=4)
    d.line((9,46,19,46), fill=6)
    d.line((10,45,15,45), fill=8)
    # An amber seal and attached growths echo the mountain's flower beds.
    _ink(d, 11, 1, (
        '..111111..',
        '.18788761.',
        '1876666551',
        '176cddc461',
        '16cdeedc51',
        '.14dfed41.',
        '.14ceed41.',
        '..15dd31..',
        '...1441...',
        '....11....',
    ))
    _ink(d, 1, 12, _FLOWER)
    _ink(d, 24, 29, tuple(row[:8] for row in _FLOWER))
    _ink(d, 0, 39, ('...9..9', '.9a9.a9', '9abb9a.', '.9aaa9.', '9b9a9..', '.99....'))
    if stage == 2:
        _ink(d, 24, 12, ('.c...', '..c.c', '...dc', '..ec.', '..d..', 'c.c..', '.dc..'))
    return image


def _crown(draw, kind, variant):
    """The chalk crust comes over the edge in unequal lobes. No handhold
    cadence on a blocked rim; amber pinheads stay on the leaf mass."""
    _ink(draw, 0, 0, (
        '7777778777777777',
        '7888888877666787',
        '6766667665566676',
        '6566656665545666',
        '4544545554333455',
        '3433435443222343',
        '2322323432111232',
        '1221122321122231',
        '2112211211233312',
        '3223332123344332',
        '3344433234444433',
        '4454443244554444',
        '4444433244444444',
        '4433332233444334',
        '3333322333333333',
        '3333333333333333',
    ))
    if kind == 'cap_left':
        _ink(draw, 0, 0, ('4788.', '3578.', '2356.', '3234.', '3323.', '3332.'))
        _ink(draw, 1, 3, _FERN)
    elif kind == 'cap_right':
        _ink(draw, 10, 0, ('...774', '...652', '...523', '..4233', '..2333', '.23333'))
        _ink(draw, 4, 4, _FLOWER)
    elif variant == 1:
        _ink(draw, 2, 2, _FERN)
        _ink(draw, 7, 6, _FLOWER)
    elif variant == 2:
        _ink(draw, 1, 1, ('777766..', '6577766.', '5456665.', '3445554.', '2344432.'))
        _ink(draw, 8, 3, ('..9a99..', '.9abbb9.', '9a9aa9a9', '9.99a9.9', '...99...'))
    else:
        _ink(draw, 0, 3, ('.9a.9..', '9bab9a9', '99aaa99', '..9a99.', '...99..', '...9...'))


def contact(image, variant):
    # A little broken bounce light and mineral dust at the damp wall foot.
    # Keep the center contact connected to long-drop shade.
    draw = ImageDraw.Draw(image)
    _ink(draw, 0, 0, (
        '2222222222222222',
        '...22......2222.',
        '............2...',
    ))
    if variant % 2:
        _ink(draw, 6, 1, ('..9a9..', '9abb9a9', '.9a99a.', '..9..9.'))
        _ink(draw, 0, 11, ('...44...44.....4', '..444.44.44..444', '4444445444444444',
                            '4444544444445444', '4444444444444444'))
    else:
        _ink(draw, 2, 2, ('..4..', '.4544', '44...'))
        _ink(draw, 0, 11, ('4....44.......4.', '44..4444..44..44', '4444444444544444',
                            '4454444544444444', '4444444444444444'))
    return image


def edge(stage=0,kind='solid_left',variant=0):
    """Native stone caps, returns and corners in cream_cliff{stage}.

    All cells remain solid artwork.  A turned plane does not advertise a
    passable half-cell; the room generator owns the actual height/collision.
    Top/side joins share restrained inks3/4 and short light-facing shoulders.
    """
    if kind not in EDGE_KINDS:raise ValueError('unknown dynamic stone edge '+kind)
    image,draw=_canvas(stage)
    v=int(variant)&1
    if kind=='toe':
        _ink(draw, 0, 1, (
            '3333344433333333',
            '4444444444333444',
            '4445544444444444',
            '4444444433444544',
            '3344443333444443',
            '2333433323344433',
            '2233333323333332',
            '1222333222233322',
            '2122222122222211',
            '3211111222111132',
            '3322223333322333',
            '2333323334333322',
            '1122222223322211',
            '2221122222211122',
            '1111111111111111',
        ))
        _ink(draw, 4, 8, ('..9.9', '9.9ba', '9aa99', '.99..'))
    elif kind in ('cap_left','cap_mid','cap_right'):
        _crown(draw, kind, variant)
    elif kind=='narrow':
        draw.polygon([(0,5),(4,3),(9,3),(15,5),(15,8),(10,9),(4,8),(0,9)],fill=4)
        draw.line([(1,5),(5,4),(10,4),(14,5)],fill=5)
        draw.line([(0,11),(5,10),(10,12),(15,11)],fill=2)
    elif kind.startswith('outer_'):
        left=kind.endswith('left')
        if left:
            draw.polygon([(4,0),(15,0),(15,4),(8,4),(5,6),(4,10),(0,10),(1,5)],fill=4)
            draw.line([(4,1),(8,1),(15,1)],fill=6)
            draw.line([(3,4),(2,6),(2,8)],fill=5)
            draw.line([(6,5),(8,6),(15,6)],fill=2)
        else:
            draw.polygon([(0,0),(10,0),(14,4),(15,9),(11,10),(10,6),(6,4),(0,4)],fill=4)
            draw.line((0,1,9,1),fill=6)
            draw.line([(10,5),(12,7),(12,9)],fill=2)
            draw.line([(0,6),(5,6),(8,7)],fill=2)
        draw.polygon([(0,12),(5,11),(9,13),(15,12),(15,15),(0,15)],fill=4)
    elif kind.startswith('inner_'):
        left=kind.endswith('left')
        draw.polygon([(0,2),(5,2),(8,4),(15,3),(15,8),(10,9),(4,7),(0,8)],fill=4)
        draw.line([(0,10),(5,10),(9,12),(15,11)],fill=2)
        x=1 if left else 14
        draw.line((x,11,x,14),fill=2)
        if left:draw.line((3,11,6,11),fill=5)
    else:
        # Short overhangs at each indent. The far side is darker.
        draw.polygon([(0,3),(5,3),(8,5),(15,4),(15,9),(10,10),(5,8),(0,9)],fill=4)
        if kind == 'solid_left':
            _ink(draw, 0, 0, ('12..','123.','12..','2345','3455','2344','123.',
                              '123.','1234','1223','1122','123.','234.','3445','234.','123.'))
        else:
            _ink(draw, 11, 0, ('.3452','..342','..332','..343','..455','..445','.3445',
                               '..343','..232','..223','..332','33442','45553','34452','..342','..342'))
    return image


def ladder(design=0,stage=0,kind='mid'):
    return _CLIMBS.ladder(LADDER_DESIGNS[int(design)%3],stage,kind)


def foot_floor(design=0,stage=0):
    return _CLIMBS.foot_floor(LADDER_DESIGNS[int(design)%3],stage)


def ladder_mask(design=0,stage=0,kind='mid'):
    """Optional actual-carving alpha, avoiding an opaque32px shaft matte.

    Internal dark stone remains painted.  Only surroundings outside the cut
    treads, groove or pegs become transparent, so real backing beds can pass
    behind the climb while its existing CLIMB collision remains authoritative.
    The floor-foot can use the same mask on its separate floor-bank picture.
    """
    if kind not in ('top','mid','bottom'):
        raise ValueError('unknown carved climb segment '+kind)
    design=int(design)%3
    image=Image.new('L',(32,16),0);draw=ImageDraw.Draw(image)
    if design==0:
        for y in (2,10):draw.rectangle((7,y,24,min(15,y+5)),fill=255)
    elif design==1:
        draw.rectangle((6,0,25,15),fill=255)
    else:
        draw.rectangle((8,2,14,6),fill=255)
        draw.rectangle((17,10,23,14),fill=255)
    if kind=='top':
        draw.rectangle((2,0,29,1),fill=255)
        draw.rectangle((6,0,9,3),fill=255)
        draw.rectangle((22,0,25,3),fill=255)
    elif kind=='bottom':
        draw.rectangle((4,13,28,15),fill=255)
    return image


def masked_ladder(design=0,stage=0,kind='mid',floor_foot=False):
    """Native alpha version for the existing BG-ground blend cache."""
    image=(foot_floor(design,stage) if floor_foot and kind=='bottom' else
           ladder(design,stage,kind)).copy()
    mask=ladder_mask(design,stage,kind)
    image.putdata([ink if keep else 0 for ink,keep in zip(image.tobytes(),mask.tobytes())])
    return image


def fall(style=1,stage=0,width=1,kind='mid',phase=0):
    """Whitewater Ribbons. Offset adjacent columns so a 48px waterfall
    reads as one dancing sheet of water rather than three parallel pipes."""
    water = _WATER.fall(1, stage, width, kind, phase)
    draw = ImageDraw.Draw(water)
    for column in range(width):
        x = column * 16
        beat = (phase + column) % 4
        if kind == 'top':
            _ink(draw, x + 2, 0, (
                '656667767655',
                '788877888677',
                '898998889888',
                '788797788879',
                '.78.8..68.78',
            ))
            draw.point((x + 4 + beat * 2, 2), fill=15)
        elif kind == 'bottom':
            _ink(draw, x + 2, 8, (
                '.......8....',
                '...8..78..7.',
                '.787..798.8.',
                '789887899889',
                '998998998998',
                '887888788887',
                '677788756677',
                '455655556654',
            ))
            _ink(draw, x + 3 + beat * 2, 9 - beat % 2, ('..9.', '.988', '9f99'))
        else:
            # The staggered wakes join vertically. The bank is reserved
            # for little green overhangs where water meets wet rock.
            for offset, start, inks in (
                (3, 6, '88987788877'), (4, 0, '8999987777788887'),
                (5, 3, '889877'), (6, 2, '6776'), (7, 8, '444445'),
                (9, 0, '7766666777766'), (10, 5, '7888877677776766'),
                (11, 2, '677876'), (12, 9, '67876'),
            ):
                for dy, ink in enumerate(inks):
                    draw.point((x + offset, (start + beat * 4 + dy) % 16), fill=int(ink))
            if column:
                draw.line((x, 0, x, 15), fill=4)
    if kind == 'top':
        _ink(draw, 0, 0, ('abbaa', 'aba2a', '1a2.2', '12...'))
        _ink(draw, water.width-4, 0, ('abaa', '2aba', '.2a2', '..22'))
    elif kind == 'mid':
        _ink(draw, 0, 3, ('2..', 'a2.', 'ba2', 'a2.', 'a..', '2..'))
        _ink(draw, water.width-3, 9, ('.22', '.aa', '2ab', '.2a', '..2'))
    else:
        _ink(draw, 0, 11, ('b2.', 'aa2', '2a2', '122', '112'))
        _ink(draw, water.width-3, 11, ('.ab', '2aa', '.2a', '.22', '221'))
    return water


def pool(style=1,stage=0,phase=0):
    return _WATER.pool(1,stage,phase)
