"""The three forest quests, played in the ROM.

  HUNT    the Hermit Knight: kill every monster in his glade, talk, a key drops
  FETCH   the Weeping Nun: take the relic from its chamber, bring it back,
          a heart container is granted
  TORCH   the Blind Gardener: light four censers with the lamp, talk, a key

Room-load fixtures and an owned lamp isolate NPC mechanics from travel.
The critical path probe verifies the barriers and earned tools separately.

    python3 tools/quest_probe.py [--seed N]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import probe as P  # noqa: E402
import critical_path as CP  # noqa: E402
import lift_probe as LP  # noqa: E402

S = os.environ.get('SNAPDIR', '/tmp')
res = []
ROLE = {0: '-', 1: 'ENTRY', 2: 'GOAL', 3: 'KEY', 4: 'chest', 5: 'hunt', 6: 'fetch', 7: 'torch', 8: 'relic', 9: 'shrine', 10: 'keych'}


def check(name, ok, detail=''):
    res.append(bool(ok))
    print('%s %-44s %s' % ('PASS' if ok else 'FAIL', name, detail), flush=True)


def grant_all(c):
    pl = P.sym('gPl')
    P.w8(c, pl + 8, 0x0F)   # items: sword, bombs, lamp, cloak
    P.w8(c, pl + 7, 20)     # bombs
    P.w8(c, pl + 6, 3)      # keys


def go(c, w, target):
    """Request the seeded room through the ordinary transition."""
    CP.dismiss(c)
    if CP.cell(c) != target:
        side = next(i for i, gate in enumerate(w['cells'][target]['gate']) if gate)
        LP.warp(c, target, side)
    return CP.wait_play(c) and CP.cell(c) == target


def tt_floor(c, tx, ty):
    """Use the current cartridge's semantic table."""
    tile = CP.tt_at(c, tx, ty)
    return tile is not None and tile != 0xFFFF and P.r8(c, P.sym('metatile_type') + tile) == 0


def npc_pos(c):
    a = CP.find_actor(c, 5)
    return a


def talk(c, npc, quiet=True):
    """stand below the NPC, face up, press A, then page through until the
    box closes (never re-opening it)"""
    tb = P.sym('gTbActive')
    if P.r8(c, tb):
        # a box is open already (a quest's own words): close it first, or
        # A would only turn its pages
        print('   (a box was open before the talk)')
        CP.dismiss(c)
    CP.heal(c)
    if quiet:
        CP.clear_enemies(c)
    CP.teleport(c, npc['x'], npc['y'] + 22)
    P.hold(c, 'UP', 6)
    P.press(c, 'A', 2, 30)
    print('   talk: box %d state %d hero %s' % (P.r8(c, tb), CP.gstate(c), P.player_pos(c)))
    for _ in range(12):
        if not P.r8(c, tb):
            break
        P.press(c, 'A', 2, 25)
    P.run(c, 10)


def main():
    seed = int(sys.argv[sys.argv.index('--seed') + 1], 0) if '--seed' in sys.argv else 0x28c
    c = P.boot(seed=seed)
    P.run(c, 20)
    w = CP.world(c)
    roles = {i: ROLE[w['cells'][i]['role']] for i in range(CP.FOREST_CELLS)}
    print('seed', hex(seed), 'roles', {k: v for k, v in roles.items() if v != '-'})
    grant_all(c)
    P.enter_forest(c)
    pl = P.sym('gPl')

    def cells_with(role):
        return [i for i in range(CP.FOREST_CELLS) if roles[i] == role]

    # HUNT
    for cellid in cells_with('hunt')[:1]:
        ok = go(c, w, cellid)
        check('HUNT: reached the hermit', ok, 'cell %d' % CP.cell(c))
        npc = npc_pos(c)
        check('HUNT: the hermit stands in his glade', npc is not None and npc['type'] == 2, str(npc))
        if npc:
            talk(c, npc, quiet=False)
            check('HUNT: the glade remains active after accepting', CP.find_actor(c, 2) is not None)
            # Set surviving foes to one HP; finish them with the regular sword.
            A = P.sym('gActors')
            for i in range(1, 96):
                a = P.actor(c, i)
                if a['kind'] == 2:
                    P.w16(c, A + i * 64 + 26, 1)
            # strike each from behind (a thorn knight's shield takes hits
            # from the front), rotating through the survivors
            for step in range(60):
                en = [P.actor(c, i) for i in range(1, 96)]
                en = [e for e in en if e['kind'] == 2]
                if not en:
                    break
                e = en[step % len(en)]
                CP.heal(c)
                f = e['facing']  # 0 N, 1 E, 2 S, 3 W: stand on the far side
                if f == 1:
                    CP.teleport(c, e['x'] - 14, e['y'] + 2); key = 'RIGHT'
                elif f == 3:
                    CP.teleport(c, e['x'] + 14, e['y'] + 2); key = 'LEFT'
                elif f == 0:
                    CP.teleport(c, e['x'], e['y'] + 18); key = 'UP'
                else:
                    CP.teleport(c, e['x'], e['y'] - 14); key = 'DOWN'
                P.hold(c, key, 2)
                P.press(c, 'B', 2, 16)
            keys0 = P.r8(c, pl + 6)
            talk(c, npc)
            P.run(c, 60)
            # the key dropped: walk over it
            k = CP.find_actor(c, 4, 4)
            if k:
                CP.teleport(c, k['x'], k['y'] + 2)
                P.run(c, 10)
            check('HUNT: the reward key is given', P.r8(c, pl + 6) == keys0 + 1, 'keys %d -> %d' % (keys0, P.r8(c, pl + 6)))
            P.snap(c, os.path.join(S, 'q1.png'))

    # FETCH
    for cellid in cells_with('fetch')[:1]:
        relic_cell = w['cells'][cellid]['arg']
        if go(c, w, cellid) and (npc := npc_pos(c)):
            talk(c, npc)
        flags = P.r8(c, P.sym('gWorld') + 4 + cellid * 13 + 11)
        check('FETCH: the nun records the request before collection', flags & 0x40)
        ok = go(c, w, relic_cell)
        check('FETCH: reached the relic chamber', ok, 'cell %d (want %d)' % (CP.cell(c), relic_cell))
        r = CP.find_actor(c, 4, 5)
        check('FETCH: the relic lies there', r is not None, str(r))
        if r:
            CP.teleport(c, r['x'], r['y'] + 2)
            P.run(c, 10)
        check('FETCH: the relic is carried', P.r8(c, pl + 8) & 0x10, 'items 0x%02x' % P.r8(c, pl + 8))
        ok = go(c, w, cellid)
        check('FETCH: back to the nun', ok, 'cell %d' % CP.cell(c))
        npc = npc_pos(c)
        hpmax0 = P.r16(c, pl + 2)
        if npc:
            talk(c, npc)
        check('FETCH: the nun grants a heart container', P.r16(c, pl + 2) == hpmax0 + 8, 'hp_max %d -> %d' % (hpmax0, P.r16(c, pl + 2)))
        P.snap(c, os.path.join(S, 'q2.png'))

    # TORCH
    for cellid in cells_with('torch')[:1]:
        ok = go(c, w, cellid)
        check('TORCH: reached the gardener', ok, 'cell %d' % CP.cell(c))
        # Use a tool button that cannot also talk to the keeper or open a door.
        P.w8(c, pl + 9, CP.EQ_NONE)
        P.w8(c, pl + 11, CP.EQ_LAMP)
        w_, h_, g = CP.room_tiles(c)
        torches = [k for k, v in g.items() if v == CP.mt('TORCH')]
        check('TORCH: four censers stand cold', len(torches) == 4, str(torches))
        for (tx, ty) in torches:
            # from below first, then whichever side has ground
            for dx, dy, key in ((0, 1, 'UP'), (-1, 0, 'RIGHT'), (1, 0, 'LEFT'), (0, -1, 'DOWN')):
                if tt_floor(c, tx + dx, ty + dy):
                    CP.heal(c)
                    CP.clear_enemies(c)  # a bite cancels the swing: this tests the lamp
                    CP.teleport(c, (tx + dx) * 16 + 8, (ty + dy) * 16 + 14)
                    P.hold(c, key, 4)
                    P.press(c, 'L', 2, 30)
                    if CP.tt_at(c, tx, ty) == CP.mt('TORCH_LIT'):
                        break
        w_, h_, g = CP.room_tiles(c)
        lit = [k for k, v in g.items() if v == CP.mt('TORCH_LIT')]
        check('TORCH: the lamp lights them', len(lit) == 4, 'lit %d' % len(lit))
        npc = npc_pos(c)
        keys0 = P.r8(c, pl + 6)
        if npc:
            talk(c, npc)
            P.run(c, 40)
            k = CP.find_actor(c, 4, 4)
            if k:
                CP.teleport(c, k['x'], k['y'] + 2)
                P.run(c, 10)
        check('TORCH: the gardener pays a key', P.r8(c, pl + 6) == keys0 + 1, 'keys %d -> %d' % (keys0, P.r8(c, pl + 6)))
        P.snap(c, os.path.join(S, 'q3.png'))
    print('RESULT %s %d/%d' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return 0 if all(res) else 1


if __name__ == '__main__':
    sys.exit(main())
