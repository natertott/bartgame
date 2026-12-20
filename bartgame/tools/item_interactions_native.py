#!/usr/bin/env python3
"""Check combinations of equipment in the current mGBA build.

Run python3 tools/item_interactions_native.py after make. Uses a private copy
of the ROM, prepared equipment, skill bits, positions, HP and cleared Forest rooms.
The bomb and retired boots trials use a 40 HP test beetle. The dig trial supplies soil.
No damage outcomes, pickup actors, fairy rescues or input timers are forced.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil

import critical_path as C
import lift_probe as L
import probe as P

# Equipment slots, inventory and actor offsets match handoff_items_native.
EQUIP_B, EQUIP_L, COOLDOWN, ARROWS, ITEMS2 = 10, 11, 25, 35, 36
SKILLS, BOTTLE, DIG_UPGRADE = 32, 42, 49
DAMAGE, TOOL = 47, 48
BOW, LIGHT, BOOM, MAGIC, SPATULA, BOOTS, BOTTLE1 = 6, 9, 10, 11, 14, 16, 19
BUTTER, MILK, HALF_MILK, BLUE_POTION, FAIRY, NAYRU, FARORE, DIN = 33, 34, 35, 37, 40, 47, 48, 49
GILT, BIG_GILT = 1, 3


def check_build(rom):
    c = P.boot(str(rom), seed=0xB4A7)
    C.dismiss(c)
    pl, inv, hero = (P.sym(name) for name in ('gPl', 'gLegacyInventory', 'gActors'))
    failures = []
    count = 0

    def check(name, actual, expected):
        nonlocal count
        count += 1
        print('PASS' if actual == expected else 'FAIL', name, actual)
        if actual != expected:
            failures.append((name, actual, expected))

    def restore(snapshot):
        if not c.load_raw_state(snapshot):
            raise RuntimeError('mGBA snapshot restore failed')

    def actors(kind, subtype=None):
        for i in range(1, 96):
            a = hero + i * P.ACTOR_SIZE
            if P.r8(c, a) == kind and (subtype is None or P.r8(c, a+1) == subtype):
                yield a

    def own(item):
        byte = inv + item // 8
        P.w8(c, byte, P.r8(c, byte) | (1 << (item % 8)))

    def attempt_retired_drink(contents):
        P.w8(c, inv+BOTTLE, contents)
        P.w8(c, pl+EQUIP_B, BOTTLE1)
        P.press(c, 'B', 1, 35)
        check(f'Retired charm {contents} gives no activation', P.r8(c, inv+BOTTLE), contents)

    # Thorn Bow, Light Arrow, boomerangs, Spatula, bottles 1/2, Arrow Butterfly.
    for item in (9, 10, 11, 12, 18, 28, 29, 112):
        own(item)
    P.w8(c, pl+ITEMS2, P.r8(c, pl+ITEMS2) | 1)
    P.w8(c, pl+ARROWS, 40)
    P.w8(c, hero+P.A_FACING, 1)
    P.w8(c, hero+P.A_DIR, 8)
    fresh = c.save_raw_state()

    for charm in (None, NAYRU, FARORE, DIN):
        restore(fresh)
        if charm:
            attempt_retired_drink(charm)
        for eq, actor, damage in [(BOW, (3, 3), 2), (LIGHT, (6, 23), 4)]:
            P.w8(c, pl+EQUIP_B, eq)
            ammo = P.r8(c, pl+ARROWS)
            P.press(c, 'B', 1, 2)
            check(f'Bow {eq}, charm {charm} damage and arrow cost',
                  ([P.r8(c, a+DAMAGE) for a in actors(*actor)], ammo-P.r8(c, pl+ARROWS)), ([damage], 1))
            P.run(c, 170)

        # Place a beetle between the blast edge and the contact radius.
        P.w8(c, pl+EQUIP_B, 2)
        P.w8(c, pl+7, 8)
        P.w8(c, pl+8, P.r8(c, pl+8) | 2)
        hp = P.r16(c, pl)
        P.press(c, 'B', 1, 5)
        P.w16(c, P.sym('gDbgSpawn'), 1 << 8)
        P.run(c, 1)
        target, = actors(2, 0)
        x, y = P.player_pos(c)
        P.w16(c, target+P.A_X+2, x+20)
        P.w16(c, target+P.A_Y+2, y)
        P.w16(c, target+P.A_HP, 40)
        P.run(c, 11)
        check(f'Bomb, charm {charm} hits the beetle and spares Bloom',
              (40-P.r16(c, target+P.A_HP), hp-P.r16(c, pl)), (8, 0))

    # Stale IDs must not grant healing, even if inserted after normal save
    # conversion. A migrated potion has one ordinary serving of milk.
    for retired in (BUTTER, BLUE_POTION, *range(41, DIN+1)):
        restore(fresh)
        P.w16(c, pl, 2)
        P.w8(c, inv+BOTTLE, retired)
        P.w8(c, pl+EQUIP_B, BOTTLE1)
        P.press(c, 'B', 1, 35)
        check(f'Retired bottle content {retired} is inert', P.r16(c, pl), 2)
    restore(fresh)
    P.w16(c, pl, 2)
    P.w16(c, pl+2, 88)
    P.w8(c, inv+BOTTLE, MILK)
    P.w8(c, pl+EQUIP_B, BOTTLE1)
    for hp, remaining in ((42, HALF_MILK), (82, 0)):
        P.press(c, 'B', 1, 35)
        check('Fresh Milk restores five hearts per serving',
              (P.r16(c, pl), P.r8(c, inv+BOTTLE)), (hp, remaining))

    # Exercise both sides of the full-health check with the retired Peril
    # Beam bit set. A normal cut must not release a low-health projectile.
    for full, skills, expected in ((False, 128, False), (False, 144, False), (True, 16, True)):
        restore(fresh)
        P.w16(c, inv+SKILLS, skills)
        P.w16(c, pl, P.r16(c, pl+2) if full else 8)
        P.press(c, 'B', 1, 1)
        beam = False
        for _ in range(30):
            beam |= any(P.r8(c, a+TOOL) == 5 for a in actors(6, 23))
            P.run(c, 1)
        check(f'Sword Beam at full health {full}, skills {skills}', beam, expected)

    # An old boots binding and Dash Attack bit must both be inert.
    for skills in (0, 4):
        restore(fresh)
        own(21)  # Pegasus Boots
        P.w16(c, inv+SKILLS, skills)
        P.w8(c, pl+EQUIP_B, BOOTS)
        P.hold(c, 'B', 14)
        P.w16(c, P.sym('gDbgSpawn'), 1 << 8)
        P.hold(c, 'B', 1)
        target, = actors(2, 0)
        x, y = P.player_pos(c)
        P.w16(c, target+P.A_X+2, x+28)
        P.w16(c, target+P.A_Y+2, y)
        P.w16(c, target+P.A_HP, 40)
        P.hold(c, 'B', 5)
        check(f'Retired boots cannot dash or attack, skills {skills}',
              (P.player_pos(c)[0] > x, P.r16(c, target+P.A_HP)), (False, 40))

    for eq in (BOOM, MAGIC):
        restore(fresh)
        P.w8(c, pl+EQUIP_B, LIGHT)
        P.w8(c, pl+EQUIP_L, eq)
        P.press(c, 'B', 1, 9)
        P.hold(c, 'L', 1)
        check(f'Boomerang {eq} coexists with Light Arrow',
              sorted(P.r8(c, a+TOOL) for a in actors(6, 23)), [eq-BOOM, 4])
        P.run(c, 14)
        P.hold(c, 'L', 1)
        returning = [a for a in actors(6, 23) if P.r8(c, a+TOOL) in (0, 1)]
        check(f'Repeated throw {eq} leaves cooldown free', (len(returning), P.r8(c, pl+COOLDOWN)), (1, 0))

    # Matched seeded sites. Keep base coins, improve some and uncover extras.
    for upgraded in (0, 1):
        for x, y, base, bonus in [(25, 16, [GILT], [BIG_GILT]), (12, 15, [], [GILT]), (16, 15, [GILT], [GILT])]:
            restore(fresh)
            if upgraded:
                own(113)
                P.w8(c, inv+DIG_UPGRADE, 1)
            P.w8(c, pl+EQUIP_B, SPATULA)
            C.teleport(c, x*16-5, y*16+12)
            tile = P.sym('gRoom') + 2 + (32*y+x)*2
            P.w16(c, tile, C.mt('LH_DIG'))
            P.press(c, 'B', 1, 5)
            check(f'Spatula lifts soil at {(x, y)}, Dig Butterfly {upgraded}',
                  (P.r16(c, tile) != C.mt('LH_DIG'), [P.r8(c, a+1) for a in actors(4)]),
                  (True, bonus if upgraded else base))

    for quick in (False, True):
        restore(fresh)
        P.w8(c, pl+EQUIP_B, SPATULA)
        if quick:
            own(116)
            P.w16(c, inv+SKILLS, 1024)
        for _ in range(4):
            P.hold(c, 'B', 1)
            if P.r8(c, pl+COOLDOWN):
                break
        check(f'Spatula recovery with Quick Flip {quick}', P.r8(c, pl+COOLDOWN), 8 if quick else 16)

    restore(fresh)
    P.enter_forest(c)
    C.dismiss(c)
    cells = C.world(c)['cells']
    gate = next(i for i, room in enumerate(cells) if 6 in room['gate'])
    for cell, kind, approach in [(3, 'water', (296, 284, 'RIGHT')),
                                 (gate, 'pit', C.door_inside(cells[gate]['gate'].index(6)))]:
        L.warp(c, cell, next(i for i, g in enumerate(cells[cell]['gate']) if g not in (0, 6)))
        C.clear_enemies(c)
        x, y, direction = approach
        C.teleport(c, x, y)
        start = c.save_raw_state()
        for hp, fairies in [(2, 2), (3, 1), (2, 0)]:
            restore(start)
            P.w16(c, pl, hp)
            for slot in range(fairies):
                P.w8(c, inv+BOTTLE+slot, FAIRY)
            for _ in range(60):
                P.hold(c, direction, 1)
                if P.r8(c, hero+P.A_STATE) == 4:
                    break
            else:
                raise AssertionError(f'Could not enter {kind}')
            safe = (P.r16(c, pl+14), P.r16(c, pl+16))
            P.run(c, 40)
            alive = hp > 2 or fairies > 0
            remaining = [P.r8(c, inv+BOTTLE+i) for i in range(2)]
            expect = [FAIRY if i < fairies and (i or hp > 2) else 0 for i in range(2)]
            health = min(32, P.r16(c, pl+2)) if hp == 2 and fairies else hp-2
            check(f'{kind} with {hp} HP and {fairies} fairies',
                  (P.r8(c, hero+P.A_STATE), P.r16(c, pl), remaining, P.player_pos(c)),
                  (0 if alive else 7, health, expect, safe))
        restore(start)

    print('RESULT', count - len(failures), '/', count)
    if failures:
        raise AssertionError(failures)


if __name__ == '__main__':
    with TemporaryDirectory() as work:
        check_build(shutil.copy(P.ROM, work))
