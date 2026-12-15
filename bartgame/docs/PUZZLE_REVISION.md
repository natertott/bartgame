# Puzzle chambers and compact regions

The puzzle pass addresses three reported problems. Rooms need a readable
goal and tool requirements, interactions should make visible contact, and
dialogue must wait for the player. The Forest and Curdled Cream now generate
sixteen field rooms each. The Cream retains two terraces per room and
multiroom descents. Local block boards keep their own dimensions.

## How a room communicates

A lectern at the entry gives the Forest mystery objective and repeats it
with A. Shaped devices, inlaid floor edges and enclosed approaches point to
the puzzle or to its reward. Sealed doors show ironwork. An open shutter
shows a walkable threshold. The play surface leaves room for walking
approaches, carries, rolls and combat.

| Room or task | Intended reading and resolution |
| --- | --- |
| Locked Forest chest and marked jar | The chest has a visible lock and floor latch. The jar with the gold seal reveals a chest when lifted or broken. Ordinary jars cannot reveal it. |
| Forest plates, censers and boulders | Step onto the raised brass plates, apply flame to the dark censers, or lift the stones with R after finding the Root Gauntlet. Floor lights show progress. |
| Forest encounters and spring | Read the wave, survival or captain objective before play. Actual opponents and a finite clear condition open the combat exits. Stand in the spring to heal. Speak to the keeper for the price of a heart piece. |
| Cream Four Seals, Three Wicks and Turned Guard | Read the shape sequence, clear the complete waves, or bait and punish the guard's recovery. Each opens a physical shutter. Claim the tool from the chest. The south stairs allow retreat and a won chest persists. |
| Regional device courses | Read tool and action at the entry or return to the clue. Distinct native sprites indicate pressure, ring targets, arrow eyes, light receivers and keys. The full-width threshold blocks a walk around the active device. The return stays accessible. |
| Regional memory, plate and block chambers | Learn the flashing plate sequence, see the actual recalled plate, and reset after a mistake. Plate variants explain latch, adjacent-toggling or ordered behavior. The two board types explain the push input, goal and reset. |
| Regional waves, cleanup and transport | Clear every spawned foe in a finite wave. Flame stays on the object that reacted and suction pulls silk with a small gust. Read the ferry, bridge, climb or other traverse requirements at the physical course. |
| Forest and regional NPCs | Hunt, relic, gardener, pot, scavenging, stealth, carry, courier and block tasks state their objective on acceptance and can repeat it. A physically faced Forest NPC takes priority over a nearby annex entry. |
| Four Seals expedition | Claim the actual trial gifts before the fourth seal. The compact generation retains a reachable guardian option for either region's trial route. A completed contract culminates in physically collecting the Earth Element. |

The bottom step of a Forest mystery is a deliberate Down exit. A knockback
impulse cannot end the attempt. A grounded step gives a plate a click and
flash. Lighting a fixture briefly shows flame at that fixture. Refinements
reuse the regional material palettes and preserve the existing native
glitter cadence.

Dialogue accepts a fresh press to reveal a page, then a separate press to
continue. The top edge says Reveal, Next or Close. Holding buttons while
talking or alternating them before a completed page's advance prompt does
not skip its text.

## Saves

Continuing a previous 5×5 expedition rebuilds both maps from the same seed.
Inventory, already earned mandatory trial rewards, cards and persistent
profile records carry forward. The old geography, opened gates, room flags
and pending local tasks are regenerated for the smaller maps. New compact
checkpoints retain their own visited rooms and local state. The serialized
record keeps the old capacity and offsets to identify and read earlier
versions.

The host gate and pacing checks, physical route audits and native mGBA
probes use deterministic seeds. Route probes may stage approach positions
or load an encounter template. The game still handles the tool input,
collision, progress and reward claims. Captures are native 240×160 emulator
frames. The graph certificates cover generated connections and supports,
while native checks cover the selected rooms and implemented interactions.

## Verified cartridge

The cartridge built from `7206d516` reproduced byte for byte in an
independent build. Its SHA-256 is
`ecf5f8bf8305ef631a6a5126f15e96b029fc5508ed5c7d1f57f6d89a39099ce9`.

| Check | Result |
| --- | --- |
| Forest | 33/33 mystery checks, 54/54 required-trial and reward checks, 14/14 classic NPC checks and 21/21 on the route through the Heart and Grail. The Forest atlas scanned all 16 cells, clamped at the outer edges, and entered and exited zoom through ordinary controls. |
| Curdled Cream | 81/81 integrated route checks with the wall and Cape probes. The complete ascent used the new trials, climbed and dropped on the intended routes, and finished the summit fight. Separate compact-atlas, three-row drop and migrated-save captures also passed. |
| Regional puzzles | 131/131 across all twelve authored mechanism patterns, active hints, ordinary doors and returns. Tested both trial regions through the four-seal contract and the physical Earth Element pickup. The guard control denied the fourth objective before actual trial wins. A second Earth replay at seed 13 ended in combat after three seals. |
| Memory, quests and cards | A wrong Recall plate left the reward locked, and the learned sequence unlocked it. Courier, carry re-entry, the regional block puzzle, and the overlapping giver and door passed. The 67-check collection suite and 13-check Rind bridge replay passed. |
| Dialogue and interaction | 23/23 native dialogue checks, including held and alternating buttons, shop refusal, the mystery lectern and the overlapping Hermit approach. 18/18 pressure, gate, flame, silk and key feedback checks and 27/27 field mechanism checks. |
| Generation and legacy data | The Forest host generator passed 19,999 seeds, plus 5,000 for each pacing profile. The Cream graph passed 100,000 seeds. The template suites passed 38,474 event, mechanism and mobility checks. Repeatable mGBA saves exercised both old and new checkpoints. |

Puzzle layouts rotate across seeds. Optional field stamps are drawn and marked
only when their complete footprint fits the generated room. The native
verification used mGBA 0.10.5 and the real GBA build. Source art, host geometry
and emulator results serve different checks.
