#!/usr/bin/env python3
"""Play equipped bomb throws in a private mGBA session.

A seeded Drain and fixtures set position, facing, gear and ammunition. The
hostile control asks the debug spawner for one real Bomb Peahat and moves
Bloom to the edge of its falling projectile. No HP, AI, timer, terrain,
projectile or result fields are written. Measure the actual explosion sprite
and the armed remote actor independently from the requested throw range.

Run after make. Pass --out DIR for native captures and the measurement log.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

import critical_path as C
import probe as P

# Open runs and a narrow eastward lane in the native Drain.
LANES = [(232, 172, 0, -1), (232, 212, 1, 0), (232, 160, 0, 1), (232, 212, -1, 0)]
DIR = ('north', 'east', 'south', 'west')
IMPACT, REMOTE = 2, 8
AK_OBJECT, OBJ_BOMB, AK_FX, FX_BLAST = 6, 21, 7, 2
BOMB_PEAHAT, ENEMY_BOMB = 47, 101


def find(c, kind, subtype):
    base = P.sym('gActors')
    for i in range(1, 96):
        a = base + i * P.ACTOR_SIZE
        if P.r8(c, a) == kind and P.r8(c, a+1) == subtype:
            return P.actor(c, i)
    return None


def position(c, x, y):
    for offset, val in ((P.A_X, x), (P.A_Y, y)):
        P.w16(c, P.sym('gActors') + offset, 0)
        P.w16(c, P.sym('gActors') + offset + 2, val)


def hostile_blast(c):
    """One hostile bomb, with the player clear of the flying body."""
    position(c, 200, 270)
    P.w16(c, P.sym('gDbgSpawn'), (1 << 8) | BOMB_PEAHAT)
    for _ in range(220):
        P.run(c, 1)
        shot = find(c, 3, ENEMY_BOMB)
        if shot and shot['z'] <= 5:
            break
    else:
        raise AssertionError('No Bomb Peahat projectile')
    hp = P.r16(c, P.sym('gPl'))
    position(c, shot['x']-20, shot['y'])
    for _ in range(16):
        P.run(c, 1)
        if not find(c, 3, ENEMY_BOMB):
            break
    if not find(c, AK_FX, FX_BLAST):
        raise AssertionError('Hostile projectile did not explode')
    return dict(impact=(shot['x'],shot['y']), hp_before=hp, hp_after=P.r16(c, P.sym('gPl')))


def run(rom, out):
    c = P.boot(str(rom), seed=0xb4a7)
    C.dismiss(c)
    pl, hero, charge, inv = (P.sym(n) for n in ('gPl','gActors','gBombChargeTicks','gLegacyInventory'))
    P.w8(c, pl+8, P.r8(c,pl+8) | 2)
    P.w8(c, pl+7, 9)
    P.w8(c, inv+1, P.r8(c,inv+1) | 1)
    seed = c.save_raw_state()
    results = []

    def restore():
        if not c.load_raw_state(seed):
            raise RuntimeError('Failed to restore Drain snapshot')

    def check(name, ok, **detail):
        print('PASS' if ok else 'FAIL', name, detail)
        results.append(dict(name=name, passed=bool(ok), detail=detail))

    def snap(name):
        if out:
            P.snap(c, str(out / (name+'.png')))

    def toss(eq, face, ticks, expected, wall=False):
        restore()
        x,y,dx,dy = LANES[face]
        if wall:
            x,y = 236,160
            # The east wall starts at x=256. The last legal pixel is 255.
            assert P.r8(c,P.sym('gRoom')+4098+64*((y-4)//8)+32)
        label = ('remote' if eq == REMOTE else 'impact') + '-' + DIR[face] + '-' + str(ticks)
        if wall:
            label += '-wall'
        position(c,x,y)
        P.w8(c,hero+P.A_FACING,face)
        P.w8(c,hero+P.A_DIR,face*8)
        P.w8(c,pl+10,eq)
        P.run(c,5)
        hp = P.r16(c,pl)
        frames = 0
        c.set_keys(c.KEY_B)
        # A game update can span two video frames. Release as soon as the
        # requested count is present. Include a long hold beyond saturation.
        while frames < (ticks+12 if ticks <= 120 else ticks):
            c.run_frame()
            frames += 1
            if P.r8(c,charge) >= ticks:
                break
        held = P.r8(c,charge)
        intact = P.r8(c,pl+7)==9 and not find(c,AK_OBJECT,OBJ_BOMB)
        if ticks==120 and face==1 and not wall:
            snap(label+'-held')
        c.set_keys()
        for age in range(50):
            c.run_frame()
            obj = find(c, AK_OBJECT, OBJ_BOMB)
            fx = find(c, AK_FX, FX_BLAST)
            if fx or (obj and obj['state']==1):
                break
            if age==14 and face==1 and ticks==120 and not wall:
                snap(label+'-flight')
        armed = None
        if eq==REMOTE and obj:
            P.run(c,180)
            obj = find(c, AK_OBJECT, OBJ_BOMB)
            if obj and obj['state']==1:
                armed = (obj['x'],obj['y'])
                if face==1 and ticks==120 and not wall:
                    snap(label+'-armed')
                P.press(c,'B',2,3)
                fx = find(c, AK_FX, FX_BLAST)
        at = (fx['x'],fx['y']) if fx else None
        target = (x+expected*dx,y+expected*dy)
        P.run(c,6)
        if ticks in (1,120) and face==1:
            snap(label+'-burst')
        check(label, held==min(ticks,120) and intact and at==target and
              (eq!=REMOTE or armed==target) and P.r8(c,pl+7)==8 and P.r16(c,pl)==hp
              and P.player_pos(c)==(x,y) and not find(c,AK_OBJECT,OBJ_BOMB),
              held=held, video_frames=frames, before=(x,y), after=at, expected=target,
              armed=armed, ammo=P.r8(c,pl+7), damage=hp-P.r16(c,pl))

    for eq in (IMPACT, REMOTE):
        for face in range(4):
            toss(eq, face, 120, 64)
        for ticks, distance in ((1,0), (3,0), (30,24), (60,32), (90,48), (119,63), (180,64)):
            toss(eq, 1, ticks, distance)
        toss(eq, 1, 120, 19, wall=True)

    restore()
    hit = hostile_blast(c)
    check('Hostile explosion still hurts Bloom', hit['hp_before']-hit['hp_after']==4, **hit)
    passed = sum(row['passed'] for row in results)
    if out:
        report = dict(method=__doc__,rom_sha256=hashlib.sha256(rom.read_bytes()).hexdigest(),
                      checks=results, passed=passed,total=len(results))
        (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print('RESULT',passed,'/',len(results))
    return int(passed!=len(results))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',type=Path)
    ap.add_argument('--bundle',type=Path)
    args = ap.parse_args()
    if args.out:
        args.out.mkdir(parents=True,exist_ok=True)
    if args.bundle:
        P.MAP=str(args.bundle/'bartgame.map')
        P.ROM=str(args.bundle/'bartgame.gba')
    with TemporaryDirectory() as tmp:
        raise SystemExit(run(Path(shutil.copy(P.ROM,tmp)),args.out))
