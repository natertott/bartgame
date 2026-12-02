#!/usr/bin/env python3
"""Check Peddler prices and ammo caps in the actual ROM through mGBA inputs."""

import argparse
import json
from pathlib import Path

import probe as P
from trading_cards_native import SHA
from trophy_case_native import DRAIN, FOREST, TrophyReview


class PeddlerReview(TrophyReview):
    def player(self, c, field, wide=False):
        address = self.address('PlayerState', field)
        return (P.r16(c, address) & 65535) if wide else P.r8(c, address)

    def player_fixture(self, c, field, value, wide=False):
        write = P.w16 if wide else P.w8
        write(c, self.address('PlayerState', field), value)
        self.fixtures.append(dict(kind='prior player state', field=field, value=value))

    def prices(self, c):
        pointer, _ = self.abi.variable('text.c', 'sShopItems')
        count, _ = self.abi.variable('text.c', 'sShopCount')
        first, stride = P.r32(c, pointer), self.abi.size('ShopItem')
        price = self.abi.members('ShopItem')['price']
        return [P.r16(c, first + row * stride + price) for row in range(P.r8(c, count))]

    def open_shop(self, c):
        self.press(c, 'A', 2, 10)
        if not P.r8(c, self.shop):
            raise AssertionError(('Peddler did not open the counter', self.state(c)))

    def purchase(self, c, row, item, received, price):
        self.open_shop(c)
        before = self.wallet(c)
        for _ in range(row):
            self.press(c, 'DOWN', 2, 6)
        self.press(c, 'A', 2, 10)
        self.settle(c, DRAIN)
        quantity = self.player(c, item, wide=item == 'hp')
        self.check(f'{item} purchase leaves {received} and charges {price} gilt',
                   quantity == received and self.wallet(c) == before - price,
                   dict(quantity=quantity, wallet_before=before, wallet_after=self.wallet(c)))

    def merchant(self, c):
        peddler = next(actor for actor in self.actors(c, 5) if actor['type'] == 1)
        self.front(c, peddler['x'], peddler['y'] + 23)
        self.player_fixture(c, 'gilt', 200, wide=True)
        self.player_fixture(c, 'items', self.player(c, 'items') | 2)
        self.player_fixture(c, 'items2', self.player(c, 'items2') | 1)
        for field in ('bomb_bag', 'quiver'):
            P.w8(c, self.address('LegacyInventory', field), 3)
            self.fixtures.append(dict(kind='previous capacity upgrade', field=field, level=3))
        self.open_shop(c)
        self.check('regular counter displays 10, 15 and 10 gilt', self.prices(c) == [10, 15, 10])
        self.shot(c, '01-regular-counter')
        self.press(c, 'B')
        self.settle(c, DRAIN)

        mask = self.address('HandoffState', 'food_mask')
        self.w32(c, mask, P.r32(c, mask) | (1 << 12))
        self.fixtures.append(dict(kind='previous Broken Bargain gift', food_bit=12))
        self.open_shop(c)
        self.check('Broken Bargain counter displays 7, 11 and 7 gilt', self.prices(c) == [7, 11, 7])
        self.shot(c, '02-broken-bargain-counter')
        self.press(c, 'B')
        self.settle(c, DRAIN)

        maximum = self.player(c, 'hp_max', wide=True)
        self.player_fixture(c, 'hp', maximum - 16, wide=True)
        self.purchase(c, 0, 'hp', maximum, 7)
        self.purchase(c, 0, 'hp', maximum, 0)
        for row, item, old_cap, count, price in ((1, 'bombs', 30, 5, 11), (2, 'arrows', 50, 10, 7)):
            self.player_fixture(c, item, old_cap)
            self.purchase(c, row, item, old_cap + count, price)
            self.player_fixture(c, item, 98)
            self.purchase(c, row, item, 99, price)
            self.purchase(c, row, item, 99, 0)

    def loose_ammo(self, c, kind, roll, item, initial, expected, tried):
        self.player_fixture(c, item, initial)
        self.player_fixture(c, 'hp', self.player(c, 'hp_max', wide=True), wide=True)
        for cell in range(tried, 25):
            self.load_room(c, FOREST, cell)
            for turn in range(40):
                foes = [enemy for enemy in self.actors(c, 2) if enemy['hp'] > 0 and enemy['z'] == 0]
                if not foes or P.actor(c, 0)['state'] == 7:
                    break
                self.ordinary_attack(c, foes[turn % len(foes)], turn, drop_roll=roll)
                drop = next((actor for actor in self.actors(c, 4) if actor['type'] == kind), None)
                if not drop:
                    continue
                self.shot(c, f'{item}-{initial}-drop')
                self.normal(c)
                self.nav(c, drop['x'], drop['y'])
                self.check(f'loose {item} drop takes stock from {initial} to {expected}',
                           self.seen_frames(c, 40, lambda: self.player(c, item) == expected),
                           dict(pickup=drop, quantity=self.player(c, item)))
                return cell
        raise AssertionError(f'No live enemy dropped {item} from seeded roll {roll}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    review = PeddlerReview(args)
    review.configure(args.bundle)
    try:
        core = review.start('live-peddler', seed=0xb4a7)
        review.merchant(core)
        cell = 0
        for kind, roll, item, stock, count in ((2, 10, 'bombs', 30, 3), (9, 15, 'arrows', 50, 10)):
            cell = review.loose_ammo(core, kind, roll, item, stock, stock + count, cell)
            cell = review.loose_ammo(core, kind, roll, item, 98, 99, cell)
    finally:
        report = dict(rom_sha256=SHA((args.bundle / 'bartgame.gba').read_bytes()), emulator='mGBA 0.10.5',
                      checks=review.rows, fixtures=review.fixtures, frames=review.media)
        (review.out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
