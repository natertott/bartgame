#!/usr/bin/env python3
"""Check a direct start in the Drain with only sword, shield and Drain Cap.

Private SRAM starts fresh and the title seed is fixed. All other actions are
real controls. Only introductory text is dismissed before the idle test.
The probe never selects an offer or assigns inventory, menus or unlocks.
"""
import argparse
import json
from pathlib import Path

from regional_native_support import NativeRun, sha


def gear(run):
    a = run.abi
    return dict(
        items=run.u8('gPl', a['player_items']),
        items2=run.u8('gPl', a['player_items2']),
        equip=[run.u8('gPl', a['player_equip'] + i) for i in range(3)],
        sword_damage=run.u8('gPl', a['player_sword_damage']),
        **{k: run.u8('gPl', a['player_' + k]) for k in ('arrows', 'bombs', 'keys', 'pieces')},
        gilt=run.u16('gPl', a['player_gilt']),
        health=[run.u16('gPl', a[k]) for k in ('player_hp', 'player_hp_max')],
    )


def inventory(run):
    return bytes(run.u8('gLegacyInventory', i) for i in range(run.abi['inventory_size']))


def journal(run):
    data = bytes(run.u8('gJournalItemBits', i) for i in range(run.abi['journal_bytes']))
    return [bit for bit in range(len(data) * 8) if data[bit // 8] & (1 << (bit % 8))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--seeds', nargs='+', default=['0xb4a7', '0xdeadbeef', '7'])
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    checks, cases = [], []

    def check(name, ok, detail=None):
        checks.append(dict(name=name, passed=bool(ok), detail=detail))
        print(('PASS ' if ok else 'FAIL ') + name, flush=True)

    for raw in args.seeds:
        seed = int(raw, 0)
        run = NativeRun(args.bundle, args.out / f'seed-{seed:08x}')
        a = run.abi
        initial = run.start(seed)
        run.keys([], 180)
        run.image('introduction')
        run.dismiss()
        run.keys([], 24)
        ready = run.snapshot()
        check('Introduction returns directly to the Drain ' + raw,
              run.opening_ready(ready) and ready['actor']['kind'] == 1, ready)
        check('No gift rounds or offers ' + raw,
              ready['draft'] == dict(round=0, state=a['enum_draft_done'], options=[0, 0, 0])
              and not ready['starting_draft'], ready['draft'])
        expected = dict(items=a['starter_items'], items2=a['starter_items2'],
                        equip=[a['starter_a'], a['starter_b'], a['starter_l']],
                        sword_damage=2, arrows=0, bombs=0, keys=0, pieces=0, gilt=0,
                        health=[24, 24])
        check('Only the sword, shield and cap with original stats ' + raw,
              gear(run) == expected, gear(run))
        # The cap is stored in PlayerState. Only sword and shield also have
        # LegacyInventory records. Every upgrade and reward field starts clear.
        empty = bytearray(a['inventory_size'])
        for field in ('inventory_owned', 'inventory_seen'):
            offset = a[field]
            empty[offset:offset + 4] = a['starter_owned'].to_bytes(4, 'little')
        check('No other gear, consumables, skills or upgrades ' + raw,
              inventory(run) == empty, inventory(run).hex())
        # The journal includes legacy aliases for the sword and shield.
        known = sorted(a['journal_' + key] for key in
                       ('sword', 'shield', 'cap', 'legacy_sword', 'legacy_shield'))
        check('Only starting equipment recorded in the fresh journal ' + raw,
              journal(run) == known, journal(run))
        run.keys([], 180)
        idle = run.snapshot()
        run.image('finished-opening')
        check('No delayed menu, grants or discoveries ' + raw,
              run.opening_ready(idle) and idle['draft'] == ready['draft']
              and gear(run) == expected and inventory(run) == empty
              and journal(run) == known, idle)
        run.keys('RIGHT', 12)
        moved = run.snapshot()
        check('D-pad moves Bloom immediately without any choice ' + raw,
              run.opening_ready(moved) and moved['actor']['x'] > idle['actor']['x'], moved)
        report = dict(**run.report_identity(), method=__doc__, initial=initial, ready=ready,
                      idle=idle, moved=moved, inputs=run.inputs)
        (run.out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
        cases.append(dict(seed=seed, identity=run.report_identity(), path=run.out.name))

    report = dict(method=__doc__, tool_sha256=sha(__file__), checks=checks, cases=cases,
                  passed=sum(c['passed'] for c in checks), total=len(checks),
                  rom_sha256=sha(args.bundle / 'bartgame.gba'),
                  source_commit=(args.bundle / 'source-commit.txt').read_text().strip(),
                  limits=['Fresh starts only. Cold Continue is covered by victory_save_review.py.'])
    (args.out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print('RESULT', report['passed'], '/', report['total'])
    raise SystemExit(report['passed'] != report['total'])


if __name__ == '__main__':
    main()
