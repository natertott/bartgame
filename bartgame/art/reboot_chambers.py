"""Native chamber scenery. Shared motifs have identical pixel indices in
four local banks so the hardware stores only one copy of the pattern."""
from PIL import Image, ImageDraw, ImageOps

# Ink, recessed rock, front bevels, floor ramp, living accent, bronze and light.
PALETTES = {
    'grotto': '000000 131327 211d3b 302b51 35355b 3d4368 464e74 4e587e 7688a5 195169 208c98 63ead8 834535 cb7744 ffb752 fff4bb',
    'heartwood': '000000 20132a 381934 53253b 68333f 804343 904e47 9e5b4c c48360 26464b 398760 8dd95f 8a362c e26b34 ffb640 fff8be',
    'arbor': '000000 0f1428 13263a 183f47 205749 286951 317754 408555 67a658 66306a c65675 ffa38b 794031 d07b34 ffc450 fffbc2',
    'cloister': '000000 1a1631 302343 41355c 514369 625578 726284 806f8d b99fb9 215991 379fca 8ef4f5 984939 dc7642 ffca68 fff5cc',
}
PALETTES = {k: ['#'+v for v in row.split()] for k,row in PALETTES.items()}


def canvas(w=16,h=16,ink=6):
    im=Image.new('P',(w,h),ink)
    return im,ImageDraw.Draw(im)


def floret(d,x,y,a=10,b=11):
    for dx,dy in ((0,-1),(1,0),(-1,0),(0,1)):
        d.point((x+dx,y+dy),a)
    d.point((x,y),b)


def leaf(d,x,y,s=1,dark=3,light=5):
    d.polygon([(x,y),(x+s,y-4),(x+5*s,y-6),(x+4*s,y-2)],dark)
    d.line((x,y-1,x+3*s,y-4),light)
    d.point((x+4*s,y-5),light)


def floor_patch(style):
    # A large repeating ground, with staggered joins. Very close values
    # keep the center calm underneath the actors and treasure.
    im,d=canvas(48,32)
    if style in (0,3):
        for j in range(4):
            y=j*8
            for x in range(-8 if j%2 else 0,48,16):
                d.line((x+2,y,x+14,y),5)
                d.line((x,y+2,x,y+6),5)
                d.point((x+1,y+1),5)
                d.line((x+2,y+1,x+7+(j%3),y+1),7)
                d.line((x+1,y+2,x+1,y+3),7)
                if (x//8+2*j)%3==0:
                    d.line((x+11,y+5,x+13,y+5),7)
                    d.point((x+10,y+4),7)
                if style==3:
                    d.line((x+13,y+1,x+14,y+2),7)
                    d.point((x+13,y+6),5)
                    d.line((x+5,y+6,x+9,y+6),5)
                elif (j-x//8)%3==1:
                    d.line((x+3,y,x+7,y+3,x+7,y+4),5)
    elif style==1:
        # Broad, branching wood grain around recessed amber knots.
        for x,y,w in ((-4,2,17),(16,5,30),(4,10,16),(28,13,22),
                      (11,18,21),(-7,22,15),(31,26,14),(1,29,24)):
            d.line((x,y,x+w//3,y-1,x+w//2,y+1,x+w-2,y,x+w,y),5)
            d.line((x+w//3,y,x+w//2,y+2,x+w*3//4,y+2),7)
        for x,y in ((14,14),(39,21)):
            d.ellipse((x-5,y-2,x+4,y+2),outline=5)
            d.line((x-3,y+2,x+1,y+2),7)
            d.line((x-1,y,x+1,y),5)
    else:
        for x,y in ((4,6),(37,7),(24,22),(16,11),(29,4),(6,24),(42,18),(34,28)):
            d.line((x-2,y-1,x,y,x+3,y-1),5)
            d.line((x,y-1,x+2,y-3),7)
            d.point((x-2,y-2),7)
        for x,y in ((13,17),(31,15),(18,26)):
            d.ellipse((x-3,y,x+3,y+2),fill=5)
            d.line((x-1,y,x+1,y),7)
    return im


def stone(d,x,y,w,h,shade):
    d.polygon([(x,y+2),(x+2,y),(x+w-3,y),(x+w-1,y+1),(x+w-1,y+h-3),
               (x+w-3,y+h-1),(x+1,y+h-1),(x,y+h-3)],shade)
    d.line((x+1,y+2,x+3,y+1,x+w-4,y+1),shade+2)
    d.line((x+2,y+h-2,x+w-4,y+h-2,x+w-2,y+h-4),shade-1)


def masonry(style,face):
    im,d=canvas(32,16,1)
    if style in (0,3):
        for y in (0,8):
            for x in range(-8 if y else 0,32,16):
                stone(d,x,y,15,8,3 if y or not face else 4)
        if style==3:
            d.rectangle((0,0,31,3),4)
            d.line((0,0,31,0),8)
            d.line((0,2,31,2),6)
            for x in (1,10,21):
                d.point((x,0),5)
                d.line((x+2,3,x+3,5,x+5,5),3)
        else:
            for x,y in ((1,3),(3,2),(21,9),(25,8)):
                d.line((x,y,x+2,y+1),4)
            if face:
                for x,h in ((5,6),(8,9),(24,4)):
                    d.polygon(((x-1,0),(x+3,0),(x,h)),2)
                    d.line((x,1,x,h-3),9)
                    d.point((x,h),10)
    elif style==1:
        for x,y in ((-3,2),(5,-1),(12,1),(20,-2),(28,2)):
            d.line((x,0,x+2,5+y,x,11,x+1,16),2,7)
            d.line((x-1,0,x+1,5+y,x-1,11,x,16),4,4)
            d.line((x-2,0,x,5+y,x-2,11,x-2,14),6)
            d.line((x-1,1,x,3),7)
        d.ellipse((8,3,16,13),2,5)
        d.ellipse((10,5,14,11),3,1)
        d.point((12,8),14)
        d.line((0,9,5,10,12,15,20,13,28,9,31,9),2,3)
        d.line((0,8,5,9,12,14,20,12,28,8,31,8),6)
    else:
        for y in (13,7,1):
            for x in range(-3 if y==7 else 1,37,8):
                d.ellipse((x-6,y-6,x+5,y+4),2,1)
                d.ellipse((x-5,y-6,x+4,y+1),4)
                d.line((x-4,y-3,x-2,y-5,x+1,y-5),6)
                leaf(d,x,y,1,3,5)
                leaf(d,x-1,y,-1,4,7)
        if face:
            floret(d,6,6)
            floret(d,10,4)
    if face:
        d.line((0,15,31,15),1)
        d.line((0,13,5,13,8,14,17,14,21,13,31,13),2)
    else:
        for y in (2,9):
            for x in (2,15,27):
                d.line((x,y,x+2,y),3)
    return im


def border(style,side):
    im,d=canvas()
    d.rectangle((0,0,15,1),3)
    d.line((0,2,5,2,9,4,15,2),4,2)
    d.line((1,4,5,4,10,6,15,4),5)
    d.point((12,7),5)
    if style in (0,3):
        d.line((1,12,14,12),5)
        d.line((6,13,11,13),7)
        if style==3:
            d.line((0,4,15,4),8)
            d.line((0,6,15,6),4)
            d.line((4,6,7,9,10,6),5)
        else:
            d.ellipse((3,2,7,5),4)
            d.line((4,2,6,2),6)
            d.point((9,6),4)
    else:
        if style==1:
            d.line((1,0,5,4,7,9,12,11),3,2)
            d.line((0,0,4,4,6,9,10,11),7)
        else:
            for x in (2,7,13):
                d.line((x-1,3,x,7,x+1,4),4)
                d.point((x+1,7),7)
    return im.rotate((0,-90,180,90)[side])


def growth(style):
    im,d=canvas()
    if style in (0,3):
        for x,y,h in ((5,13,7),(11,12,10),(8,14,6)):
            d.polygon(((x-3,y-2),(x-2,y-h+1),(x,y-h-1),(x+2,y-h+2),(x+2,y-1),(x,y)),9,2)
            d.line((x-1,y-h+1,x,y-2),10)
            d.line((x,y-h,x+1,y-h+2),11)
    else:
        for x,y in ((5,12),(10,14),(10,9),(6,8)):
            leaf(d,x,y,1,3,7 if style==2 else 10)
            leaf(d,x-1,y,-1,3,8 if style==2 else 10)
        for x,y in ((3,6),(10,4),(12,11)):
            floret(d,x,y,10 if style==2 else 13,15)
    return im


def support(style):
    im,d=canvas(16,16,6)
    d.ellipse((0,11,15,15),4)
    d.rectangle((2,6,13,12),3,1)
    d.rectangle((3,6,5,11),5)
    d.line((2,9,13,9),12,2)
    d.line((3,9,10,9),14)
    d.ellipse((1,1,14,8),4,1)
    d.ellipse((3,2,12,6),2,8)
    d.ellipse((5,2,10,5),9)
    d.point((6,3),11)
    return im


def sconce(phase):
    im,d=canvas(16,16,2)
    d.rectangle((1,0,14,15),3,1)
    d.line((3,1,12,1),7)
    d.rectangle((3,2,12,12),1,5)
    d.line((2,10,5,14,11,14,14,10),12,2)
    d.line((4,11,11,11),14)
    d.line((6,12,10,12),13)
    x=(8,7,9,8)[phase]
    d.polygon([(4,9),(4,6),(6,7),(x,1+phase%2),(10,6),(11,5),(11,9),(9,10),(6,10)],13)
    d.polygon([(5,9),(6,6),(7,7),(x,4),(10,8),(9,10),(6,10)],14)
    d.line((7,9,8,7,9,9),15)
    return im


def steps():
    im,d=canvas(16,16,1)
    for i in range(4):
        y=i*4
        d.rectangle((2,y,15,y+1),7-i)
        d.line((2,y,15,y),8-i)
    d.rectangle((0,0,2,15),2)
    d.line((0,0,0,15),13)
    d.line((1,0,1,15),12)
    return im


def crest():
    """A carved lintel with a small enameled flower above the door axis."""
    im,d=canvas(48,16,1)
    for x in (0,16,32):
        stone(d,x,0,16,16,3)
    for x,s in ((0,1),(47,-1)):
        def pt(u,y):return (x+u*s,y)
        d.line([pt(0,4),pt(4,4),pt(12,10),pt(22,10)],12,3)
        d.line([pt(0,3),pt(5,3),pt(12,9),pt(20,9)],14)
        d.line([pt(5,6),pt(4,10),pt(7,12),pt(10,10)],13)
        d.line([pt(10,1),pt(17,1),pt(20,6)],13)
        d.point(pt(7,9),11)
    for x,y in ((24,3),(19,6),(29,6),(21,11),(27,11)):
        d.ellipse((x-3,y-3,x+3,y+3),9,1)
        d.line((x-2,y-1,x,y-2,x+1,y-2),11)
        d.line((x-1,y,x,y+1),10)
    d.ellipse((21,4,27,10),13,1)
    d.ellipse((22,5,26,9),14)
    d.point((23,6),15)
    return im


def blossom(wide=False):
    """Petal-shaped votive inlay. The clear central field takes the reward."""
    n=80 if wide else 48
    im,d=canvas(n,n)
    r=n//2
    for gap,ink in ((2,5),(3,7),(6,5),(7,8),(10,5)):
        d.ellipse((gap,gap,n-1-gap,n-1-gap),outline=ink)
    for i in range(4):
        # Brass trim is broken into four leaves instead of a second floor switch.
        d=ImageDraw.Draw(im)
        d.polygon(((r,2),(r+5,7),(r+4,11),(r,16),(r-5,10),(r-6,7)),fill=5,outline=4)
        d.line((r-4,7,r,3,r+3,7),13)
        d.line((r-3,8,r-1,11,r+2,8),8)
        d.point((r,5),14)
        for x in range(9,r-5,5):
            d.point((x,r-2),7)
        if wide:
            d.line((r-8,15,r-11,12,18,18,r-18,r-13,r-7,r-9),5,2)
            d.line((r-10,15,20,20,23,27),8)
            d.line((18,13,14,13,13,18),12)
            d.point((16,16),14)
            d.line((r,16,r,20),8)
        im=im.transpose(Image.Transpose.ROTATE_90)
    # Enamel and brass rosettes. The outlines use a darker ink to keep
    # the four arms legible under the switches.
    for i in range(4):
        d=ImageDraw.Draw(im)
        d.arc((3,3,n-4,n-4),194,248,12)
        d.arc((4,4,n-5,n-5),208,238,13)
        d.arc((6,6,n-7,n-7),195,242,4)
        if wide:
            d.arc((8,8,n-9,n-9),202,231,7)
            d.line((16,15,25,20,30,29,36,31),8)
            d.line((15,16,22,24,25,31,34,33),4)
            d.polygon(((r-1,7),(r+3,13),(r,21),(r-4,13)),9,3)
            d.line((r-2,13,r-1,10,r+1,13),11)
            d.line((r,13,r,17),10)
            d.line((r-1,22,r-1,24),13)
            d.point((r-2,24),14)
            d.arc((23,23,56,56),190,254,5)
        else:
            d.line((r-2,7,r,5,r+1,7,r-1,9),10)
            d.point((r,6),11)
        im=im.transpose(Image.Transpose.ROTATE_90)
    return im


def spring():
    # The animated lily at (1,1) is a distinct overlay in the water bank.
    im,d=canvas(48,48)
    d.ellipse((0,6,47,45),4)
    d.ellipse((0,4,47,42),3,1)
    d.ellipse((1,3,46,39),7,2)
    d.arc((3,4,44,37),182,341,8,2)
    d.ellipse((5,6,42,36),9,1)
    d.ellipse((6,9,41,36),9,10)
    d.arc((8,10,39,33),15,158,11)
    for x,y in ((12,16),(29,14),(10,23),(33,27),(21,33)):
        d.line((x-2,y,x+1,y),10)
        d.point((x-1,y),11)
    for x,y in ((6,12),(41,12),(7,31),(40,32),(14,37),(33,36),(16,7),(30,6)):
        d.ellipse((x-3,y-2,x+3,y+2),4,2)
        d.line((x-1,y-1,x+1,y-1),8)
        d.point((x+2,y),7)
    for x,y in ((4,14),(41,34),(10,38),(36,8)):
        leaf(d,x,y,-1,2,10)
        leaf(d,x,y,1,3,10)
        floret(d,x+2,y-3,14,15)
    d.line((18,39,23,42,29,39),13)
    d.line((21,39,24,40,26,39),14)
    return im


def runner(part):
    """Warp threads, a double woven edge, and a top hem for the carpet."""
    im,d=canvas(16,16,4)
    for x,y in ((4,0),(12,8),(4,16)):
        d.polygon([(x,y-6),(x-6,y),(x,y+6),(x+6,y)],outline=3)
        d.line((x-3,y,x,y-3,x+3,y),5)
        d.line((x-1,y,x,y+1,x+1,y),8)
    if part<2:
        d.rectangle((0,0,2,15),6)
        d.line((2,0,2,15),3)
        d.rectangle((3,0,6,15),12)
        d.line((4,0,4,15),13)
        d.line((7,0,7,15),3)
        d.line((8,0,8,15),8)
        d.polygon([(5,2),(9,7),(5,12),(1,7)],3)
        d.line((5,3,8,7,5,11,2,7,5,3),13)
        d.line((5,3,2,7,3,8),14)
        d.line((5,6,5,8),10)
        d.point((5,6),11)
        d.line((11,6,13,7,11,8),8)
    if part==3:
        d.rectangle((0,0,15,1),6)
        d.line((0,2,15,2),3)
        d.line((0,3,15,3),13)
        d.line((0,5,15,5),12)
        d.line((5,2,8,0,10,2),12)
        d.point((8,1),14)
    return ImageOps.mirror(im) if part==1 else im


def garland(style):
    """Root fingers, fresh leaves, or veins in wet stone. The silhouette
    lives on the floor just inside the wall and never covers an object."""
    im,d=canvas(48,32)
    d.rectangle((0,28,47,31),3)
    d.line((0,26,10,24,20,28,30,22,47,25),5,3)
    roots=[[(0,25),(8,20),(21,22),(25,31)],[(2,31),(7,24),(16,19),(18,10),(25,5)],
           [(17,31),(24,23),(29,12),(36,12),(43,5)],[(28,31),(36,23),(43,25),(47,13)]]
    if style in (0,3):
        for x,y in ((0,22),(14,23),(26,17),(32,23),(41,19)):
            stone(d,x,y,13,8,4)
        for x,y,h in ((4,21,8),(15,23,14),(20,19,10),(19,27,7),(36,22,10),(41,23,17)):
            d.polygon(((x-4,y-1),(x-3,y-h+2),(x,y-h-2),(x+3,y-h+2),(x+4,y),(x,y+1)),9,2)
            d.line((x-2,y-h+2,x,y-h,x+2,y-h+2,x,y-h+4,x-2,y-h+2),11)
            d.line((x-2,y-h+3,x-1,y-2),10,2)
            d.line((x+2,y-h+4,x+2,y-3),3)
            d.point((x-1,y-3),11)
        for x,y in ((9,10),(32,17),(23,12)):
            floret(d,x,y,8,11)
    else:
        for path in roots:
            d.line(path,3,5)
            d.line(path,4,3)
            d.line([(x-1,y-1) for x,y in path],7,1)
        for x,y in ((8,24),(13,21),(23,25),(33,17),(36,22),(39,12),(45,25),(16,15),(8,18)):
            leaf(d,x,y,1,2,7 if style==2 else 10)
            leaf(d,x-1,y,-1,3,8 if style==2 else 10)
        for x,y in ((12,17),(6,19),(32,12),(36,18),(44,20)):
            floret(d,x,y,10 if style==2 else 13,15)
    for x,y in ((1,14),(29,8),(20,3),(36,3),(8,6)):
        d.line((x,y,x+2,y-1),5)
        d.point((x+2,y),7)
    return im


def flourishes():
    """A wing of gilded leaves for the two sides of a shrine medallion."""
    im,d=canvas(48,32)
    path=[(0,16),(7,13),(17,13),(27,17),(36,17),(47,12)]
    d.line(path,4,4)
    d.line(path,12,2)
    d.line([(x,y-1) for x,y in path],13)
    d.line((33,15,28,12,28,7,32,4,37,5,37,9,34,10,33,8),4,3)
    d.line((33,15,28,12,28,7,32,4,36,5,36,9,34,10),13)
    d.line((31,5,33,4,35,5),14)
    for x,y,sign in ((7,12,-1),(15,12,-1),(21,17,1),(31,19,1),(23,11,-1)):
        d.polygon(((x,y),(x+4,y+sign*5),(x+10,y+sign*7),(x+6,y+sign*2)),4)
        d.line((x+2,y+sign,x+6,y+sign*5),8)
    d.line((7,18,11,22,18,23,21,20),4,2)
    d.line((8,18,12,21,18,22),8)
    d.polygon(((1,15),(7,11),(12,15),(7,20)),9,3)
    d.line((3,15,7,12,10,15),10)
    d.point((6,14),11)
    d.point((40,19),13)
    return im


def fret():
    im,d=canvas()
    d.line((0,7,15,7),4,3)
    d.line((0,7,15,7),13)
    d.polygon([(3,7),(7,3),(11,7),(7,11)],9,3)
    d.line((4,7,7,4,10,7),14)
    d.point((7,7),11)
    return im


def arcades():
    """The four split pads share the side pieces of a living root arch."""
    im,d=canvas(48,48)
    for flip in range(2):
        d=ImageDraw.Draw(im)
        for path in (((8,34),(11,29),(11,21),(15,12),(23,9)),
                     ((8,27),(10,17),(13,14),(12,8),(15,5)),
                     ((9,24),(5,19),(3,19)),
                     ((6,31),(8,36),(15,40),(23,38))):
            d.line(path,3,4)
            d.line(path,4,2)
            d.line([(x-1,y-1) for x,y in path],8)
        for x,y in ((6,16),(14,11),(7,36),(17,39)):
            leaf(d,x,y,-1,3,10)
            floret(d,x+2,y+1,13,15)
        d.arc((13,13,34,34),97,256,12,2)
        d.arc((13,13,34,34),115,240,14)
        d.line((18,14,20,13,22,13),15)
        im=ImageOps.mirror(im)
    d=ImageDraw.Draw(im)
    d.polygon([(18,9),(23,3),(24,3),(29,9),(24,13),(23,13)],9,3)
    d.line((20,9,23,6,24,6,27,9),11)
    d.point((23,9),15)
    return im


def filigree():
    """Fine cast-bronze sockets under machines that power a seal."""
    im,d=canvas(48,48)
    for i in range(4):
        d=ImageDraw.Draw(im)
        d.arc((6,6,41,41),196,254,5,2)
        d.arc((7,7,40,40),201,249,8)
        d.line((4,15,7,15,13,9,13,6,17,6),5)
        d.polygon([(7,12),(12,7),(16,8),(15,11),(12,12),(11,15),(8,16)],4)
        d.line((8,13,12,9,14,9),13)
        d.point((11,11),14)
        d.arc((10,10,37,37),246,292,4,2)
        d.arc((10,10,37,37),246,292,8)
        im=im.transpose(Image.Transpose.ROTATE_90)
    return im


def keystone():
    im,d=canvas(ink=1)
    d.rectangle((1,0,14,15),3)
    d.rectangle((3,0,12,15),4)
    for y in (1,12):
        d.rectangle((0,y,15,y+2),12)
        d.line((1,y,14,y),13)
        d.line((2,y,6,y),14)
    d.polygon([(4,7),(7,3),(11,7),(7,12)],9,2)
    d.line((5,7,7,5,9,7),11)
    d.line((7,6,7,9),10)
    return im


def splits(im):
    return [im.crop((x,y,x+16,y+16)) for y in range(0,im.height,16)
            for x in range(0,im.width,16)]


def make_tiles(style):
    tiles=[]
    def add(name,im):
        assert im.size==(16,16) and min(im.tobytes())>0,name
        tiles.append((name,im))
    def patch(name,im):
        for i,cell in enumerate(splits(im)):
            add(name+str(i),cell)
    patch('floor',floor_patch(style))
    patch('wall',masonry(style,False))
    patch('face',masonry(style,True))
    for i in range(4):
        add('edge'+str(i),border(style,i))
    add('growth',growth(style))
    add('pillar',support(style))
    add('step_l',steps())
    add('step_r',ImageOps.mirror(steps()))
    patch('crest',crest())
    patch('dais',blossom())
    patch('wheel',blossom(True))
    patch('pool',spring())
    for i in range(4):
        add('rug'+str(i),runner(i))
    add('band_n',runner(0).rotate(-90))
    add('band_s',runner(0).rotate(90))
    patch('flowers',garland(style))
    patch('flowers_e',ImageOps.mirror(garland(style)))
    patch('wing',flourishes())
    patch('wing_e',ImageOps.mirror(flourishes()))
    patch('root',arcades())
    patch('socket',filigree())
    add('chain',fret())
    add('key',keystone())
    return tiles


def rows(im):
    pix=im.tobytes()
    return [''.join(format(p,'x') for p in pix[i:i+16]) for i in range(0,256,16)]


def append(metatiles,coverage):
    layout=None
    for style,bank in enumerate(PALETTES):
        tiles=make_tiles(style)
        names=[name for name,_ in tiles]
        if layout is None:layout=names
        assert layout==names
        for name,im in tiles:
            mt=dict(name='myst_'+bank+'_'+name,type='FLOOR',art=rows(im),pal=bank,coll=0)
            metatiles.append(mt)
            coverage.append(dict(name=mt['name'],owner='reboot_chambers',frames=1,material=bank,glitter=False))
        mt=dict(name='myst_'+bank+'_lamp',type='FLOOR',frames=[rows(sconce(i)) for i in range(4)],
                pal=bank,coll=0,anim_speed=9)
        metatiles.append(mt)
        coverage.append(dict(name=mt['name'],owner='reboot_chambers',frames=4,material=bank,glitter=False))
