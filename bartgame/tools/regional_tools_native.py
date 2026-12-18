#!/usr/bin/env python3
"""Exercise the two independent regional tool pairs in mGBA.

Seeded private ROMs use normal room-load requests and position/facing
fixtures to reach the generated chests. Opening them, reading the atlases
and using Save and Continue all use real button input. No tool ownership,
journal, terrain, chest state, map state or framebuffer is assigned.
Use --prior with a pre-update bundle to exercise migration of opened chests.
"""
import argparse
import json
from pathlib import Path
import traceback

import critical_path as C
import probe as P
from collection_migration_native import Migration
from release_boundary_review import text_message
from trophy_case_native import CREAM, DRAIN, FOREST, SHA

NAMES = ('Forest Map', 'Forest Astrolabe', 'Cream Map', 'Cream Astrolabe')
JOURNAL = (9, 10, 146, 147)
SATCHEL = (0x47, 0x51, 120, 121)  # Forest legacy IDs, then new regional IDs
CHEST, CACHE, TRIAL, BOSS = 2, 16, 32, 64


class RegionReview(Migration):
    def placements(self, c):
        forest = C.world(c)
        rooms = [[i for i, cell in enumerate(forest['cells'])
                  if cell['role'] == 4 and cell['arg'] == arg] for arg in (7, 8)]
        self.check('The Forest has one dedicated chest per tool',
                   all(len(group) == 1 for group in rooms) and rooms[0] != rooms[1], rooms)
        nodes = list(self.raw(c, P.sym('gCreamToolNodes'), 2))
        world = P.sym('gCreamWorld')
        content = self.raw(c, world + self.field('CreamWorld', 'content'), 32)
        avoid = {P.r8(c, world + self.field('CreamWorld', f)) for f in ('goal_node', 'entry_node')}
        self.check('Cream reserves two separate chests off the entry and summit',
                   len(set(nodes)) == 2 and all(n < len(content) and content[n] & 2
                                                and n not in avoid for n in nodes), nodes)
        return rooms[0] + rooms[1] + nodes

    def verify(self, c, expected, label):
        bits = P.r8(c, self.address('PlayerState', 'items2'))
        cream = self.raw(c, self.address('LegacyInventory', 'region_tools'), 2)
        owned = [bool(bits & 4), bool(bits & 8), bool(cream[0] & 1), bool(cream[1] & 1)]
        journal = P.sym('gJournalItemBits')
        known = [bool(P.r8(c, journal + entry // 8) & (1 << (entry % 8))) for entry in JOURNAL]
        want = [i in expected for i in range(4)]
        self.check(label + ' has exactly its own earned tools and discoveries',
                   want == owned == known, dict(owned=owned, discovered=known, expected=want))

    def visit(self, c, tool):
        node = self.locations[tool]
        if tool < 2:
            self.load_room(c, FOREST, node)
        else:
            self.load_room(c, CREAM, node // 2, node % 2)
        self.normal(c)

    def claimed(self, c, tool):
        n = self.locations[tool]
        if tool < 2:
            address = self.address('World', 'cells') + n*self.abi.size('Cell') + self.field('Cell', 'flags')
            return bool(P.r8(c, address) & 2)
        bits = P.sym('gCreamProgress') + self.field('CreamProgress', 'chests')
        return bool(P.r32(c, bits + n//32*4) & (1 << (n % 32)))

    def approach(self, c, x, y):
        self.nav(c, x, y)
        # The live camera pans after a navigation fixture. Let it catch up
        # so the held-up sprite is on screen before the textbox freezes it.
        for _ in range(150):
            if (96 <= x - P.r16(c, P.sym('gCamX')) <= 144
                    and 96 <= y - P.r16(c, P.sym('gCamY')) <= 124):
                break
            P.run(c, 1)

    def open_chest(self, c, tool, name, prior=False):
        self.normal(c)
        if tool < 2:
            # Forest chests open on contact.
            tx, ty = next((x, y) for (x, y), tile in C.room_tiles(c)[2].items()
                          if tile < 65535 and P.r8(c, P.sym('metatile_type') + tile) == 18)
            self.approach(c, tx*16 + 8, ty*16 + 32)
            P.hold(c, 'UP', 18)
        else:
            # Cream's two physical terraces each have their own front.
            node = self.locations[tool]
            front = (P.sym('gCreamRoom') + self.field('CreamRoomInfo', 'terrace')
                     + (node % 2)*self.abi.size('CreamTerraceSpots')
                     + self.field('CreamTerraceSpots', 'chest'))
            tx, ty = self.raw(c, front, 2)
            self.approach(c, tx*16 + 8, ty*16 + 28)
            self.press(c, 'A', 26, 6)
        P.run(c, 34)
        message = text_message(c)
        self.check(name + (' opens before the upgrade' if prior else ' names the item at its real chest'),
                   self.claimed(c, tool) and (bool(message) if prior else NAMES[tool] in message),
                   dict(cell=C.cell(c), chest=[tx, ty], message=message, state=self.state(c)))
        self.shot(c, name)
        self.settle(c, FOREST if tool < 2 else CREAM)
        self.normal(c)

    def atlas(self, c, earned, label, focus=None):
        area = C.area(c)
        self.normal(c)
        self.press(c, 'START', 2, 24)
        self.press(c, 'SELECT', 2, 24)
        count = P.r8(c, self.abi.variable('gear_menu.c', 'sCount')[0])
        pack = list(self.raw(c, self.abi.variable('gear_menu.c', 'sList')[0], count))
        shown = [i for i in pack if i in SATCHEL]
        self.check(label + ' lists every earned tool once in the Satchel',
                   sorted(shown) == sorted(SATCHEL[i] for i in earned), pack)
        if focus is not None:
            position = pack.index(SATCHEL[focus])
            for _ in range(position):
                self.press(c, 'RIGHT', 2, 12)
            self.check(label + ' can inspect the pickup in the Satchel',
                       P.r8(c, self.abi.variable('gear_menu.c', 'sCursor')[0]) == position)
            self.shot(c, label + '-satchel')
        self.press(c, 'R', 2, 100)
        self.check(label + ' opens the local atlas', C.gstate(c) == 4 and
                   (self.value(c, 'gMenuStudyPage') == 2 if area == FOREST else
                    self.value(c, 'gCreamMapCell') == C.cell(c)), self.state(c))
        self.shot(c, label + '-atlas')
        if area == CREAM:
            # Read the actual data used by both Cream map views.
            scratch = self.abi.variable('cream_map_concepts.c', 'sWork')[0]
            view = P.r32(c, scratch) + self.field('CMWork', 'data')
            data = {k: list(self.raw(c, view + self.field('CreamMapData', k), 16))
                    for k in ('known', 'visited', 'events', 'summit')}
            expected = [1]*16 if 2 in earned else data['visited']
            self.check(label + ' reveals exactly the charted terraces',
                       data['known'] == expected and any(expected), data)
            summit = P.r8(c, P.sym('gCreamWorld') + self.field('CreamWorld', 'goal_node')) // 2
            self.check(label + ' marks the summit only with the local Astrolabe and a charted summit',
                       bool(data['summit'][summit]) == (3 in earned and bool(expected[summit])), data)
            # Our fresh profiles have not completed any trials or boss fight.
            # Compare every marker to both physical levels of each room.
            bonus = CHEST | CACHE | TRIAL | BOSS
            markers = [0]*16
            if 3 in earned:
                world = P.sym('gCreamWorld')
                content = self.raw(c, world + self.field('CreamWorld', 'content'), 32)
                opened = P.r32(c, P.sym('gCreamProgress') + self.field('CreamProgress', 'chests'))
                for node, flags in enumerate(content):
                    if expected[node // 2]:
                        if opened & (1 << node):
                            flags &= ~(CHEST | CACHE)
                        markers[node // 2] |= flags & bonus
            actual = [event & bonus for event in data['events']]
            self.check(label + ' shows exactly the earned chest, cache, trial and boss markers',
                       actual == markers, dict(expected=markers, actual=actual))
        else:
            # Use the unvisited Heart chamber to distinguish charted terrain
            # from the Astrolabe's boss icon without entering the room.
            cell, goal = C.cell(c), C.world(c)['goal']
            for delta, pos, neg in ((goal%4-cell%4, 'RIGHT', 'LEFT'), (goal//4-cell//4, 'DOWN', 'UP')):
                for _ in range(abs(delta)):
                    self.press(c, pos if delta > 0 else neg, 2, 18)
            self.press(c, 'A', 2, 48)
            self.check(label + ' inspects the unvisited Heart room',
                       self.value(c, 'gMenuStudyMapCell') == goal and self.value(c, 'gMenuStudyZoom'))
            drawn = P.r32(c, self.abi.variable('menu.c', 'sMaskDone')[0])
            markers = [P.r8(c, P.sym('gMenuMapMarkers') + i*self.abi.size('MenuMapMarker')
                            + self.field('MenuMapMarker', 'kind'))
                       for i in range(self.value(c, 'gMenuMapMarkerCount'))]
            self.check(label + ' reveals unvisited terrain only with the Forest Map',
                       bool(drawn & (1 << goal)) == (0 in earned), dict(mask=drawn, goal=goal))
            self.check(label + ' marks the unvisited Heart only with both Forest tools',
                       (5 in markers) == ({0, 1} <= earned), markers)
            self.shot(c, label + '-heart')
        self.press(c, 'START', 2, 24)
        self.settle(c, area)
        self.verify(c, earned, label + ' after browsing')

    def checkpoint(self, c, earned, label):
        self.load_room(c, DRAIN, 0)
        self.open_case(c)
        saved = self.save(c, label)
        c = self.fresh(label + '-reload', saved, start=False)
        self.check(label + ' cold boot offers Continue', P.r8(c, self.has_checkpoint))
        self.press(c, 'START', 2, 12)
        self.settle(c, DRAIN)
        self.verify(c, earned, label + ' after Continue')
        self.check(label + ' keeps all chest assignments', self.placements(c) == self.locations)
        self.check(label + ' keeps each claim independently',
                   [self.claimed(c, i) for i in range(4)] == [i in earned for i in range(4)])
        return c

    def upgrade(self):
        # In the preceding cartridge, both assigned locations at seed 8085
        # were normal chests. Open both and preserve the cartridge's save.
        self.configure(self.args.prior)
        c = self.start('legacy', seed=8085)
        self.locations = [None, None, 27, 19]
        for tool in (2, 3):
            self.visit(c, tool)
            self.open_chest(c, tool, 'prior-' + str(tool), prior=True)
        counts = self.progress(c)['counts']
        self.load_room(c, DRAIN, 0)
        self.open_case(c)
        saved = self.save(c, 'Prior expedition')
        self.configure(self.args.bundle)
        c = self.fresh('upgrade', saved, start=False)
        self.check('Prior expedition offers Continue', P.r8(c, self.has_checkpoint))
        self.press(c, 'START', 2, 12)
        self.settle(c, DRAIN)
        nodes = self.placements(c)
        self.check('Both former chest locations now hold tools', nodes[2:] == self.locations[2:], nodes)
        self.locations = nodes
        self.check('Formerly opened chests can be claimed again for the tools',
                   not any(self.claimed(c, i) for i in (2, 3)))
        earned = set()
        self.verify(c, earned, 'Upgraded expedition')
        for tool in (2, 3):
            self.visit(c, tool)
            self.open_chest(c, tool, 'upgrade-' + str(tool))
            earned.add(tool)
            self.verify(c, earned, 'Upgraded expedition after ' + NAMES[tool])
        self.check('Tool chests do not repeat the former card rewards',
                   counts == self.progress(c)['counts'])
        self.checkpoint(c, earned, 'Upgraded expedition')

    def run(self):
        if self.args.prior:
            self.upgrade()
        self.configure(self.args.bundle)
        for first, order in [('forest', (0, 1, 2, 3)), ('cream', (3, 2, 1, 0))]:
            c = self.start(first + '-first', seed=self.args.seed)
            self.locations = self.placements(c)
            earned = set()
            self.verify(c, earned, first + ' new expedition')
            for step, tool in enumerate(order):
                slug = NAMES[tool].lower().replace(' ', '-')
                name = slug if first == 'forest' else 'reverse-' + slug
                self.visit(c, tool)
                self.verify(c, earned, name + ' before opening')
                if step in (0, 2) or tool == 2:
                    self.atlas(c, earned, name + '-before')
                self.open_chest(c, tool, name)
                earned.add(tool)
                self.verify(c, earned, name)
                self.atlas(c, earned, name + '-after', tool)
                if step in (1, 3):
                    c = self.checkpoint(c, earned, name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--prior', type=Path, help='optional bundle from before the regional tools update')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--seed', type=lambda v: int(v, 0), default=0xb4a7)
    args = parser.parse_args()
    review = RegionReview(args)
    error = None
    try:
        review.run()
    except Exception:
        error = traceback.format_exc()
        raise
    finally:
        record = dict(method=__doc__, rom_sha256=SHA((args.bundle / 'bartgame.gba').read_bytes()),
                      seed=args.seed,
                      prior_sha256=SHA((args.prior / 'bartgame.gba').read_bytes()) if args.prior else None,
                      checks=review.rows, fixtures=review.fixtures, frames=review.media,
                      complete=error is None, error=error)
        (review.out / 'report.json').write_text(json.dumps(record, indent=2) + '\n')


if __name__ == '__main__':
    main()
