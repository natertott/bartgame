# Additive item and surface restoration

The runtime uses the original migration vocabulary from `docs/newgame/02`,
`03`, `05` and `12`, checked against the readable original `src/playerItem/`
and `include/item.h`. Bloom begins with Sword, Bark Shield and Drain Cap. The
[shared item catalogue](../items/PLAYER_ITEM_CATALOG.md) lists how to find
each item and which variants share a Trophy Case page.

`legacy_items.h` keeps 118 stable inventory IDs, including hidden and retired
slots. The three old colored-half drop codes (`0xFC` through `0xFE`) are
retired. Code `0xFF` still spawns a beetle. The golden seal pieces keep their
own reward codes and quest checks. A 56-byte extension stores inventory,
skills, bottle contents and upgrades independently of the base save.

On Continue, an equipped Home Ocarina becomes the Drain Cap. The 25
[retired records](../items/PLAYER_ITEM_CATALOG.md#retired-records), unused
pickup action and wallet keep their IDs for compatibility. Empty Bottle
still describes an empty vessel. Glass Bottle is the award that adds one.

An old Butter Bottle becomes empty. A Blue Potion becomes one serving of
Fresh Milk, preserving its five-heart heal. Both vessels retain their button
assignments. Continue also clears Dash Attack, Peril Beam, Lucky Shells and
the seven retired curses. The old shell counter and discovery history remain.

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

- Boomerang2px/30outbound updates, Magic2.5px/60 with steering; return speed
  ramps, stuns, switches and pickup retrieval. Multipart enemies receive
  weapon contact before body collision.
- Gust Jar slows movement to0.5, vacuums dust/webs and pulls pickups/enemies;
  medium charge120 and large240. Pacci moves2px/update, flips susceptible
  enemies and charges visible spring holes. Fire Rod4px/update burns and
  melts marked ice. Light Arrows4px/update consume arrow ammunition.
- Pegasus has a16-update windup,3px dash (2.5 Minish), wall bounce and marked
  dash-wall breaks. Mole Mitts dig marked soil/walls with a dig-upgrade speed
  benefit and a distinct digging event hook.
- Spin Attack charges in 80 updates, or 40 with Fast Spin. The circular
  attack lasts 34 updates, or 68 with Long Spin. Great Spin widens it.
  Roll Attack, Rock Breaker and Down Thrust remain separate skills.
  Sword Beam fires at full health. Enduring Blade removes this condition.
  Pegasus Boots still dash and break marked walls.
- Four Sword clones stage on visible plates while charging and activate on
  release. Up to three mirror movement and pressure; walls/hurt dissolve them.
- Bottles catch water/fairies, keep two milk servings, hold Red Potion, pour
  water/mineral water on sprouts/ice, consume bottle charms and picolytes.
  A stored fairy automatically rescues Bloom from a lethal hit.
- Flippers enable swimming/dive; swimming upgrade speeds it up. R at a marked
  portal changes Minish form, with new8×16 art and root-owned4×4 collision.
- New visible terrain includes ice inertia, swamp sinking while stationary,
  shallow water, dust, lava/burning, slopes,4conveyors, soft earth/dig walls,
  Pacci spring holes, Minish portal/gaps, clone plates, crumbling floors,
  dash walls, ice blocks and thirsty sprouts. Sparse room state supplements
  actual native tiles; it never makes invisible terrain into a puzzle.
- Enemy slow, silence, freeze, burn, shock, confusion and capture states have
  timers/immunities. Button shaking escapes captures/freeze. Captor retirement
  releases Bloom safely. Movement ownership cannot overwrite death/talking.

Cream climbing, cart/parachute/layers, and the wider interactive-object
vocabulary are separate additive modules, not aliases for these item enums.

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

`art/handoff_items.py` draws all new icons directly at16×16, tool effects at
16×16 and Minish poses at8×16. Two new16-color RGB555 terrain banks are packed
only in annex/Cream sets; old forest and Drain tile/palette payloads are not
changed. Quiet horizontal floor clusters, material outlines and explicit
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

Arrow Butterfly follows the source `itemBow.c` animation-recovery upgrade,
not an invented projectile-speed bonus: it shortens cooldown16→8 while keeping
normal3px and Light4px arrow travel. Four Sword charging works without learning
Spin first, and clones press the same live plates as the hero. Diving has an
explicit submerged visual and vulnerability predicate. Shallow water is1px
walking between dry1.25 and deep0.75; burning forces a3px run, with R to put it
out. These added movement paths reuse the selected Bloom walk poses.

Final release3 qualification supersedes the initial diagnostic pass: all19item
checks,48world-frame checks,8form checks and20mechanism-action checks pass.
See [native evidence and exact ROM hash](evidence/items-objects/README.md).
