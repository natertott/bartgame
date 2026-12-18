#!/usr/bin/env python3
"""Verify one-shot item cache rewards in mGBA, including both former curse seeds.

Private SRAM, title seeds, generated room requests and player positions shorten
the routes. The ROM chooses each prize. Actual controls claim the chest, close
its receipt and try to collect again. No card, gear or quest flag is assigned.
"""
import argparse
import json
from pathlib import Path

import interior_review as scenes
import probe as P
from release_boundary_review import static, text_message
from trading_cards_native import CardReview, SHA


class CacheReview(CardReview):
    def receipt(self, c, item):
        if item >= 0x100:
            piece = ('Flow', 'Left', 'Middle', 'Right')[item - 0x100]
            return piece + ' gold half', 'Golden Fusion'
        base = P.sym('gLegacyItemDefs') + self.abi.size('LegacyItemDef') * item
        fields = self.abi.members('LegacyItemDef')

        def label(field):
            ptr = P.r32(c, base + fields[field])
            return self.raw(c, ptr, 256).split(b'\0', 1)[0].decode('ascii')

        # LIF_HIDDEN and LIF_ARCHIVE, plus the old global map and compass IDs.
        self.check('generic chest grants an active, non-regional item',
                   not P.r8(c, base + fields['flags']) & (2 | 8) and item not in (71, 81), item)
        return label('name'), label('description')

    def visit(self, seed, site):
        c = self.start(f'cache-{seed}', seed=seed)
        plan = next(p for label, p in scenes.scenes(c, self.symbols, False)
                    if label == 'event-item' and p['site'] == site)
        self.fixtures.append(dict(kind='generated item room request', plan=plan))
        scenes.enter(c, self.symbols, plan)
        self.nav(c, 264, 202)
        P.run(c, 20)
        before = self.prize_state(c)
        notice = static('sNoticeTicks', 'trading_cards.o')
        cards = sum(self.progress(c)['counts'])
        self.check(f'seed {seed} starts without a prize',
                   not before['food'] and not before['wallet'] and not before['gold'] and not cards)

        def owned():
            return int.from_bytes(self.raw(c, self.address('LegacyInventory', 'owned'), 16), 'little')

        initial = owned()
        self.press(c, 'A', 85, 8)
        message = text_message(c)
        self.shot(c, f'cache-{seed}')
        paid = self.prize_state(c)
        # Identify the prize from the change in ownership, independently of
        # the displayed receipt. Gold halves have their own four-bit field.
        added = owned() & ~initial
        self.check('holding A gives exactly one prize without a curse offer',
                   added.bit_count() + paid['gold'].bit_count() == 1
                   and message and 'curse' not in message.lower(), message)
        item = added.bit_length() - 1 if added else 0x100 + paid['gold'].bit_length() - 1
        name, effect = self.receipt(c, item)
        self.check('receipt explains the item Bloom actually owns',
                   name in message and effect in message, dict(item=item, name=name, message=message))
        self.check('no retired curse or luck bonus has been applied',
                   not paid['food'] & ((7 << 3) | (15 << 13) | (1 << 18)), paid)
        if item == 0x62:  # Heart Container
            self.check('full heart added immediately', paid['hearts'] == before['hearts'] + 4)
        if item == 0x34:  # Keen Edge
            self.check('sword blessing applied immediately', paid['food'] == 1 << 17)
        if item >= 0x100:
            self.check('gold piece recorded in the Trophy Case',
                       P.r8(c, P.sym('gJournalItemBits') + (142 + item - 0x100) // 8)
                       & (1 << ((142 + item - 0x100) % 8)) != 0)
        collected = self.progress(c)['counts']
        self.check('one bonus card waits during the receipt',
                   sum(collected) == cards + 1 and P.r8(c, notice) > 0, collected)

        state = bytes(c.save_raw_state())
        for key in ('A', 'B', 'R'):
            if not c.load_raw_state(state):
                raise RuntimeError('Could not restore the receipt')
            self.press(c, key, 2, 80)
            if key == 'R':
                self.check('R no longer chooses a curse', text_message(c) == message)
            self.settle(c, 4)
            P.run(c, 10)
            self.check(name + ' card resumes after ' + key, P.r8(c, notice) < 54)
            self.press(c, 'A')
            self.check(name + ' cannot pay twice after ' + key,
                       not text_message(c) and self.prize_state(c) == paid
                       and self.progress(c)['counts'] == collected, self.prize_state(c))

    def run(self):
        self.configure(self.args.bundle)
        self.symbols = scenes.symbols(self.bundle / 'bartgame.elf')
        for seed, site in [(44, 111), (29, 110), (1, 117)]:
            self.visit(seed, site)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    review = CacheReview(args)
    review.run()
    report = dict(method=__doc__, rom_sha256=SHA((args.bundle / 'bartgame.gba').read_bytes()),
                  checks=review.rows, fixtures=review.fixtures, frames=review.media, passed=True)
    (args.out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print('PASS', len(review.rows), 'cache checks')


if __name__ == '__main__':
    main()
