"""Save unmodified 240x160 mGBA frames of matched art fixtures.

Run from bartgame with a matching build in each tree.
    python tools/board_art_review.py GAME_DIR OUTPUT_DIR
The room transitions, position and camera are test controls.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import critical_path as C
import probe as P


def capture(game, out, seed=0xB4A7):
    out.mkdir(exist_ok=True, parents=True)
    rom = game / 'bartgame.gba'
    P.MAP = str(game / 'build/bartgame.map')
    P._syms = None
    nm = subprocess.check_output(['arm-none-eabi-nm', str(game / 'build/bartgame.elf')], text=True)
    symbols = {line.split()[2]: int(line.split()[0], 16) for line in nm.splitlines()
               if len(line.split()) == 3}
    data = rom.read_bytes()
    report = dict(sha256=hashlib.sha256(data).hexdigest(), seed=hex(seed), shots={})
    with tempfile.TemporaryDirectory() as d:
        private = Path(d) / 'art.gba'
        private.write_bytes(data)
        c = P.boot(str(private), seed=seed)

        def shot(name):
            path = out / (name + '.png')
            P.snap(c, str(path))
            hero = P.actor(c, 0)
            hero['hp'] = C.pl(c, 0, True)  # Player HP lives outside Actor.
            report['shots'][name] = dict(area=C.area(c), cell=C.cell(c), hero=hero,
                                         sha256=hashlib.sha256(path.read_bytes()).hexdigest())

        def pos(x, y, face=2, frames=62):
            C.teleport(c, x, y)
            P.w8(c, P.sym('gActors') + P.A_FACING, face)
            P.w8(c, P.sym('gActors') + P.A_DIR, face * 8)
            P.run(c, frames)

        def record_collision():
            # Compare actual 8-pixel collision masks, including the state
            # of closed gates, independently of all illustration IDs.
            start = P.sym('gRoom') + 4098
            grid = bytes(c.memory.u8[start:start+4096])
            key = f'{C.area(c)}-{C.cell(c)}'
            report.setdefault('collision', {})[key] = hashlib.sha256(grid).hexdigest()

        def load(area, cell):
            transition = dict(sNextArea=area, sNextCell=cell, sNextSide=2, sTransPhase=0)
            if area == 3:
                transition.update(sCreamNextNode=cell*2, sCreamNextFacing=0, sCreamDropRows=0)
                for key in ('sCreamNextX', 'sCreamNextY'):
                    P.w16(c, symbols[key], 65535)
            for key, value in transition.items():
                P.w8(c, symbols[key], value)
            P.w8(c, P.sym('gGame'), 2)
            if not C.wait_play(c, area, 1200):
                raise RuntimeError((area, cell, C.gstate(c)))
            P.run(c, 3)
            for _ in range(5):
                if not P.r8(c, P.sym('gTbActive')):
                    break
                P.press(c, 'A', 2, 18)

        record_collision()
        shot('arrival')
        pos(248, 247)
        shot('bridge')
        for name, x, y in [('stall', 96, 122), ('hall', 248, 142), ('wizard', 326, 124)]:
            pos(x, y)
            shot(name)
        pos(344, 117, 0)
        P.press(c, 'A', 2, 90)
        shot('talk')
        for _ in range(12):
            if not P.r8(c, P.sym('gTbActive')):
                break
            P.press(c, 'A', 2, 18)
        report['stages'] = [v['stage'] for v in C.world(c)['cells']]
        hub = c.save_raw_state()
        for area, prefix in ((1, 'forest'), (3, 'cream')):
            for cell in range(len(report['stages'])):
                load(area, cell)
                record_collision()
                shot(f'{prefix}-{cell:02}')
                # The harness also supplies a local camera for composition
                # review. Use undisturbed gameplay frames above for HUD.
                for side, x, y in (('w', 60, 64), ('e', 234, 146)):
                    P.w16(c, P.sym('gForestReviewCamera'), x)
                    P.w16(c, P.sym('gForestReviewCamera')+2, y)
                    P.w8(c, P.sym('gForestReviewEnabled'), 1)
                    P.run(c, 6)
                    shot(f'{prefix}-{cell:02}-{side}')
                P.w8(c, P.sym('gForestReviewEnabled'), 0)
                P.run(c, 3)
        # Real player-follow camera and HUD. Coordinates refer to the pinned
        # seed, and are applied after the sweep to leave its timing intact.
        for name, area, cell, x, y in (
                ('crossing', 1, 6, 181, 204),
                ('hollow', 1, 11, 294, 236),
                ('relic', 1, 4, 192, 187),
                ('chapel', 3, 10, 180, 126),
                ('falls', 3, 1, 156, 124)):
            if not c.load_raw_state(hub):
                raise RuntimeError('Could not restore the hub')
            load(area, cell)
            pos(x, y, frames=24 if name == 'crossing' else 62)
            shot(name)
    (out / 'manifest.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    capture(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
