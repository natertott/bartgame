#!/usr/bin/env python3
"""Inspect displayed watcher cells and a locked courier offer on a compiled ROM.

Isolated fixtures only select title seeds, regular room loads and hero positions.
Quest, clock, camera, OAM, entitlement and completion state come from the game.
For full movement routes use regional_journey_review.py --suite quest --kind 4
with --seed 3 and --seed 10. For five waves run regional_pairs_native.py --suite wave.
"""
import argparse
from pathlib import Path
import probe as P
import release_boundary_review as B
from regional_journey_review import Journey, sha


def start_quest(run, kind):
    p = next(p for p in run.plans() if p['quest_kind'] == kind)
    run.request_room(p['area'], p['cell'], p['cell'] * 2 + p['terrace'])
    x, y = run.run.snapshot()['spots']['npc']
    run.wait_normal()
    run.nav(x * 16 + 8, y * 16 + 14)
    run.run.tap('A', 4)
    return B.text_message(run.c)


def courier(run):
    run.start(25)
    for restricted in (True, False):
        run.open_trophy_settings()
        run.run.tap('A', 12)
        run.run.dismiss()
        run.wait_normal()
        run.check('challenges ' + ('enabled' if restricted else 'disabled'),
                  bool(run.run.snapshot()['entitlement']) == restricted)
        notice = start_quest(run, 6)
        run.run.image('courier-locked' if restricted else 'courier-open')
        run.run.dismiss()
        run.run.keys([], 4)
        quest = run.quest()
        if restricted:
            run.check('locked ladder explained without assigning a parcel',
                      'Cream' in notice and '500' in notice and 'Trophy Case' in notice
                      and not quest['state'] and not quest['cargo_held'], (notice, quest))
            run.request_room(0, 0)
        else:
            run.check('same giver can issue parcel after unlocking',
                      quest['state'] == 2 and quest['kind'] == 6 and quest['target_area'] == 3
                      and quest['cargo_held'], (notice, quest))


def footprints(run, name):
    tiles = run.r_addr + run.extra['r_icons']
    tile = P.r16(run.c, tiles + 2 * run.defs['F_HANDOFF_WARNING'])
    goal = P.r16(run.c, tiles + 2 * run.defs['F_HANDOFF_GOAL'])
    cam_x, cam_y = (P.r16(run.c, P.sym('gCam' + d)) for d in ('X','Y'))
    rows = run.r_addr + run.extra['r_warning']
    cells = {(x * 16 - cam_x, y * 16 - cam_y) for y in range(32)
             for x in range(32) if P.r32(run.c, rows + 4 * y) & (1 << x)
             and -16 < x * 16 - cam_x < 240 and -16 < y * 16 - cam_y < 160}
    resources = run.run.resources()
    markers = [(a['x'],a['y']) for a in resources['world_oam'] if a['tile'] == tile]
    run.check('exact coverage with distinct marker and no duplicate sprites at ' + name,
              tile and goal and tile != goal and cells and sorted(cells) == sorted(markers)
              and not resources['alloc_failures'], dict(camera=[cam_x,cam_y],mask=sorted(cells),oam=markers))
    run.run.image(name)
    return {(x + cam_x,y + cam_y) for x,y in cells}


def watcher(run):
    run.start(3)
    notice = start_quest(run, 4)
    run.check('briefing distinguishes gold and red', 'gold' in notice and 'red' in notice,notice)
    run.run.dismiss()
    run.run.keys([], 2)
    # On this seed the middle watcher faces east. In the old ROM the first
    # capture happened at (120,299) despite no warning at Bloom's feet.
    run.nav(120,316)
    run.run.keys([], 45)  # let the camera finish panning to the fixture
    cells = footprints(run, 'crosses')
    run.check('off-axis warning 48 pixels ahead and one row across', (112,272) in cells,sorted(cells))
    on_cross = False
    missed = []
    for step in range(29):
        run.run.keys('UP',1)
        actor = run.run.snapshot()['actor']
        foot = (actor['x']//16*16,(actor['y']-4)//16*16)
        on_cross = foot in cells
        if run.quest()['state'] == 4:
            break
        if on_cross:
            missed.append(foot)
        if step == 10:
            run.run.image('old-edge-now-safe')
    run.check('walking is safe until actual contact with the displayed cross',
              run.quest()['state']==4 and on_cross and not missed,
              dict(step=step,foot=foot,actor=actor,missed=missed))
    run.run.image('cross-contact')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--bundle', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path)
    args=ap.parse_args()
    failures=[]
    for case in (watcher, courier):
        run=Journey(args.bundle,args.out / case.__name__)
        run.harness_sha256=sha(__file__)
        case(run)
        run.scope_complete=all(c['passed'] for c in run.checks)
        run.save()
        if not run.scope_complete:
            failures.append(case.__name__)
    if failures:
        raise SystemExit('Failed '+', '.join(failures))


if __name__=='__main__':
    main()
