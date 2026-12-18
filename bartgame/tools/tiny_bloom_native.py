#!/usr/bin/env python3
"""Compare normal and tiny sword OAM, then take the Drain Cap to Cream.

Run after make. Fixtures place a shrinking jar at the seeded Forest entry
and assign the starting Drain Cap to A. All size changes, swings, travel
and climbing use controls. Pass --out DIR to keep native screenshots.
"""
import argparse
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

import critical_path as C
import lift_probe as L
import probe as P


def run(rom, out):
    c = P.boot(rom, seed=0x04E5367B)
    C.dismiss(c)
    P.enter_forest(c)
    C.dismiss(c)
    mini, blade, climb, pose, fx = map(L.ssym, ('sMiniTile', 'sActionTile', 'sClimbTile',
                                                 'sMiniFrame', 'sLastActionFrame'))
    actor, player, game, sprites, count = map(P.sym, ('gActors', 'gPl', 'gGame', 'gOam', 'gOamCount'))

    def capture(label):
        if out:
            P.snap(c, str(out / (label+'.png')))

    def sprite(slot):
        tile = P.r16(c, slot)
        for i in range(P.r8(c, count)):
            a = sprites + i*8
            if P.r16(c, a+4) & 1023 == tile:
                return (P.r16(c, a), P.r16(c, a+2), P.r16(c, a+4))

    def tiny():
        t = P.r16(c, mini)
        assert 0 < t <= 876-2, ('mini tile overlaps HUD', t)
        obj = sprite(mini)
        assert obj and ((obj[0] >> 14) & 3, (obj[1] >> 14) & 3) == (2, 0), ('expected 8x16', obj)

    def toggle():
        x, y = P.player_pos(c)
        tile = P.sym('gRoom') + 2 + (((y-1)//16)*32+x//16)*2
        floor = P.r16(c, tile)
        P.w16(c, tile, C.mt('LH_MINISH_PORTAL'))
        P.press(c, 'R', 2, 22)
        P.w16(c, tile, floor)

    def swing(direction, small):
        P.press(c, direction, 2, 4)
        frames = []
        for i in range(22):
            P.hold(c, 'B' if i == 0 else [], 1)
            if P.r8(c, actor+P.A_STATE) != 2:
                assert sprite(blade) is None
                break
            if small:
                tiny()
                if i == 6:
                    capture('swing-'+direction)
            obj = sprite(blade)
            assert obj, ('missing blade', direction, i)
            frames.append((P.r8(c, player+21), P.r16(c, fx), obj))
        assert len(frames) == 15 and any(f[0] for f in frames)
        return frames

    normal = c.save_raw_state()
    toggle()
    tiny()
    small = c.save_raw_state()
    toggle()
    assert sprite(mini) is None
    print('PASS R shrinks and restores Bloom')
    for direction in ('UP', 'RIGHT', 'DOWN', 'LEFT'):
        assert c.load_raw_state(normal)
        expected = swing(direction, False)
        assert c.load_raw_state(small)
        assert swing(direction, True) == expected
        print('PASS', direction, 'blade position, phase and contact clock')

    assert c.load_raw_state(small)
    P.w8(c, player+9, 7)  # EQ_HUBCAP on A
    P.press(c, 'A', 3, 230)
    assert P.r8(c, game+1) == 0
    tiny()
    print('PASS Drain Cap returns tiny Bloom to the hub')
    for key, duration in [('RIGHT', 27), ('UP', 97), ('RIGHT', 48), ('UP', 86)]:
        P.press(c, key, duration, 6)
    P.run(c, 80)
    C.dismiss(c)
    assert P.r8(c, game+1) == 3
    tiny()
    P.press(c, 'LEFT', 85, 6)
    for direction in ('UP', 'DOWN'):
        poses = set()
        frames = 0
        for _ in range(250):
            P.hold(c, direction, 1)
            if P.r8(c, actor+P.A_STATE) == 13:
                tiny()
                assert not P.r16(c, climb), 'full-size climb slot was allocated'
                poses.add(P.r8(c, pose))
                frames += 1
                if frames == 60:
                    capture('climb-'+direction)
            elif frames:
                tiny()
                break
        else:
            raise RuntimeError('Did not finish climbing '+direction)
        assert poses == {1, 2} and frames > 60
        print('PASS', direction, frames, 'tiny climb frames')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp:
        run(shutil.copy(P.ROM, tmp), args.out)
