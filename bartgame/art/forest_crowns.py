"""The two oaks, poplar and birch. Native indexed cutouts, rooted at y=30.

A bough carries overlapping fans of leaves. The second state loses whole
boughs, exposing the cut and the sap. The last keeps only the scaffold.
"""
from PIL import Image, ImageDraw

# Outline, shade, walnut, copper, honey, then the five planes of a crown.
# Disease uses indigo, wine, violet, fuchsia and a hot ivory-pink glint.
INKS = ['#000000', '#101028', '#102840', '#382038', '#804028', '#d88838',
        '#083858', '#085060', '#087058', '#38a048', '#98d850',
        '#281040', '#582078', '#9830c8', '#f850e8', '#f8c0f8']

# Lower branches sit behind the foreground leaf clusters. The shape is
# uneven by design; the leftmost bright leaves wrap toward the viewer.
FANS = (
    ('....aa....', '..aaba.a..', '.abbcabb..', 'abbcbbbba.',
     '.bbabcbbaa', 'aabbabbaba', '.aababa.a.', '..a..a....'),
    ('...aa.....', '..abba.a..', '.abcabbba.', '.bcaabbcba',
     'ababbcbba.', 'a.aabbaba.', '...aba..a.', '....a.....'),
    ('..a..a...', '..baaba..', '.abbcbaa.', 'abcbabbba',
     '.baabbba.', 'aa.ababa.', '.a.a..a..'),
)
# Origin, reach and bend of each branch, separate roots for each species.
ARMS = (
    (((15,23),(11,18),(5,17),(3,11)), ((11,18),(10,12),(7,10)),
     ((15,22),(18,14),(16,8),(19,4)), ((17,18),(24,15),(26,9),(29,8)),
     ((23,16),(28,15),(30,12))),
    (((17,25),(11,21),(8,15),(1,13)), ((8,15),(7,9),(4,7)),
     ((15,22),(18,15),(13,10),(15,5),(19,3)), ((15,11),(11,9),(10,5)),
     ((17,18),(24,17),(27,13),(30,13)), ((23,17),(24,10),(22,8))),
    (((8,23),(4,19),(3,12),(1,10)), ((8,22),(9,14),(7,8),(9,3)),
     ((8,17),(12,12),(13,7)), ((9,22),(13,19),(14,16))),
    (((8,22),(4,15),(6,9),(3,6)), ((5,13),(2,12),(1,8)),
     ((7,23),(11,16),(10,11),(13,5)), ((10,12),(8,9),(9,4)), ((10,19),(14,15)))
)
# Centre x, top y, light level. Layer from the back to the front.
BOUGHS = (
    ((7,12,0),(15,15,0),(24,13,0),(5,9,1),(11,11,2),(21,11,1),(26,9,1),
     (10,5,2),(22,5,2),(16,8,2),(15,2,3),(20,3,2),(8,8,3),(17,12,2)),
    ((12,14,0),(24,13,0),(6,11,0),(18,12,1),(26,10,1),(6,8,2),(13,10,2),
     (22,8,1),(9,4,2),(17,6,3),(15,1,2),(21,4,2),(5,9,3),(11,6,3)),
    ((7,16,0),(5,12,1),(10,13,1),(6,9,2),(10,7,1),(8,3,2),(8,1,3),(6,12,2)),
    ((6,13,0),(11,10,0),(5,9,2),(10,7,1),(6,4,2),(10,3,2),(6,7,3)),
)


def leaves(im, index, torn):
    # Blue reflected light remains visible below the first yellow-green plane.
    ramps = ((1,6,7),(6,7,8),(7,8,9),(8,9,10))
    rot = ((1,11,12),(11,12,13),(11,12,13),(12,13,14))
    px = im.load()
    for i, (x,y,h) in enumerate(BOUGHS[index]):
        if torn and ((i+index)%3 == 0 or (x > im.width*.56 and y >= 7)):
            continue
        colors = (rot if torn and (x >= im.width//2 or i%4 == 0) else ramps)[h]
        fan = FANS[(i+index)%len(FANS)]
        for dy, row in enumerate(fan):
            if i%2:
                row = row[::-1]
            for dx,ch in enumerate(row):
                u = x + dx - len(row)//2
                if ch != '.' and 0 <= u < im.width:
                    px[u,y+dy] = colors[ord(ch)-97]


def tree(size, variety, state):
    broad = size == 'broad'
    clipped = variety == 2
    index = (0 if broad else 2) + (0 if clipped else variety)
    w = 32 if broad else 16
    x = w//2
    infected, bare = state != 'healthy', state == 'dead'
    dark, mid, light = (11,12,13) if bare else (3,4,5)
    im = Image.new('P', (w,32))
    d = ImageDraw.Draw(im)
    # Broad heel and tapering roots, drawing each plane over the one behind.
    span = 12 if broad else 7
    d.ellipse((x-span,26,x+span-1,30), fill=2)
    base = ((x-3,17),(x+3,17),(x+4,24),(x+span-1,28),(x+6,28),
            (x+3,27),(x+4,30),(x+1,29),(x-1,27),(x-6,30),(x-5,27),
            (x-span,28),(x-4,23))
    d.polygon(base,fill=dark)
    for branch in ARMS[index]:
        for j, (a,b) in enumerate(zip(branch,branch[1:])):
            weight = max(1,4-j)
            d.line([a,b], fill=dark, width=weight)
            d.line([a,b], fill=mid, width=max(1,weight-2))
            if j == 0:
                d.line([a, ((a[0]+b[0])//2,(a[1]+b[1])//2)],fill=light)
    d.polygon([(x-2,19),(x+1,20),(x,24),(x+3,28),(x,26),(x-5,29),
               (x-2,25),(x-span+3,27),(x-3,23)],fill=mid)
    d.line([(x-2,22),(x-3,24),(x-5,25)],fill=light)
    d.line([(x,24),(x-2,27)],fill=light)
    d.line([(x+2,21),(x+2,24),(x+4,26)],fill=mid)
    if infected:
        # Sap follows a split in the trunk, intensifying at the heartwood.
        d.line([(x+3,15),(x+1,19),(x-1,23),(x,25),(x-3,28)],fill=13)
        if bare:
            d.ellipse((x-3,17,x+3,23), fill=11, outline=13)
            d.ellipse((x-1,18,x+1,21), fill=14)
            d.line((x,19,x,20),fill=15)
            for arm in ARMS[index][::2]:
                u,v = arm[-1]
                d.line((u,v,u-1,v+1),fill=13)
        else:
            d.line([(x+1,21),(x-1,23)],fill=14)
    if not bare:
        leaves(im,index,infected)
    if clipped:
        # A gate or a puzzle owns the cell above this root. Give the
        # remaining 16px a complete, low pollard instead of a sawn-off top.
        d.rectangle((0,0,w-1,22),fill=0)
        d.ellipse((x-4,19,x+4,23),fill=dark,outline=1)
        d.ellipse((x-3,19,x+3,21),fill=light)
        d.line((x-1,20,x+2,20),fill=mid)
        for cx,cy in ((x-6,17),(x+6,19),(x-8,20),(x+8,18)):
            for dy,row in enumerate(FANS[2]):
                for dx,ch in enumerate(row):
                    if ch!='.':
                        d.point((cx+dx-4,cy+dy),fill=(11 if infected else 7)+ord(ch)-97)
    # Ink exposed curves. Do not double-outline internal leaf clusters.
    core = im.copy()
    for y in range(31):
        for u in range(w):
            if core.getpixel((u,y)):
                continue
            if any(0 <= a < w and b>=0 and core.getpixel((a,b)) not in (0,2)
                   for a,b in ((u-1,y),(u+1,y),(u,y-1),(u,y+1))):
                im.putpixel((u,y),1)
    im.putpalette([int(c[i:i+2],16) for c in INKS for i in (1,3,5)])
    im.info['transparency'] = 0
    return im
