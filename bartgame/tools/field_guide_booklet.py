#!/usr/bin/env python3
"""Lay out the retail booklet using the linked cartridge's own art and records."""
import argparse
import re
import struct
import subprocess
from pathlib import Path

from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

PAPER = '#F7EEDC'
INK = '#172A2A'
TEAL = '#1C5654'
WINE = '#733546'
BRASS = '#AD8044'
PALE = '#DCCBA9'
WHITE = '#FFFAE9'
SIZE = 396


class Cartridge:
    def __init__(self, rom, elf, header):
        self.data = rom.read_bytes()
        symbols = subprocess.check_output(['nm', '-S', elf], text=True)
        self.symbols = {(n, int(size, 16)): int(addr, 16) - 0x08000000
                        for addr, size, n in re.findall(r'^(\w+) (\w+) \w (\w+)$', symbols, re.M)}
        self.defs = {n: int(v) for n, v in re.findall(
            r'^#define (\w+) (\d+)$', header.read_text(), re.M)}

    def addr(self, name, size=None):
        matches = [offset for (symbol, length), offset in self.symbols.items()
                   if symbol == name and (size is None or size == length)]
        if len(matches) != 1:
            raise ValueError((name, size, matches))
        return matches[0]

    def string(self, pointer):
        start = pointer - 0x08000000
        assert 0 <= start < len(self.data)
        return self.data[start:self.data.index(0, start)].decode('ascii')

    def tile_picture(self, offset, palette, w, h):
        colors = []
        for color in struct.unpack_from('<16H', self.data, palette):
            channels = [(color >> shift) & 31 for shift in (0, 5, 10)]
            colors.append(tuple((v << 3) | (v >> 2) for v in channels))
        im = Image.new('RGBA', (w, h))
        pixels = im.load()
        for y in range(h):
            for x in range(w):
                tile = y // 8 * (w // 8) + x // 8
                pair = self.data[offset + tile * 32 + y % 8 * 4 + x % 8 // 2]
                i = pair >> 4 if x & 1 else pair & 15
                if i:
                    pixels[x, y] = colors[i] + (255,)
        return im

    def sprite(self, sheet, frame, palette=None):
        if isinstance(sheet, str):
            sheet = self.defs['SHEET_'+sheet]
        address, count, stride, _, _, bank, w, h = struct.unpack_from(
            '<IH6B', self.data, self.addr('sheets') + sheet * 12)
        assert (frame+1)*stride <= count
        palette = self.addr('pal_obj')+32*(bank if palette is None else palette)
        if sheet == self.defs['SHEET_FACE']:
            palette = self.addr('pal_face') + frame*32
        if sheet == self.defs['SHEET_ICON32']:
            offset = self.addr('icon32_exact_tiles')
            palette = self.addr('icon32_exact_pal')+32*frame
        else:
            offset = address - 0x08000000
        return self.tile_picture(offset + frame*stride*32, palette, w, h)

    def art(self, kind, i):
        w, h = (48, 64) if kind == 'portrait' else (48, 48)
        name = 'trading_'+kind
        return self.tile_picture(self.addr(name+'_art')+i*w*h//2,
                                 self.addr(name+'_palettes')+i*32, w, h)

    def face(self, who):
        frame = self.defs['F_FACE_'+who]
        return self.sprite('FACE', frame)

    def exhibits(self, table, count):
        at = self.addr(table, count*16)
        for idx in range(count):
            name, detail, sheet, frame, pal = struct.unpack_from('<II3B', self.data, at+idx*16)
            yield self.string(name), self.string(detail), self.sprite(sheet, frame, pal)

    def items(self):
        # The linked journal stores target + 1 for grouped records and
        # 255 for retired records. Only zero-valued pages enter the index.
        slots, = (length for name, length in self.symbols if name == 'sItemPage')
        mapping = self.addr('sItemPage', slots)
        regional_count = slots - 146
        assert regional_count >= 2 and regional_count % 2 == 0
        groups = self.addr('sItemGroups', 16)
        items, retired = [], []
        def add(raw, entry):
            status = self.data[mapping + raw]
            if status == 255:
                retired.append(entry)
            elif status == 0:
                if raw in (24 + 0x40, 142):  # Earth Element and Flow Gold Half
                    offset = groups + (8 if raw == 142 else 0)
                    title, notes = struct.unpack_from('<II', self.data, offset)
                    entry = (self.string(title), self.string(notes), entry[2])
                items.append(entry)

        for i, entry in enumerate(self.exhibits('sItems', 24)):
            add(i, entry)
        a = self.addr('gLegacyItemDefs')
        for i in range(118):
            name, desc, _, _, _, _, flags, frame = struct.unpack_from('<II6B', self.data, a+16*i)
            if flags & 2:
                continue
            add(24+i, (self.string(name), self.string(desc), self.sprite('HANDOFF_ITEMS', frame)))
        for i, entry in enumerate(self.exhibits('sGoldHalves', 4)):
            add(142+i, entry)
        for i, entry in enumerate(self.exhibits('sRegionalItems', regional_count)):
            add(146+i, entry)
        return sorted(items, key=lambda e:e[0].casefold()), retired

    def creatures(self):
        entries = list(self.exhibits('sEnemies', 9))
        start = self.addr('gLegacyEnemyDefs')
        for i in range(75):
            base = start+i*24
            name, desc = struct.unpack_from('<II', self.data, base+8)
            entries.append((self.string(name), self.string(desc), self.sprite(self.data[base], 2)))
        return sorted(entries, key=lambda e:e[0].casefold())

    def cards(self):
        cards = []
        for i in range(16):
            name, desc, rarity = struct.unpack_from('<IIB', self.data, self.addr('gTradingCards')+i*12)
            cards.append((self.string(name), self.string(desc), self.art('card', i), rarity))
        return cards


def color(value):
    return HexColor(value)


def fontsetup(root):
    pdfmetrics.registerFont(TTFont('Body', str(root/'open-sans/OpenSans-Regular.ttf')))
    pdfmetrics.registerFont(TTFont('Bold', str(root/'open-sans/OpenSans-Bold.ttf')))
    pdfmetrics.registerFont(TTFont('Title', str(root/'dejavu/DejaVuSerifCondensed-Bold.ttf')))
    pdfmetrics.registerFont(TTFont('Book', str(root/'dejavu/DejaVuSerifCondensed.ttf')))


class Book:
    def __init__(self, target, cart, gallery, cover):
        self.c = canvas.Canvas(str(target), pagesize=(SIZE, SIZE), pageCompression=True, invariant=True)
        self.c.setTitle('BARTGAME · Instruction Booklet and Field Guide')
        self.c.setAuthor('BARTGAME')
        self.cart, self.gallery, self.cover = cart, gallery, cover
        self.page = 0

    def rect(self, x, y, w, h, fill):
        self.c.setFillColor(color(fill))
        self.c.rect(x, SIZE-y-h, w, h, fill=1, stroke=0)

    def line(self, x, y, x2, y2, tint=BRASS, width=.7):
        self.c.setStrokeColor(color(tint)); self.c.setLineWidth(width)
        self.c.line(x, SIZE-y, x2, SIZE-y2)

    def label(self, x, y, value, font='Body', size=10, tint=INK, right=False):
        self.c.setFillColor(color(tint)); self.c.setFont(font, size)
        f = self.c.drawRightString if right else self.c.drawString
        f(x, SIZE-y, value)

    def para(self,x,y,w,value,font='Body',size=10,leading=15,tint=INK):
        line=''
        for word in value.split():
            test=(line+' '+word).strip()
            if line and pdfmetrics.stringWidth(test,font,size)>w:
                self.label(x,y,line,font,size,tint); y+=leading; line=word
            else:
                line=test
        if line:
            self.label(x,y,line,font,size,tint); y+=leading
        return y

    def image(self, im, x, y, w, h, crop=False, native=False):
        if not isinstance(im, Image.Image):
            im=Image.open(im)
        if crop and im.mode=='RGBA' and im.getbbox():
            im=im.crop(im.getbbox())
        scale=min(w/im.width,h/im.height)
        iw,ih=im.width*scale,im.height*scale
        if native:
            # Replicate pixels explicitly. Some PDF readers interpolate embedded images.
            im=im.resize((im.width*4,im.height*4),Image.Resampling.NEAREST)
        self.c.drawImage(ImageReader(im),x+(w-iw)/2,SIZE-y-(h+ih)/2,iw,ih,mask='auto')

    def start(self, section, title, subtitle='', mark=None):
        self.page+=1
        if mark:
            self.c.bookmarkPage(mark); self.c.addOutlineEntry(title,mark,0)
        self.rect(0,0,SIZE,SIZE,PAPER)
        self.rect(0,0,SIZE,5,TEAL)
        self.label(21,22,'BARTGAME', 'Bold',7,TEAL)
        self.label(375,22,section.upper(),'Bold',7,WINE,True)
        self.line(21,29,375,29)
        self.label(20,57,title,'Title',24,INK)
        if subtitle: self.label(21,73,subtitle,'Body',8.4,TEAL)
        self.line(21,375,375,375)
        self.label(21,387,'A GAME OF THE DRAIN','Bold',6.5,TEAL)
        self.label(375,388,'%02d'%self.page,'Bold',8,TEAL,True)

    def end(self):
        self.c.showPage()

    def scene(self, name, x,y,w,h):
        self.rect(x-2,y-2,w+4,h+4,BRASS); self.rect(x-1,y-1,w+2,h+2,INK)
        matches = sorted(self.gallery.glob('*-'+name+'.png'))
        if len(matches) != 1:
            raise ValueError((name,matches))
        self.image(matches[0],x,y,w,h,native=True)

    def textrow(self,x,y,w,name,desc):
        self.label(x,y,name,'Bold',10.4,WINE)
        return self.para(x,y+14,w,desc,size=9.4,leading=13)

    def topic(self, section, title, intro, shot, caption, rows, mark=None):
        self.start(section,title,intro,mark)
        self.scene(shot,24,88,183,122)
        self.rect(219,88,154,122,TEAL)
        self.para(230,109,132,caption,'Book',11.6,16,WHITE)
        y=238
        for name, desc in rows:
            y=self.textrow(23,y,350,name,desc)+9
        assert y<=382,(title,y)
        self.end()

    def people(self,title,subtitle,entries,mark=None):
        self.start('People of the regions', title, subtitle, mark)
        pitch=282/len(entries)
        for i,(name,desc,im) in enumerate(entries):
            y=83+i*pitch
            self.rect(22,y+2,51,pitch-8,TEAL)
            self.image(im,24,y+4,47,pitch-12,crop=True,native=True)
            self.label(84,y+15,name,'Bold',10.8,WINE)
            end=self.para(84,y+29,285,desc,size=9.2,leading=12.3)
            assert end<=y+pitch+6,(name,end,pitch)
            self.line(83,y+pitch-1,371,y+pitch-1,PALE)
        self.end()

    def catalogue(self,entries,kind,mark):
        for off in range(0,len(entries),10):
            batch=entries[off:off+10]
            self.start('Catalogue  /  '+kind,kind,
                       f'{batch[0][0]}  —  {batch[-1][0]}',mark if off==0 else None)
            for j,(name,detail,im) in enumerate(batch):
                col=j%2; row=j//2; x=21+181*col; y=84+row*57.5
                self.line(x,y,x+172,y,PALE)
                self.image(im,x+1,y+5,27,32,crop=True,native=True)
                size=9
                while pdfmetrics.stringWidth(name,'Bold',size)>139: size-=.2
                self.label(x+32,y+12,name,'Bold',size,WINE)
                size=8.25
                # Long tool instructions retain all their text.
                while sum(pdfmetrics.stringWidth(v+' ','Body',size) for v in detail.split())>488 and size>7.4:
                    size-=.15
                end=self.para(x+32,y+23,141,detail,'Body',size,9.2)
                assert end<=y+67,(name,end-y)
            self.end()


def controller(b):
    b.start('Field controls','In your hands','Default bindings. You can assign any carried tool to A, B or L.','controls')
    c=b.c
    b.rect(21,85,354,122,TEAL)
    c.setFillColor(color('#D7C493')); c.roundRect(66, SIZE-193,264,88,31,fill=1,stroke=0)
    c.setFillColor(color('#5B766B')); c.roundRect(69,SIZE-190,258,80,29,fill=1,stroke=0)
    b.rect(143,116,106,64,INK); b.rect(148,120,96,54,'#A2B09A')
    b.image(b.cart.art('portrait',0),169,122,48,50,True,True)
    b.rect(88,141,38,12,INK); b.rect(101,129,12,37,INK)
    for x,y,letter in [(273,151,'B'),(299,140,'A')]:
        c.setFillColor(color(WINE)); c.circle(x,SIZE-y,10,stroke=0,fill=1)
        b.label(x-3.5,y+3.5,letter,'Bold',9,WHITE)
    for x,letter in [(86,'L'),(285,'R')]:
        b.rect(x,101,26,8,PALE); b.label(x+9,108,letter,'Bold',6,INK)
    for x,label in ((157,'SELECT'),(207,'START')):
        b.rect(x,183,16,3,INK); b.label(x-5,198,label,'Bold',5.8,WHITE)
    rows=[('D-pad','Walk in eight directions. Tap a direction to turn the next cut.'),
          ('B / L','B swings the starting sword. Hold L to guard and sidestep.'),
          ('A','Face a person or fixture to interact. In open space, use the tool on A.'),
          ('R','Roll while moving. Stand still to lift, then press R to throw.'),
          ('Start / Select','Start opens your pack. Select near a thought bubble offers a card.')]
    for i,(key,value) in enumerate(rows):
        y=227+i*28
        b.label(23,y,key,'Bold',9.6,WINE)
        b.para(104,y,267,value,size=9,leading=11)
    b.end()


def contents(b, item_pages, creature_pages):
    creatures = 22 + item_pages
    milestones = creatures + creature_pages
    b.start('Instruction booklet','Contents','A pocket manual for the first expedition and the hundredth.','contents')
    cols=[(('03','A new expedition','start'),('04','Field controls','controls'),('05','The reach of a sword','combat'),
           ('06','The Drain','drain'),('07','Blighted Forest','forest'),('08','The Curdled Cream','cream'),
           ('09','Side paths & trials','trials'),('10','People & trades','people')),
          (('12','Trading Cards','album'),
           ('15','The Trophy Case','case'),('16','Three ways to win','goals'),('17','Field techniques','lessons'),('21','Shared discoveries','discoveries'),('22','Item register','items'),
           (str(creatures),'Creature register','creatures'),(str(milestones),'Milestones','milestones'))]
    for j,col in enumerate(cols):
        x=22+180*j
        for i,(num,label,dest) in enumerate(col):
            y=99+i*23
            b.label(x,y,num,'Bold',8,BRASS); b.label(x+22,y,label,'Book',10.5,INK)
            b.line(x,y+6,x+157,y+6,PALE)
            b.c.linkRect('',dest,(x,SIZE-y-6,x+162,SIZE-y+12),relative=0,thickness=0)
    b.rect(21,291,354,73,TEAL)
    b.image(b.cart.art('portrait',0),27,295,53,64,True,True)
    b.para(93,314,266,'A flower grows beneath a city of stone. A frog has a price for everything. Somewhere above their heads, a sick heart is still beating.','Book',12.4,17,WHITE)
    b.end()


def plate_cards(b, cards):
    for spread in range(2):
        b.start('The card album','Card plates',('Green and bright blue inks.','Deep blue and gold inks.')[spread])
        for j,(name,_,im,r) in enumerate(cards[spread*8:spread*8+8]):
            row,col=divmod(j,4); x=22+89*col; y=87+141*row
            b.rect(x,y,80,95,('#314C36','#244C60','#343D69','#6A4F27')[r])
            b.image(im,x+4,y+10,72,72,native=True)
            b.label(x+5,y+91,['COMMON','UNCOMMON','RARE','ULTRA-RARE'][r],'Bold',6.6,WHITE)
            b.para(x,y+109,83,name,'Bold',9.2,11,INK)
        b.end()



def field_lessons(b,items):
    drawings = {name:image for name, _, image in items}
    units = [
        ('Inside the pack','Choose gear for the room ahead.',[
            ('Sword','Items and the Satchel','Press Start. Highlight a tool on Items and press the button you want to assign. From any page, Select opens the Satchel with the rest of your possessions.'),
            ('Cream Map','Map and Astrolabe','Press R to reach the map. Look for two chests in each region. Its Map reveals rooms. Its Astrolabe adds markers. Find both tools again when you enter the other region.'),
            ('Piece of Heart','Read the field HUD','Your remaining hearts are on the left and gilt is near the center. A, B and L show the equipped tools and their ammunition. The corner map marks the room you occupy.')]),
        ('Sword lessons','Learn these techniques from the run’s skill rewards.',[
            ('Spin Attack','Hold, charge, release','After learning Spin Attack, keep holding the sword button after a cut. Release when the charge is ready to cut around Bloom. Fast Spin shortens the wait.'),
            ('Roll Attack','Attack out of movement','With Roll Attack learned, press the sword button during a roll to thrust. Down Thrust turns a descending cloak jump into a strike.'),
            ('Sword Beam','Choose the right opening','Sword Beam fires at full health. The Enduring Blade lets a learned beam fire at any health.')]),
        ('Crossings','Look for the object that makes the crossing possible.',[
            ('Cane of Pacci','Springs and shells','Point the cane at a marked spring hole. It can also tip armored creatures so the soft part is exposed. Along the Cream summit route, save a slot for the cane.'),
            ('Flippers','Water, wind and rails','With Flippers, press A in deep water to dive briefly. In a rail chamber, A boards the minecart and requests a stop at the next station. Directional input steers a silk parachute.'),
            ('Fourfold Sword','Heavy mechanisms','Charge the Fourfold Sword on split pads to form companions. Line them up with broad switches. The Root Gauntlet helps with heavy obstacles elsewhere.')]),
        ('Tricks of the trade','Tools keep working between fights.',[
            ('Boomerang','Recover from a distance','Throw a boomerang across the room to stun, work a switch or fetch loose pickups. The sword also collects hearts and gilt within the blade’s reach.'),
            ('Glass Bottle','Keep a second chance','Equip an empty bottle beside water or a loose fairy. Stored water feeds a marked sprout. A bottled fairy can rescue Bloom when he falls. Milk provides two drinks.'),
            ('Gust Jar','Open the path','Hold the jar on dust or webs. Release a charged gust to shove. For a cracked wall, tap Blightseeds to drop one, or hold and release to throw it. Save the Grail Lamp for silk and censers.')]),
        ('Shared discoveries','The Trophy Case remembers finds across expeditions.',[
            ('Glass Bottle','One page, four bottles','Each Glass Bottle award adds a vessel until you have four. Open your Satchel to see what each holds. Assign a bottle to a button and check the number of servings left.'),
            ('Four Seals','Follow the contract','Your first proof opens the Four Seals page. It records each proof you have ever earned. For the current expedition, open Key Items and check which seals you carry.'),
            ('Golden Fusion','Read the gold pieces','The Flow piece opens a gate. The statue seal needs Left, Middle and Right together. The Golden Fusion page records each find. Check Key Items before visiting a seal.')])]
    for idx,(title,intro,rows) in enumerate(units):
        b.start('Field techniques',title,intro,{0:'lessons',4:'discoveries'}.get(idx))
        for i,(item,head,desc) in enumerate(rows):
            x=22; y=87+i*94
            b.rect(x,y,64,72,TEAL);b.image(drawings[item],x+8,y+8,48,49,crop=True,native=True)
            b.line(x+6,y+65,x+58,y+65,BRASS,1.7)
            b.label(x+77,y+16,head,'Title',13,WINE)
            bottom=b.para(x+77,y+32,272,desc,size=10.1,leading=14)
            assert bottom<y+92,(head,bottom)
            b.line(x+77,y+78,372,y+78,PALE)
        b.end()


def checklist(b):
    b.start('Beyond the endings','Milestones','Fourteen brass plaques. A single profile carries them across expeditions.','milestones')
    data=[('First Victory','Finish any route.'),('The Grail','Take the Grail from the fallen Heart.'),
          ('Summit Guardian','Defeat the Peak Curd Wyrm.'),('Four-Seal Champion','Claim the Earth Element.'),
          ("Peddler’s Exchange",'Give the Peddler Blightseeds.'),('Moss Archivist','Give the Archivist Quill Moth.'),
          ('Brook Locksmith','Trade the Blighted Tree card.'),('Rind Collector','Trade the Blight Heart card.'),
          ('Golden Rope','Defeat the summoned Golden Rope.'),('Complete Card Album','Discover all sixteen designs.'),
          ('Cream Access','Earn 500 points or win once.'),('Hidden Pot Trials','Earn 500 points.'),
          ('Advanced Trials','Earn 1,500 points or win twice.'),('Rank IV','Accumulate 2,000 points.')]
    for i,(name,how) in enumerate(data):
        row,col=divmod(i,2);x=22+col*181;y=94+row*38
        b.c.setStrokeColor(color(BRASS));b.c.rect(x,SIZE-y,7,7,stroke=1,fill=0)
        b.label(x+13,y,name,'Bold',9,WINE)
        b.para(x+13,y+12,150,how,size=8.2,leading=10)
    b.end()


def create(b):
    cart=b.cart; items,retired=cart.items(); creatures=cart.creatures();cards=cart.cards()
    assert len(items) >= 80 and (len(retired),len(creatures),len(cards))==(25,84,16)
    item_pages, creature_pages = (len(items)+9)//10, (len(creatures)+9)//10
    b.page=1; b.c.bookmarkPage('cover'); b.c.addOutlineEntry('Cover','cover',0)
    b.image(b.cover,0,0,SIZE,SIZE); b.rect(0,365,SIZE,31,INK)
    b.label(17,385,'INSTRUCTION BOOKLET','Bold',11.5,WHITE)
    b.label(379,383,'FIELD GUIDE EDITION','Bold',7.5,'#D9B775',True); b.end()
    contents(b, item_pages, creature_pages)
    b.topic('First steps','A new expedition','The layout changes each run. Landmarks keep their meaning.',
            'starting-gear','You start with the Sword, Bark Shield and Drain Cap. Find new gear as you explore.',
            [('What to do first','Walk north through the Drain. The left ladder enters the Forest. The right ladder leads to The Curdled Cream. You can return with the Drain Cap.'),
             ('Keeping a run','At the Trophy Case press Start, then choose Save expedition. Continue wakes Bloom in the Drain with his gear and the routes he opened. Death also saves a checkpoint.')],'start')
    controller(b)
    b.topic('Swordplay','The reach of a sword','Turn first, then commit. Each facing has its own sweep.',
            'forest-sword','Watch the steel move. An enemy beside the leading edge can be hit before one straight ahead.',
            [('Step and cut','Aim along a side of the target and tap your sword button. During recovery, tap again for the next swing, or hold a direction and tap R to roll away.'),
             ('Read the windup','The Bellflower points its trumpet before it fires. Sidestep its lane or return the seed with your sword. A Quill Moth folds its wings before diving. Guard from the front or move across its line.')],'combat')
    b.topic('Home waters','The Drain','Brass fixtures, damp brick and two ways into daylight.',
            'drain-wizard','On the north bank, the Wizard knows the trials. The Trophy Case records what you have found.',
            [('The Billious Peddler','Buy Healing Petals, Blightseeds, or arrows once you own the bow. A full pack or full health costs you nothing. His floating card bubble opens a separate trade.'),
             ('Read your pack','Start opens Items. Move to a tool, then press A, B or L to assign it. R changes pages. Select opens the Satchel for the extended gear list. R in the Satchel opens the atlas.')],'drain')
    b.topic('First region','Blighted Forest','Return to the branches that your last tool could not open.',
            'forest-entry','Short-lived arrows show the room’s real ways out. Check your map before leaving a promising side path.',
            [('Three gates','Win the seed trial for Blightseeds and break cracked stone. The Grail Lamp burns the web. The Petal Cloak crosses the chasm. Follow the trial clue when a gate stays shut.'),
             ('In the hollows','Look inside tree mouths, caves and thickets. A chest opens from below. The Forest Map reveals room outlines. The Forest Astrolabe marks rewards and the deepest glade.')],'forest')
    b.topic('Second region','The Curdled Cream','Every room can hold a lower route and an upper shelf.',
            'grip-bracelet','Press Up against marked rock to grip it. Move in all four directions and swing while climbing. A hit knocks you loose.',
            [('Read the cliff','Ladders and rock faces join shelves. Caves can link distant rooms. A worn lip marks a committed drop, sometimes across several rooms. Check the atlas for the landing.'),
             ('Work toward the peak','The three trials award Blightseeds, the Grail Lamp, then the Petal Cloak and Cane of Pacci. At the summit, turn the guardian’s head with the cane and strike the exposed core.')],'cream')
    b.topic('Exploration','Side paths & trials','A new seed deals its favors and hazards into different rooms.',
            'regional-map','Select an explored room on the map. Its discovered features help you retrace a useful detour.',
            [('Seven field jobs','A regional giver may ask for a pot search, hunt, scavenger search, unseen crossing, delivery of a carried pot, courier run, or block puzzle. Listen for the stakes and the destination.'),
             ('Waves and chambers','A wave site keeps sending tougher groups. Five clears earn the Golden Croissant, which protects you briefly on room entry. Elsewhere, watch for matching memory runes, pressure plates, cisterns and locked caches.')],'trials')
    b.people('On the road','Listen from the front with A. Some favors take a second conversation.',[
        ('Bloom','A flower-and-root wanderer with a sword, a Bark Shield and a way home. Choose the rest of his tools as the expedition unfolds.',cart.art('portrait',0)),
        ('The Drain Wizard','The pale keeper with a lit staff. Ask about your next trial and the regional seals.',cart.face('GATEKEEPER')),
        ('The Hermit Knight','His rusting sword can no longer clear his glade. Talk again after the last beast falls for a key and gilt.',cart.face('HERMIT')),
        ('The Weeping Nun','Return her lost relic from another chamber. She gives Bloom a Heart Container.',cart.face('NUN')),
        ('The Blind Gardener','Light his four censers with the Grail Lamp and return to collect a key.',cart.face('GARDENER'))],'people')
    b.people('Those who trade','Approach the thought bubble and press Select.',[
        ('Billious Peddler','The frog in the Drain wants Blightseeds. His reward is a Boomerang, or 100 gilt if you already carry one.',cart.art('portrait',1)),
        ('Moss Archivist','After four kills, bring a Quill Moth print. The Archivist pays 100 gilt and opens a nearby cache.',cart.art('portrait',2)),
        ('Brook Locksmith','Return when the brook is quiet. The Blighted Tree print opens a real door to a hidden pocket.',cart.art('portrait',3)),
        ('Rind Collector','After fifteen kills, bring the Blight Heart print to this Cream shelf. The Golden Rope it summons pays 200 gilt and a Heart Piece.',cart.art('portrait',4))])
    b.topic('Collection','Trading Cards','Sixteen original prints. Spare copies belong to the current expedition.',
            'billious-trader','Read the request, scroll to an owned card and press A to offer. A wrong guess keeps your card.',
            [('Where to look','Enemy defeats, chests, quests and events can award cards. Regional waves provide repeat chances. Green means common, bright blue uncommon, deep blue rare and gold ultra-rare.'),
             ('Other people to seek','The Stranger in a hollow sells a Heart Piece for 10 gilt. Mountain folk share advice about shelves and trials. Field givers set the terms of a job, and a courier’s recipient waits in the named region.')],'album')
    plate_cards(b,cards)
    b.topic('Permanent collection','The Trophy Case','Approach the north-bank cabinet and press A.',
            'trophy-case','L and R change the tab. Select shows discoveries only. A inspects, B steps back.',
            [('Browse the shelves','Up and Down move one entry. Left and Right turn a page. In an exhibit, Left or Right visits its neighbor and Up or Down scrolls the notes. Cards remain on record even after a trade.'),
             ('Run Options','Start from the case index opens Run Options. Save expedition writes your checkpoint. Difficulty changes the odds in later waves. Optional challenge mode ties some events and rewards to your record.')],'case')
    b.topic('Objectives','Three ways to win','Any ending completes the expedition. The Trophy Case survives it.',
            'forest-heart','Watch the Heart’s pulse. Its spores and lunges change as it weakens. Stay for the Grail when it falls.',
            [('The Grail and the summit','Defeat the Blight Heart and take its Grail. Or earn the three ascent tools, reach the high peak and defeat the Peak Curd Wyrm. Each route has its own trophy.'),
             ('The Four Seals','Find the current regional objective on your atlas or ask the Wizard. Earn Fire, Water and Wind proofs. Finish the three trials in either region to reach the last guardian, then collect the Earth Element.')],'goals')
    field_lessons(b,items)
    b.catalogue(items,'Item register','items')
    b.catalogue(creatures,'Creature register','creatures')
    checklist(b)
    b.start('Pocket reference','Before you leave','A final page for the hand holding the cartridge.')
    b.rect(21,87,354,86,TEAL);b.image(cart.art('card',13),32,98,61,61,native=True)
    b.para(105,113,250,'The field changes with every seed. A sword, a way home and a pencilled-in room on your map are enough to begin.','Book',12.5,17,WHITE)
    end=b.textrow(22,195,350,'Continuing an older expedition',f'Your discoveries carry over to the new shelves. The Trophy Case groups related finds and counts {len(items)} item pages. Retired effects clear on Continue. Check your Satchel for the contents of each bottle and your A, B and L assignments.')
    assert end<=305,end
    b.line(22,305,372,305);b.textrow(22,326,350,'A last look','Check the thought bubble. Look down before a drop. Save at the cabinet before you switch off.')
    b.end()
    assert b.page==23+item_pages+creature_pages,b.page
    b.c.save()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('rom','elf','header','gallery','cover','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    parser.add_argument('--fonts',type=Path,default=Path('/usr/share/fonts/truetype'))
    args=parser.parse_args()
    fontsetup(args.fonts)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    book=Book(args.out,Cartridge(args.rom,args.elf,args.header),args.gallery,args.cover)
    create(book)


if __name__=='__main__':
    main()
