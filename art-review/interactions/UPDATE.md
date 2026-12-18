# Interaction fixes and item review

The [original playtest](README.md) records the earlier behavior. These captures
come from the revised game running at 240 × 160 in mGBA. The game still
starts with the sword, shield and Drain Cap. Both personal bomb types
retain a 64-pixel maximum range after 120 updates and leave Bloom unharmed.

## Rewards

Marked pots | Rind Collector crossing | Stranger
--- | --- | ---
![Fleet Croissant in inventory](check-pot-receipt.png) | ![Sword Beam at the bridge](check-red-island-reward.png) | ![Single transaction](check-stranger-receipt.png)

Quest, crossing and first-wave loot goes directly into inventory in the
same update as completion. The reward message can wait for other dialogue.
Guardian defeats no longer modify the vault's paid cache flags. The
Stranger charges once, awards one heart piece and leaves no hidden prize.
Entering the room removes an erroneous pending Stranger chest from older
saves. There is no reliable record of prizes lost or incorrectly paid by an
older build, so those cannot be reconstructed.

## Censers

Gardener | Shrine | Claimed regional chamber
--- | --- | ---
![One of four](check-garden-first.png) | ![Censer target](check-shrine-rod.png) | ![Revisited chamber](check-regional-after-claim.png)

Follow the hollow sparks and count your lit targets. Face a bowl and use
the Grail Lamp, or aim the Fire Rod. The layout and lighting progress
survive room changes. In the vault the bowl, diamond and central door
respond to fire. The Three Wicks combat trial displays checked banners
for defeated waves. No ignition is required there.

## Inventory and curses

Red Potion | Same slot with Fairy | Curse offer
--- | --- | ---
![Potion in slot 1](check-loaded-satchel.png) | ![Fairy in slot 1](check-rotated-satchel.png) | ![The optional Blur Orb](check-cache-44.png)

Bottle contents, remaining uses and equipped icons update when filled,
drunk, poured or reassigned. Spent drinks leave the Satchel but remain
discoveries. Beneficial chest rewards are named. At a cursed chest press
A or B for 50 gilt, subject to the usual 999 limit, or R to accept the
displayed curse for this run. An automatic prize substitutes 50 gilt
for a curse. A failed highest-difficulty quest can still impose its
announced penalty. This is separate from accepting a treasure.

## Memory and stealth

Learn | Recall | Watcher
--- | --- | ---
![First flash](check-memory-learn-approach.png) | ![Reset marker](check-memory-recall-mistake.png) | ![Warned floor](check-crosses.png)

The Learn lesson starts with all four plates in view. Interrupted
demonstrations start over. Press A at the upper book to replay. Progress
markers count consecutive repeats. Red crosses show the actual floor
tiles that can trigger the watcher, clipped by walls. The gold destination
is safe. A turn gives 12 updates of grace. Couriers check that the
destination is unlocked. Fleet requires five actual field clears.

## Catalog decisions

The [review table](../../bartgame/docs/items/ITEM_REVIEW.csv) includes
156 guide entries plus ten internal or retired IDs. The [item catalog](../../bartgame/docs/items/PLAYER_ITEM_CATALOG.md)
documents the underlying pickup and inventory rules. Recommendations are
separate from the blank decision and notes columns. No item definitions
or numeric save IDs have been deleted.

* Compare Sword and Hopeful Sword, or Drain Cap and Home Ocarina.
  Look for shared player flags and identical actions.
* Preserve distinct progression states when consolidating display names.
  Four physical bottle slots are needed even with a single bottle page.
* Verify the behavior before removing an old identifier. The old
  unused-sword ID drives Dull Edge. Retired discovery records can still
  matter to older profiles.
* Categories overlap. A variant can also be an upgrade or a prerequisite.
  A legacy theme can be changed without losing a useful mechanic.

## Regression coverage

The native tests use seeded mGBA runs with room, position, equipment,
health or discovery fixtures when needed. They exercise real button
inputs, including door transitions and cold Continue. Host checks exercise
C logic and geometry. They do not replace a hardware test or cover every seed.

After building, place the matching ROM, ELF, map, generated assets header
and source tree ID in a test bundle. Run from the game directory with
the bundle path in `BUNDLE` and an output directory in `OUT`.

```sh
for test in reward_integrity_native cache_rewards_native bottles_native censer_native field_warning_native
do
    python3 "tools/$test.py" --bundle "$BUNDLE" --out "$OUT/$test"
done
python3 tools/regional_pairs_native.py --suite memory --seed 0x04E5367B --bundle "$BUNDLE" --out "$OUT/learn"
python3 tools/regional_pairs_native.py --suite wave --bundle "$BUNDLE" --out "$OUT/waves"
python3 tools/cream_runtime_review.py --wall-mechanics --bundle "$BUNDLE" --out "$OUT/cream"
```
