"""Capture paired 240x160 interior screens from the actual GBA build in mGBA.

  python tools/interior_review.py --out /tmp/before --all
  python tools/interior_review.py --out /tmp/after --all --baseline /tmp/before/report.json

Fresh private SRAM, title seeds, transition requests and player positioning are
fixtures. Forest mystery layouts are pinned before the room is generated.
Regional sites come from the running generator. No camera, pixel, inventory,
enemy or progress edits. This is a scene review, not a progression test.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from PIL import Image, ImageDraw

import critical_path as CP
import probe as P

# src/myst.h. The tuple is (name, size, style), in packed mystery-kind order.
FOREST = (
    ('pots', 1, 1), ('chest', 0, 0), ('npc', 0, 0), ('fairy', 0, 1),
    ('waves', 2, 0), ('survive', 0, 2), ('miniboss', 2, 1),
    ('switches', 1, 2), ('torches', 1, 2), ('boulders', 2, 2),
)
# src/handoff_events.h and regional_content.h. Use only regional interior sites.
EVENTS = {1: 'item', 2: 'guard', 3: 'trader', 4: 'waves', 5: 'pots', 6: 'spring',
          7: 'learn', 8: 'recall', 9: 'switches', 10: 'blocks', 11: 'maze',
          12: 'torches', 13: 'cleanup', 14: 'survival', 23: 'portal',
          24: 'pocket', 25: 'guardian', 26: 'gold'}
MECHANISMS = ('storeroom', 'vaults', 'ferry', 'wind', 'garden', 'staircase',
              'bridge', 'crypt', 'mirror', 'roots', 'seals', 'cellar')
TRAVERSALS = ('railway', 'overpass', 'chute')
PREVIEW = {'forest-chest', 'forest-fairy', 'forest-switches', 'forest-miniboss',
           'cream-trial-1', 'cream-trial-3', 'event-recall', 'event-spring',
           'event-gold', 'mechanism-roots', 'event-blocks', 'traversal-railway'}
SEEDS = (0x04E5367B, 0xB4A7, 1, 4)
MYST, HANDOFF = 2, 4

# Favor the side of a room holding its interactable, keeping Bloom clear of
# plates, levers and the telegraphed attacks on the pinned seeds.
FOCUS = {
    'forest-miniboss': (6, 8), 'forest-waves': (6, 8), 'forest-chest': (3, 6),
    'forest-fairy': (8, 6), 'forest-npc': (7, 6), 'forest-switches': (7, 6),
    'cream-trial-1': (16, 17), 'cream-trial-2': (16, 17), 'cream-trial-3': (13, 17),
    'event-guard': (21, 19), 'event-guardian': (18, 14), 'event-pots': (12, 12),
    'event-learn': (15, 12), 'event-recall': (15, 12), 'event-switches': (15, 12),
    'event-blocks': (13, 12), 'event-maze': (10, 14), 'event-gold': (16, 12),
    'event-torches': (12, 12), 'event-cleanup': (11, 11), 'event-pocket': (17, 17),
    'mechanism-cellar': (13, 15), 'mechanism-vaults': (15, 14),
    'mechanism-roots': (22, 19), 'mechanism-garden': (20, 15),
    'mechanism-crypt': (13, 14), 'mechanism-storeroom': (18, 14),
    'mechanism-seals': (11, 13), 'traversal-railway': (9, 9),
    'traversal-chute': (9, 16), 'traversal-overpass': (20, 12),
}


def symbols(elf):
    result = {}
    for line in subprocess.check_output(['arm-none-eabi-nm', '-S', elf], text=True).splitlines():
        words = line.split()
        if len(words) == 4 and words[-1] in {'sNextArea', 'sTransPhase', 'sNextCell',
                                             'sHandoffSite', 'sHandoffKind', 'sPlan'}:
            address, size, _, name = words
            if name in result or int(size, 16) != (50 * 13 if name == 'sPlan' else 1):
                raise RuntimeError(f'Unexpected symbol layout for {name}')
            result[name] = int(address, 16)
    return result


def scenes(core, sym, first):
    if first:
        world = CP.world(core)
        cell = next(i for i in range(CP.FOREST_CELLS)
                    if i not in (world['goal'], world['entry']) and world['cells'][i]['role'] not in (3, 7))
        for kind, (name, size, style) in enumerate(FOREST, 1):
            yield 'forest-' + name, dict(area=MYST, cell=cell, layout=kind | size << 4 | style << 6)
        for i, kind in enumerate((9, 4, 2)):
            yield f'cream-trial-{i+1}', dict(area=HANDOFF, site=160+i, kind=kind)
    for i in range(50):
        p = sym['sPlan'] + i * 13
        area, cell, field, site, kind, _, mech, traversal = [P.r8(core, p+j) for j in range(8)]
        if site == 255:
            continue
        if field != 32+i or area not in (1, 3) or not 82 <= site <= 127:
            raise RuntimeError('Invalid regional plan row')
        if kind == 27:
            label = 'traversal-' + TRAVERSALS[traversal]
        elif kind == 28:
            label = 'mechanism-' + MECHANISMS[mech]
        else:
            label = 'event-' + EVENTS[kind]
        yield label, dict(area=HANDOFF, site=site, kind=kind, parent=area, cell=cell)


def enter(core, sym, spec):
    if spec['area'] == MYST:
        # gWorld.myst and myst_flags offsets from src/world.h.
        slot = P.sym('gWorld') + 4 + CP.WORLD_SAVE_CELLS * 14 + 13 + spec['cell']
        P.w8(core, slot, spec['layout'])
        P.w8(core, slot + CP.WORLD_SAVE_CELLS, 0)
        P.w8(core, sym['sNextCell'], spec['cell'])
    else:
        P.w8(core, sym['sHandoffSite'], spec['site'])
        P.w8(core, sym['sHandoffKind'], spec['kind'])
    P.w8(core, sym['sNextArea'], spec['area'])
    P.w8(core, sym['sTransPhase'], 0)
    P.w8(core, P.sym('gGame'), 2)
    if not CP.wait_play(core, spec['area']):
        raise RuntimeError(f'Transition stalled for {spec}')
    P.run(core, 4)
    CP.dismiss(core)
    P.run(core, 5)


def capture(core, area, file):
    w, h, ground = CP.room_tiles(core)
    x, y = P.player_pos(core)
    cam = [P.r16(core, P.sym(name)) for name in ('gCamX', 'gCamY')]
    screen = P.r8(core, P.sym('gTbActive'))
    if CP.gstate(core) != 1 or CP.area(core) != area or screen:
        raise RuntimeError(f'{file} did not settle in play')
    if not (0 <= x-cam[0] < 240 and 0 <= y-cam[1] < 160):
        raise RuntimeError(f'{file} player out of view at {(x, y)} from {cam}')
    if P.r16(core, P.sym('gSpriteAllocFailures')):
        raise RuntimeError(f'{file} has sprite allocation failures')
    # Fingerprint interaction semantics instead of art IDs or framebuffer pixels.
    types = bytes(P.r8(core, P.sym('metatile_type')+mt) for mt in ground.values())
    solids = P.sym('gRoom') + 2 + 2 * 2 * 32 * 32
    mask = bytes(P.r8(core, solids+64*r+c) for r in range(h*2) for c in range(w*2))
    P.snap(core, str(file))
    with Image.open(file) as image:
        if image.size != (240, 160) or image.getcolors(16):
            raise RuntimeError(f'{file} is not a populated native GBA screen')
    return dict(file=file.name, player=[x, y], camera=cam, size=[w, h],
                terrain=hashlib.sha256(types).hexdigest(), collision=hashlib.sha256(mask).hexdigest())


def focus(core, label):
    w, h, ground = CP.room_tiles(core)
    # Stand a little south of the objective, allowing the game's camera to follow.
    tx, ty = FOCUS.get(label, (w//2, h//2 + 2))
    terrain = P.sym('metatile_type')
    dry = [(x, y) for (x, y), mt in ground.items() if P.r8(core, terrain+mt) == 0]
    x, y = min(dry, key=lambda pos: (pos[0]-tx)**2 + (pos[1]-ty)**2)
    CP.teleport(core, 16*x+8, 16*y+13)
    P.run(core, 48)


def sheet(out, rows, before=None, compare=None):
    panel = Image.new('RGB', (984, ((len(rows)+1)//2)*188), '#13222a')
    draw = ImageDraw.Draw(panel)
    for i, row in enumerate(rows):
        left, top = (i%2)*492 + 4, (i//2)*188
        draw.text((left, top+3), row['label'], fill='#f7c45a')
        pair = ((out, 'entry'), (out, 'focus'))
        if before:
            pair = ((before, compare), (out, compare))
            draw.text((left+154, top+3), 'Before', fill='#cccfda')
            draw.text((left+242, top+3), 'After', fill='#cccfda')
        for j, (folder, pose) in enumerate(pair):
            with Image.open(folder/row[pose]['file']) as image:
                panel.paste(image, (left+242*j, top+20))
    panel.save(out/(f'compare-{compare}.png' if before else 'gallery.png'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--bundle', type=Path, help='Matching bartgame.gba, bartgame.map and bartgame.elf')
    parser.add_argument('--baseline', type=Path, help='Compare terrain and collision to a prior report.json')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--all', action='store_true', help='All active chamber families')
    group.add_argument('--rooms', nargs='+', help='Limit to these named rooms')
    args = parser.parse_args()
    if args.baseline and args.baseline.resolve().parent == args.out.resolve():
        parser.error('Choose a different output directory from the reference captures')
    root = Path(P.ROOT)
    build = args.bundle or root/'build'
    P.MAP = str(build/'bartgame.map')
    source = (args.bundle or root)/'bartgame.gba'
    sym = symbols(build/'bartgame.elf')
    args.out.mkdir(parents=True, exist_ok=True)
    required = {'forest-'+m[0] for m in FOREST} | {'cream-trial-'+str(i) for i in range(1, 4)}
    required |= {'event-'+name for name in EVENTS.values()}
    required |= {'traversal-'+name for name in TRAVERSALS} | {'mechanism-'+name for name in MECHANISMS}
    if not args.all:
        required = set(args.rooms or PREVIEW)
    rows = []
    with tempfile.TemporaryDirectory() as sandbox:
        for seed in SEEDS:
            rom = Path(sandbox)/f'run-{seed}.gba'
            shutil.copyfile(source, rom)
            core = P.boot(str(rom), seed=seed)
            CP.dismiss(core)
            P.run(core, 25)
            state = bytes(core.save_raw_state())
            for label, spec in list(scenes(core, sym, seed == SEEDS[0])):
                if label not in required:
                    continue
                if not core.load_raw_state(state):
                    raise RuntimeError('Could not restore opening snapshot')
                enter(core, sym, spec)
                entry = capture(core, spec['area'], args.out/(label+'-entry.png'))
                focus(core, label)
                center = capture(core, spec['area'], args.out/(label+'-focus.png'))
                rows.append(dict(label=label, seed=seed, setup=spec, entry=entry, focus=center))
                required.remove(label)
                print(label, hex(seed), spec, flush=True)
            if not required:
                break
    if required:
        raise RuntimeError(f'Rooms not found: {sorted(required)}')
    rows.sort(key=lambda r: r['label'])
    changed = []
    if args.baseline:
        old = {r['label']: r for r in json.loads(args.baseline.read_text())['rooms']}
        for row in rows:
            label = row['label']
            if label not in old or row['setup'] != old[label]['setup'] or row['seed'] != old[label]['seed']:
                raise RuntimeError(f'No matching reference layout for {label}')
            for pose in ('entry', 'focus'):
                for key in ('size', 'terrain', 'collision'):
                    if row[pose][key] != old[label][pose][key]:
                        changed.append([label, pose, key])
        for pose in ('entry', 'focus'):
            if all((args.baseline.parent/row[pose]['file']).is_file() for row in rows):
                sheet(args.out, rows, args.baseline.parent, pose)
    sheet(args.out, rows)
    report = dict(rom_sha256=hashlib.sha256(source.read_bytes()).hexdigest(), rooms=rows,
                  changes=changed if args.baseline else None, method=__doc__)
    (args.out/'report.json').write_text(json.dumps(report, indent=2)+'\n')
    print(f'{len(rows)} rooms, {2*len(rows)} native frames')
    if changed:
        raise SystemExit(f'Changed reference semantics: {changed}')


if __name__ == '__main__':
    main()
