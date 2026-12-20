#!/usr/bin/env python3
"""Check old JRN2 discoveries against the new Trophy Case in mGBA.

Use --prior and --bundle directories with matching bartgame.gba, .elf, .map
and assets.h. Private SRAM fixtures supply historical discovery bits and a
seed. Both ROMs save through Run Options. Each Continue boots a separate core.
The discovery checks never write inventory or live journal data. A separate
old-ROM fixture seeds withdrawn gear, skills, food, bottles, a contract and
shop rewards and reduced health before saving. Each checkpoint is first loaded in the old ROM.
The new ROM uses only Continue, walking and normal button inputs.
"""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import struct
import traceback

import critical_path as C
import probe as P
from arcade_journal_review import fnv, preferences
from release_boundary_review import text_message
from trophy_case_native import CREATURES, DRAIN, ITEMS, SHA, SRAM, TrophyReview

SEED = 0xb4a7
STARTERS = {0, 1, 8, 25, 37}  # Three starter pages plus old sword/shield bits.
LAMP = 4
CREATURE_IDS = {1, 8, 42, 83}
# Fixed IDs from the previous cartridge. Keep the expected migration separate
# from the current implementation's metadata flags.
REVIEW_ITEMS = {33, 37, 74, 79, 97, 54, 56, 106, 5, 24, 25, 26}
REVIEW_BITS = {24 + i for i in REVIEW_ITEMS}
REMOVED_FOOD = sum(1 << i for i in (3, 4, 5, 13, 14, 15, 16, 18))



def catalog(abi):
    # Resolve the policy against the *old* ROM's IDs. Reading current headers
    # would hide a renumbering regression in either of the saved item enums.
    ids = {d.attributes['DW_AT_name'].value.decode(): d.attributes['DW_AT_const_value'].value
           for unit in abi.elf.get_dwarf_info().iter_CUs() for d in unit.iter_DIEs()
           if d.tag == 'DW_TAG_enumerator'
           and d.attributes['DW_AT_name'].value.startswith((b'JI_', b'LI_'))}

    def raw(expression):
        return sum(ids[token.strip()] for token in expression.split('+'))

    policy = (Path(__file__).resolve().parents[1] / 'src/item_catalog.inc').read_text()
    policy = re.sub(r'/\*.*?\*/|//[^\n]*', '', policy, flags=re.S)
    merges = {raw(a): raw(b) for a, b in re.findall(r'MERGE_ITEM\(([^,]+),([^)]+)\)', policy)}
    retired = {raw(a) for a in re.findall(r'RETIRE_ITEM\(([^)]+)\)', policy)}
    reserved = {raw('JI_LEGACY_BASE+' + name) for name in ('LI_NONE', 'LI_32', 'LI_33', 'LI_5A')}
    pages = set(range(ids['JI_COUNT'])) - merges.keys() - retired - reserved
    # Old profiles cannot contain the two appended Cream pages. Include
    # them in the expected list but leave them sealed in every old fixture.
    if ids['JI_COUNT'] not in (146, 148):
        raise ValueError('Use a 146- or 148-ID pre-review cartridge for --prior')
    return merges, retired, pages | {146, 147}


def mask(ids, size):
    return sum(1 << i for i in ids).to_bytes(size, 'little')


def latest(sram):
    records = {}
    for start in (0x7e40, 0x7e80):
        slot = sram[start:start+64]
        magic, version, size, generation = struct.unpack_from('<4sHHI', slot)
        if ((magic, version, size) == (b'JRN2', 2, 64) and not any(slot[44:60])
                and fnv(slot[:60]) == int.from_bytes(slot[60:], 'little')):
            records[generation] = slot[12:44]
    generation = max(records, default=0)
    return generation, records.get(generation)


def fixture(sram, items):
    # Newer than either slot in the fresh expedition checkpoint. Leave the
    # other slot intact to exercise actual generation selection on Continue.
    buf = bytearray(sram)
    previous, _ = latest(buf)
    data = (struct.pack('<4sHHI', b'JRN2', 2, 64, previous + 1) + mask(items, 20)
            + mask(CREATURE_IDS, 12) + bytes(16))
    buf[0x7e40:0x7e80] = data + struct.pack('<I', fnv(data))
    return bytes(buf)


class Migration(TrophyReview):
    def save(self, c, label):
        self.press(c, 'START', 2, 12)
        self.press(c, 'DOWN')
        self.press(c, 'DOWN')
        self.press(c, 'A', 2, 12)
        self.check(label + ' saved through Run Options',
                   self.seen_frames(c, 90, lambda: 'Expedition saved.' in text_message(c)))
        return self.raw(c, SRAM, 32768)

    def inventory(self, c):
        return dict(seed=P.r32(c, P.sym('gGame') + self.game_fields['seed']),
                    gear=self.raw(c, P.sym('gLegacyInventory'), self.abi.size('LegacyInventory')).hex(),
                    items=P.r8(c, self.address('PlayerState', 'items')),
                    items2=P.r8(c, self.address('PlayerState', 'items2')),
                    gilt=self.wallet(c), cards=self.progress(c)['counts'],
                    gold_owned=P.r8(c, self.address('HandoffState', 'gold_owned')),
                    gold_fused=P.r8(c, self.address('HandoffState', 'gold_fused')))

    def resume(self, sram, label, items):
        self.fixtures.append(dict(label=label, discovered=sorted(items), sha256=SHA(sram)))
        c = self.fresh(label, sram, start=False)
        self.check(label + ' offers Continue', P.r8(c, self.has_checkpoint))
        self.press(c, 'START', 2, 12)
        self.settle(c, DRAIN)
        actual = self.inventory(c)
        self.check(label + ' retains seed and gear without granting discoveries as items',
                   actual == self.starter_gear, actual)
        self.check(label + ' retains raw discoveries and preferences',
                   self.raw(c, P.sym('gJournalItemBits'), 20) == mask(items, 20)
                   and self.raw(c, P.sym('gJournalEnemyBits'), 12) == mask(CREATURE_IDS, 12)
                   and self.raw(c, SRAM + 0x7f00, 12) == preferences(2, 1))
        generation, bits = latest(self.raw(c, SRAM, 32768))
        self.check(label + ' stores the same discoveries in a valid JRN2 generation',
                   bits == mask(items, 20) + mask(CREATURE_IDS, 12), generation)
        self.open_case(c)
        self.select_page(c, ITEMS)
        return c

    def shelves(self, c, label, listing, known, lamp=False):
        # Compare every raw ID, including sealed entries, to catch a repeated
        # row displacing a different item without changing the total.
        rows = []
        for _ in range((self.catalogue(c)['Cursor'] + 4) // 5):
            self.press(c, 'LEFT', 2, 6)
        for i in range(self.catalogue(c)['Count']):
            if i:
                self.press(c, 'DOWN', 2, 6)
            row = self.catalogue(c)
            rows.append((row['Entry'], row['Seen'], row['PreviewTiles']))
            if lamp and row['Entry'] == LAMP:
                self.shot(c, '02-lamp-merged')
        expected = [(item, int(item in known), 56 if item in known else 0)
                    for item in sorted(listing)]
        self.check(label, rows == expected, dict(rows=rows, expected=expected if rows != expected else None))

    def upgraded(self, saved, label, items, full=False):
        c = self.resume(saved, label, items)
        found = {self.merges.get(i, i) for i in items} & self.pages
        self.check(f'{label} lists {len(self.pages)} pages', self.catalogue(c)['Count'] == len(self.pages))
        if full:
            self.shelves(c, label + ' has one page per item and only known art', self.pages, found, lamp=True)
        self.set_filter(c, True)
        self.shelves(c, label + ' has exactly the expected discoveries', found, found)
        if full:
            self.select_page(c, CREATURES)
            self.shelves(c, 'Unrelated creature discoveries survive', CREATURE_IDS, CREATURE_IDS)
        return c

    def equipment(self):
        # Freeze these values to the old ROM's ABI. In particular, 23 is the
        # historical item ID and 18 is its separate equipment ID.
        self.configure(self.args.prior)
        c = self.fresh('gear-prior', seed=13)
        self.open_case(c)
        self.fixtures.append(dict(label='gear-prior', seed=13, target=38,
                                  equipment=['Ocarina', 'Blue Sword', 'shield with Mirror upgrade'],
                                  retired_contract=23, old_halves=17))
        old, current = bytes([18, 25, 5]), bytes([7, 1, 12])
        gear = (1 << 23) | (1 << 14) | (1 << 3) | (1 << 4)
        for field in ('owned', 'seen'):
            addr = self.address('LegacyInventory', field)
            self.w32(c, addr, P.r32(c, addr) | gear)
        flags = self.address('PlayerState', 'items2')
        P.w8(c, flags, P.r8(c, flags) | 16)
        P.w8(c, self.address('LegacyInventory', 'sword_level'), 3)
        P.w16(c, self.address('LegacyInventory', 'kinstones'), 17)
        self.write(c, self.address('PlayerState', 'equip'), old)
        for field, value in [('contract_kind', 5), ('contract_state', 1),
                             ('contract_step', 2), ('contract_target', 38)]:
            P.w8(c, self.address('HandoffState', field), value)
        P.w16(c, self.address('HandoffState', 'contract_item'), 23)
        saved = self.save(c, 'Prior gear')
        replacement = None
        for label in ('prior-control', 'migrated', 'resaved'):
            if label == 'migrated':
                self.configure(self.args.bundle)
            c = self.fresh('gear-' + label, saved, start=False)
            self.check(label + ' gear offers Continue', P.r8(c, self.has_checkpoint))
            self.press(c, 'START', 2, 12)
            self.settle(c, DRAIN)
            equip = self.raw(c, self.address('PlayerState', 'equip'), 3)
            # The immediate predecessor already normalizes the Ocarina on
            # Continue. Older pre-merge ROMs retain the original bindings.
            prior = label == 'prior-control' and not self.prior_merged
            self.check(label + ' preserves button functions', equip == (old if prior else current), list(equip))
            self.check(label + ' preserves gear bits, spin tier and historical counters',
                       P.r32(c, self.address('LegacyInventory', 'owned')) & gear == gear
                       and P.r8(c, self.address('LegacyInventory', 'sword_level')) == 3
                       and P.r16(c, self.address('LegacyInventory', 'kinstones')) == 17)
            item = P.r16(c, self.address('HandoffState', 'contract_item'))
            self.check(label + ' preserves the contract site and replaces only a retired reward',
                       P.r8(c, self.address('HandoffState', 'contract_target')) == 38
                       and (item == 23 if prior else item not in (0, 23))
                       and (replacement is None or replacement == item), item)
            if label == 'migrated':
                replacement = item
                self.open_case(c)
                saved = self.save(c, 'Migrated gear')
        P.enter_forest(c)
        self.settle(c, 1)
        self.normal(c)
        P.run(c, 30)
        self.press(c, 'A', 2, 15)
        self.settle(c, DRAIN, limit=550)
        self.check('Migrated A button returns Bloom from the Forest to the Drain',
                   C.area(c) == DRAIN)

    def retired_loadout(self):
        # Seed old values only in the previous ROM. Keep unaffected controls
        # beside removed items so clearing the whole extension cannot pass.
        self.configure(self.args.prior)
        c = self.start('old-loadout', fixture(b'\xff' * 32768, REVIEW_BITS), 13)
        self.open_case(c)
        bottles = bytes([33, 37, 36, 38])  # Butter, Blue, Red, Water
        equipped = bytes([19, 20, 21])  # Physical bottles 1, 2 and 3
        stock = (99, 93, 94, 33, 37, 79)
        controls = {17, 28, 29, 30, 31, 36, 38, 72, 76, 104}
        self.fixtures.append(dict(label='prior loadout', retired=sorted(REVIEW_ITEMS),
                                  controls=sorted(controls), bottles=list(bottles),
                                  equipment=list(equipped), stock=stock, inn_reward=97,
                                  food_mask=REMOVED_FOOD | 1, skills=0x95, shells=17, hp=8, hp_max=64))

        def inventory(field):
            return self.address('LegacyInventory', field)

        def handoff(field):
            return self.address('HandoffState', field)

        ownership = int.from_bytes(mask(REVIEW_ITEMS | controls, 16), 'little')
        for field in ('owned', 'seen'):
            original = int.from_bytes(self.raw(c, inventory(field), 16), 'little')
            self.write(c, inventory(field), (original | ownership).to_bytes(16, 'little'))
        self.write(c, inventory('bottles'), bottles)
        self.write(c, self.address('PlayerState', 'equip'), equipped)
        P.w16(c, inventory('skills'), 0x95)  # Spin, Dash, Beam, Peril
        P.w16(c, inventory('shells'), 17)
        P.w16(c, self.address('PlayerState', 'hp'), 8)
        P.w16(c, self.address('PlayerState', 'hp_max'), 64)
        self.w32(c, handoff('food_mask'), REMOVED_FOOD | 1)  # Keep Brioche
        self.write(c, handoff('stock'), struct.pack('<6H', *stock))
        P.w16(c, handoff('inn_reward'), 97)
        gilt = self.wallet(c)
        saved = self.save(c, 'Old item fixture')
        replacements = None
        for label in ('prior', 'migrated', 'resaved'):
            if label == 'migrated':
                self.configure(self.args.bundle)
            prior = label == 'prior'
            c = self.fresh('loadout-' + label, saved, start=False)
            self.check(label + ' loadout offers Continue', P.r8(c, self.has_checkpoint))
            self.press(c, 'START', 2, 12)
            self.settle(c, DRAIN)
            # The inn receipt and the normal wake-up dialogue can appear
            # in consecutive frames with a short pause between them.
            P.run(c, 30)
            self.settle(c, DRAIN)
            C.dismiss(c)
            for field in ('owned', 'seen'):
                raw = int.from_bytes(self.raw(c, inventory(field), 16), 'little')
                self.check(f'{label} keeps historical {field} bits', raw & ownership == ownership, hex(raw))
            bits = int.from_bytes(self.raw(c, P.sym('gJournalItemBits'), 20), 'little')
            self.check(label + ' keeps all twelve old discovery bits',
                       all(bits & (1 << i) for i in REVIEW_BITS))
            self.check(label + ' keeps real vessels, their order and live contents',
                       self.raw(c, self.address('PlayerState', 'equip'), 3) == equipped
                       and self.raw(c, inventory('bottles'), 4) == (bottles if prior else bytes([0, 35, 36, 38])),
                       list(self.raw(c, inventory('bottles'), 4)))
            skills = P.r16(c, inventory('skills'))
            food = P.r32(c, handoff('food_mask'))
            self.check(label + ' preserves Spin, Sword Beam and Brioche',
                       skills == (0x95 if prior else 0x11) and food == (REMOVED_FOOD | 1 if prior else 1),
                       dict(skills=skills, food=food))
            goods = struct.unpack('<6H', self.raw(c, handoff('stock'), 12))
            inn = P.r16(c, handoff('inn_reward'))
            # On Continue, the old cartridge grants 30 shells. The new
            # cartridge must retain the old count and pay 50 gilt once.
            shells = P.r16(c, inventory('shells'))
            self.check(label + ' redeems exactly one pending inn prize',
                       not inn and self.wallet(c) == gilt + (0 if prior else 50)
                       and shells == (47 if prior else 17), dict(shells=shells, gilt=self.wallet(c)))
            self.check(label + ' preserves live stock and replaces only withdrawn offers',
                       goods == stock if prior else
                       (goods[:3] == stock[:3] and (replacements is None or goods == replacements)
                        and all(item and item + 24 not in self.retired for item in goods)), goods)
            self.press(c, 'START', 2, 30)
            self.press(c, 'SELECT', 2, 30)
            size, _ = self.abi.variable('gear_menu.c', 'sCount')
            items, _ = self.abi.variable('gear_menu.c', 'sList')
            satchel = list(self.raw(c, items, P.r8(c, size)))
            # Old drinks have no separate row. They appear in their
            # physical bottles, checked above by contents and button.
            old_rows = REVIEW_ITEMS - {33, 37} if prior else set()
            self.check(label + ' Satchel shows the expected tools and effects',
                       {17, 28, 29, 30, 31, 72, 76, 104} <= set(satchel)
                       and (set(satchel) & REVIEW_ITEMS) == old_rows, satchel)
            self.shot(c, '07-loadout-' + label)
            self.press(c, 'START', 2, 30)
            if label == 'migrated':
                replacements = goods
                self.open_case(c)
                saved = self.save(c, 'Converted loadout')
            else:
                # Use the real bottle binding before and after migration.
                hp = self.address('PlayerState', 'hp')
                # Avoid crossing the old 256-frame rot tick while measuring
                # the drink. Then observe a full period in the same room.
                while (P.r32(c, P.sym('gFrame')) & 255) > 192:
                    P.run(c, 1)
                before = P.r16(c, hp)
                self.press(c, 'B', 2, 30)
                self.check(label + ' bottle on B restores five hearts and empties once',
                           P.r16(c, hp) == before + 40
                           and self.raw(c, inventory('bottles'), 4) == bytes([33 if prior else 0, 0, 36, 38]),
                           dict(hp=P.r16(c, hp), bottles=list(self.raw(c, inventory('bottles'), 4))))
                P.run(c, 256)
                self.check(label + ' loses health to rot only in the old cartridge',
                           P.r16(c, hp) == before + 40 - int(prior), P.r16(c, hp))

    def reviewed_loadout(self):
        # Slot IDs are frozen from the shipped 04e0c592 ABI. Seed the old
        # cartridge only and prove it can still use the original controls.
        self.configure(self.args.prior)
        withdrawn = {6, 19, 21, *range(41, 50), 55, 60, *range(64, 68), 82}
        retained = {4, 17, 18, 28, 29, 30, 31, 36, 113, 116}
        bits = {24+i for i in withdrawn | retained} | set(range(142, 148))
        c = self.start('reviewed-loadout', fixture(b'\xff' * 32768, bits), SEED)
        self.open_case(c)

        def inv(field):
            return self.address('LegacyInventory', field)

        def event(field):
            return self.address('HandoffState', field)

        for field in ('owned','seen'):
            original = int.from_bytes(self.raw(c, inv(field), 16), 'little')
            self.write(c, inv(field), (original | int.from_bytes(mask(withdrawn | retained, 16), 'little')).to_bytes(16, 'little'))
        self.write(c, self.address('PlayerState', 'equip'), bytes([15, 26, 16]))
        self.write(c, inv('bottles'), bytes([41, 46, 49, 36]))
        self.write(c, inv('region_tools'), bytes([1, 1]))
        P.w16(c, inv('skills'), 0x500)
        P.w8(c, inv('sword_level'), 4)
        P.w8(c, event('gold_owned'), 15)
        P.w8(c, event('charm_mask'), 7)
        self.write(c, event('stock'), struct.pack('<6H', 99, 93, 94, 6, 19, 21))
        saved = self.save(c, 'Pre-review loadout')
        for label in ('original', 'converted', 'reloaded'):
            if label == 'converted':
                self.configure(self.args.bundle)
            old = label == 'original'
            c = self.fresh('review-' + label, saved, start=False)
            self.check(label + ' offers Continue', P.r8(c, self.has_checkpoint))
            self.press(c, 'START', 2, 12)
            self.settle(c, DRAIN)
            eq = list(self.raw(c, self.address('PlayerState', 'equip'), 3))
            self.check(label + ' handles both removed bindings and the sword', eq == ([15,26,16] if old else [0,1,0]), eq)
            bottles = list(self.raw(c, inv('bottles'), 4))
            self.check(label + ' keeps potion in slot four', bottles == ([41,46,49,36] if old else [0,0,0,36]), bottles)
            self.check(label + ' preserves Blue Sword and Quick Flip', P.r8(c, inv('sword_level')) == (4 if old else 3)
                       and P.r16(c, inv('skills')) == (0x500 if old else 0x400))
            self.check(label + ' preserves both Cream tools', self.raw(c, inv('region_tools'), 2) == bytes([1,1]))
            self.check(label + ' clears legacy golden halves and charms',
                       (P.r8(c, event('gold_owned')), P.r8(c, event('charm_mask'))) == ((15,7) if old else (0,0)))
            goods = struct.unpack('<6H', self.raw(c, event('stock'), 12))
            self.check(label + ' updates only withdrawn stock', goods[:3] == (99,93,94) and
                       (goods[3:] == (6,19,21) if old else all(x and x+24 not in self.retired for x in goods)), goods)
            seen = int.from_bytes(self.raw(c, P.sym('gJournalItemBits'), 20), 'little')
            self.check(label + ' preserves historic discovery bits', all(seen & (1<<i) for i in bits))
            self.press(c, 'START', 2, 30)
            self.press(c, 'SELECT', 2, 30)
            size, _ = self.abi.variable('gear_menu.c', 'sCount')
            items, _ = self.abi.variable('gear_menu.c', 'sList')
            satchel = set(self.raw(c, items, P.r8(c, size)))
            self.check(label + ' retains Gust Jar and renamed gear, filters retired items',
                       {17,18,28,29,30,31,113,116,120,121} <= satchel and
                       ({6,19,21,64,118} <= satchel if old else not (satchel & (withdrawn | {118}))), sorted(satchel))
            self.shot(c, 'satchel-' + label)
            self.press(c, 'START', 2, 30)
            if label == 'converted':
                self.open_case(c)
                saved = self.save(c, 'Converted gear')

    def run(self):
        self.configure(self.args.prior)
        self.merges, retired, self.pages = catalog(self.abi)
        self.retired = retired
        self.prior_merged = ('journal.c', 'sItemPage') in self.abi.variables
        self.check('Prior IDs resolve to unique visible targets',
                   len(self.pages) == 63 and len(retired) == 53 and len(self.merges) == 31 and set(self.merges.values()) <= self.pages
                   and REVIEW_BITS <= retired and not (self.pages & REVIEW_BITS))
        previous_regions = 'area_tool_collect' in P._syms
        sram = bytearray(b'\xff' * 32768)
        sram[0x7f00:0x7f0c] = preferences(2, 1)
        history = set(self.merges) | retired
        c = self.start('prior', fixture(sram, history), SEED)
        self.starter_gear = self.inventory(c)
        self.open_case(c)
        self.select_page(c, ITEMS)
        self.select_entry(c, LAMP)
        self.check('Prior cartridge shows the expected lamp state and catalogue size',
                   self.catalogue(c)['Count'] == (80 if previous_regions else 90 if self.prior_merged else 139)
                   and bool(self.catalogue(c)['Seen']) == self.prior_merged)
        self.shot(c, '01-lamp-prior')
        old = self.save(c, 'Prior ROM')
        all_bits = history | STARTERS
        self.resume(old, 'prior-continue', all_bits)

        self.configure(self.args.bundle)
        c = self.upgraded(old, 'upgraded', all_bits, full=True)
        new = self.save(c, 'Upgraded ROM')
        self.upgraded(new, 'resaved', all_bits)
        # Leave starter bits out to exercise publication of new generations
        # by journal_note_owned. Retired IDs alone must add zero exhibits.
        c = self.upgraded(fixture(old, retired), 'retired-only', retired | STARTERS)
        self.shot(c, '03-retired-only')
        self.upgraded(self.raw(c, SRAM, 32768), 'republished', retired | STARTERS)

        # Each fixture has at most one alias for each target, so another
        # variant can't mask missing support for an individual saved bit.
        groups = defaultdict(list)
        for source, target in self.merges.items():
            groups[target].append(source)
        for index in range(max(map(len, groups.values()))):
            bits = STARTERS | {g[index] for g in groups.values() if index < len(g)}
            self.upgraded(fixture(old, bits), f'variant-{index + 1}', bits)
        both = all_bits | set(self.merges.values())
        self.upgraded(fixture(old, both), 'aliases-and-originals', both)
        self.equipment()
        if previous_regions:
            self.reviewed_loadout()
        else:
            self.retired_loadout()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('--prior', '--bundle', '--out'):
        parser.add_argument(arg, type=Path, required=True)
    args = parser.parse_args()
    review = Migration(args)
    error = None
    try:
        review.run()
    except Exception:
        error = traceback.format_exc()
        raise
    finally:
        report = dict(method=__doc__, prior_sha256=SHA((args.prior / 'bartgame.gba').read_bytes()),
                      rom_sha256=SHA((args.bundle / 'bartgame.gba').read_bytes()),
                      checks=review.rows, fixtures=review.fixtures, frames=review.media,
                      complete=error is None, error=error)
        (review.out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
