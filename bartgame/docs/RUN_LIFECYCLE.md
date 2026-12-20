# Run completion and Continue

At the Drain Trophy Case, open the index with A. Press Start and select
**Save expedition** to save an unfinished run. Death, a change to the run
settings, and defeating the Heart also save progress. Continue wakes
Bloom in the Drain with the saved world and gear.

With an expedition saved, selecting **New Game** opens a confirmation with
**Cancel** selected. B also cancels. Starting a replacement leaves the
previous checkpoint in place until the new expedition saves or wins.

## The Heart and the Grail

The final hit marks the goal cleared and saves the pending Grail before
the death animation starts. If Bloom leaves the clearing during the animation,
the next visit places the Grail at the center. A death or settings change
before pickup saves that pending state. Continue reminds the player where
to collect the prize.

Only collecting the Grail awards this victory. The summit and Guardian's Pact
remain separate routes. All three endings record the result and retire the
checkpoint before the victory screen. The next warm or cold title offers
New Game and Options. Victories preserve statistics on the results screen,
the independent discovery journal, the trophy profile and appearance settings.

## Compatibility and recovery

The base layout and checksum are unchanged. Versions 1 and 2 migrate the
earlier 5×5 map into the current 4×4 layout using the saved seed and earned
milestones. Version 3 stores an ordinary compact map. An older checkpoint
with a cleared goal is still treated as retired. Version 4 explicitly marks
a pending Grail and requires a cleared goal. Only the goal cell counts.
The reader bounds-checks the saved entry and goal before accessing cells.

The primary base occupies SRAM at `0x0000` with a second copy at `0x1000`.
Both extended inventory and region records, at `0x4000` and `0x5000`, carry
the base checksum. A save stages the next extension in the inactive slot,
publishes the inactive base and then its twin, and finally mirrors the
extension. Each write publishes its signature last. Until the new record
is complete, the existing checkpoint retains a matching extension. Winning
invalidates both base headers and both extension headers.

If the primary base fails validation, Continue accepts the backup only
with a matching extension and region seed. If one extension is damaged the
other can restore all the gear. When only the primary base survives, its
core world and inventory can still be loaded, but damaged optional data
must be rebuilt. Continue warns the player about recovery. Rebuilding the
optional state preserves the saved run count.

## Regression checks

- `tools/victory_save_review.py` runs the real sword fight and Grail pickup
  in mGBA. It exercises room re-entry, pending saves after death and at
  the Trophy Case, cold Continue, victory retirement, replacement confirmation,
  compact and legacy save admission, and simulated interrupted writes.
  The test uses a prepared player position, protection, healing, a room
  transition and isolated emulator saves.
- `tools/save_probe.py` checks migration against a separately generated
  compact map and tests unclaimed trial rewards, pocket flags and corruption.
- `tools/run_extension_host_review.py` checks serialization, validation,
  interrupted publication and profile isolation using private host memory.

The interrupted-write tests use synthetic byte sequences. They do not
measure power failures on a physical cartridge.
