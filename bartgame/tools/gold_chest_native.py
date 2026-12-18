#!/usr/bin/env python3
"""Exercise the seeded Golden Fusion chamber in a private mGBA core.

Run after make. Supply --out DIR for screenshots. Fixtures place the hero,
load the parent room and supply gold pieces. The migration case also supplies
the old fully fused mask. Doors, stands, chest, rewards and revisits use inputs.
"""
import argparse
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

import critical_path as C
import lift_probe as L
import probe as P

CREAM, CHAMBER = 3, 4
CELL, SITE, GOLD_GATE = 13, 116, 26
# Byte offsets in the saved HandoffState and the room's metatile overlay.
OWNED, FUSED, COMPLETED, WON = 23, 24, 91, 123
OVERLAY = 2 + 32 * 32 * 2
CHEST = (16, 11)
FLOW, STATUES = (12, 10), (19, 10)


def run(rom, out):
    c = P.boot(rom=rom, seed=0xB4A7)
    C.dismiss(c)
    pl, state, room = (P.sym(n) for n in ('gPl', 'gHandoffState', 'gRoom'))
    closed, opened = C.mt('MYST_CHEST'), C.mt('MYST_CHEST_OPEN')
    failures = []
    checks = 0

    def check(label, actual, expected):
        nonlocal checks
        checks += 1
        print('PASS' if actual == expected else 'FAIL', label, actual)
        if actual != expected:
            failures.append((label, actual, expected))

    def wait(area):
        if not C.wait_play(c, area):
            raise RuntimeError(('Room transition failed', area, P.actor(c, 0)))
        C.dismiss(c)
        P.run(c, 12)

    def nav(x, y, facing=0):
        a = P.sym('gActors')
        for field, value in ((P.A_X, x*16+8), (P.A_Y, y)):
            P.w16(c, a+field, 0)
            P.w16(c, a+field+2, value)
        P.w8(c, a+P.A_FACING, facing)

    def enter():
        door = P.sym('gRegionalSpots')
        nav(P.r8(c, door), P.r8(c, door+1)*16+24)
        P.press(c, 'A', 2, 8)
        wait(CHAMBER)
        if P.r8(c, L.ssym('sHandoffSite')) != SITE or P.r8(c, L.ssym('sHandoffKind')) != GOLD_GATE:
            raise RuntimeError('Expected Golden Fusion at Cream cell 13, site 116')

    def revisit():
        nav(16, 21*16+14, 2)
        P.hold(c, 'DOWN', 9)
        wait(CREAM)
        if C.cell(c) != CELL:
            raise RuntimeError('Exit returned to a different room')
        enter()

    def action(point):
        x, y = point
        # Approach the chest from one tile south, facing north.
        nav(x, y*16 + (30 if point == CHEST else 14))
        P.run(c, 16)
        was_pending = observed()[2]
        P.press(c, 'A', 2, 8)
        if point == CHEST:
            check('receipt only for a pending chest', bool(P.r8(c, P.sym('gTbActive'))), was_pending)
        wait(CHAMBER)

    def observed():
        x, y = CHEST
        def flag(base):
            return bool(P.r8(c, state+base+SITE//8) & (1 << (SITE%8)))
        chest = P.r16(c, room+OVERLAY+2*(y*32+x))
        # The seeded prize is a Glass Bottle. Check all four ownership
        # bits (0x1c..0x1f) so a repeated payout can't pass unnoticed.
        vessels = P.r8(c, P.sym('gLegacyInventory') + 3) >> 4
        return (P.r8(c, state+FUSED), flag(COMPLETED), flag(WON), chest, P.r16(c, pl+4), vessels)

    def barriers():
        tiles = C.room_tiles(c)[2]
        return [P.r8(c, P.sym('metatile_type') + tiles[x, 8]) for x in range(11, 21)]

    def capture(label):
        if out:
            nav(16, 14*16+14)
            P.run(c, 45)
            P.snap(c, str(out / (label+'.png')))

    # Use the normal room loader to generate the lower terrace of Cream 13.
    for name, value in (('sNextArea', CREAM), ('sNextCell', CELL), ('sNextSide', 2), ('sTransPhase', 0),
                        ('sCreamNextNode', CELL*2), ('sCreamNextFacing', 0), ('sCreamDropRows', 0)):
        P.w8(c, L.ssym(name), value)
    for name in ('sCreamNextX', 'sCreamNextY'):
        P.w16(c, L.ssym(name), 65535)
    P.w8(c, P.sym('gGame'), 2)
    wait(CREAM)
    origin = c.save_raw_state()
    gilt = P.r16(c, pl+4)
    pending = (15, True, True, closed, gilt, 0)
    paid = (15, True, False, opened, gilt, 1)

    for label, first, second, mask in [('flow-first', FLOW, STATUES, 1), ('statues-first', STATUES, FLOW, 14)]:
        if not c.load_raw_state(origin):
            raise RuntimeError('Failed to restore parent room')
        enter()
        P.w8(c, state+OWNED, 6)  # Two statue halves, no Flow half.
        action(first)
        check(label+' incomplete pieces', observed(), (0, False, False, -1, gilt, 0))
        blocked = barriers()
        check(label+' both walls sealed', all(blocked), True)
        P.w8(c, state+OWNED, mask)
        action(first)
        partial = (mask, False, False, -1, gilt, 0)
        walls = ([0]*5 + blocked[5:]) if mask == 1 else (blocked[:5] + [0]*5)
        check(label+' one wall opens', (observed(), barriers()), (partial, walls))
        revisit()
        action(second)
        action(CHEST)
        check(label+' partial revisit and premature claim', (observed(), barriers()), (partial, walls))
        P.w8(c, state+OWNED, 15)
        action(second)
        check(label+' last seal reveals a closed chest', (observed(), barriers()), (pending, [0]*10))
        capture(label+'-closed')
        action((16, 5))
        check(label+' old empty floor has no effect', observed(), pending)
        revisit()
        check(label+' unclaimed reward survives re-entry', observed(), pending)
        action(CHEST)
        check(label+' claim from the south', observed(), paid)
        capture(label+'-open')
        action(CHEST)
        action(first)
        check(label+' repeat claim and stand', observed(), paid)
        revisit()
        action(CHEST)
        check(label+' paid revisit', (observed(), barriers()), (paid, [0]*10))

    if not c.load_raw_state(origin):
        raise RuntimeError('Failed to restore parent room')
    P.w8(c, state+OWNED, 15)
    P.w8(c, state+FUSED, 15)
    enter()
    check('Old fused record receives the missing chest', observed(), pending)
    action(CHEST)
    check('Old fused record pays once', observed(), paid)
    revisit()
    action(CHEST)
    check('Old fused record stays claimed', observed(), paid)
    print('RESULT', checks-len(failures), '/', checks)
    if failures:
        raise AssertionError(failures)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp:
        run(shutil.copy(P.ROM, tmp), args.out)
