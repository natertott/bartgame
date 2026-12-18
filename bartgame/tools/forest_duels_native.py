#!/usr/bin/env python3
"""Reproduce the Confessor misses and the Heart's out-of-bounds Grail in mGBA.

Use a disposable --out directory. The Confessor uses a clear practice floor
and live enemy spawns. The Heart gets the real north entry and a bow/quiver
fixture. Bow pressure, a sidestep, sword counterattacks and pickup use only controls. A separate negative control
moves the defeated Heart to the old invalid drop location.
"""
import argparse
import json
from pathlib import Path

import critical_path as C
import lift_probe as L
import probe as P
import wood_probe as W
from combat_contacts_native import FOOT, FORWARD, DIRECTIONS, Review, sha

SEED = 0xB4A7
WINDUP, SWING = 6, 7
BURST, LUNGE, DYING, AIM = 2, 4, 6, 7
ENEMY, PICKUP, HEART, GRAIL = 2, 4, 5, 6
WIN = 6


def confessor(r):
    c = r.core
    for facing, (dx, dy) in enumerate(FORWARD):
        r.reset(facing)
        name = DIRECTIONS[facing]
        i = r.encounter(4, FOOT[0] + 62 * dx, FOOT[1] + 62 * dy)
        hp = P.r16(c, r.player)
        for _ in range(240):
            if P.actor(c, i)['state'] == WINDUP:
                break
            r.tick()
        actor = P.actor(c, i)
        r.check(name + ' approach gives a full tell before contact',
                actor['state'] == WINDUP and actor['timer'] == 16 and P.r16(c, r.player) == hp, actor)
        if facing == 0:
            r.shot('confessor-windup')
        windup = c.save_raw_state()
        for _ in range(32):
            r.tick()
            if P.r16(c, r.player) != hp:
                break
        actor = P.actor(c, i)
        r.check(name + ' first swing hits idle Bloom when its blade becomes live',
                actor['state'] == SWING and actor['timer'] == 10 and P.r16(c, r.player) < hp, actor)
        if facing == 0:
            r.shot('confessor-strike')
        assert c.load_raw_state(windup)
        P.hold(c, 'UP' if dx else 'RIGHT', 16)
        P.run(c, 16)
        r.check(name + ' sidestep evades that exact swing', P.r16(c, r.player) == hp)


def heart(r):
    c = r.core = P.boot(rom=P.ROM, seed=r.seed)
    C.dismiss(c)
    goal = C.world(c)['goal']
    L.warp(c, goal, 0)
    C.dismiss(c)
    hero = r.player
    P.w8(c, hero + 9, 6)  # equip Thorn Bow on A
    P.w8(c, hero + 35, 50)
    P.w8(c, hero + 36, P.r8(c, hero + 36) | 1)
    i, boss = W.find_actor(c, ENEMY, HEART)
    r.check('north entry to the real 40 HP Heart', goal == 8 and boss and boss['hp'] == 40, boss)
    if not boss:
        return
    P.hold(c, 'RIGHT', 12)
    P.hold(c, 'DOWN', 55)
    r.shot('bow-stance')
    aim, states, all_inside = [], [], True
    tell = None
    dodge = None
    for step in range(800):
        boss = P.actor(c, i)
        if boss['kind'] != ENEMY or C.cell(c) != goal:
            break
        state = boss['state']
        if not states or states[-1] != state:
            states.append(state)
        all_inside &= 80 <= boss['x'] <= 432 and 96 <= boss['y'] <= 304
        if state == AIM:
            aim.append((boss['x'], boss['y'], P.r8(c, r.hero + i * P.ACTOR_SIZE + P.A_DIR)))
            if tell is None:
                tell, hp = step, P.r16(c, hero)
            if len(aim) == 6:
                r.shot('heart-tell')
        if state == DYING:
            break

        # Press the attack until the Heart commits, then get off its line.
        # Staying still and shooting at the original spot can now kill Bloom.
        if tell is None:
            keys = ['A'] if step % 18 == 0 else []
        elif step - tell < 24:
            keys = ['RIGHT']
        elif step - tell <= 64:
            keys = []
            if step - tell == 44:
                r.shot('heart-dodge')
            if step - tell == 64:
                dodge = (state == BURST and P.r16(c, hero) == hp)
        else:
            px, py = P.player_pos(c)
            dx, dy = boss['x'] - px, boss['y'] + 8 - py
            keys = []
            if abs(dx) > 12:
                keys.append('RIGHT' if dx > 0 else 'LEFT')
            if abs(dy) > 10:
                keys.append('DOWN' if dy > 0 else 'UP')
            if (step - tell) % 2 == 0 and abs(dx) < 29 and abs(dy) < 29:
                keys.append('B')
        r.tick(*keys)
    r.check('bow pressure permits bursts and a locked 24-update charge',
            BURST in states and LUNGE in states and len(aim) >= 24 and len(set(aim[:24])) == 1, states)
    r.check('stepping across the windup avoids the full lunge', dodge, states)
    r.check('Heart stays on arena floor through the lethal hit',
            all_inside and boss['kind'] == ENEMY and boss['state'] == DYING, boss)
    if boss['kind'] != ENEMY or boss['state'] != DYING:
        return
    defeated = c.save_raw_state()
    hp = P.r16(c, hero)
    P.hold(c, 'DOWN', 46)
    P.run(c, 100)
    grail = C.find_actor(c, PICKUP, GRAIL)
    r.check('the death sequence ends with the Grail still in reach and Bloom safe',
            grail and grail['x'] == boss['x'] and grail['y'] in (boss['y'], boss['y'] + 8)
            and P.r16(c, hero) == hp, grail)
    r.shot('grail')
    if grail:
        for _ in range(120):
            x, y = P.player_pos(c)
            if C.gstate(c) == WIN or C.cell(c) != goal:
                break
            keys = []
            if abs(grail['x'] - x) > 1:
                keys.append('RIGHT' if x < grail['x'] else 'LEFT')
            if abs(grail['y'] - y) > 1:
                keys.append('DOWN' if y < grail['y'] else 'UP')
            r.tick(*keys)
        r.check('D-pad pickup wins without leaving the clearing',
                C.gstate(c) == WIN and C.cell(c) == goal and P.r16(c, P.sym('gGame') + 14) >= 1)
        P.run(c, 130)
        r.shot('victory')

    # Separate fallback proof at the former wall failure. No enemy edits in
    # the above controller fight, and no reward or room edits in either case.
    assert c.load_raw_state(defeated)
    at = r.hero + i * P.ACTOR_SIZE
    r.w32(at + P.A_X, 259 << 16)
    r.w32(at + P.A_Y, 370 << 16)
    P.run(c, 150)
    grail = C.find_actor(c, PICKUP, GRAIL)
    r.check('a body stranded in trees produces the canonical re-entry Grail',
            grail and (grail['x'], grail['y']) == (272, 200), grail)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    review = Review(args.bundle.resolve(), args.out.resolve(), SEED)
    confessor(review)
    heart(review)
    passed = sum(check['passed'] for check in review.checks)
    report = dict(method=__doc__, seed=SEED, rom_sha256=sha(review.bundle / 'bartgame.gba'),
                  checks=review.checks, fixtures=review.fixtures, images=review.media)
    (review.out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(f'RESULT {passed}/{len(review.checks)}')
    return passed != len(review.checks)


if __name__ == '__main__':
    raise SystemExit(main())
