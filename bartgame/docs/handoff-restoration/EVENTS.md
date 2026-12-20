# Regional handoff events, quests and run flow

The restored vocabulary now belongs to generated Blighted Forest and Curdled
Cream rooms. The normal Drain no longer sends the player to a challenge
selection annex. `AREA_HANDOFF` remains an internal interior runtime and retains
old numeric IDs for save compatibility; it is not a new region in the run.
The approved Forest trials, original Heart win, Cream traversal graph and
summit win remain independent, available routes.

This implements the placement rule in original handoff chapter 06: events are
node decorations in generated regions, quests have regional givers, and the
next chain objective is dealt against current traversal facts. The earlier
Annex was an invented access hub, not that integration. Its old mechanical
proofs remain historical evidence; they are not relabelled as regional tests.

## Ordinary run loop

A new run starts with Sword, Bark Shield and Drain Cap. The first room
has no extra gift rounds. Continue retains earned gear and honors a pending
reward from an older paid stay. A retired inn reward pays 50 gilt.
The Drain houses the Billious Peddler, the Wizard, and the Trophy
Case. Run options open from the case. Regional NPCs exchange cards.
Twin Locks uses two physical switches in a single chamber.

## Guardian's Pact

The Guardian's Pact gives Bloom a third way to win, alongside the Heart
and summit routes. Ask the Wizard in the Drain for the current task and
look for its marker on the regional atlas. Each step records progress
directly in the expedition save.

1. Solve a reachable chamber. A memory puzzle requires a learned sequence
   and a tool puzzle requires the relevant equipment.
2. Complete an accepted regional quest or clear a field wave. If a room
   or quest is unavailable, the game can offer a wave or a cache instead.
3. Open the marked gift cache. The game picks a reachable anchor outside
   the card gates. Finding the same item in another room leaves the objective
   active.
4. Win all three Forest trials and claim their gifts, or earn the three Cream
   trial rewards. Defeat the marked guardian, then press A at the chest to
   finish the expedition and earn 200 points. You can leave and return
   before opening the chest.

The game checks both regions when picking each target. The Forest spine
and Cream each have a guardian encounter outside the card gates. A late
elite can stand in for the boss, followed by an earlier miniboss if necessary.
A previously defeated guardian can return for a new challenge. Difficulty
restrictions stay unavailable while they would strand an active Cream task
or courier delivery.

Old saves keep the same progress. An unclaimed final Earth Element becomes
the guardian's closed chest. The pact awards no elemental items or sword.

## Generated event sites

`regional_content.c` assigns up to 28 optional interior nodes across the two
4×4 regions. Original entrances, boss rooms, required trials and exit corridors
are retained. Actual dry geometry supplies the entry and its approach. A room
with sufficient off-path space uses the existing cave, hollow or thicket
threshold; constrained rooms use the native small hatch. Both draw and entry
consume the same recorded anchor and actual component. Blue-fusion pockets and
paired pockets visibly remain closed until their fact is earned.

The event vocabulary includes item caches, minibosses, traders, quota waves,
hidden pots, fairy wells, a separated Learn/Recall memory pair, three switch
variants, certified template/maze boards, timed censers, Gust/flame cleanup,
survival, guardians and Twin Locks. Twelve coherent mechanism interiors and
three traversal interiors are dealt as real regional nodes. Small physical
mechanisms and traversals can also decorate ordinary fields. These are
purposeful local routes/rewards, not a menu of demonstration stations.

Portal trials occur in approximately one run in three. Their actual three-wave
clear wakes a distinct paired pocket. The blue-fusion pocket remains a separate
feature and cannot be entered by the portal as an alternate fusion bypass.
Pocket exits return through the captured regional origin; escape tools are
supplied before entry when required. All normal scene exits remain available.

Forest chambers reuse the resident cave/hollow/thicket material families based
on their room seed. Cream chambers use the shared gray stone cave vocabulary.
Existing pixels are not repainted. Added field props stream only the small
native frames they need, rather than loading the entire Annex prop atlas into
every outdoor room.

## Regional endless waves

Each region has a generated field wave site. It activates and refills only
while Bloom occupies that site's verified dry component. Spawn sampling tests
actual feet clearance, existing actors, reserved landmarks and distance from
Bloom. Initial component enemies, new casts and their descendants are tracked;
enemies on another Cream terrace do not become an impossible quota.

The next wave increases its quota and composition difficulty, with bounded
actor/art costs and the source role archetypes. Replacements arrive while fewer
than three wave foes remain. After the quota and live members are both cleared,
a pause allows ordinary clearing rewards and traversal before the next wave.
The first regional clear has a one-time eligible reward; later waves cannot
farm that first-clear gift. Wave five grants the special Fleet food once.
Leaving preserves the region's wave/quota; returning resumes it. Spawn admission retries other cast members and then a bounded eligible source pool when another terrace changes a family or actor budget. All attempts retain the original verified component, feet clearance, landmark reservations and safe distance. Region-wave
facts use sites 132/133, separate from the 50 field scene identities.

## Seven regional quest forms

One giver and one of seven forms are selected per run; the form varies across
seeds. The physical giver, task objects, safe points and receiver belong to the
loaded ordinary room. Quests persist across room changes, and timed stakes stay
latched at acceptance. A pending courier has a distinct reserved receiver at
the other region's arrival, with a recorded map position, not at Bloom's feet.

| Quest | Field behavior |
| --- | --- |
| Pot | Search the seeded marked pots with the sword or interaction; opened pots and chosen prize persist for the active quest. |
| Hunt | Defeat 7–13 real foes within 30 seconds, with bounded current-component refills. |
| Scavenger | Catch a moving glint on a dry path, cut its cover, or fire a Spatula shot at the glint to flip the soil. Without a suitable surface or tool, the quest switches to an available method. |
| Stealth | Reach the far seal within 40 seconds while avoiding rotating, wall-occluded sight cones. The giver's immediate space is safe for acceptance. |
| Carry | Lift the sound pot, survive two real mixed ambushes, and deliver it to the physical receiver. A thrown pot lands recoverably; room travel cannot leave an invisible carried-object lock. The remaining ambush quota persists across exits and refills on return; leaving cannot bypass either fight. |
| Courier | Carry a parcel between Forest and Cream, retaining it through ordinary borders, caves, the Drain and the other area's ladder. |
| Blocks | Solve an actual source-certified 5×5 maze board on a prepared 7×7 field footprint. Direction restrictions, no pulling, grounded movement and Select reset use the actual puzzle rules. |

The giver announces the stake before an attempt. Failure never adds a curse.

| Difficulty | Cost of failure |
| --- | --- |
| 0–3 | None |
| 4–7 | Up to 50 gilt |
| 8–11 | Up to 100 gilt and half of current health if above one heart |
| 12 and up | Up to 200 gilt, the same health penalty and one eligible food blessing if available |

Completion and prize credit happen in the same update. This covers all
seven field quests, first wave clears and mechanism prizes, including
the Rind Collector's island. The receipt can wait for other dialogue to
close. Bloom keeps the item on a room change or a saved Continue even
if the player never walks to the local cache. A failed attempt can be
retried at its giver.

## One-time purchases and caches

The Stranger charges ten gilt for one Heart Piece. Completing this event
still awards its card and advances a matching pact task, with no chest under
the NPC. Loading an older paid room discards its stray pending chest.
Vault guards use the live enemy count. Defeating one leaves both saved
side-cache flags and opened doors intact.

Run `python3 tools/reward_integrity_native.py --bundle BUNDLE --out OUTPUT`
to replay the marked pots (seed 13), bridge (seed 4), Stranger and vault
(seed 0x04E5367B). The mGBA tests cover both orders of side-cache payment,
room revisits, a legacy Stranger flag and cold Continue after field awards.

Talk to the giver again to review the active objective. The hunt reports the
remaining foes and time, the scavenger names the current search method, and
the courier names the destination room using the same coordinates as its map.
Carry instructions give the lift and throw controls, identify both ambushes,
and explain that the receiver waits for the pot. The Forest Hermit, Nun and
Gardener also report the remaining opponents, target relic room or cold
censers when asked.

## Trading cards, Twin Locks and regional rewards

The Moss Archivist unlocks a one-time field cache. The Brook Locksmith
opens the generated secret pocket. The Rind Collector releases a golden
foe and raises a bridge when the region has room for an island.
Each trade spends one copy of the requested card.

In **Twin Locks**, press A at the two brass stands in either order. Each
unlocks half the wall and changes its icon. The second reveals a chest
at tile (16, 11) between them. Open it with A. The save field `gold_fused`
preserves each switch and accepts partially solved rooms from older saves.
A completed room still offers any unclaimed chest. The old gold pieces
no longer appear in rewards or the inventory.

Field prizes, interiors and shops draw from a shared reward pool with
common, uncommon and rare tiers. Prerequisite checks use current ownership
and capacity. Fresh Milk, Red Potion, mineral water and bottled fairies
require an empty vessel. Milk provides two servings. Dig Butterfly and
Quick Flip become eligible once Bloom has the Spatula.

[Retired items](../items/PLAYER_ITEM_CATALOG.md#retired-records) stay out
of the reward pool. Continue replaces withdrawn shop stock and clears old
charm, curse and luck effects. A pending pact with a retired prize keeps
the same step and target while the game selects a valid replacement.
If an old scavenger quest calls for the retired mitts, Bloom can flip
the soil with a Spatula or follow a moving glint when he has no Spatula.

## State and integration contracts

`HandoffState` remains 1,240 bytes; its published layout is not changed.
The extension-save owner appends actual discovered regional anchors in EX3
and migrates genuine published EX2 records. Old owned items, Elements, profile
facts and discoveries survive migration. An old Annex-only active quest is
retired without a failure penalty, and an old optional contract becomes a
real regional chain rather than counting Annex progress as world objectives.

- Sites 0–31 retain old internal scene IDs; normal menus do not select them.
- Fields 32–81 reserve 25 save slots per region, with 16 active cells each.
- Interiors 82–127 reserve 23 slots per region, with up to 14 active chambers each.
- Old contract sites 128–131 are retained compatibility vocabulary.
- Sites 132/133 store the two regions' endless-wave state and first clear.
- Sites 160–162 remain the three separate Cream trials.

Field `completed` bits represent quest completion; field `won` bits record
local wave clears. Field `remaining` bits 15/14/13 store mechanism, fusion or
traversal prizes according to exclusive room roles. Interior mechanism low
bits retain their own optional-cache claims. No field flag can satisfy the
three original Forest trial facts.

`handoff_open_run_options`, `handoff_claim_inn_reward`,
`handoff_chain_location` and `handoff_chain_text` provide real game/UI entry
points. `handoff_suspend_region` clears transient draw/collision/movement
ownership during multi-room falls without erasing progress. Every enemy spawn
and child spawn calls `handoff_track_enemy`; kill accounting occurs before
retirement. The regional context binds both area and room, so an old door or
mechanism cannot affect generation of the next room.

## Qualification

`tools/handoff_events_host.py` executes the actual C module. Its
checks include 1,528 certified boards, 2,000 corrupt-board rejections,
1,000 starts with no gifts, 10,000 reward draws, source-exact effects and stakes, and real-chain admission
with explicit admitted-graph/engine spies. Negative controls cover undiscovered
or fusion-locked item caches, unreachable targets, required regional trials,
old-contract migration, one reachability batch per retarget, entitlement
stranding controls and victory only after a chest claim. The suite checks the
early guardian fallback after trial completion and confirms that a missing
trial gift still blocks it. It also exercises the Hunt progress text and the
courier's Cream map label. This is host logic evidence.

`tools/regional_pairs_native.py` tests the Moss Archivist and Brook
Locksmith card gates, Twin Locks, Learn and Recall, the three-wave portal
and its paired pocket, and the field-wave first reward with a second-clear
negative control. It compiles private observations from the frozen source
and runs mGBA with a private ROM and SRAM copy. Its reports list navigation,
sword upgrades, Cream traversal gear for the portal and trading prerequisites as fixtures. Separate suites cover
the Rind Collector, regional mechanisms and the complete Guardian's Pact.
`tools/gold_chest_native.py` tests both switch orders, revisits and migration.

## Historical tests before the card and inventory updates

The earlier suites in `evidence/` have their own source and ROM hashes.
Their records below refer to retired gold pieces and colored halves.

The final paired-event suite passed **46 of 46 checks** on source
`51880a55e6ecf86728f3a0923e5547e7bdeed5a0`, ROM SHA-256
`0dd8554384b53e618140f8c61590fc7e6a7ff0888f296ece034a95f357b34fdd`:

| Native case | Checks | Actual behavior and negative controls |
| --- | --- | --- |
| Green, blue and gold fusion | 20 | An absent half refuses fusion; matching colored halves are consumed at real NPCs. Green grants 100 gilt once across a revisit. Blue changes its actual closed door frame, admits the proper pocket and returns to the original room. Gold Flow and statue halves open their own physical barriers, unlock the final cache and retain their opened state on return. |
| Learn and Recall | 10 | Unlearned input refuses completion. The real timed Learn animation displays the stored sequence; a wrong Recall plate fails, the correct plate sequence completes, and completion persists on revisit. |
| Portal and paired pocket | 10 | The separate pocket door stays closed before the trial. The portal refuses premature entry, three waves die through actual sword combat, and the earned portal enters the nonblue pocket. A nested exit returns to the portal's original regional room; the pocket's ordinary door then remains open. |
| Regional endless waves | 6 | A real first field clear grants a unique golden half. A second genuine clear after a room reload escalates the wave without duplicating that half or an anchored pickup. |

The fusion, memory and field-wave cases use seed `0xb4a7`; the optional portal
case uses seed `1`. Reports include the exact committed ABI, ROM and harness
hashes, all inputs, all fixture declarations and native screenshots. The memory
report also includes an actual timed display GIF. These are isolated mechanic
proofs with supplied tools/halves and navigation, rather than proofs of natural
item acquisition, an unassisted full run, or exhaustive procedural coverage.
The separate journey suite qualifies genuine regional trials and the full
four-seal route without inventory or outcome fixtures.


The production enemy-admission regression passes 14 checks for intact and
released Acro stacks, per-family limits, the 26-unit global cost budget and
28-actor ceiling. Six living Acro members cost six units throughout their
stack/release lifecycle; releasing their visual formation no longer inflates
the same six bodies to 36 units and starves another terrace's quest. New-stack
admission still reserves six units. The unchanged regression fails against the
previous frozen implementation, establishing the negative control. This fixes
budget accounting without changing their AI, damage, art or animation timing.
The separate native quest journey passes six checks for the previously
stalled Cream Hunt at seed 51, including actual kills, refills and completion.
Its read-only diagnostic observes live replacement targets at 5/7 kills and
11 active budget units, versus the previous inflated 39-unit rejection.
