"""Grounded forest matter for the room-cohesion pass, profile32 only.

Native indexed drawings, transparent local contacts, restrained material planes.
The forest, carry and treasure paintings use matching physical palettes.
"""
from functools import lru_cache
from PIL import Image, ImageDraw
import forest_concepts_v2_props as BASE
import forest_treasures as TREASURE

BG_PALETTE_ALIASES = {name: list(colors) for name, colors in BASE.BG_PALETTE_ALIASES.items()}
# The carried fern uses the cloak's OBJ bank. Keep the same viridian
# ramp in both copies; other object families use independent banks.
BG_PALETTE_ALIASES['forest_obj_foliage'][2:8] = [
    '#082840', '#084048', '#086058', '#109068', '#40b848', '#a0e860'
]
TILE_NAMES = BASE.TILE_NAMES
FRAME_NAMES = BASE.FRAME_NAMES
ANCHORS = BASE.ANCHORS
RETAINED_TILE_NAMES = frozenset({'relic', 'door_open'})
OWNED_TILE_NAMES = TILE_NAMES - RETAINED_TILE_NAMES
LIFT_NAMES = {'bush':'bush','rock_small':'rock','boulder':'boulder','myst_pot':'pot'}


def supports_tile(name):
    return name in TILE_NAMES


def supports_frame(sheet, frame):
    return BASE.supports_frame(sheet, frame)


def paint_frame(sheet, frame, variant=1):
    if sheet == 'interactiveentry':
        return TREASURE.entry(frame)
    if sheet == 'interactivechest':
        return TREASURE.chest(frame)
    if sheet == 'lift':
        return TREASURE.carry(frame)
    if sheet == 'forestlandmark':
        return landmark(frame, variant)
    raise KeyError((sheet, frame))


landmark = TREASURE.landmark


def canvas(w=16, h=16):
    image = Image.new('P', (w, h), 0)
    return image, ImageDraw.Draw(image)


def _contact(d, x0=2, x1=13, y=14, ink=1):
    # An attached, short contact mass; exterior alpha is real local ground.
    d.line([(x0+1, y), (x1-1, y)], fill=ink)
    if x1-x0 > 7:
        d.line([(x0+3, y+1), (x1-3, y+1)], fill=ink)


def _rock(name):
    im, d = canvas()
    if name == 'mossy_stone':
        # This ID is walkable: a sunk low flagstone, not another tall boulder.
        d.polygon([(2,9),(5,6),(11,6),(14,9),(12,12),(5,13),(2,11)], fill=2)
        d.polygon([(3,9),(6,7),(11,7),(13,9),(10,11),(5,12)], fill=4)
        d.line([(5,8),(8,7),(10,7)], fill=5)
        d.line([(4,11),(7,11),(8,10)], fill=3)
        return im, 'forest_obj_stone'
    # Eroded faces and iron staining distinguish these rocks from smooth
    # liftable stones. No ink fracture reaches across their crowns.
    if name == 'rock2':
        drawing = """
        ................
        ................
        ......11111.....
        ....116665511...
        ...17665454441..
        ..166554344431..
        .16555444553331.
        1644444554433311
        1455544334333221
        1343333433323221
        1332322323223221
        123223322222321.
        .1222232232221..
        .1a1112221111...
        ..19911221991...
        ....11111111....
        """
    elif name == 'rock3':
        drawing = """
        ......111.......
        ....11655111....
        ...1766555541...
        ..176545444431..
        ..154445434331..
        ..143443223231..
        .12333766655321.
        .11116555444421.
        ..1465544544431.
        .166554434434431
        1555443334433321
        1444333322332221
        133223322223221.
        .1222211222211..
        ..11a19911191...
        ....11111111....
        """
    else:
        drawing = """
        ................
        .......1111.....
        ....11165551....
        ...1766554551...
        ..175554545541..
        ..165544544541..
        .15554453444331.
        .13444433443331.
        144434333333231.
        1433433333232231
        1332322332232231
        1222322322222221
        .12223322222191.
        .19a22221119991.
        ..119111199111..
        ....1111111.....
        """
    TREASURE.stamp(im,0,0,drawing)
    if name == 'sick_rock':
        d.line([(10,5),(12,6),(12,9),(10,10)], fill=3)
        d.line([(3,10),(5,11),(6,10)], fill=5)
    return im, 'forest_obj_stone'


def _stump(sick=False):
    im, d = canvas()
    _contact(d, 0, 15, 14)
    if sick:
        TREASURE.stamp(im,0,0,"""
            ................
            .....111111.....
            ...11bbbbba11...
            ..1baaa9aaaba1..
            ..1ba995665aa1..
            ..1abb99a6da91..
            ..18aabba56581..
            ...1a98986591...
            ...1b9895d891...
            ..11b99565991...
            .1a9a8955a8a91..
            18aa98565889a91.
            1a9985958a89891.
            .18856989a18991.
            .1159118911111..
            ...11111111.....
        """)
        return im, 'blight'
    TREASURE.stamp(im,0,0,"""
        ................
        .....111111.....
        ...11ccccbb11...
        ..1cbaaabbcba1..
        ..1cbaabbabba1..
        ..1bcbaaaab991..
        ..18abbba99881..
        ...1b998ba891...
        ...1a988aa891...
        .1.1a988a9891...
        171ba998998aa1..
        157a98989989a91.
        155498a989899891
        .1341b998981981.
        .1181991888111..
        ...11111111.....
    """)
    return im, 'foliage'


@lru_cache(None)
def log_group(variant=1, orientation='h', opaque=False):
    im, d = canvas(32, 16)
    # A broken branch, exposed rings at the cut and two sprays of moss.
    TREASURE.stamp(im,0,0,"""
        .............11.................
        ............1ba1.....11.........
        ....11111111ab91111117611111....
        ..11cbbbcbbbbbaaaaab6765aaa11...
        .1ccbbaabccbaaa9999565549ab9a1..
        1ccbaa9bbabbbbaaaaa9465399ba991.
        1cba9aba9a99aaabbbb9943299998a91
        1cbaabca99888899999a999889998991
        1bcba9ba98989aaa999999a999988991
        1abcbaba98999999a999889aaa988981
        1abbbaaa8988aa99999898889999881.
        18abaaa998998899988889998889981.
        .18aa9998988888888999888998881..
        ..188888888888888888888888881...
        ...1111111111111111111111111....
        .......111111111111111111.......
    """)
    if orientation == 'v':
        im = im.transpose(Image.Transpose.ROTATE_270)
    elif orientation != 'h':
        raise ValueError(orientation)
    return im, 'foliage'


def _bones(sick=False):
    im, d = canvas()
    d.line([(3,12),(10,12)], fill=2)
    # A low connected rib group. It no longer resembles a white pickup icon.
    d.arc((3,5,11,13), 175, 345, fill=4, width=2)
    d.arc((3,4,11,12), 175, 345, fill=6)
    d.line([(5,7),(5,10)], fill=5)
    d.line([(8,6),(8,10)], fill=5)
    d.line([(10,7),(10,9)], fill=5)
    d.line([(4,6),(6,5)], fill=7)
    if sick:
        d.line([(8,9),(10,10),(10,12)], fill=3)
    return im, 'forest_obj_stone'


def _fence():
    im, d = canvas()
    # No borrowed rectangular grass color: the local floor supplies all gaps.
    for x, top in ((1,2),(11,1)):
        d.rectangle((x,top,x+3,15), fill=8)
        d.line([(x+1,top+1),(x+1,14)], fill=10)
        d.line([(x+2,top+1),(x+2,top+4)], fill=11)
    d.polygon([(0,6),(15,5),(15,8),(0,9)], fill=8)
    d.line([(0,6),(7,6),(12,5),(15,5)], fill=10)
    d.line([(1,9),(14,8)], fill=1)
    return im, 'foliage'


def _stonework(name):
    im, d = canvas()
    _contact(d, 0, 15, 14)
    if name == 'statue':
        d.polygon([(3,13),(5,8),(4,4),(6,1),(10,1),(12,4),(11,8),(13,13)], fill=1)
        d.polygon([(5,12),(6,8),(5,4),(7,2),(9,2),(10,4),(9,8),(11,12)], fill=4)
        d.line([(6,5),(7,2),(8,2)], fill=6)
        d.line([(6,7),(8,8),(10,7)], fill=3)
        d.polygon([(1,12),(13,12),(15,14),(2,15),(0,14)], fill=3)
        d.line([(2,12),(11,12)], fill=6)
        d.line([(7,4),(7,6)], fill=7)
    elif name == 'pillar':
        d.polygon([(2,3),(5,1),(8,2),(10,0),(13,2),(13,13),(15,14),(14,15),(1,15),(0,14),(2,12)], fill=1)
        d.rectangle((3,3,12,12), fill=4)
        d.line([(3,3),(3,11)], fill=6)
        d.line([(6,3),(11,3)], fill=5)
        d.line([(8,5),(7,8),(9,10)], fill=3)
        d.line([(2,13),(12,13)], fill=5)
        d.line([(4,14),(13,14)], fill=3)
    else:
        d.polygon([(0,4),(3,2),(6,3),(8,1),(13,2),(15,4),(15,14),(0,14)], fill=2)
        d.polygon([(0,4),(4,3),(7,4),(9,2),(13,3),(15,5),(15,8),(0,8)], fill=5)
        d.line([(1,4),(4,3),(6,4)], fill=6)
        d.rectangle((0,8,15,12), fill=4)
        d.line([(0,9),(15,9)], fill=3)
        d.line([(6,4),(6,7)], fill=3)
        d.line([(10,10),(10,12)], fill=2)
        d.line([(0,13),(15,13)], fill=2)
        d.line([(1,11),(3,11)], fill=5)
    return im, 'forest_obj_stone'


def _thorns():
    im, d = canvas()
    # A hooked thorn silhouette. A thin line of exposed sap links the
    # tangled branches so the three-cell barrier reads as one obstruction.
    TREASURE.stamp(im,0,0,"""
        ................
        ...1.......11...
        ...11..1..1d1...
        ...1d11911651...
        .1.16a1a15a1..1.
        .1115b185a91.11.
        .1596a95b891161.
        ..18595a8959651.
        1115995a89d6a111
        1566969895696655
        559d65956d59a965
        1958596d55989851
        15a96d5598a89591
        .1a5659a919a591.
        .1195a911119911.
        ..11111....111..
    """)
    return im, 'blight'


def _crack():
    im, d = canvas()
    d.polygon([(0,6),(3,2),(9,1),(13,3),(15,7),(15,13),(12,15),(2,15),(0,12)], fill=1)
    d.polygon([(1,6),(4,3),(9,2),(12,4),(14,7),(13,12),(10,14),(3,13),(1,11)], fill=4)
    d.polygon([(2,6),(5,3),(9,3),(11,5),(8,8),(3,9)], fill=6)
    d.line([(3,5),(5,3),(8,3)], fill=7)
    fracture = [(9,2),(8,6),(10,8),(7,10),(8,14)]
    d.line(fracture, fill=1, width=2)
    d.line([(8,6),(4,6),(3,9)], fill=1)
    d.line([(10,8),(13,9)], fill=1)
    d.line([(7,3),(7,5)], fill=8)
    d.line([(6,10),(6,12)], fill=7)
    return im, 'forest_obj_stone'


def _web():
    im, d = canvas()
    # Connected stretched silk: the supports are secondary, the light net is
    # one clear burnable sheet, with large open windows revealing local floor.
    for p in ([(0,2),(2,1),(3,4)], [(13,1),(14,3),(15,2)], [(0,13),(2,12),(3,15)], [(13,14),(14,12),(15,14)]):
        d.line(p, fill=3, width=2)
    hub = (8,8)
    for p in ((1,2),(7,0),(14,2),(15,9),(13,14),(6,15),(1,13),(0,7)):
        d.line([p,hub], fill=6)
    d.line([(3,4),(7,3),(12,4),(13,8),(11,12),(6,13),(3,11),(2,7),(3,4)], fill=7)
    d.line([(5,6),(8,5),(11,6),(11,9),(9,11),(6,10),(5,8),(5,6)], fill=6)
    d.line([(3,4),(7,3),(10,4)], fill=8)
    d.line([(5,6),(8,5)], fill=8)
    d.line([(1,13),(3,11),(4,10)], fill=8)
    d.line([(13,8),(15,9)], fill=8)
    return im, 'forest_obj_stone'


def _lock():
    im, d = canvas()
    # The real forest gate has one shared16x32 keylock OBJ across its paired
    # cells. This BG frame deliberately has no duplicate tiny keyholes.
    for x in (1,12):
        d.rectangle((x,1,x+2,15), fill=8)
        d.line([(x,2),(x,13)], fill=10)
        d.line([(x+1,2),(x+1,6)], fill=11)
    for top in (3,10):
        d.rectangle((0,top,15,top+3), fill=8)
        d.line([(0,top),(14,top)], fill=10)
        d.line([(2,top+1),(11,top+1)], fill=9)
    d.line([(3,12),(12,5)], fill=8, width=3)
    d.line([(3,11),(11,5)], fill=10)
    return im, 'foliage'


def _plate(down=False):
    im, d = canvas()
    d.polygon([(0,8),(3,5),(12,5),(15,8),(15,12),(13,15),(3,15),(0,12)], fill=1)
    d.polygon([(1,8),(4,6),(11,6),(14,8),(14,12),(12,14),(3,14),(1,12)], fill=3)
    top = 6 if down else 2
    d.polygon([(2,top+3),(5,top),(11,top),(13,top+3),(12,top+7),(4,top+7),(2,top+5)], fill=1)
    d.polygon([(3,top+3),(5,top+1),(11,top+1),(12,top+3),(11,top+5),(5,top+5),(3,top+4)], fill=12 if down else 6)
    d.line([(4,top+2),(5,top+1),(10,top+1)], fill=14 if down else 8)
    d.line([(6,top+3),(9,top+3)], fill=14 if down else 4)
    d.line([(6,14),(9,14)], fill=15 if down else 2)
    return im, 'forest_obj_stone'


def _lantern(phase=0, censer=False, lit=True):
    im, d = canvas()
    if censer:
        _contact(d, 2, 13, 14)
        d.polygon([(2,9),(13,9),(12,12),(9,14),(10,15),(5,15),(6,14),(3,12)], fill=1)
        d.line([(3,10),(12,10)], fill=13)
        d.line([(4,11),(6,12),(9,12),(11,11)], fill=11)
        d.line([(6,14),(9,14)], fill=11)
        if lit:
            d.polygon([(6,10),(4,7),(6,4),(7,1+phase%2),(9,5),(11,7),(10,10)], fill=12)
            d.polygon([(6,9),(6,6),(8,3+phase%2),(9,7),(9,9)], fill=14)
            d.line([(7,8),(7,6)], fill=15)
        else:
            d.line([(5,9),(10,9)], fill=3)
            d.point((7,9), fill=11)
        return im, 'forest_obj_stone'
    TREASURE.stamp(im,0,0,"""
        ..1111111111....
        .1dbddccbba1....
        .1ba99991191....
        .1a91a91.1d1....
        .1a9191.1bbb1...
        .1b911.1ebdc91..
        .1a91..1cfef91..
        .1a91..1bfef91..
        .1b91..1acec91..
        .1a91..1bcdb91..
        .1a91...19a91...
        .1b91....111....
        1edca1..........
        1aa991..........
        1bbba1..........
        .1111...........
    """)
    if phase % 2:
        d.line((9,6,9,8),fill=15)
        d.point((11,7),fill=13)
    return im, 'forest_obj_stone'


def _fungus():
    im, d = canvas()
    # Attached translucent shelf caps grow upwards from a shared root.
    TREASURE.stamp(im,0,0,"""
        ................
        ........11......
        .......1dd1.....
        ......17d661....
        .....1d666651...
        .....16555551...
        ..11.1a89a981...
        .1d71..1ba1.11..
        1d6661.1a91d761.
        165551.1a1d66651
        .1a91.19a155551.
        .1b91198591aa1..
        .1aaa85569891...
        112985dd599921..
        122995655992221.
        .1112211122111..
    """)
    return im, 'blight'


def _shrine_pad():
    im, d = canvas()
    d.polygon([(1,8),(4,5),(11,5),(15,8),(13,13),(9,15),(3,14),(0,11)], fill=2)
    d.polygon([(2,8),(5,6),(11,6),(13,8),(12,11),(8,13),(3,12)], fill=4)
    d.line([(3,7),(6,6),(10,6)], fill=6)
    d.line([(3,11),(6,12),(10,12)], fill=3)
    d.line([(6,8),(7,10),(10,8)], fill=11)
    return im, 'forest_obj_stone'


def _spring(phase=0):
    im, d = canvas()
    d.polygon([(0,7),(3,3),(11,3),(15,6),(15,12),(11,15),(3,15),(0,12)], fill=2)
    d.polygon([(1,7),(4,4),(10,4),(14,7),(13,11),(10,13),(4,13),(1,11)], fill=4)
    d.line([(2,6),(5,4),(10,4)], fill=6)
    d.polygon([(3,7),(6,6),(11,7),(12,10),(9,12),(5,11),(3,9)], fill=2)
    d.line([(4+phase%2,8),(8+phase%2,8)], fill=7)
    d.line([(7-phase%2,10),(10-phase%2,10)], fill=5)
    return im, 'forest_obj_stone'


def _mouth(style):
    im, d = canvas()
    if style == 'cave':
        d.polygon([(0,9),(3,3),(6,1),(11,2),(15,7),(15,15),(0,15)], fill=2)
        d.line([(1,8),(4,3),(7,2),(10,3)], fill=6)
        d.polygon([(3,15),(3,8),(6,5),(10,5),(13,9),(13,15)], fill=1)
        return im, 'forest_obj_stone'
    d.polygon([(0,8),(3,2),(8,0),(13,3),(15,9),(15,15),(0,15)], fill=8 if style == 'hollow' else 2)
    d.polygon([(3,15),(3,8),(6,4),(10,4),(13,8),(13,15)], fill=1)
    if style == 'hollow':
        d.line([(2,8),(4,3),(7,2)], fill=10)
        d.line([(12,4),(14,9),(14,13)], fill=9)
    else:
        d.line([(2,7),(4,3),(7,1)], fill=5)
        d.line([(12,3),(14,7)], fill=6)
    return im, 'foliage'


def _chest_tile(opened=False):
    im, d = canvas()
    _contact(d, 0, 15, 14)
    d.polygon([(1,7),(14,7),(14,13),(12,15),(3,15),(1,13)], fill=1)
    d.rectangle((2,8,13,12), fill=4)
    d.line([(2,12),(12,13)], fill=3)
    if opened:
        d.rectangle((2,2,13,7), fill=2)
        d.line([(2,2),(13,2),(13,7)], fill=5)
        d.rectangle((3,7,12,10), fill=1)
    else:
        d.polygon([(1,7),(2,3),(5,1),(11,1),(14,4),(14,8)], fill=5)
        d.line([(3,3),(5,2),(10,2)], fill=6)
        d.line([(2,8),(13,8)], fill=2)
    d.line([(4,3),(4,12)], fill=7)
    d.line([(11,3),(11,12)], fill=7)
    d.rectangle((7,8,9,10), fill=9)
    d.point((7,8), fill=11)
    return im, 'gold'


@lru_cache(None)
def paint_tile(name, phase=0, variant=1):
    if name not in TILE_NAMES:
        raise KeyError(name)
    if name in LIFT_NAMES:
        return TREASURE.carry(LIFT_NAMES[name], standing=True)
    if name in RETAINED_TILE_NAMES:
        image, bank = BASE.paint_tile(name, phase, 1)
        return image.copy(), bank
    if name in ('hlog_0','hlog_1','log'):
        image, bank = log_group()
        x = 16 if name == 'hlog_1' else 0
        return image.crop((x,0,x+16,16)), bank
    if name in ('rock','rock2','rock3','mossy_stone','sick_rock','cave_prop'):
        return _rock(name)
    if name in ('stump','sick_stump','hollow_prop','thicket_prop'):
        return _stump(name == 'sick_stump')
    if name in ('bones','sick_bones'):
        return _bones(name == 'sick_bones')
    if name == 'fence':
        return _fence()
    if name in ('pillar','ruin_wall','statue'):
        return _stonework(name)
    if name == 'thorn':
        return _thorns()
    if name == 'crack':
        return _crack()
    if name == 'web':
        return _web()
    if name == 'door_locked':
        return _lock()
    if name in ('myst_switch','myst_switch_down'):
        return _plate(name.endswith('_down'))
    if name in ('torch','torch_lit'):
        return _lantern(phase, censer=True, lit=name.endswith('_lit'))
    if name == 'lantern_post':
        return _lantern(phase)
    if name == 'blight_crystal':
        return _fungus()
    if name == 'shrine_plate':
        return _shrine_pad()
    if name in ('myst_spring','cave_spring','hollow_spring','thicket_spring'):
        return _spring(phase)
    if name.startswith('mouth_'):
        return _mouth(name.split('_')[1])
    if name in ('chest','chest_open','myst_chest','myst_chest_open'):
        return _chest_tile(name.endswith('_open'))
    if name == 'stairs_down':
        im, d = canvas()
        d.polygon([(1,5),(4,2),(12,2),(15,5),(14,14),(1,14)],fill=2)
        d.polygon([(3,6),(5,4),(11,4),(13,6),(12,13),(3,13)],fill=1)
        for x,y,length in ((4,6,8),(5,9,7),(6,12,6)):
            d.line([(x,y),(x+length-1,y)],fill=5)
            d.point((x,y),fill=6)
        return im, 'forest_obj_stone'
    raise AssertionError(('uncovered forest prop', name))


def validate():
    import json
    from pathlib import Path
    specs = {m['name']:m for m in json.loads(Path(__file__).with_name('reboot_contracts.json').read_text())['tiles']}
    native = 0
    for name in sorted(TILE_NAMES):
        for phase in range(specs[name]['frames']):
            image, _ = paint_tile(name, phase)
            assert image.mode == 'P' and image.size == (16,16)
            assert set(image.tobytes()) <= set(range(16))
            native += 1
    sizes = {'lift': (16, 16), 'interactiveentry': (32, 64),
             'interactivechest': (32, 32), 'forestlandmark': (16, 32)}
    for sheet, names in FRAME_NAMES.items():
        distinct = set()
        for frame in names:
            image, _ = paint_frame(sheet, frame)
            assert image.mode == 'P' and image.size == sizes[sheet]
            assert image.getbbox() and image.getextrema()[1] < 16
            distinct.add(image.tobytes())
        assert len(distinct) == len(names), (sheet, 'duplicate art')
    carried = []
    for tile, frame in LIFT_NAMES.items():
        bg, _ = paint_tile(tile)
        obj, _ = paint_frame('lift',frame)
        assert bg.tobytes() == obj.tobytes(), (tile, 'carry identity changed')
        carried.append(tile)
    return {'native_prop_frames':native, 'redrawn_tile_ids':len(OWNED_TILE_NAMES),
            'retained_tile_ids':sorted(RETAINED_TILE_NAMES), 'exact_carry_pairs':carried,
            'shared_OBJ_frames':'paired terrain and carried sprites', 'extra_palette_banks':0}
