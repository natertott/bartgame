#!/usr/bin/env python3
"""Replay the four field guide reward failures in mGBA.

A private save, title seed, room requests and player position shorten routes.
The Stranger test starts with 25 gilt. Bloom starts the bridge test at
full health after earning the 15 kills. A separate compatibility check
recreates the erroneous pending-chest bit from an older paid transaction.
Bloom uses the real A button, sword, room exits, trade and save controls.
No prize, boss health, completion, or card total is assigned by these tests.
"""
import argparse
import json
from pathlib import Path
import traceback

import probe as P
from release_boundary_review import text_message
from trading_cards_native import CardReview, SHA


class RewardReview(CardReview):
    def visit(self, c, area, cell):
        plan = next(p for p in self.plans(c) if p['area'] == area and p['cell'] == cell)
        self.plan_room(c, plan)
        return plan

    def checkpoint(self, c, label):
        self.load_room(c, 0, 0)
        return self.start('continued-' + label, self.trophy_save(c))

    def cards(self, c):
        return sum(self.progress(c)['counts'])

    def marked_pots(self):
        c = self.start('pots', seed=13)
        plan = self.visit(c, 1, 7)
        self.approach_trader(c, region=True)
        self.press(c, 'A')
        self.settle(c, 1)
        quest = self.quest(c)
        self.check('a generated marked-pot job starts', quest['kind'] == 1 and quest['state'] == 2, quest)
        # Follow the active room's marked pot. Its position is generated.
        fields, info = self.abi.variable('handoff_events.c', 'r')
        which = P.r8(c, self.address('HandoffState', 'quest') + self.members['HandoffQuest']['wave'])
        x, y = self.raw(c, fields + self.abi.members(info)['points'] + 2 * which, 2)
        self.nav(c, x * 16 + 8, y * 16 + 14)
        score = self.address('HandoffState', 'score')
        start_score, start_cards = P.r32(c, score), self.cards(c)
        # The retired consumables and curses changed the seeded prize pool.
        # This marked pot now rolls the Gust Jar. Check actual ownership.
        owned = self.address('LegacyInventory', 'owned')
        jar = 1 << 17
        self.check('the run starts without the Gust Jar', not P.r32(c, owned) & jar)
        self.press(c, 'A')
        self.check('breaking the pot grants the field prize without picking up another actor',
                   self.quest(c)['state'] == 3 and P.r32(c, owned) & jar
                   and not any(a['type'] == 22 for a in self.actors(c, 6)), self.prize_state(c))
        self.check('the receipt names Gust Jar', 'Gust Jar' in text_message(c), text_message(c))
        P.run(c, 60)
        self.shot(c, 'pot-receipt')
        paid = self.prize_state(c)
        site = plan['field_site']

        def paid_once(core):
            completed = self.address('HandoffState', 'completed') + site // 8
            return (P.r8(core, completed) & (1 << (site % 8))
                    and P.r32(core, score) == start_score + 20 and self.cards(core) == start_cards + 1
                    and self.prize_state(core) == paid)

        self.settle(c)
        self.enter_field_door(c)
        self.leave_field_door(c, 1)
        self.check('door return preserves the prize, one card and 20 score', paid_once(c), paid)
        self.approach_trader(c, region=True)
        self.press(c, 'A')
        self.settle(c, 1)
        self.check('returning to the giver cannot issue a second prize', paid_once(c))
        cold = self.checkpoint(c, 'pots')
        self.check('cold Continue retains the credited prize, score and card', paid_once(cold))

    def stranger(self):
        c = self.start('stranger', seed=0x04E5367B)
        site = self.visit(c, 3, 2)['interior_site']
        self.enter_field_door(c)
        self.fixtures.append(dict(kind='purchase funds', gilt=25))
        P.w16(c, self.address('PlayerState', 'gilt'), 25)
        pieces, cards = self.hearts(c), self.cards(c)
        mask = 1 << (site % 8)
        won = self.address('HandoffState', 'won') + site // 8
        done = self.address('HandoffState', 'completed') + site // 8

        def talk():
            self.normal(c)
            self.nav(c, 264, 203)
            self.press(c, 'A')

        talk()
        self.check('the Stranger sells exactly one heart piece and grants one card',
                   self.hearts(c) == pieces + 1 and self.wallet(c) == 15 and self.cards(c) == cards + 1)
        self.check('the sale completes the event without a pending chest',
                   P.r8(c, done) & mask and not P.r8(c, won) & mask)
        paid = self.prize_state(c)
        P.run(c, 60)
        self.shot(c, 'stranger-receipt')
        self.leave_field_door(c, 3)
        self.enter_field_door(c)
        talk()
        self.check('a subsequent conversation has no hidden payout',
                   self.prize_state(c) == paid and self.cards(c) == cards + 1 and 'at peace' in text_message(c))
        self.leave_field_door(c, 3)
        self.fixtures.append(dict(kind='legacy stale pending chest at a paid Stranger', site=site))
        P.w8(c, won, P.r8(c, won) | mask)
        self.enter_field_door(c)
        talk()
        self.check('revisiting a pre-fix purchase clears its stale chest without a grant',
                   not P.r8(c, won) & mask and self.prize_state(c) == paid and self.cards(c) == cards + 1)

    def vault(self, first):
        c = self.start('vault-' + str(first), seed=0x04E5367B)
        plan = self.visit(c, 3, 7)
        self.enter_field_door(c)
        self.check('the generated vault has both guardians', plan['mechanism_variant'] == 1
                   and len(self.actors(c, 2)) == 2)
        addr = self.address('HandoffState', 'remaining') + 2 * plan['interior_site']
        objects, info = self.abi.variable('handoff_objects.c', 'sObj')
        mirror = P.r8(c, objects + self.abi.members(info)['mirror'])

        def step_on_cache(index):
            tx = (7, 16)[index]
            self.normal(c)
            self.nav(c, (31 - tx if mirror else tx) * 16 + 8, 108)
            P.run(c, 5)

        initial = self.wallet(c)
        step_on_cache(first)
        flag = 1 << first
        self.check(f'cache {first} credits 20 gilt and records only its own flag',
                   self.wallet(c) == initial + 20 and P.r16(c, addr) & 3 == flag)
        # The opposite cache is several screens from the guardian vault.
        # Bring both guardians back on camera before choosing a sword angle.
        self.settle(c)
        self.nav(c, (6 if mirror else 25) * 16 + 8, 190)
        previous = self.kills(c)
        for turn in range(40):
            if self.kills(c) > previous:
                break
            foes = self.actors(c, 2)
            self.ordinary_attack(c, foes[turn % len(foes)], turn)
        self.check('a sword defeat leaves both cache flags intact',
                   self.kills(c) == previous + 1 and P.r16(c, addr) & 3 == flag,
                   dict(kills=self.kills(c), flags=P.r16(c, addr)))
        self.leave_field_door(c, 3)
        self.enter_field_door(c)
        wallet = self.wallet(c)
        step_on_cache(first)
        self.check('revisiting the paid cache cannot add gilt', self.wallet(c) == wallet)
        step_on_cache(1 - first)
        self.check('the untouched cache remains payable exactly once',
                   self.wallet(c) == wallet + 20 and P.r16(c, addr) & 3 == 3)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.seed = 4  # Rind Collector bridge with a nearby censer room.
    review = RewardReview(args)
    error = None
    try:
        review.configure(args.bundle)
        review.marked_pots()
        review.stranger()
        for cache in (1, 0):
            review.vault(cache)
        review.run_red_bridge()
    except Exception:
        error = traceback.format_exc()
        raise
    finally:
        report = dict(method=__doc__, rom_sha256=SHA((args.bundle / 'bartgame.gba').read_bytes()),
                      checks=review.rows, fixtures=review.fixtures, frames=review.media, error=error)
        (review.out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
