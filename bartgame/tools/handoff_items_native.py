#!/usr/bin/env python3
"""Actual mGBA input review; loadout, navigation and hostile encounter fixtures."""
from pathlib import Path
import sys,re,json,struct,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent));import probe as P,critical_path as C,bloom_probe as B
from types import SimpleNamespace
import argparse
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--bundle',required=True);parser.add_argument('--out',required=True);args=parser.parse_args()
bundle=Path(args.bundle).resolve();out=Path(args.out).resolve();out.mkdir(parents=True,exist_ok=True)
P.ROM=str(bundle/'bartgame.gba');P.MAP=str(bundle/'bartgame.map');P._syms=None
D=B.configure(SimpleNamespace(map=P.MAP,assets_header=str(bundle/'assets.h')))
checks=[];frames={};fixtures=[]
def check(name,ok,detail=None):checks.append(dict(name=name,passed=bool(ok),detail=detail));print('PASS' if ok else 'FAIL',name,detail,flush=True)
def w32(c,a,n):P.w16(c,a,n&65535);P.w16(c,a+2,(n>>16)&65535)
def raw(c,a,n):return bytes(P.r8(c,a+i) for i in range(n))
def shot(c,name):P.snap(c,str(out/(name+'.png')))
def equip(c,eq):
 pl=P.sym('gPl');P.w8(c,pl+9,1);P.w8(c,pl+10,eq);P.w8(c,pl+11,0)
 fixtures.append(dict(kind='loadout equipment only',B=eq));P.run(c,40)
def nav(c,x=200,y=270,face=1):
 a=P.sym('gActors');w32(c,a+8,x<<16);w32(c,a+12,y<<16);P.w8(c,a+7,face);P.w8(c,a+6,face*8)
 fixtures.append(dict(kind='navigation position/facing only',x=x,y=y,face=face));P.run(c,5)
def actors(c,kind=None,typ=None):
 return [dict(i=i,**P.actor(c,i),v=list(raw(c,P.sym('gActors')+64*i+48,6))) for i in range(1,96) if (kind is None or P.r8(c,P.sym('gActors')+i*64)==kind) and (typ is None or P.r8(c,P.sym('gActors')+i*64+1)==typ)]
c=P.boot(rom=P.ROM,seed=0xb4a7);C.dismiss(c)
for i in range(4):P.press(c,'A',2,12)
C.dismiss(c);P.run(c,40)
check('real fresh run in sewer',C.area(c)==0,dict(actor=P.actor(c,0),state=C.gstate(c)))
# Disclosed ownership/ammunition fixture. No HP, enemy, room, action, completion,
# animationclock or timer fields are assigned by this review.
li=P.sym('gLegacyInventory');pl=P.sym('gPl')
for i in range(16):P.w8(c,li+i,255)
P.w8(c,pl+8,0x7f);P.w8(c,pl+36,0x1f);P.w8(c,pl+35,40);P.w8(c,pl+7,20)
fixtures.append(dict(kind='loadout ownership and ammunition only',all118=True,arrows=40,bombs=20))
for name,eq,kind,damage in [('boomerang',10,0,0),('magic-boomerang',11,1,0),('spatula',14,2,2),('fire-rod',17,3,4),('light-arrow',9,4,4)]:
 equip(c,eq);nav(c);before=P.r8(c,pl+35);P.hold(c,'B',1);P.run(c,2)
 got=[a for a in actors(c,6,23) if a['v'][0]==kind]
 check(name+' input spawns explicit tool actor',len(got)==1,got)
 if got:check(name+' damage matches tool',P.r8(c,P.sym('gActors')+got[0]['i']*64+47)==damage,got)
 shot(c,name);P.run(c,180)
 if eq==9:check('Light Arrow consumes one arrow',P.r8(c,pl+35)==before-1)
equip(c,13);nav(c);P.hold(c,'B',122);P.run(c,2);got=[a for a in actors(c,6,23) if a['v'][0]==6];check('Gust medium charge releases gust',bool(got),got);shot(c,'gust-release');P.run(c,160)
for eq in (15,16):
 equip(c,eq);nav(c);start=P.player_pos(c);P.hold(c,'B',28)
 check('Retired button '+str(eq)+' is inert',P.player_pos(c)==start and not P.r8(c,pl+25) and P.actor(c,0)['state']==0)
equip(c,4);nav(c);P.hold(c,'B',8);a=P.actor(c,0);check('Cape takes actual jump state and height',a['state']==5 and a['z']>0,a);shot(c,'cape');P.run(c,90)
# Spawn a real beetle in the Drain with the debug spawn request. The
# projectile, enemy's HP/AI, OBJ flip flag and recovery all come from play.
equip(c,14)
snapshot=c.save_raw_state()
nav(c,134,232);P.run(c,40)
nav(c,272,292)
P.w16(c,P.sym('gDbgSpawn'),1<<8);P.run(c,2)
bug,=actors(c,2,0)
fixtures.append(dict(kind='one test beetle via spawn request',actor=bug['i']))
nav(c,134,232)
def overturned():
    actor=P.sym('gActors')+64*bug['i']
    frame=P.r8(c,P.sym('gEnemyPresentedFrame')+bug['i'])
    tile=P.r16(c,actor+44)+frame*B.sheet_metadata(c,P.r8(c,actor+36))['frame_tiles']
    body=next((o for o in B.oam(c) if o['tile']==tile),None)
    if body:return bool(P.r16(c,0x07000002+body['index']*8)&0x2000)
check('Beetle begins upright',overturned() is False)
shot(c,'spatula-ready')
P.press(c,'B',1,16)
shot(c,'spatula-flight')
check('Spatula projectile travels toward the target',
      any(a['v'][0]==2 and P.player_pos(c)[0]<a['x']<bug['x'] for a in actors(c,6,23)))
P.run(c,25)
shot(c,'spatula-flipped')
flipped=c.save_raw_state()
down=P.actor(c,bug['i'])
check('Spatula flips the beetle without hurting it',
      overturned() is True and down['hp']==bug['hp'] and not actors(c,6,23),down)
P.run(c,15)
check('Flipped beetle stays down',overturned() is True and P.actor(c,bug['i'])==down)
P.run(c,46)
check('Beetle rights itself and resumes pursuit',
      overturned() is False and P.actor(c,bug['i'])['x']<down['x'],P.actor(c,bug['i']))
if not c.load_raw_state(flipped):raise RuntimeError('Could not restore the flipped beetle')
before=P.r16(c,pl)
P.hold(c,'RIGHT',30)
check('Toppled beetle does no contact damage',
      overturned() is True and abs(P.player_pos(c)[0]-down['x'])<10 and P.r16(c,pl)==before)
if not c.load_raw_state(flipped):raise RuntimeError('Could not restore the flipped beetle')
P.hold(c,'RIGHT',22)
P.press(c,'A',2,12)
check('A sword cut can finish the toppled beetle',not actors(c,2,0))
if not c.load_raw_state(snapshot):raise RuntimeError('Could not restore the Drain')
# Verify a tap drop next to Bloom. For healing, draw actual hostile bombs
# from the developer spawn request rather than writing low HP.
from bomb_throw_native import hostile_blast
P.w8(c,li+42,0x24)
fixtures.append(dict(kind='bottle1 contents loadout',value='Red Potion'))
equip(c,2);nav(c)
hp0=P.r16(c,pl);ammo=P.r8(c,pl+7)
P.press(c,'B',1,60)
check('Bloom survives a tap drop unhurt',P.r16(c,pl)==hp0 and P.r8(c,pl+7)==ammo-1,
      dict(hp=P.r16(c,pl),ammo=P.r8(c,pl+7)))
def enemy_hit():
    hit=hostile_blast(c)
    fixtures.append(dict(kind='Bomb Peahat spawn, position Bloom near the falling bomb',**hit))
    P.run(c,83)
    return hit
hit=enemy_hit()
check('Hostile bomb inflicts real damage',hit['hp_before']-hit['hp_after']==4,hit)
equip(c,19);P.press(c,'B',1,40)
check('Red Potion cures real damage and empties bottle',P.r16(c,pl)==hp0 and P.r8(c,li+42)==0,
      dict(hp=P.r16(c,pl),bottle=P.r8(c,li+42)))
P.w8(c,li+42,0x28);fixtures.append(dict(kind='bottle1 contents loadout',value='Fairy'))
for _ in range(6):
    hit=enemy_hit()
    if not P.r8(c,li+42):break
check('Bottled Fairy rescues a lethal hostile blast',hit['hp_before']==4 and P.r8(c,li+42)==0 and P.r16(c,pl)>0,
      dict(hp=P.r16(c,pl),state=P.actor(c,0)['state']))
shot(c,'fairy-rescue')
(out/'report.json').write_text(json.dumps(dict(checks=checks,fixtures=fixtures,rom_sha256=hashlib.sha256((bundle/'bartgame.gba').read_bytes()).hexdigest(),notes='Equipment, navigation, Beetle and Bomb Peahat spawn fixtures. No HP/AI/action/completion/geometry/framebuffer writes.'),indent=2))
print('RESULT',sum(x['passed'] for x in checks),'/',len(checks))
raise SystemExit(int(not all(row["passed"] for row in checks)))
