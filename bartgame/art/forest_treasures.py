"""Field objects for Forest 32. All coordinates are final cartridge pixels.

The carried pictures alias the very same drawings as the standing objects.
The voids are black ink rather than transparency so a moving bank or a tree
behind an entrance never shines through. Keep both foot and door anchors.
"""
from PIL import Image, ImageDraw


def canvas(w, h):
    im = Image.new('P', (w, h))
    return im, ImageDraw.Draw(im)


def stamp(im, x0, y0, rows, remap=None):
    """Stamp an indexed drawing, treating empty pixels as cutouts."""
    px = im.load()
    for y, row in enumerate(rows.split()):
        for x, ink in enumerate(row):
            if ink != '.':
                px[x+x0, y+y0] = int(remap.get(ink, ink) if remap else ink, 16)


# Pointed fern fronds, different facets for each of the two rock weights,
# and a cooper-glazed jar. Keep all four silhouettes distinct at 1x.
LIFT = {
    'bush': ('bugs', 'forest_obj_foliage', """
        ................
        ......11...1....
        ..11.1751.161...
        .176117651561...
        .15751665154111.
        115675165145761.
        165466455457631.
        .155355343643411
        1233455763436551
        144663576466541.
        .135456551431211
        1255136514553431
        143246532144531.
        .13234313434221.
        ..122322222111..
        ....1111111.....
    """),
    'rock': ('iron', 'forest_obj_stone', """
        ................
        ................
        ................
        ................
        .......1111.....
        .....1166551....
        ....178865551...
        ...1787665541...
        ...16566554431..
        ..154544433231..
        ..144344333221..
        ..13433323221...
        ...1223222211...
        ....11222211....
        .....111111.....
        ................
    """),
    'boulder': ('iron', 'forest_obj_stone', """
        ................
        .....111111.....
        ....177766511...
        ...18876655551..
        ..1876666555541.
        ..1675554555541.
        .17545444334441.
        .164455443343431
        1653444433234331
        1543444332324331
        1443444332323321
        1332333322233221
        132223322122221.
        .1222222112221..
        ..11222111211...
        ....1111111.....
    """),
    'pot': ('gear', 'gold', """
        ................
        ................
        .....111111.....
        ...116aa98811...
        ...19b3222371...
        ...1869988741...
        ....13443321....
        ...1566543321...
        ..16a655543321..
        .15bb9655544311.
        .1a988a88988771.
        .17656565554331.
        ..156555543321..
        ..144444433221..
        ...1233333221...
        ....11111111....
    """)
}


def carry(name, standing=False):
    obj, bg, picture = LIFT[name]
    im, _ = canvas(16, 16)
    stamp(im, 0, 1 if name == 'rock' else 0, picture)
    return im, bg if standing else obj


def chest(frame):
    """Polished hinges catch the light at the roll of the lid. The open
    chest retains its body and feet but loses the clasp, showing a cavity."""
    im, d = canvas(32, 32)
    tier = frame.split('_')[0]
    opened = frame.endswith('_open')
    alternate = frame.startswith('wooden_b')
    # Coffer construction: wood, brass and relic. A limited family of
    # enamels leaves the illumination and hinge construction intact.
    match = {
        'wooden': {'a':'9','9':'8','8':'7','7':'4','b':'a'} if not alternate
                  else {'a':'9','9':'8','8':'7','7':'4','b':'a','6':'5','5':'4','4':'3'},
        'brass': {},
        'relic': {'3':'1','4':'d','5':'e','6':'e'},
    }[tier]
    stamp(im, 4, 19, """
        .1111111111111111111111.
        .1461971665555551881331.
        .1541a71665554441971431.
        .1421871333333331881321.
        .1361981655555441971331.
        .1561a71665444441871431.
        .1431981444433331871321.
        .1431871222222221771221.
        .1221771777777771771221.
        ..11211111111111111211..
        ...111............111...
    """, match)
    if opened:
        stamp(im, 4, 3, """
            ....1111111111111111....
            ..116ab9aaa99a999a9811..
            .169b8611111111118b9781.
            .1985335555555444333891.
            .1834434434334344333281.
            .1834243323323333333281.
            .1934333433343333333271.
            .1833333333333333322271.
            .1872222222222222222271.
            .1788222222222222227771.
            .1737888888888888873371.
            .1bb9888888888888889971.
            .1a71111111111111111771.
            .1811111111111111111171.
            .1a11111111111111111181.
            .1911111111111111111181.
            .1b98888888888888889881.
            .1971a71111221111881771.
        """, match)
        if tier == 'relic':
            stamp(im, 13, 6, '..99.. .9ee9. 9e11e9 .9ee9. ..99..')
    else:
        stamp(im, 4, 9, """
            ....1111111111111111....
            ...16ab9666666659a981...
            ..161ba1666655551a9961..
            .16b1c91666565551a91651.
            .1651a81655555551981441.
            16551a816655554519815441
            155419715555544418714431
            144318714444443318714321
            133318713333333317713221
            1a9989888888888888888771
            118111111111111111111811
            .1331971333333331971331.
        """, match)
        if alternate:
            # A third rib on the coopered version and matching endgrain.
            d.line((16,10,16,16),fill=2)
            d.line((15,10,15,16),fill=6)
            d.line((6,18,6,24),fill=7)
            d.line((7,19,7,25),fill=8)
        if tier == 'relic':
            stamp(im, 11, 13, """
                ....11....
                ...1bb1...
                ..1a9a91..
                .1a9ff891.
                1b9fbbf891
                1a8f99f881
                .198ff871.
                ..198871..
                ...1971...
                ....11....
            """)
        else:
            stamp(im, 13, 16, """
                111111
                1cbba1
                1a1191
                1a1191
                191181
                198871
                .1111.
            """, match)
    return im, 'gear'


def _cave(im, d):
    # Vault made of separately lit trapezoidal blocks with a gold-set
    # keystone. The warmer mossy top plane is narrow on the far side.
    d.polygon([(0,60),(0,31),(3,26),(4,24),(11,19),(19,18),(26,22),
               (31,30),(31,61),(1,61)],fill=1)
    for side in (0, 1):
        x = 24*side
        for i, y in enumerate((33,41,49)):
            stamp(im,x,y,"""
                .111111.
                17655541
                16454431
                15444431
                15443331
                14433331
                13333221
                .111111.
            """, {'7':'5','6':'4','5':'3','4':'3','3':'2'} if side else None)
            d.line((x+2+(i&1),y+2,x+4+(i&1),y+2),fill=5 if side else 6)
            d.point((x+3,y+3+i),fill=4 if side else 5)
        stamp(im,x,55,"""
            .111111.
            17666551
            16554431
            14433321
            13444431
            13333321
            12222221
        """)
    stamp(im,0,18,"""
        .............111111.............
        ..........111766665111..........
        ........11651866555165111.......
        ......11676518877651555441......
        .....1776654176654415544431.....
        ....176655541755544155344331....
        ...17655554416554441533444331...
        ...16544433315433421433443331...
        ..175443333311cb98114333322331..
        ..165431122211aa87112221133331..
        .176442211111188771111112233321.
        .1655511.....111111.....1123321.
        177655441..............143344331
        165544431..............134333321
        145444331..............133333221
        144333321..............123333221
        133333221..............122222221
        .1111111................1111111.
    """)
    # Narrow illuminated inner lip contrasts against the dark recess.
    d.line([(8,46),(8,34),(10,30),(13,28)],fill=2,width=2)
    d.line([(22,46),(22,32),(19,29)],fill=2)
    d.line((15,25,15,27),fill=15)
    d.line((16,26,16,27),fill=13)
    for y,c in ((58,2),(59,3),(60,4),(61,5)):
        d.line((8,y,23,y),fill=c)
    d.line((9,61,15,61),fill=7)
    d.line((11,59,13,59),fill=4)
    d.line((18,60,21,60),fill=3)
    for x,y in ((2,43),(4,31),(22,23),(27,50),(1,58)):
        d.line((x,y,x+1,y),fill=11)
        d.point((x+2,y+1),fill=10)


def _leaf_cluster(im, x, y, remap):
    stamp(im,x,y,"""
        ...11...1..
        ..1671.151.
        1145611551.
        16535115411
        .1544451561
        11431455541
        1554414321.
        .143431211.
        ..121211...
        ...11......
    """, remap)


def _grove(im,d,style):
    # A crooked, buttressed root arch. The wood is gnarled in the old
    # hollow, and almost obscured by the leaf sprays on a thicket door.
    thicket = style == 'thicket'
    bark = [1,8,9,10,11,12] if thicket else [1,2,3,4,5,6]
    d.polygon([(0,62),(0,54),(1,41),(0,35),(0,29),(5,24),(9,20),
               (17,18),(25,21),(30,26),(31,30),(29,43),(30,53),
               (31,59),(31,62),(25,61),(5,61)],fill=1)
    def stripe(points, ink, width):
        d.line(points,fill=bark[ink],width=width,joint='curve')
    stripe([(3,56),(6,47),(4,38),(4,32),(9,26),(16,22),(22,24),
            (27,29),(26,41),(27,55)],2,6)
    stripe([(2,59),(2,55),(5,48),(3,38),(3,31),(9,25),(16,21),(22,23),
            (28,29),(27,38),(27,52),(30,58)],3,3)
    stripe([(1,57),(4,51),(4,47),(2,39),(2,31),(8,25),(13,22),(18,21)],4,2)
    stripe([(5,33),(12,26),(16,24),(22,26),(26,31)],1,2)
    stripe([(8,31),(13,27),(19,26),(22,27)],3,1)
    stripe([(7,25),(11,22),(17,20)],5,1)
    stripe([(26,42),(26,36),(27,32),(25,30)],1,1)
    stripe([(23,25),(29,29),(28,38),(29,41)],4,1)
    stripe([(4,59),(7,55),(8,47),(7,42),(7,38),(10,32)],1,3)
    stripe([(0,61),(5,56),(6,50),(6,40),(5,34),(9,30)],3,2)
    stripe([(1,59),(4,57),(6,51),(6,45)],4,1)
    stripe([(7,61),(9,56),(8,51)],2,2)
    stripe([(9,60),(11,55),(11,50),(9,46),(8,40)],1,1)
    stripe([(31,61),(26,57),(25,49),(23,42)],0,2)
    stripe([(28,61),(24,56),(24,49),(25,44),(24,38)],2,3)
    stripe([(27,60),(24,56),(24,51)],4,1)
    stripe([(9,58),(15,58),(22,58)],2,2)
    stripe([(8,60),(23,60)],3,1)
    stripe([(10,61),(14,61),(16,60)],4,1)
    stripe([(17,59),(20,59)],4,1)
    if thicket:
        # One well-lit plane with an underhang at each side.
        for i,(x,y) in enumerate(((1,28),(18,25),(11,21),(19,18),(3,20),
                                 (0,44),(21,40),(9,17),(0,34),(21,31))):
            _leaf_cluster(im,x,y,{'7':'5','6':'4','5':'3'} if i < 3 or i in (6,9) else None)
    else:
        for x,y in ((1,26),(8,18),(21,22),(20,45)):
            _leaf_cluster(im,x,y,{'2':'2','3':'2','4':'d','5':'d','6':'e','7':'e'})
        # Sunlight warms the upper leaves. Three small scarlet fruits
        # mark the two thickets growing across the old trunk.
        for x,y in ((5,31),(13,23),(27,28)):
            d.line((x,y,x+1,y),fill=15)
            d.point((x,y-1),fill=10)
        stamp(im,2,40,"""
            ..555..
            .65345.
            652234.
            562224.
            .55223.
            .4634..
            ..44...
        """)
        stamp(im,24,31,"""
            ..66...
            .5525..
            .52245.
            ..4225.
            ..4445.
            ...55..
        """)


def entry(frame):
    style = frame.split('_')[0]
    im,d = canvas(32,64)
    if style == 'cave':
        _cave(im,d)
        bank = 'iron'
        metal = (3,5,7,8)
    else:
        _grove(im,d,style)
        bank = 'gear' if style == 'hollow' else 'bugs'
        metal = (7,8,9,11) if style == 'hollow' else (9,10,11,12)
    if frame.endswith('_closed'):
        # The grille seats in the lintel and reaches the illuminated step.
        for x,y in ((10,29),(15,27),(20,29)):
            d.rectangle((x,y,x+1,58),fill=metal[0])
            d.line((x,y,x,58),fill=metal[2])
            d.line((x,y+3,x,y+8),fill=metal[3])
        for y in (40,52):
            d.rectangle((7,y,24,y+3),fill=1)
            d.rectangle((8,y+1,23,y+2),fill=metal[1])
            d.line((8,y+1,22,y+1),fill=metal[2])
            for x in (10,15,20):
                d.point((x,y+1),fill=metal[3])
    return im, bank


def landmark(frame, variant=1):
    """Keep the keyhole unique and the healing drop above the basin."""
    im, d = canvas(16,32)
    if frame == 'keylock':
        stamp(im,1,6,"""
            ....111111....
            ...19bba981...
            ..1bcaa98871..
            ..1ba1111971..
            ..1a91..1871..
            ..1b91..1981..
            ..1a81..1981..
            ..1971..1871..
            ..1871..1771..
            .111111111111.
            1abbbbbbaaaa81
            1cbbaaaaaaa981
            1baa9888899981
            1aa98111199981
            1a981111119881
            1aa81111119881
            1a981111119881
            1a998111198881
            1a999111198881
            19998111198871
            19998111188771
            19881111118771
            19888888888771
            18aaaa99999871
            .177777777711.
            ..1111111111..
        """)
        return im, 'gear'
    if frame == 'relic':
        stamp(im,0,1,"""
            .......11.......
            ......1b91......
            .....1ba981.....
            .....1a9881.....
            ....1a8ee881....
            ...1a8eeee871...
            ..1baeecced871..
            ..1ceecbdde781..
            .1b9eebeddde871.
            .1a8eeedddd8871.
            .19aeedddde8871.
            .1988edddd88771.
            ..1a88ded88871..
            ...1988d88771...
            ....18888771....
            .....177771.....
            ....1baaa981....
            ....19887771....
            .....1a9871.....
            .....1b9871.....
            .....1a9871.....
            .....198871.....
            .....188771.....
            ....19aaa981....
            ....18777771....
            ...1baa999881...
            ..198866555881..
            .18776665444771.
            .1aaa9998888771.
            .17777777777771.
            ..111111111111..
        """)
        return im,'gear'
    if frame not in ('shrine_available', 'shrine_spent'):
        raise KeyError(frame)
    stamp(im,0,7,"""
        .....111111.....
        ...1177766511...
        ..187665555431..
        .17642111123431.
        1763211111123311
        1652111111112331
        1542111111112331
        1544321111223431
        1655544333445431
        1878877766665541
        .16555444444331.
        ..145554544331..
        ...1344544331...
        ....12444321....
        ....17766651....
        .....143321.....
        .....175441.....
        .....165431.....
        .....165431.....
        .....154331.....
        ....17665541....
        ...1755444431...
        ..187776665541..
        .14444443333331.
        ..111111111111..
    """)
    if frame == 'shrine_available':
        stamp(im,3,0,"""
            ....11....
            ....1f1...
            ...1fe1...
            ...1fe1...
            ..1feca1..
            ..1fcca1..
            ..1efca1..
            ...1ec1...
            ....11....
            ..........
            ....aa....
            ..beeeda..
            .eaaacccc.
            .cccccbda.
            ..ccccaa..
        """)
    return im,'iron'
