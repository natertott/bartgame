# Chambers and encounters

## Reading a room

The Forest includes cool stone grottos, warm hollow trunks and thickets
with flowering roots. Curdled Cream uses violet stone and blue crystals.
The south stairs and their paired lamps mark the way back. Lecterns carry
the task. A water lily marks the healing pool. The four matching brass
rings link the Learn and Recall rooms.

- In Echo Roots, push the two statues onto the outer plates, then stand
  on the middle plate. Use R at the jar to change size.
- In Three Vaults, strike the marked lever with your sword to open the vault.
- In Lever Crypt, hit the side switches with your sword and pull the heavy
  levers with R and the Root Gauntlet.
- In Twin Locks, press A at both stands in either order, then open the chest.
  Progress stays with the room when you leave.

The Confessor draws back before a cut. Sidestep across its line of attack.
The Heart locks its aim for 24 updates before lunging. Move across its path
and attack during recovery. Its final hit clears remaining attackers and
saves the pending Grail. The [mountain guide](curdled-cream/ART_ROOM.md)
covers the third trial and summit. The [run guide](RUN_LIFECYCLE.md)
explains how Continue works.

## How the art fits the game

- `art/reboot_chambers.py` generates indexed 16×16 metatiles that share
  hardware patterns across four 16-color banks. The default mystery set
  uses 768 of 1,024 hardware tiles and all 12 world palette slots.
- `src/chambers.c` chooses pictures at map drawing time. The renderer
  retains the logical tiles used by puzzles, saves and collision. Special
  surfaces such as conveyors, water, pressure plates and ice keep their own
  pictures. Machine inlays follow the real positions after mirroring.
- `src/myst.c` and `src/handoff_events.c` choose the material and room
  arrangement. `src/handoff_objects.c` supplies the machinery locations.
  The small Forest chambers use a centered view with masonry beyond
  the playfield. Bloom can pass in front of the lectern.
- The fixtures, puzzle states and props live in `art/mystery_puzzles.py`,
  `art/cream_trial_art.py`, `art/handoff_events.py`, `art/handoff_items.py`
  and `art/handoff_objects.py`.

## Native checks

Build the default ROM with `make`. The Python tests use mGBA bindings and
Pillow. Run from the game folder with fresh temporary output directories.

```sh
out=$(mktemp -d)
python3 tools/interior_review.py --all --out "$out/rooms"
python3 tools/item_interactions_native.py
python3 tools/gold_chest_native.py --out "$out/gold"
python3 tools/tiny_bloom_native.py --out "$out/tiny"
python3 tools/save_probe.py
SNAPDIR="$out" python3 tools/myst_probe.py
SNAPDIR="$out" python3 tools/critical_path.py --boss --seed 0xb4a7
make verify-world
```

To compare two builds, capture the first with the same review script and
pass `--baseline /absolute/path/to/first/report.json` when capturing the
second. The review covers ten Forest layouts, three Cream trials, 18 event
layouts, three traversal layouts and twelve mechanism layouts. It checks
terrain, collision masks and room sizes at entry and near each objective.
Visual comparisons still need a person to inspect the frames.

For a build from a committed source revision, prepare a matching bundle
for tests that read the ARM data layout from Git. These tests also use
the ARM cross compiler and pyelftools.

```sh
bundle="$out/bundle"
mkdir -p "$bundle"
cp bartgame.gba build/bartgame.elf build/bartgame.map build/gen/assets.h "$bundle/"
git rev-parse HEAD > "$bundle/source-commit.txt"
python3 tools/victory_save_review.py --bundle "$bundle" --out "$out/save"
python3 tools/forest_duels_native.py --bundle "$bundle" --out "$out/duels"
python3 tools/combat_contacts_native.py --bundle "$bundle" --out "$out/contacts"
python3 tools/cream_runtime_review.py --bundle "$bundle" --out "$out/cream" --wall-mechanics
python3 tools/regional_journey_review.py --bundle "$bundle" --out "$out/earth" --suite chain
python3 tools/regional_mechanisms_native.py --bundle "$bundle" --out "$out/mechanisms"
```

These checks use isolated emulator sessions. Depending on the scenario,
they set seeds, room entries, equipment, health or starting positions.
The individual scripts describe their fixtures. They exercise specific
interactions and routes. They do not cover every generated room or test
a physical cartridge.
