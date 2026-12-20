#!/usr/bin/env python3
"""Test bottle presentation and use in a private mGBA session.

The fixture supplies four bottles, previous grant flags, assignments and
contents, including the same four liquids in a different order. Native menu
navigation, button reassignment and use drive the rest. Check real uploaded
OBJ tiles against the ROM, HUD counts, Satchel rows, healing and discovery.
"""
import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

import critical_path as C
import probe as P

BOTTLE1, EQ_BOTTLE1, EMPTY, MILK, HALF, RED, MINERAL, FAIRY, DIN = 28, 19, 32, 34, 35, 36, 39, 40, 49
RETIRED_DRINKS = {33, 37, *range(41, DIN+1)}  # Butter, Blue Potion, Picolytes and charms
EQUIPMENT, CONTENTS, HUD_TILE, JOURNAL_BASE = 9, 42, 876, 24
STARTER = [1, 13, 119]  # Sword, Bark Shield, menu-only Drain Cap
BOTTLES = list(range(BOTTLE1, BOTTLE1+4))


def run(rom, out):
    c = P.boot(str(rom))
    C.dismiss(c)
    mapping = Path(P.MAP).read_text()
    checks = []

    def local(name, module):
        pattern = rf'\.bss\.{name}\s+0x([0-9a-f]+)\s+0x[0-9a-f]+\s+\S*/{module}\.o'
        return int(re.search(pattern, mapping)[1], 16)

    pl, inv = P.sym('gPl'), P.sym('gLegacyInventory')
    satchel, count = local('sList', 'gear_menu'), local('sCount', 'gear_menu')
    hud_count = local('sHudCount', 'text')
    graphics = P.sym('sheet_handoff_items_tiles')

    def read(addr, n):
        return [P.r8(c, addr+i) for i in range(n)]

    def check(label, result):
        print('PASS' if result else 'FAIL', label)
        checks.append(dict(name=label, passed=bool(result)))

    def shot(name):
        if out:
            P.snap(c, str(out/(name+'.png')))

    def press(key):
        P.press(c, key, 2, 30)

    def matches(slot, content):
        # 16x16 native icons occupy four consecutive 4bpp tiles.
        vram = 0x06010000 + HUD_TILE*32 + slot*128
        return read(vram, 128) == read(graphics + (content or BOTTLE1)*128, 128)

    def hud(values):
        return all(matches(i*4, item) and P.r16(c, hud_count+2*i) ==
                   (2 if item == MILK else int(bool(item))) for i, item in enumerate(values))

    def slots():
        return read(satchel, P.r8(c, count))

    for item in range(BOTTLE1, DIN+1):
        address = inv+item//8
        P.w8(c, address, P.r8(c, address) | (1 << (item % 8)))
    for i in range(3):
        P.w8(c, pl+EQUIPMENT+i, EQ_BOTTLE1+i)
    P.w16(c, pl, 8)
    fresh = c.save_raw_state()

    def load(values):
        if not c.load_raw_state(fresh):
            raise RuntimeError('mGBA could not restore Drain fixture')
        for i, value in enumerate(values):
            P.w8(c, inv+CONTENTS+i, value)
        P.run(c, 14)

    # Old saves convert retired contents before play. Even a stale value
    # injected after Continue must never display an archived drink or use.
    for liquid in [0, *range(EMPTY+1, DIN+1)]:
        P.w8(c, inv+CONTENTS, liquid)
        P.run(c, 6)
        check(f'Live HUD contents and uses for state {liquid}',
              hud([0 if liquid in RETIRED_DRINKS else liquid]))

    for name, contents in [('loaded', [RED, MILK, FAIRY, MINERAL]),
                           ('rotated', [FAIRY, MINERAL, RED, MILK])]:
        load(contents)
        check(name+' equipped HUD', hud(contents[:3]))
        shot(name+'-hud')
        press('START')
        check(name+' Pack grid', all(matches(i+3, v) for i, v in enumerate(contents)))
        check(name+' Pack assignments', all(matches(i+12, v) for i, v in enumerate(contents[:3])))
        shot(name+'-pack')
        press('SELECT')
        check(name+' Satchel grid', all(matches(i+len(STARTER), v) for i, v in enumerate(contents)))
        check(name+' one row per bottle plus Drain Cap', slots() == STARTER + BOTTLES)
        for _ in STARTER:
            press('RIGHT')
        shot(name+'-satchel')

    # Use actual menu buttons to exchange the Red Potion and Fresh Milk.
    load([RED, MILK, FAIRY, MINERAL])
    press('START')
    press('SELECT')
    for _ in range(len(STARTER)+1):
        press('RIGHT')
    press('A')
    press('LEFT')
    press('B')
    shot('swapped')
    press('START')
    check('Reassign two bottles without moving their contents',
          read(pl+EQUIPMENT, 3) == [20, 19, 21] and hud([MILK, RED, FAIRY]))
    press('B')
    check('Red Potion heals once and clears its assigned icon',
          P.r16(c, pl) == P.r16(c, pl+2) and read(inv+CONTENTS, 4) == [0, MILK, FAIRY, MINERAL]
          and hud([MILK, 0, FAIRY]))
    press('A')
    check('Fresh Milk keeps one serving on the same button',
          read(inv+CONTENTS, 4) == [0, HALF, FAIRY, MINERAL] and hud([HALF, 0, FAIRY]))
    shot('one-serving')
    press('A')
    check('Last serving empties the same vessel', hud([0, 0, FAIRY]) and P.r8(c, inv+CONTENTS+1) == 0)
    bit = JOURNAL_BASE + HALF
    check('Last serving remains recorded after drinking',
          P.r8(c, P.sym('gJournalItemBits')+bit//8) & (1 << (bit % 8)))
    press('START')
    press('R')
    check('Only the two standard counters remain in Key Items', P.r8(c, P.sym('gMenuStudyCount')) == 2)
    press('SELECT')
    for _ in STARTER:
        press('RIGHT')
    check('Spent drinks absent and bottles reusable',
          slots() == STARTER + BOTTLES and matches(len(STARTER), 0) and matches(len(STARTER)+1, 0))
    shot('spent')
    passed = sum(row['passed'] for row in checks)
    if out:
        report = dict(method=__doc__, rom_sha256=hashlib.sha256(rom.read_bytes()).hexdigest(),
                      checks=checks, passed=passed, total=len(checks))
        (out/'report.json').write_text(json.dumps(report, indent=2)+'\n')
    print('RESULT', passed, '/', len(checks))
    return int(passed != len(checks))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
    if args.bundle:
        P.MAP, P.ROM = str(args.bundle/'bartgame.map'), str(args.bundle/'bartgame.gba')
    with TemporaryDirectory() as tmp:
        raise SystemExit(run(Path(shutil.copy(P.ROM, tmp)), args.out))
