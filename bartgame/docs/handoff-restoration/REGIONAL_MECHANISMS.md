# Mechanisms placed in the generated regions

The regional planner assigns these features to ordinary Forest and Curdled
Cream nodes. Generated entrances lead to themed, single-purpose puzzle rooms;
small field mechanisms and traversal routes are also stamped into the outdoor
rooms themselves. The old multi-station courts remain compatibility code,
not the normal game's route to this content.

The normal geometry owns its doors, landings, required tools and boss paths.
A field stamp is admitted only on a reserved component. Hazards and blocking
material stay inside its footprint, with an ordinary dry perimeter so an old
route can pass around the optional feature. Each builder checks the final
room with the production regional route validator. A rejected stamp restores
the footprint's ground, overlay and visual underlay and resets its controller.
Qualification verifies the actual builder succeeded, not just that the
planner found a rectangle.

## Twelve regional mechanism puzzles

Horizontal mirroring and seeded ferry type vary the layouts. Each room keeps
its permanent southern return and places a golden reward mark beyond its own
mechanism. The cave walls and channel banks now meet the perimeter using the
existing room tiles, closing walkways around sealed doors and channel ends.
Interlocked reward marks check their own mechanism states on contact.
Several rooms contain persistent optional side caches. The whole set covers
the 42 existing mechanism families across seeds.

Each chamber shows its clue on arrival. Press A by the south entrance to read
it again. The clue names the local mechanism, its tool or control, and the
optional route when one affects how the room reads.

| Guide | Chamber | Solution |
| --- | --- | --- |
| R32 | Storeroom | Hold R and push a statue onto the pressure plate. Leave the weight in place to hold the metal door open. |
| R33 | Three Vaults | Defeat the two guardians in the courtyard for the main reward. Strike the side handle with the sword for one cache. Light the censer or diamond with the Grail Lamp or Fire Rod for the center cache. |
| R34 | Ferry | Step onto the broad center of the ferry when it reaches the bank. Ride it over the pit, lava or water and disembark on the far side. |
| R35 | Wind Gallery | Wait for the steam to clear. Step into the whirlwind to cross the pit, then dodge the rotating fire. |
| R36 | Dry Garden | Press R facing the loose stair and again at the weather vane. Water the root with bottled water to finish opening the northern seal. |
| R37 | Paired Stairs | Face a paired stair or violet pad and press R to reach the upper pocket. Return the same way and keep moving over the trapdoors. |
| R38 | Raised Bridge | Press R at the near-bank handle to raise the three-tile-wide bridge. Walk across to the reward. |
| R39 | Lever Crypt | Press R at the pull, push and heavy handles. The heavy one requires the Root Gauntlet. Beyond the gate, strike each side handle with the sword to open the corresponding vault. |
| R40 | Mirror Shrine | Stand south of the light ray, face north and hold the equipped Mirror Shield to reflect the beam into the receiver. |
| R41 | Echo Roots | Hold R and push the two statues north onto the outer plates. Walk over the center plate to latch the gate open. For the side cache, stand on the jar and press R to shrink, slip through the gap and return to the jar to grow. |
| R42 | Three Tool Seals | Shoot the pot with the Spatula and the eye with the Bow. Strike the handle with the sword or fire a clod from the Gust Jar. Spare arrows are supplied. Optional soft soil yields to the Spatula and the stone breaks under a sword with Rock Breaker. |
| R43 | Frozen Cellar | Melt the large ice with the Fire Rod or Mineral Water. Light the flower with the Grail Lamp or Fire Rod and burn the silk or draw it away with the Gust Jar. |

The marked vault handles in Three Vaults and Lever Crypt work with the
starting sword. Their doors retain their individual open states across
visits, including doors opened in older saves. Each side cache pays once.
Echo Roots needs only the two statues in the room and Bloom's own weight.
The gate stays open when Bloom steps off the middle plate to take the reward.

`handoff_objects_can_solve` checks the capabilities for each chain objective.
Dry Garden requires a bottle, Lever Crypt the Root Gauntlet, Mirror Shrine
the Mirror Shield, and Three Tool Seals the Spatula and a Bow. Frozen Cellar
requires a Fire Rod or a Grail Lamp with bottled Mineral Water. The water
check reads current bottle contents. Optional side routes may appear before
Bloom owns the tools for them. Outdoor variants have a separate check.

## Outdoor mechanisms and the Rind Collector

The four compact field families are a pressure-cache, a frozen-flower/web
cache, a thirsty root and a pot flipped by the Spatula. Their reward mark responds to
actual object state. Standing on a pressure plate and leaving it does not
substitute for retained weight.

Where the terrain permits, the Rind Collector's room holds a three-by-three
pool with a dry center island. Trading the Blight Heart card raises the
southern bridge. Stepping onto the island credits the rolled prize immediately
and sets the crossing flag in that same update. No trip to the distant
field cache is required. The outer dry ring preserves the room's old
connections. The original island floor is retained, including its regional
material and blight stage.

Field admission accepts noninteractive floor flecks and the three explicit
Cream mould overlays, whose prop-priority ink does not mean an obstacle.
Admitted dressing is cleared only inside the reserved feature. Solid tiles,
special surfaces and interactive props remain vetoes. This distinction fixed
a native failure where otherwise valid Forest and Cream rectangles silently
failed the stricter builders.

## Regional traversal routes

The three traversal families use the same portable controller in generated
caves and compact outdoor footprints. Field caches and interior caches have
separate saved claim bits.

- **Minecart:** connected rails join two dry stations across visible water.
  Suspended rail drawings retain WATER semantics; the mounted cart supplies
  support. A requests dismount at the next station, and regional stops select
  a genuinely dry adjacent landing. Reaching the far station wakes its cache.
- **Over/under bridge:** the end ramps enter the upper collision plane and
  its rails contain the rider. A perpendicular dry bank remains below it.
  Crossing from one ramp to the other wakes the upper cache; walking beneath
  the span provides a separate lower-bank cache.
- **Parachute shelf:** a marked upper edge launches an actual controlled
  descent over a cliff face to its dry lower shelf. Left/right steers, Up
  slows, Down accelerates and A folds the silk. Reaching the landing wakes
  its cache. The optional stamp's outer path remains available for return.

Small field stamps do not pretend to add unverified graph edges between
Cream terraces. Their cliff and landing are local to a reserved safe feature;
the existing regional climbing/drop graph remains authoritative.

## Verification scope

`tools/regional_mechanisms_host.py` compiles the actual production C with
explicit room/input/inventory fixtures and undefined-behavior/bounds checking.
The current pass has 28,840 checks (20,458 object and 8,382 mobility).
It covers 64 seeds across 12 puzzles, all 42 object families, 384 field traversal
builds in both area contexts, protected dry perimeters, real state counters,
pressure retention, red-fusion floor changes, mounted water support, safe
stops, both bridge planes, controlled descent and once-only rewards. Each
chamber's dry floor search checks that the south return remains reachable and
its reward stays isolated before solving. The fixture also checks entrance clue
replay and opens the actual pressure and bridge approaches before taking their
rewards.
Every traversal template also checks the ordinary unassisted south arrival
and return feet boxes. The cart's channel stops north of that bank; it cannot
require Flippers simply to enter or leave its chamber.

The host checks also exercise the three sword-operated vaults, their saved
door states and Echo Roots with one, two and three plates occupied.
`tools/regional_mechanisms_native.py` separately surveys actual generated
regional doors and exercises the controllers in the normal ROM. It compiles
private-record offsets and regional dimensions with the ARM compiler against
the exact pinned source. It accumulates the complete chamber and crossing
sets across the seeded 4×4 regions. Its report discloses navigation, loadout
and player-protection fixtures. All completion, fusion, terrain, enemy state
and displayed pixels come from the ROM. The card-era island check verifies
that reaching it early pays no reward. The physical trade and post-trade bridge
are exercised by `tools/trading_cards_native.py --red-bridge`. This mode
defaults to seed 4, which places the bridge beside a censer-room entrance.

The inventory review's main native run passed 144 checks. It uses controller
inputs to strike the vault handles, push both statues onto their plates and
walk Bloom across the center. It also checks that the gate stays open and
that the Spatula, Bow and sword operate their seals. These tests use seeded
navigation and equipment fixtures to reach individual puzzles.

## Archived C4 qualification before the inventory review

The C4 native qualification had 167 passing checks across five groups
(114 main, 20 field, 5 lily-ferry, 5 lava-ferry and 23 Cream-field checks).
Every substantive check starts from a fresh seeded core and requires an
active game with positive player health; the input driver stops on depleted
health. All 159 substantive checks passed, and every recorded input interval
kept positive health. Earlier diagnostic runs whose long survey depleted
health are invalidated and excluded from this qualification.

The native evidence covers all 42 families' ordinary regional access and
exact sprite uploads; the physical reaction checks cover representative
push, pressure, Cape/Minish refusal, the former copy mechanism, Mirror Shield,
bottle, weather, sword, arrow, pot flipping and fire interactions. It also covers actual
outdoor cart/upper-bridge/underpass/parachute routes and their separate
once-only caches, the matching red half and physical island crossing, and
a parachute landing specifically in a Cream field. All three traversal
interiors remain dry for 120 real frames without Flippers, and actual
southward walking returns to each parent. This does not claim a native test
of every specialized reaction merely because its sprite was instantiated.

Qualification identity: source `51880a55e6ecf86728f3a0923e5547e7bdeed5a0`,
ROM SHA256 `0dd8554384b53e618140f8c61590fc7e6a7ff0888f296ece034a95f357b34fdd`,
harness SHA256 `1de971a45ff5ab0cff27ba111ba6d40d6a92bb5ef97b11916de0685c0b34adbe`.
Native PNGs remain unedited 240×160 frames. GIFs are diagnostic encodings;
stepped navigation can play slowly, so input/frame traces establish timing.

The final workspace proof is
`/workspace/setup/regional-integration/mechanisms-live-c4/manifest.json`, with
`main`, `fields`, `lily`, `lava` and `cream` report groups. The published
[main report](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/regional-handoff-review/validation/mechanisms/report.json),
[field report](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/regional-handoff-review/validation/mechanisms-fields/report.json)
and [Cream report](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/regional-handoff-review/validation/mechanisms-cream/report.json)
contain the corresponding traces. The manifest lists 111 raw native media
files, including positive-health replacements for the invalidated diagnostic
run. Gilt is explicitly decreased to 0 before isolated cache accounting; no
player HP or completion/fusion/claim flags are assigned.
