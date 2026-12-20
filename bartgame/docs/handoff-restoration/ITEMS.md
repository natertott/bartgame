# Additive item and surface restoration

The runtime uses the original migration vocabulary from `docs/newgame/02`,
`03`, `05` and `12`, checked against the readable original `src/playerItem/`
and `include/item.h`. Bloom begins with Sword, Bark Shield and Drain Cap. The
[shared item catalogue](../items/PLAYER_ITEM_CATALOG.md) lists how to find
each item and which variants share a Trophy Case page.

`legacy_items.h` keeps 118 stable inventory IDs, including hidden and retired
slots. The three old colored-half drop codes (`0xFC` through `0xFE`) are
retired. Code `0xFF` still spawns a beetle. A 56-byte extension stores
inventory, skills, bottle contents and upgrades independently of the base
save.

## Continuing an earlier game

The [retired records](../items/PLAYER_ITEM_CATALOG.md#retired-records)
keep their IDs for compatibility. They no longer contribute to discovery
totals or appear in the reward pool.

- The Spatula inherits the Cane of Pacci's button assignment and discovery.
  Quick Flip replaces Fast Split and reduces the delay between shots.
- The sword takes over a Fourfold Sword binding. If Bloom already has a
  sword button, it stays in place. Bloom keeps the best remaining blade
  upgrade. Pegasus Boots and Mole Mitts bindings clear. The Drain Cap
  handles returns previously assigned to the Home Ocarina.
- Butter, all six Picolytes and the three charms leave their vessels empty.
  A Blue Potion becomes one serving of Fresh Milk for the same five-heart
  heal. The bottles keep their button assignments. Old charm and drink
  bonuses, Dash Attack, Peril Beam, Lucky Shells and curse effects clear.
- The separate album keeps 12 Trading Cards. The four retired prints
  never contribute to completion. Trading in a print keeps the discovery.

## Regional tools

Each region supplies its own Map and Astrolabe through separate chests.
The Map reveals that region's room layout. The Astrolabe marks points
of interest. The four tools have individual Trophy Case discoveries.
Old map and compass discovery IDs resolve to the Forest entries.
The [Forest chest placement](../../src/world.c) favors an early Map
and a distant Astrolabe. [Cream placement](../../src/cream_world.c) favors
the foot of the climb and the first gate. An older run may have opened a
cache at one of those positions. On Continue the game reopens only a
missing tool's chest. That chest awards the tool without another card.

When adding a region, append its pair to [the region list](../../src/area_tools.h)
and the paired IDs and metadata in the journal. Keep the order of existing
pairs stable. Give each tool a chest in its region, then add those two chest
paths to `BASE` in [the catalogue generator](../../tools/player_item_catalog.py).
The generator checks names and order against the region list.

New equipment IDs append after the eight old IDs. Metadata supplies names,
verbs, tier, prerequisites, category, repeatability and native 16-pixel icon frame.
The menu, journal, reward generator and HUD consume that same metadata.
Repeated Glass Bottle awards add up to four vessels and preserve existing
contents. Bag and quiver upgrades stack through three levels.

## Controls and mechanics

- The Boomerang travels 2 pixels per update for 30 updates. The steerable
  Magic Boomerang travels 2.5 pixels per update for 60 updates. Both stun
  enemies, hit switches and retrieve loose pickups.
- Hold the Gust Jar to draw in loose items, dust and webs. A medium charge
  takes 120 updates and a large charge takes 240. Release to fire.
- The Spatula fires a projectile that flips vulnerable enemies and pottery,
  wakes springs and turns over soil. Quick Flip cuts
  recovery from 16 updates to 8. Dig Butterfly doubles the chance of
  finding buried gilt and can uncover large purses.
- The Fire Rod lights targets and melts ice. Light Arrows use arrow
  ammunition. Both projectiles travel 4 pixels per update. Arrow Butterfly
  shortens bow recovery from 16 updates to 8 without changing arrow speed.
- Spin Attack charges in 80 updates, or 40 with Fast Spin. The circular
  attack lasts 34 updates, or 68 with Long Spin. Great Spin widens it.
  Roll Attack and Down Thrust remain separate skills. Rock Breaker lets
  the sword cut through weakened stone. Sword Beam fires at full health.
  Enduring Blade removes this condition.
- Each Glass Bottle can catch water or a fairy. Milk restores five hearts
  per serving and carries two servings. A Red Potion fills every heart.
  Pour water on thirsty sprouts. Mineral Water also melts ice. A fairy
  in a bottle automatically rescues Bloom from a lethal hit.
- Flippers let Bloom swim and dive. The Swim Butterfly speeds up swimming.
  Press R at a marked portal to change size.

## Rooms and quests

| Location | How to finish |
| --- | --- |
| Echo Roots | Hold R and push both statues north onto the outer plates. Stand on the middle plate to open the gate. |
| Lever Crypt | Use R on all three handles. The heavy one needs the Root Gauntlet. Strike the side handles with the sword to open the two bonus vaults. |
| Three Vaults | Defeat the guardians for the main vault. Hit the handle in the alcove with the sword for a side cache. Light the censer or diamond with the Grail Lamp or Fire Rod for the center vault. |
| Twin Locks | Press A at each stand, in either order, then open the chest. |
| Guardian's Pact | Follow the four regional objectives. Complete three trials in either region to reach the last guardian. Open its chest after the fight to finish the expedition. |

These rooms track local switches and quest steps. They no longer require
separate Farm, Graveyard or Big Keys, elemental proofs or gold pieces.
Ordinary keys still open their matching Forest doors.

## Blightseeds and Remote Blightseeds

Press the assigned button to charge, then release to spend one seed. Bloom
can hold a full charge indefinitely. The two active bomb limit applies to
both types. A room change, menu or damage cancels the charge at no cost.

| Hold time at 60 updates per second | Updates | Distance in clear space |
| --- | ---: | ---: |
| Tap | 1–3 | At Bloom's feet |
| Half a second | 30 | 24 pixels |
| One second | 60 | 32 pixels |
| One and a half seconds | 90 | 48 pixels |
| Two seconds or longer | 120+ | 64 pixels |

Flight takes 12 to 28 updates. Every pixel along the path is checked,
including the last pixel before a wall. Standard bombs burst on landing
or wall impact. Remote bombs wait for another press. Both open cracked
walls, break light liftables and deal a base 8 HP to enemies. Outgoing
bonuses apply as usual. Neither hurts or pushes Bloom. Enemy bombs still
use their own contact checks and can hurt the player.

## Art and resource rules

`art/handoff_items.py` draws all new icons directly at 16×16, tool effects at
16×16 and Minish poses at 8×16. Two new 16-color RGB555 terrain banks are packed
only in annex and Cream sets. Quiet horizontal floor clusters, material outlines and explicit
silhouettes communicate the verbs. Source artwork previews are labeled as
source art and are not passed off as emulator output.

World pickups recycle four-tile streamed slots by live actor ownership. Tool
FX share one resident sheet. Scene reset clears transient tool allocations
but deliberately preserves the new builder's surface records. Root clears
surface records **before** building the next room.

## Verification

- `python3 tools/handoff_items_review.py` compiles the actual throw code
  with a test room on the host. It checks timing, distance, all directions,
  every intervening wall distance up to 64 pixels, charge cancellation,
  ammunition, actor limits and remote detonation.
- `python3 tools/bomb_throw_native.py --out /tmp/bomb-review` runs the
  default build in mGBA. It records actual landing and explosion positions,
  taps, full charges, overholding, wall contact and hostile bomb damage.
- `python3 tools/item_interactions_native.py` checks damage bonuses on
  a beetle at the edge of a tap drop, along with other equipment combinations.
- `python3 tools/handoff_items_native.py --bundle BUNDLE --out OUT` checks
  real tool actors, ammo use and healing. Bomb Peahats supply the damage
  for potion and bottled fairy checks. The test sets up inventory, player
  positioning and a hostile spawn request. It does not write HP.

The [original native evidence](evidence/items-objects/README.md) documents
an earlier build. Its screenshots and counts predate the Spatula and the
retired gear.
