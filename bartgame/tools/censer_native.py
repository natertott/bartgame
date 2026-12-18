"""Exercise censer fires, revisits and vault links on the real GBA ROM.

mGBA fixtures set the seed, request a room, grant fire tools, remove enemies
in the dark garden and position Bloom. Forest shrine layout is pinned on
first entry only. No writes to lit bits, HUD counters, flags, or mechanisms.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

import critical_path as C
import interior_review as rooms
import probe as P


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    out = args.out
    out.mkdir(exist_ok=True, parents=True)
    root = Path(P.ROOT)
    build = args.bundle or root/'build'
    P.MAP = str(build/'bartgame.map')
    rom = (args.bundle or root)/'bartgame.gba'
    syms = rooms.symbols(build/'bartgame.elf')
    for row in subprocess.check_output(['arm-none-eabi-nm', '-S', build/'bartgame.elf'], text=True).splitlines():
        fields = row.split()
        if len(fields) == 4 and fields[3] in ('sCenserLit', 'sCenserTotal', 'sNextSide', 'sObjects'):
            syms[fields[3]] = int(fields[0], 16)
    tests = []
    pl = P.sym('gPl')

    def check(label, ok):
        tests.append({'name': label, 'passed': bool(ok)})
        print('PASS' if ok else 'FAIL', label, flush=True)
        if not ok:
            shot('failed')
            raise AssertionError(label)

    def shot(name):
        P.snap(c, str(out/(name+'.png')))

    def counter(label, lit, total):
        actual = (P.r8(c, syms['sCenserLit']), P.r8(c, syms['sCenserTotal']))
        check(f'{label} HUD {actual[0]}/{actual[1]}', actual == (lit, total))
        shot(label)

    def light(tx, ty, rod=False):
        P.w8(c, pl+11, 17 if rod else 3)  # L holds Fire Rod or Grail Lamp
        C.teleport(c, tx*16+8, (ty+1)*16+14)
        P.hold(c, 'UP', 3)
        P.press(c, 'L', 2, 36)

    def forest(cell, area=1):
        C.dismiss(c)
        side = next(i for i, gate in enumerate(world['cells'][cell]['gate']) if gate)
        for name, value in [('sNextArea', area), ('sNextCell', cell), ('sNextSide', side), ('sTransPhase', 0)]:
            P.w8(c, syms[name], value)
        P.w8(c, P.sym('gGame'), 2)
        if not C.wait_play(c, area):
            raise RuntimeError('transition failed')
        P.run(c, 5)
        C.dismiss(c)
        if area == 1:
            C.clear_enemies(c)
        P.run(c, 6)

    def tiles(name):
        header = build/'assets.h' if args.bundle else build/'gen/assets.h'
        key = int(header.read_text().split('#define MT_'+name+' ')[1].split()[0])
        return [pos for pos, value in C.room_tiles(c)[2].items() if value == key]

    def chest(name):
        header = build/'assets.h' if args.bundle else build/'gen/assets.h'
        key = int(header.read_text().split('#define MT_MYST_CHEST'+name+' ')[1].split()[0])
        return P.r16(c, P.sym('gRoom') + 2 + 2048 + 2*(11*32+16)) == key

    def vault_parts():
        # Mechanism[] holds 22-byte entries in src/handoff_objects.c.
        parts = {}
        for i in range(24):
            ptr = syms['sObjects'] + 22*i
            kind = P.r8(c, ptr+12)
            if kind in (5, 28, 32):  # light door, censer, diamond switch
                parts[kind] = (P.r16(c, ptr)//16, P.r16(c, ptr+2)//16,
                               P.r8(c, ptr+13), P.r8(c, ptr+16))
        return parts

    def start(seed):
        copy = Path(tmp)/f'{seed}.gba'
        shutil.copyfile(rom, copy)
        core = P.boot(str(copy), seed=seed)
        C.dismiss(core)
        P.run(core, 20)
        P.w8(core, pl+8, P.r8(core, pl+8) | 4)
        P.w8(core, pl+11, 3)
        li = P.sym('gLegacyInventory')
        P.w8(core, li+2, P.r8(core, li+2) | 64)
        return core, C.world(core)

    with tempfile.TemporaryDirectory() as tmp:
        c, world = start(0x28c)
        garden = next(i for i, cell in enumerate(world['cells']) if cell['role'] == 7)
        forest(garden)
        bowls = tiles('TORCH')
        check('Garden opens with four cold bowls', len(bowls) == 4)
        C.teleport(c, bowls[0][0]*16+8, (bowls[0][1]+2)*16+12)
        P.run(c, 80)
        counter('garden-cold', 0, 4)
        light(*bowls[0])
        counter('garden-first', 1, 4)
        forest(world['entry'])
        counter('ordinary-room', 0, 0)
        forest(garden)
        check('Garden restores the exact lit position', tiles('TORCH_LIT') == bowls[:1])
        counter('garden-return', 1, 4)
        for point in bowls[1:]:
            light(*point)
        counter('garden-all', 4, 4)
        forest(world['entry'])
        forest(garden)
        check('All four lit before talking to the Gardener', tiles('TORCH_LIT') == bowls)
        counter('garden-all-return', 4, 4)
        npc = C.find_actor(c, 5)
        C.teleport(c, npc['x'], npc['y']+22)
        P.hold(c, 'UP', 6)
        P.press(c, 'A', 2, 20)
        C.dismiss(c)
        counter('garden-claimed', 0, 0)

        c, world = start(0x04E5367B)
        scenes = dict(rooms.scenes(c, syms, True))
        shrine = scenes['forest-torches']
        rooms.enter(c, syms, shrine)
        bowls = tiles('TORCH')
        check('Forest shrine starts cold', len(bowls) == 3)
        counter('shrine-entry', 0, 3)
        light(*bowls[0], rod=True)
        counter('shrine-rod', 1, 3)
        forest(shrine['cell'])
        forest(shrine['cell'], 2)
        check('Forest shrine restores the exact lit position', tiles('TORCH_LIT') == bowls[:1])
        counter('shrine-return', 1, 3)
        for point in bowls[1:]:
            light(*point)
        counter('shrine-complete', 3, 3)
        forest(shrine['cell'])
        forest(shrine['cell'], 2)
        check('Shrine remains lit with chest pending', tiles('TORCH_LIT') == bowls)
        counter('shrine-complete-return', 3, 3)

        chamber = scenes['event-torches']
        rooms.enter(c, syms, chamber)
        counter('regional-entry', 0, 3)
        C.teleport(c, 12*16+8, 12*16+14)
        P.run(c, 35)
        shot('regional-cold')
        light(8, 10)
        counter('regional-first', 1, 3)
        rooms.enter(c, syms, chamber)
        counter('regional-first-return', 1, 3)
        light(8, 10)
        counter('regional-repeat-same', 1, 3)
        light(16, 10, rod=True)
        counter('regional-rod', 2, 3)
        light(24, 10)
        counter('regional-all', 3, 3)
        rooms.enter(c, syms, chamber)
        counter('regional-pending', 3, 3)
        check('Solved regional chamber restores closed prize chest', chest(''))
        C.teleport(c, 16*16+8, 12*16+14)
        P.press(c, 'A', 2, 35)
        C.dismiss(c)
        rooms.enter(c, syms, chamber)
        C.teleport(c, 12*16+8, 12*16+14)
        P.run(c, 35)
        counter('regional-after-claim', 3, 3)
        check('Collected regional chamber restores open chest', chest('_OPEN'))
        rooms.enter(c, syms, scenes['cream-trial-2'])
        counter('three-wicks', 0, 0)
        vault = scenes['mechanism-vaults']
        rooms.enter(c, syms, vault)
        state = bytes(c.save_raw_state())
        for target, name in [(28, 'censer'), (32, 'diamond'), (5, 'door')]:
            c.load_raw_state(state)
            parts = vault_parts()
            check('Vault starts shut', parts[5][2:] == (0, 1))
            x, y = parts[target][:2]
            C.teleport(c, x*16+8, (y+1)*16+14)
            P.run(c, 12)
            shot('vault-'+name+'-cold')
            light(x, y, rod=target == 32)
            parts = vault_parts()
            check(name+' opens fire door and lights the entire circuit',
                  parts[5][2:] == (1, 0) and parts[28][2:] == (1, 1) and parts[32][2] == 1)
            shot('vault-'+name+'-lit')
            P.run(c, 250)
            check(name+' stays lit after the former timeout', vault_parts()[28][2:] == (1, 1))
            rooms.enter(c, syms, vault)
            check(name+' circuit stays solved on return', vault_parts() == parts)
    (out/'report.json').write_text(json.dumps(dict(sha256=hashlib.sha256(rom.read_bytes()).hexdigest(), checks=tests), indent=2))
    print('RESULT', len(tests), '/', len(tests))


if __name__ == '__main__':
    main()
