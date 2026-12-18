# How Bloom earns the next reward

[Quests](#quests) · [Items](#items) · [Mystery rooms](#mystery-rooms) · [NPCs and services](#npcs-and-services)

This review covers 246 records including rules, services and retired records.
The codes match the illustrated guide and CSV. The counts refer to entries,
so two services offered by one trader have separate codes. The 156 item
records include 127 current journal items, 12 for older profiles, 16 cards
and the Fleet award. See the [item catalog](../../bartgame/docs/items/PLAYER_ITEM_CATALOG.md)
for the underlying inventory data.

**First priority** was preserving earned rewards through a room transition.
**First art change** made cold censers recognizable and showed which
ones remained. The follow-up also shows the contents of bottles and the
consequences of a prize before it inflicts a curse.

The initial changes covered starting gear and personal bombs.
The censer study below informed the new in-game art.

## Latest build

The [follow-up report](UPDATE.md) covers the fixes, release screenshots,
item decision list and regression checks. The observations and index below
describe the original playtest before those changes.

## Playtest findings


### What Bloom starts with

Bloom steps into the Drain with the sword on B, the shield on L and the Drain Cap in the Pack. A is free. The three gift menus and their grants are gone.

**First steps**

On three fresh seeds, I closed the directions, waited 180 frames and walked. Bloom had 24 HP, zero gilt, no ammo and no bonus gear, skills or upgrades. Three previous-build checkpoints kept their gear on Continue.

**Bombs now reach four tiles**

Impact and remote Blightseeds reach 64 pixels at 120 game updates, twice the previous range and charge time. Tapping still drops one. At 30 updates the throw travels 24 pixels. At 60 it travels 32. Solid walls still stop the flight.

**What to teach next**

Bloom takes no damage or knockback from either personal blast. A hostile Bomb Peahat still dealt 4 HP. Consider a glint at two tiles and a distinct pulse at four. At present, the same held sprite covers the whole charge. Instant R throws for carried objects have no charge and keep their existing range.

_src/game.c · src/handoff_events.c · src/bomb_throw.c · src/objects.c  /  Prepared bomb loadouts, four directions and a wall test_

### Which lights are mine?

At GBA scale, the brightest flames tell the player to look at the walls. The actual targets are small, low-contrast bowls on the floor. The clue asks players to recognize an object they may never have seen.

**The Gardener and the Forest shrine**

Light four bowls outdoors, then speak to the Blind Gardener for a key. Inside the shrine, three bowls reveal a chest. Face the bowl and use the Grail Lamp. The Fire Rod also worked in both types of puzzle room.

Outdoor target near Bloom | Three targets and six wall lamps | Three flames reveal the chest
--- | --- | ---
![Outdoor target near Bloom](quests-forest-cold-12-10.png) | ![Three targets and six wall lamps](qa-rooms-forest-torches-focus.png) | ![Three flames reveal the chest](rooms-test-forest-torches-lamp-complete.png)

**A different object for the same verb**

In the regional room, none of the three pedestals is visible at entry. At most two fit on screen together. After a win, re-entering restores cold pedestals while keeping the completion flag. Relighting them after collection yields nothing.

Entrance · no target visible | A lit and an unlit pedestal | After the prize · cold again
--- | --- | ---
![Entrance · no target visible](qa-rooms-event-torches-entry.png) | ![A lit and an unlit pedestal](rooms-extra-torches-half.png) | ![After the prize · cold again](rooms-extra-torches-claimed-return.png)

**First fix**

Use a distinctive rim and a hollow spark for every unlit objective. Fill the spark with a large flame on success. Put the same symbol beside the instruction and count each ignition. Keep completed targets visibly lit. For the Gardener, preserve the four lit states through a door transition until the key is claimed.

_Forest quest seed 0x28C · Shrine and regional seed 0x04E5367B · src/myst.c · src/react.c · src/handoff_events.c_

### A shared sign for fire

I tested this artwork in a separate GBA build. Its high rim and hollow spark distinguish the unlit target from a post or a wall light. The examples below are real emulator frames. The playable download keeps the current art for review.

**Forest shrine**

The same interaction tile now reads as a small vessel with two raised handles. Filling the spark changes the silhouette, so the state change survives the limited color contrast of the stone palette.

Current · Forest shrine | Study · waiting for a flame | Study · all three lit
--- | --- | ---
![Current · Forest shrine](qa-rooms-forest-torches-focus.png) | ![Study · waiting for a flame](trial-views-forest-torches-focus.png) | ![Study · all three lit](trial-forest-torches-lamp-complete.png)

**Regional room**

The same outline uses the regional gold palette. The third pedestal is still outside the camera. Art alone cannot solve that. A short view of the targets at entry and a persistent three-flame counter would teach the room faster.

Current · regional room | Study · waiting for a flame | Study · left lit, right unlit
--- | --- | ---
![Current · regional room](rooms-extra-torches-unlit.png) | ![Study · waiting for a flame](trial-event-torches-off.png) | ![Study · left lit, right unlit](trial-event-torches-lamp-one.png)

**Keep the vault lamp distinct**

In the Vaults, fire lights the goblet temporarily and makes it passable. The light switch also responds. Neither opened the center door. Applying fire directly to the door worked. Either wire a visible connection from the switch to the door, or mark the door itself and give the decorative fixture a different shape.

_Isolated visual study · Same room seeds, terrain and collision · Vaults site 114 · src/handoff_objects.c_

### A completed quest can pay nothing

Two successful actions mark a reward as claimed while it still lies on the floor. Leaving the area between those events can permanently erase the prize. These are the first fixes I would make.

**Marked pots · seed 13, Forest cell 7**

Complete the quest. The game adds 20 score and spawns a Fleet Croissant. Take the local door before touching it, then come back. The task remains complete, the pickup is gone and the inventory bit is clear. Collecting it immediately in the control run worked.

Task accepted | Prize on the ground | Same field after using the door
--- | --- | ---
![Task accepted](quests-test13-quest-accepted.png) | ![Prize on the ground](quests-test13-loot.png) | ![Same field after using the door](quests-test13-loot-after-door.png)

**Rind Collector · seed 4, Cream cell 11**

After 15 defeats, trade a Blight Heart card and cross the bridge. The Sword Beam reward materialized 160 pixels east of the switch. Enter the nearby censer room and walk back out. Crossing again produced no reward. Bloom still lacked Sword Beam.

The card exchange | Crossing activates the cache | Return after the local doorway
--- | --- | ---
![The card exchange](npc-final-door2-trader-3-request.png) | ![Crossing activates the cache](npc-final-door2-red-island-reward.png) | ![Return after the local doorway](npc-final-door2-lost-empty.png)

**Acceptance test**

Keep the exact rolled item and its location pending in the save until pickup succeeds, or credit it directly and announce the name. Repeat both routes with an immediate exit, a death and a cold Continue. The same item must remain obtainable once, with no duplicate score, card or equipment.

_Confirmed in mGBA with seeded rooms and navigation fixtures · src/handoff_field.inc · field_reward and field_quest_win_

### Two ways to get paid twice

The vault cache and the regional Stranger each allow a second payment. They need different fixes. One mixes unrelated counters. The other hides a pending chest under an NPC.

**The Vaults · seed 0x04E5367B, Cream cell 7**

Open the middle side cache for 20 gilt. Defeat one guardian for 1 gilt, leave, return and reopen the door. The same cache takes the wallet to 41. The fight changes the saved cache flags from 2 to 1, making one box available again and falsely marking another as taken.

First claim · 20 gilt | One defeat · 21 gilt | Repeat claim · 41 gilt
--- | --- | ---
![First claim · 20 gilt](rooms-vault-cache-paid.png) | ![One defeat · 21 gilt](rooms-vault-kill.png) | ![Repeat claim · 41 gilt](rooms-vault-cache-paid-again.png)

**The Stranger · same seed, Cream cell 2**

Pay 10 gilt for a heart piece. The transaction also sets a pending chest at the Stranger’s position. A second press gives dialogue. Leave and return, then press A again. That last press awarded the Flow gold half in this test.

**Acceptance test**

Give mechanism rooms independent cache flags and combat counters. Open each side cache first, then kill either guardian and revisit. For the Stranger, use one explicit payment path. If a bonus is intended, show its chest separately and explain it before the purchase.

_Vaults site 114 · Stranger site 111 · src/handoff_events.c · handoff_on_enemy_killed, finish and HS_NPC · src/handoff_objects.c_

### Show what the player will use

Changing a bottle’s contents can leave every visible cue unchanged. A cache can also give a run-long curse without naming it. Both make the cost of a button press hard to predict.

**An “empty” vessel can consume a fairy**

I supplied four filled bottles and rotated the same four contents between slots. The Pack, Satchel, bottle detail and HUD remained visually identical. In one trial A spent Red Potion. In the other it spent a Fairy. A consumed potion could still appear in All possessions.

Four filled slots in the Pack | A full slot described as empty | After drinking a potion
--- | --- | ---
![Four filled slots in the Pack](items-review-loaded-0-pack.png) | ![A full slot described as empty](items-review-loaded-0-bottle.png) | ![After drinking a potion](items-review-red-potion-spent.png)

**An unnamed prize can be a curse**

In 72 prepared cache interactions across seeds 1–44, no item message appeared during the 92 frames observed after A. Physical door checks confirmed Blur Orb at seed 44 and Dull Edge at seed 29. Blur obscured the view. Dull Edge reduced outgoing damage by one.

**Acceptance test**

Draw the contents and remaining uses on each vessel, including its equipped HUD slot. Keep spent drinks in the journal only. Reveal the name, effect and duration of every reward. For a harmful effect, let the player decline before applying it. Verify the result while collecting a card on the same frame.

_Prepared bottle permutations and generated cache rooms · src/gear_menu.c · src/legacy_items.c · src/handoff_events.c_

### A clue can happen off screen

Players can satisfy the memory prerequisite without seeing a single flash. The watcher challenge has the opposite problem. Bloom can be caught outside the visible warning.

**Memory · Learn and Recall**

At the entrance to Learn, the plates are above the viewport. Standing still for 270 frames recorded the pattern with all four plates out of sight. Recall then accepts the answer. Start the demonstration only with the plates visible and offer an explicit replay at the lectern.

Learn · the entrance view | Learn · a visible flash | Recall · four similar targets
--- | --- | ---
![Learn · the entrance view](rooms-extra-learn-idle.png) | ![Learn · a visible flash](qa-rooms-event-learn-focus.png) | ![Recall · four similar targets](qa-rooms-event-recall-focus.png)

**Watcher stealth**

On seeds 3 and 10, a watcher detected Bloom 48 pixels ahead and 29 pixels to one side. The warning only draws a single file of tiles. The destination shares the warning symbol. Mark the full danger footprint, then give the safe goal its own silhouette.

**Two rules that contradict the instructions**

On seed 25, optional challenge mode allowed a Forest courier to assign a locked Cream destination. The parcel survived, and turning off the mode reopened the route. Check destination access before accepting. Separately, the wave counter starts at one, so Fleet arrived after four clears under a “Five field waves” message.

_Learn site 94, seed 0x04E5367B · Watchers in Forest and Cream · Courier seed 25 · Fleet seed 0xB4A7_

### The prompt should be a promise

The clearest sign of a trade is a card bubble. At the Peddler, that bubble often looks ready before Select works. Across the regions, different people share the same field sprite.

**The Peddler · distance from the counter**

Select succeeded at 25, 29 and 30 pixels. It failed at 31, 36, 45 and 52 pixels despite a fully open bubble. Use the same proximity test for the actionable prompt and for input. Use a smaller marker to attract attention farther away.

Full bubble at 31 pixels | Select at 31 · no response | Select at 30 · exchange opens
--- | --- | ---
![Full bubble at 31 pixels](npc-final-probe-trade-31.png) | ![Select at 31 · no response](npc-final-probe-trade-result-31.png) | ![Select at 30 · exchange opens](npc-final-probe-trade-result-30.png)

**A shared silhouette hides different jobs**

The Moss Archivist, Brook Locksmith and Rind Collector share one field figure with quest givers and recipients. Their portraits are much clearer once conversation starts. Give each role one readable feature, such as a book, a ring of keys or a collector’s pack.

**New-game shopping**

The player reaches the counter with no gilt. A full-health starter cannot benefit from healing, and the seeds require a bag. Keep the lean start. Show the bag prerequisite and point to the first trial on the offer itself. The shop and all four trade paths worked once their requirements were met.

_Measured at eight approach distances · Native trade portraits and inventory checks · src/card_traders.c · src/npc.c · src/handoff_field.inc_

## Scope

Assisted mGBA checks used seeds, prepared inventories, positioning,
room entry and discovery fixtures. A preview confirms the artwork,
while the evidence column distinguishes live interactions from source
review. The profile used to inspect all 139 visible item entries had
the journal unlocked. Room numbers are internal indices. References
point into the [game directory](../../bartgame). These tests did not
measure drop rates or cover every seed or physical hardware.

The retired colored-half fusion test fails against the current card
trade flow. All four active traders were checked separately with Select.
The gold chest also has a separate check.

After building with `make`, run `python3 tools/bomb_throw_native.py`
from the game directory to check throw distance, walls, personal safety
and hostile damage. Run `tools/regional_opening_review.py` and
`tools/journal_catalogue_native.py --all-items` with Python and the
native test bundle and output directories specified by `--bundle` and
`--out` to check the opening and capture the item pages.

## Quests

### Forest quests

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
Q01 **The Hermit Knight** | Talk to the knight in his glade. | Remove every enemy there and talk again. If already clear, the first conversation still starts the job. | A key and two ten-gilt drops beside the knight, plus a card. | Show the number of foes left during the hunt. Today the knight gives that count only when asked. | mGBA · 0x28C, weakened enemies and assisted positioning · `src/npc.c#474`
Q02 **The Weeping Nun** | Ask for the relic’s Forest coordinates. The quest marks the map. | Walk over the relic in its marked clearing and return to the Nun. She also accepts it if found first. | One heart of maximum health, a full heal and a card. | The coordinate clue works. A return marker on the giver would make the second trip easier. | mGBA · 0x28C, relic in cell 1, 24 → 32 maximum HP · `src/npc.c#503`
Q03 **The Blind Gardener** | Find the dark glade. The Gardener counts cold censers and points to the second Forest trial. | Earn the Grail Lamp, face each of four bowls at close range and use its equipped button. Talk to him before leaving. | A key and ten gilt beside him, plus a card. | The low bowls blend into the dark ground. All four relit bowls went cold when I left before speaking. Add a distinct pedestal, a nearby Lamp cue, a lit count and saved progress. | mGBA · 0x28C, lamp supplied, four lit, zero after re-entry, key paid on turn-in · `src/npc.c#533`

### Regional quests

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
Q04 **Marked pots** | Press A at the field giver. One of the marked pots hides the prize. | Search with A or slash the pots. Each searched pot disappears. | A prize at the cache or giver, plus score and a card. | The field pots are identical. Their task is a search. The sealed pot chambers instead teach players to look for a marked winner. Give the two jobs different cues. | mGBA · Forest 13 and Cream 14, including departure and revisit · `src/handoff_field.inc#275`
Q05 **Timed hunt** | Talking to the giver immediately accepts the job. | Defeat the requested 7–13 foes in this clearing within 1,800 gameplay updates. Up to four targets are maintained as the quota falls. | 20 score plus five per difficulty level, a card and a reward from the middle pool. | The remaining count and time are buried in dialogue. Stepping into another room does not stop the deadline. Add a small timer and quota while active. | mGBA · Forest 7 and Cream 51, 10 kills on seed 7 · `src/handoff_field.inc#286`
Q06 **Scavenger hunt** | Ask the field giver which clue to follow. | Touch the moving glint, cut the marked brush or use the Mole Mitts on marked soil within 2,700 updates. Without Mitts, that branch falls back to cutting or chasing. | 20 score plus five per difficulty level, a card and a reward from the middle pool. | The three tasks use a token, a leaf or a floor mark, but their instructions all refer to a glint. Match the noun and picture, and show the remaining time. | mGBA · Forest 15 cut and Cream 2 chase. Dig branch reviewed in source. · `src/handoff_field.inc#121`
Q07 **Watcher stealth** | The giver starts a 2,400-update timer. Up to three watchers turn every 120 updates. | Reach the gold seal without being seen. Solid walls block sight. Wait for a turn before crossing. | 20 score plus five per difficulty level, a card and a reward from the middle pool. | Gold marks represent both danger and the destination. Three straight warning tiles understate a 76-pixel widening cone. Bloom was caught 48 pixels ahead and 29 to the side while walking towards the warning. Draw the real cone in another color. | mGBA · Forest 10 and Cream 3, continuous walks after acceptance, separate off-axis capture probes · `src/handoff_events.c#1235`
Q08 **Two-ambush delivery** | Locate the pot and receiver. Press A by the pot to lift it. | Move away from the giver and approach the receiver to trigger two ambushes. Use R to throw the pot aside, clear the foes, lift again, then use A at the receiver. | 20 score plus five per difficulty level, a card and a reward from the middle pool. | The parcel, receiver and remaining waves need persistent markers. Re-entering restored the pot at its starting position and preserved the unfinished fight. | mGBA · Forest 4 and Cream 12, including premature delivery refusal and recovery · `src/handoff_field.inc#241`
Q09 **Cross-region courier** | The giver directs Bloom to the other region’s entrance and its messenger. | Return through the Drain and take the specified ladder. Stand beside the messenger and press A. The parcel survives a saved Continue. | 30 score, a card and a reward credited directly. | The sender, receiver and card traders share the same base sprite. Use a parcel badge that moves to the destination after acceptance. | mGBA · Forest 11 → Cream, Cream 1 → Forest, cold Continue both ways · `src/handoff_field.inc#233`
Q10 **Block maze in the field** | Find the lone regional block quest in a Forest clearing. It is excluded from Cream. | Face blocks and push with A. Follow the stripe direction. Select resets. Opening a path to the goal satisfies the check. | 20 score plus five per difficulty level, a card and a reward from the middle pool. | Fixed walls and horizontally sliding blocks use the same image. Give fixed pieces a stone border. The instructions say to reach the goal, but clearing a path already wins. | mGBA · Forest 6, engine solution followed through real pushes · `src/handoff_field.inc#98`

### Quest rules and edge cases

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
Q11 **Unclaimed field prizes** | Win a regional job other than the courier. | Look for the loose item at the field cache or giver before using an exit. Some rewards credit immediately. | 20 score plus five per difficulty level, a card and a reward from the middle pool. | On seed 13, the Fleet Croissant disappeared after entering and leaving the local door. The 20 points remained, but the giver would not repeat the job. Keep the prize pending or credit it immediately. | mGBA · seed 13, Forest cell 7, compared pickup and unclaimed door branches · `src/handoff_field.inc#92`
Q12 **Quest stakes** | Set difficulty in Run Options at the Trophy Case. The game sets the cost on acceptance. | Win before timeout, capture or death. At levels 0–3 failure is free. At 4–7 it costs up to 50 gilt. At 8–11 it costs up to 100 and halves HP above one heart. | Level 12 risks up to 200 gilt, the same HP penalty and loss of a beneficial food effect or a new curse. | The penalty appears after acceptance. Show cost and duration first and offer Decline. A timed hunt expired in the Drain with its original stake intact. | mGBA · seed 7, difficulty 4 → 12, 50 gilt charged once from collected funds, HP unchanged. Other tiers from source. · `src/handoff_events.c#68`
Q13 **Courier and restricted access** | Enable the optional challenge restriction at the Trophy Case on a new profile. | A Forest giver can still assign delivery to Cream while its ladder requires 500 score or one win. Disabling the restriction restores access. | Normal courier payout is deferred until delivery. | Seed 25 sent Bloom to a locked region. Check the destination before offering the job, including when restrictions were enabled before acceptance. | mGBA · seed 25, Forest cell 12, parcel active at refused ladder and after unlocking Cream · `src/game.c#371`

### Regional side objectives

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
Q14 **Escalating field waves** | Enter a regional wave clearing and stay on the active side of the terrain. | Clear each quota and all surviving foes. New waves start after 180 updates. Progress carries between visits. | A first-clear prize per region, event cards and the Fleet effect for brief room-entry protection. | Fleet was granted after four completed waves. The message says five. The counter starts at one and the award checks the next wave number. | mGBA · 0xB4A7, Forest cell 15, four clears of 4, 4, 6 and 5 enemies · `src/handoff_field.inc#366`
Q15 **Outdoor mechanisms** | Look for a compact arrangement with a target in an ordinary clearing. | Hold R and push the statue onto its plate, thaw the flower and clear the web, water the sprout, or flip the pot with Pacci. Step on the target when it unlocks. | One field reward and an event card. | Show which part still needs an action and which tool is missing. The interlock can otherwise look identical before and after partial completion. | mGBA · 0xB4A7, Forest cell 2, statue pushed and target claimed. Other variants from source. · `src/handoff_objects.c#281`
Q16 **Crossing caches** | Find the crossing’s start on a rail, bridge or high shelf. | Finish the cart ride, walk ramp to ramp or descend with the parachute. Use A at the landing seal. Walk underneath the bridge to qualify for a separate cache. | 100 gilt once for the main crossing and 20 for the bridge’s lower route. | Label upper and lower claims separately. Reaching the far side without the traversal condition leaves the seal closed. | mGBA · all three field crossing cases with movement and equipment fixtures · `src/handoff_mobility.c#315`

### Four regional seals

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
Q17 **First seal · Chamber** | The game assigns a reachable regional objective. Follow the Goal marker on the map. | Complete the selected chamber. On 0xB4A7 it was a Forest plate puzzle. A depleted selection can fall back to a wave or cache. | Fire Element and the next objective. | Show the task name and next destination on completion. A goal marker alone gives little guidance across regions. | mGBA · 0xB4A7, site 90 · `src/handoff_events.c#652`
Q18 **Second seal · Wave or job** | The next target can use an accepted, unfinished field quest. A wave is the usual fallback. | Complete the named local quest or clear the marked wave. The observed target was the lower terrace of Cream cell 11. | Water Element and the next objective. | Explain whether the first wave, the next wave or a previously accepted job advances the seal. | mGBA · 0xB4A7, wave branch. Job selection from source. · `src/handoff_events.c#662`
Q19 **Third seal · Cache** | Find the marked regional field cache. | Press A at its token. The game assigns a specific key reward to the objective. | The assigned item and Wind Element. The fourth seal can now check trial progress. | The token also marks moving scavenger targets and wave locations. Use a distinct cache sprite with a seal count. | mGBA · 0xB4A7, Forest cell 0, middle gold half · `src/handoff_field.inc#230`
Q20 **Fourth seal · Guardian** | Earn and claim all three Forest trial tools or all three Cream trial rewards. A mixed set does not open the final seal. | Defeat the designated chamber guardian. If necessary the game resets a cleared guardian site for this objective. | A physical Earth Element appears. The run continues until pickup. | A full trial set is required even if Bloom already holds the tools. Show which set still needs a claim. | mGBA · 0xB4A7, site 83, plus early refusal and saved Continue · `src/handoff_events.c#647`
Q21 **Earth Element ending** | After defeating the fourth guardian, find the Earth Element in the same chamber. | Move onto the pickup. The objective alone leaves the ending pending. | 200 bonus score, the Fourfold Sword grant and victory. The normal win bonus also applies. | The sword is awarded as the run ends, with no opportunity to try it. Show the assembled sword in the ending or make it usable earlier. | mGBA · 0xB4A7, pickup, victory and fresh cold restart · `src/handoff_events.c#1119`

### Retired routes

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
Q22 **Annex quest and contract desks** | The old service desks and their standalone quest rooms remain in source. | Current regional givers and the automatic seal route replace those menu entries. | The old desk variants have no separate reward path in a normal fresh run. | Do not direct players to the old Annex for quest selection, beds or a contract menu. Keep historical test coverage separate. | Source review · retired access path · `src/handoff_events.c#983`

## Items

### Pack and pickups

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
I01 **Sword** | New Game. Assigned to B. | Face a target and swing. | Cuts brush, deflects seeds and deals 2 base damage. | The Satchel calls the same tool Hopeful Sword. | mGBA · checked fresh Pack and Satchel · `src/journal.c#54`
I02 **Bark Shield** | New Game. Assigned to L. | Hold toward the threat. | Stops ordinary frontal hits and shots. | The Satchel and Pack use different shield art. | mGBA · checked fresh Pack and Satchel · `src/journal.c#55`
I03 **Drain Cap** | New Game. Starts unassigned. | Use Start to equip the cap and activate it away from the Drain. | Returns Bloom to the hub. | Missing from All possessions even when owned. Assign it from Pack. | mGBA · checked fresh Pack and Satchel · `src/journal.c#62`
I04 **Gilded Shield** | Earn the Mirror Shield. | Check the shield icon in Pack after the upgrade. | Gilded art marks the shield upgrade. Equip Mirror Shield for beam reflection. | Its title and art make the distinction between appearance and function hard to read. | Source review · `src/journal.c#56`
I05 **Blightseeds** | Forest seed trial or Four Seals in Cream. Also in the common pool. | Open the reward chest. Tap to drop or hold up to 120 updates and release. | A four-tile maximum throw. Impact opens cracks and deals 8 base damage to enemies. Bloom is safe from the blast. | Keep one visual cue for full charge. | mGBA · charge and reach tested · `src/journal.c#57`
I06 **Grail Lamp** | Forest flame trial, Three Wicks in Cream or a tier 1 reward. | Claim the chest, then face the web or stand close to an unlit censer and use the lamp. | Burns silk, clears thorns and lights censers. | The decorative lamps can look more important than the target. | mGBA · assisted Forest route · `src/journal.c#58`
I07 **Petal Cloak** | Forest petal trial, The Turned Guard in Cream or a tier 1 reward. | Open the chest. Move toward a clear landing and use the cloak. | Leaps over chasms or water. | The same item is called a Cape in some hints. | mGBA · assisted Forest route · `src/journal.c#59`
I08 **Root Gauntlet** | Forest chest. Also earned as Power Bracelets in Cream or the tier 2 pool. | Press R at a heavy boulder. Press R again to throw. | Adds passive lifting strength. | Power Bracelets and Root Gauntlet share the strength flag. | Source review · `src/journal.c#60`
I09 **Thorn Bow** | Open a Forest bow chest or a Cream equipment chest. Also in tier 0. | Equip, face the target and fire. | Each shot costs one arrow and deals 2 base damage. A Forest bow chest ensures at least 20 arrows. | The Pack and Satchel use different art for this bow. | Source review · `src/journal.c#61`
I10 **Map of the Wood** | Forest chest or tier 2 reward. | Open the map from pause. | Draws room outlines before exploring them. Discover landmarks by visiting. | The journal has two records for this effect. | Source review · `src/journal.c#63`
I11 **Astrolabe** | Forest chest or Compass reward. | Look at the Forest map. | Marks chests, the Heart and barriers. | The Compass shares the map marker flag. | Source review · `src/journal.c#64`
I12 **The Relic** | Find the loose relic in the room paired with the Weeping Nun. | Collect it and return to the Nun. | Completes her delivery and earns a Heart Container. | Use the same relic picture in the request and the inventory. | Source review · `src/journal.c#65`
I13 **Piece of Heart** | Chest, stranger, quest or reward roll. | Collect four quarters. | Adds one heart to maximum health. | Another journal entry reverses the name to Heart Piece. | Source review · `src/journal.c#66`
I14 **Heart Container** | Forest chest, the Nun’s delivery or a tier 2 reward. | Open the chest or claim the reward. | One more full heart, equal to 8 HP, and a refill. |  | Source review · `src/journal.c#67`
I15 **Small Key** | Forest key chest, loose key or quest reward. | Walk into an ordinary locked door. | Spends one key to open the door. | Large vault keys and crypt keys have different rules. | Source review · `src/journal.c#68`
I16 **Heart** | Enemy or breakable drop. | Touch the heart or reach it with a sword cut. | Restores 8 HP. | The market’s Healing Petal uses exactly the same picture for twice the healing. | Source review · `src/journal.c#69`
I17 **Gilt** | Enemy or breakable drop. | Touch the coin or reach it with the sword. | Adds 1 gilt toward the wallet limit of 999. |  | Source review · `src/journal.c#70`
I18 **Purse of Gilt** | Enemy drop, hoard or chest. | Pick up the purse. | A loose purse gives 10 gilt. Chest amounts vary. | The icon alone does not show the amount. | Source review · `src/journal.c#71`
I19 **Blightseed Refill** | Drops after the seed bag is owned. | Collect by touch or sword. | Adds 3 seeds up to capacity. | The Peddler sells 5 and a Forest supply chest adds 8. | Source review · `src/journal.c#72`
I20 **Arrow** | Enemy drops after acquiring the bow. | Touch the bundle or reach it with the sword. | Restores 1 shot up to the quiver limit. |  | Source review · `src/journal.c#73`
I21 **Five Arrows** | Enemy drops after acquiring the bow. | Touch the bundle or reach it with the sword. | Restores 5 shots up to the quiver limit. |  | Source review · `src/journal.c#74`
I22 **Ten Arrows** | Enemy drops after acquiring the bow. | Touch the bundle or reach it with the sword. | Restores 10 shots up to the quiver limit. | The Peddler also sells ten. | Source review · `src/journal.c#75`
I23 **The Grail** | Defeat the Blight Heart in the Forest. | Collect the Grail. Return to the clearing if you left early. | Ends the run in victory. The last hit saves a pending prize. |  | mGBA · assisted Forest route · `src/journal.c#76`
I24 **Healing Petal** | Billious Peddler in the Drain. | Buy for 10 gilt while hurt. | Immediately restores 16 HP, or two hearts. | Reuses the single-heart pickup art. | Source review · `src/journal.c#77`

### Equipment

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
I25 **Hopeful Sword** | New Game. | Use B or another assigned button. | The same basic sword as the Pack entry. | Two names for one blade. | mGBA · checked fresh Pack and Satchel · `src/legacy_items_metadata.inc#4`
I26 **Bark Shield** | New Game. | Hold the assigned button and face the attack. | Stops frontal bites and ordinary shots. | Also listed under Pack. | mGBA · checked fresh Pack and Satchel · `src/legacy_items_metadata.inc#16`
I27 **Enduring Blade** | Tier 1 regional reward. | Learn Sword Beam before the reward can appear. | The learned beam works at any health for this run. | The benefit is passive even though the sword can be assigned. | Source review · `src/legacy_items_metadata.inc#5 · src/handoff_events.c#215`
I28 **Red Sword** | Tier 1 regional reward. | Learn Spin Attack to use its damage bonus. | Charged spins deal 6 base damage. Standard cuts stay at 2. | The red blade suggests a stronger normal swing. Its benefit applies to spins. | Source review · `src/legacy_items_metadata.inc#6 · src/handoff_events.c#167`
I29 **Blue Sword** | Tier 2 regional reward. | Own Red Sword first. Use Spin Attack or Down Thrust. | Raises spin damage to 8 and Down Thrust to 6. | The blade tier is global. Switching back to another sword keeps the bonus. | Source review · `src/legacy_items_metadata.inc#7 · src/handoff_events.c#168`
I30 **Fourfold Sword** | Tier 2 regional reward. Also awarded at the Earth ending. | For a random drop own Blue Sword. Hold the sword after the cut and move between split pads, then release. | Forms up to three companions that attack and trigger mechanisms. | The ending grants it just as play ends. Echo Roots needs the rare in-run acquisition. | Source review · `src/legacy_items_metadata.inc#9 · src/handoff_events.c#169`
I31 **Blightseeds** | Tier 0 regional reward. Guaranteed by the first required trial in either region. | Claim the chest or touch the pickup. Tap to drop or hold and release. | Explodes on impact. Up to four tiles after 120 updates, with no self-damage. | The same tool appears in both lists. | mGBA · charge and reach tested · `src/legacy_items_metadata.inc#10 · src/handoff_events.c#159`
I32 **Remote Blightseeds** | Tier 1 regional reward. | Obtain Blightseeds first. Hold and release to place a seed. Activate again to detonate. | Up to four tiles after 120 updates. Bloom is safe from the blast. | Show an armed marker where a seed has landed. | mGBA · charge and reach tested · `src/legacy_items_metadata.inc#11 · src/handoff_events.c#163`
I33 **Thorn Bow** | Tier 0 regional reward. Also in Forest and Cream chests. | Face and fire. Each shot needs one arrow. | Thorn arrows deal 2 base damage. | The base shot and Light Arrow share ammunition. | mGBA · cache grant on seed 8, site 110. · `src/legacy_items_metadata.inc#12 · src/handoff_events.c#158`
I34 **Light Arrow** | Tier 2 regional reward. | Own the Thorn Bow, then assign Light Arrow separately. | Spends one arrow for a piercing 4-damage shot. | A separate equip action is easy to miss after collecting an upgrade. | Source review · `src/legacy_items_metadata.inc#13 · src/handoff_events.c#178`
I35 **Boomerang** | Tier 0 regional reward. Also in Cream chests or trade a Blightseeds card to the Peddler. | Throw toward a target. Wait for the return before throwing another. | Stuns, hits switches and retrieves pickups. |  | mGBA · cache grant on seed 7, site 83. · `src/legacy_items_metadata.inc#14 · src/handoff_events.c#160`
I36 **Magic Boomerang** | Tier 2 regional reward. | Own Boomerang. Use the D-pad during flight. | A steerable throw with a longer reach that returns with pickups. |  | Source review · `src/legacy_items_metadata.inc#15 · src/handoff_events.c#176`
I37 **Mirror Shield** | Tier 2 regional reward. | Equip the Mirror Shield and face the incoming shot. | Reflects beams and hostile shots. | The Pack also changes Bark Shield art when this is earned. | mGBA · cache grant on seed 30, site 110. · `src/legacy_items_metadata.inc#17 · src/handoff_events.c#177`
I38 **Grail Lamp** | Tier 1 regional reward. Guaranteed by either region’s second required trial. | Equip and activate near silk, thorns or an unlit censer. | A short flame ignites nearby targets. | Use the same flame symbol on unlit targets. | mGBA · assisted Forest route · `src/legacy_items_metadata.inc#18 · src/handoff_events.c#222`
I39 **Gust Jar** | Tier 1 regional reward. Also in Cream chests. | Face dust or a loose object and hold. Release to blow. | Pulls light material in and expels a gust based on charge. |  | Source review · `src/legacy_items_metadata.inc#20 · src/handoff_events.c#165`
I40 **Cane of Pacci** | Tier 2 regional reward. Guaranteed by The Turned Guard in Cream. | Aim at a marked spring, vulnerable foe or the summit guardian’s head. | Flips susceptible enemies, awakens spring holes and exposes the summit core. |  | mGBA · assisted Cream route · `src/legacy_items_metadata.inc#21 · src/handoff_events.c#224`
I41 **Mole Mitts** | Tier 1 regional reward. Also in Cream chests. | Hold toward diggable earth or a marked dirt wall. | Reveals buried drops and clears soft soil. | Mark diggable soil consistently across rooms. | mGBA · cache grant on seed 5, site 95. · `src/legacy_items_metadata.inc#22 · src/handoff_events.c#220`
I42 **Petal Cloak** | Tier 1 regional reward. Guaranteed by either region’s third required trial. | Move toward the far side and activate the cloak. | Crosses short gaps or water. | This is the same Petal Cloak as the Pack entry. | mGBA · assisted Forest route · `src/legacy_items_metadata.inc#23 · src/handoff_events.c#219`
I43 **Pegasus Boots** | Tier 1 regional reward. Also in Cream chests. | Hold for 16 updates to begin a dash. | Crosses sinking ground and breaks dash walls. | A collision with ordinary stone interrupts the dash. | mGBA · cache grant on seed 16, site 88. · `src/legacy_items_metadata.inc#24 · src/handoff_events.c#218`
I44 **Fire Rod** | Tier 1 regional reward. | Point at silk, a censer or marked ice and fire. | Shoots a 4-damage fireball and activates fire targets. | Mark ranged and close-range solutions with the same fire symbol. | mGBA · cache grant on seed 17, site 95. · `src/legacy_items_metadata.inc#25 · src/handoff_events.c#166`
I45 **Home Ocarina** | Tier 1 regional reward. | Equip and play outside the hub. | Returns Bloom to the Drain. | Duplicates a starting ability. Replace this roll or give it a distinct destination. | Source review · `src/legacy_items_metadata.inc#26 · src/handoff_events.c#223`

### Bottles and contents

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
I46 **Glass Bottle** | Tier 0 or 1 regional reward. | Equip the vessel. Use beside a fairy or water to fill, then use again to drink or pour. | Stores one item in vessel 1 of 4. | All four vessel icons are identical, even when their contents differ. | mGBA · compared four loaded vessels · `src/legacy_items_metadata.inc#31 · src/handoff_events.c#152`
I47 **Second Bottle** | Collect Glass Bottle 2 times. | Equip the vessel. Use beside a fairy or water to fill, then use again to drink or pour. | Stores one item in vessel 2 of 4. | All four vessel icons are identical, even when their contents differ. | mGBA · compared four loaded vessels · `src/legacy_items_metadata.inc#32`
I48 **Third Bottle** | Collect Glass Bottle 3 times. | Equip the vessel. Use beside a fairy or water to fill, then use again to drink or pour. | Stores one item in vessel 3 of 4. | All four vessel icons are identical, even when their contents differ. | mGBA · compared four loaded vessels · `src/legacy_items_metadata.inc#33`
I49 **Fourth Bottle** | Collect Glass Bottle 4 times. | Equip the vessel. Use beside a fairy or water to fill, then use again to drink or pour. | Stores one item in vessel 4 of 4. | All four vessel icons are identical, even when their contents differ. | mGBA · compared four loaded vessels · `src/legacy_items_metadata.inc#34`
I50 **Butter Bottle** | Tier 0 regional reward. Requires an empty vessel. | Drink. | Restores one heart. | Show the contents on the equipped vessel. | mGBA · prepared bottle, healing and remaining contents · `src/legacy_items_metadata.inc#36 · src/handoff_events.c#143`
I51 **Fresh Milk** | Tier 0 regional reward. Requires an empty vessel. | Drink once. | Restores five hearts and leaves Half Milk. | Show the contents on the equipped vessel. | mGBA · prepared bottle, healing and remaining contents · `src/legacy_items_metadata.inc#37 · src/handoff_events.c#144`
I52 **Half Milk** | Drink Fresh Milk once. | Drink the remaining milk. | Restores five hearts and empties the bottle. | Show the contents on the equipped vessel. | mGBA · prepared bottle, healing and remaining contents · `src/legacy_items_metadata.inc#38`
I53 **Red Potion** | Tier 1 regional reward. Requires an empty vessel. | Drink. | Fully restores health. | The Satchel lists used contents even after the bottle is empty. | mGBA · prepared bottle, healing and remaining contents · `src/legacy_items_metadata.inc#39 · src/handoff_events.c#154`
I54 **Blue Potion** | Tier 0 regional reward. Requires an empty vessel. | Drink. | Restores five hearts. | Show the contents on the equipped vessel. | mGBA · prepared bottle, healing and remaining contents · `src/legacy_items_metadata.inc#40 · src/handoff_events.c#142`
I55 **Bottled Water** | Use an empty bottle beside deep or shallow water. | Pour toward a thirsty sprout. | Activates a marked sprout or garden fixture. | Pouring into open space still empties the vessel. | mGBA · prepared bottle, empty pour · `src/legacy_items_metadata.inc#41`
I56 **Mineral Water** | Tier 0 regional reward. Requires an empty vessel. | Aim at marked ice or a sprout before pouring. | Melts marked frost or feeds a sprout. | Pouring into open space still empties the vessel. | mGBA · prepared bottle, empty pour · `src/legacy_items_metadata.inc#42 · src/handoff_events.c#145`
I57 **Bottled Fairy** | Tier 2 regional reward. Also use an empty vessel near a loose fairy. | Keep it for emergencies or release it. | Restores four hearts or automatically rescues Bloom from a lethal hit. | Show the contents on the equipped vessel. | mGBA · prepared bottle, healing and remaining contents · `src/legacy_items_metadata.inc#43 · src/handoff_events.c#157`
I58 **Red Picolyte** | Tier 0 regional reward. Requires an empty vessel. | Drink from its vessel. | Grants extra heart drops for 1,800 updates or until another Picolyte replaces it. | Use a timer and a distinct stopper shape for each recipe. | mGBA · effect ID and timer, drop rules from source · `src/legacy_items_metadata.inc#44 · src/handoff_events.c#146`
I59 **Orange Picolyte** | Tier 0 regional reward. Requires an empty vessel. | Drink from its vessel. | Grants extra hearts and single gilt for 1,800 updates or until another Picolyte replaces it. | Use a timer and a distinct stopper shape for each recipe. | mGBA · effect ID and timer, drop rules from source · `src/legacy_items_metadata.inc#45 · src/handoff_events.c#147`
I60 **Yellow Picolyte** | Tier 0 regional reward. Requires an empty vessel. | Drink from its vessel. | Grants extra single gilt for 1,800 updates or until another Picolyte replaces it. | Use a timer and a distinct stopper shape for each recipe. | mGBA · effect ID and timer, drop rules from source · `src/legacy_items_metadata.inc#46 · src/handoff_events.c#148`
I61 **Green Picolyte** | Tier 0 regional reward. Requires an empty vessel. | Drink from its vessel. | Grants extra hearts, gilt, cards and purses for 1,800 updates or until another Picolyte replaces it. | Use a timer and a distinct stopper shape for each recipe. | mGBA · effect ID and timer, drop rules from source · `src/legacy_items_metadata.inc#47 · src/handoff_events.c#149`
I62 **Blue Picolyte** | Tier 0 regional reward. Requires an empty vessel. | Drink from its vessel. | Grants better trading card drop odds for 1,800 updates or until another Picolyte replaces it. | Use a timer and a distinct stopper shape for each recipe. | mGBA · effect ID and timer, drop rules from source · `src/legacy_items_metadata.inc#48 · src/handoff_events.c#150`
I63 **White Picolyte** | Tier 0 regional reward. Requires an empty vessel. | Drink from its vessel. | Grants extra ten-gilt purses for 1,800 updates or until another Picolyte replaces it. | The “rare rewards” wording overstates the effect. It changes purse drops only. | mGBA · effect ID and timer, drop rules from source · `src/legacy_items_metadata.inc#49 · src/handoff_events.c#151`
I64 **Charm Nayru** | Tier 2 regional reward. Requires an empty vessel. | Drink from the filled vessel to activate for this run. | Reduces incoming hit damage to one quarter, with a minimum of 1. | The item description does not tell players to drink it. | mGBA · prepared vessel activated the matching charm · `src/legacy_items_metadata.inc#50 · src/handoff_events.c#193`
I65 **Charm Farore** | Tier 2 regional reward. Requires an empty vessel. | Drink from the filled vessel to activate for this run. | Halves incoming hit damage and multiplies outgoing damage by 1.5, rounding down. | The item description does not tell players to drink it. | mGBA · prepared vessel activated the matching charm · `src/legacy_items_metadata.inc#51 · src/handoff_events.c#194`
I66 **Charm Din** | Tier 2 regional reward. Requires an empty vessel. | Drink from the filled vessel to activate for this run. | Doubles outgoing damage. | The item description does not tell players to drink it. | mGBA · prepared vessel activated the matching charm · `src/legacy_items_metadata.inc#52 · src/handoff_events.c#195`

### Skills and upgrades

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
I67 **Spin Attack** | Tier 0 regional reward. | Hold the sword through the cut and 80 more updates, then release. | A circular attack lasting 34 updates. |  | mGBA · cache grant on seed 2, site 82. · `src/legacy_items_metadata.inc#75 · src/handoff_events.c#179`
I68 **Roll Attack** | Tier 0 regional reward. | Start a roll and press the sword button during it. | Adds a forward strike to the roll. |  | mGBA · cache grant on seed 5, site 90. · `src/legacy_items_metadata.inc#76 · src/handoff_events.c#181`
I69 **Dash Attack** | Tier 1 regional reward. | Hold Pegasus Boots to dash. | Hits foes in front for 4 base damage. | Can be awarded before Boots. Gate the award or name its prerequisite. | Source review · `src/legacy_items_metadata.inc#77 · src/handoff_events.c#182`
I70 **Rock Breaker** | Tier 0 regional reward. | Swing through small stones or pots. | Breaks light liftable objects and marked dash walls. |  | mGBA · cache grant on seed 19, site 87. · `src/legacy_items_metadata.inc#78 · src/handoff_events.c#180`
I71 **Sword Beam** | Tier 1 regional reward. | Swing at full health. | Fires a beam for 2 base damage. Enduring Blade removes the full-health requirement. |  | mGBA · cache grant on seed 6, site 107. · `src/legacy_items_metadata.inc#79 · src/handoff_events.c#184`
I72 **Great Spin** | Tier 2 regional reward. | Learn Spin Attack first, then release a charged spin. | Increases spin radius from 20 to 28 pixels. |  | Source review · `src/legacy_items_metadata.inc#80 · src/handoff_events.c#186`
I73 **Down Thrust** | Tier 2 regional reward. | Own the Petal Cloak. Hold the sword on descent. | Damages foes in the landing area for 4 or 6 base damage. |  | Source review · `src/legacy_items_metadata.inc#81 · src/handoff_events.c#185`
I74 **Peril Beam** | Tier 1 regional reward. | Swing with one heart or less. | Fires a beam for 2 base damage. |  | mGBA · cache grant on seed 25, site 91. · `src/legacy_items_metadata.inc#82 · src/handoff_events.c#183`
I75 **Fast Spin** | Tier 2 regional reward. | Learn Spin Attack first. | Reduces spin charge from 80 to 40 updates. |  | Source review · `src/legacy_items_metadata.inc#118 · src/handoff_events.c#187`
I76 **Fast Split** | Tier 2 regional reward. | Learn Spin Attack and own Fourfold Sword. Charge on split pads. | Reduces split charge from 80 to 40 updates. | The charge sparkle uses Fast Spin timing even if only Fast Split is learned. | Source review · `src/legacy_items_metadata.inc#119 · src/handoff_events.c#188`
I77 **Long Spin** | Tier 2 regional reward. | Learn Spin Attack first. | Extends the spin from 34 to 68 updates. |  | Source review · `src/legacy_items_metadata.inc#120 · src/handoff_events.c#189`
I78 **Grip Bracelet** | Tier 2 regional reward. Granted automatically on entering Cream if missing. | Press Up at a marked rock face and climb with the D-pad. | Allows vertical travel and wall attacks. | This random reward can duplicate a guaranteed arrival gift. | mGBA · assisted Cream route · `src/legacy_items_metadata.inc#71 · src/handoff_events.c#225`
I79 **Power Bracelets** | Tier 2 regional reward. Also in Cream chests or from the Forest Root Gauntlet. | Press R at a heavy stone or handle. | Allows heavy lifting and operating reinforced levers without a copy. | Match the item name across both inventory views. | Source review · `src/legacy_items_metadata.inc#72 · src/handoff_events.c#226`
I80 **Flippers** | Tier 1 regional reward. Also in Cream chests. | Move into deep water. Press A to dive. | Allows swimming and a temporary dive. |  | mGBA · cache grant on seed 4, site 95. · `src/legacy_items_metadata.inc#73 · src/handoff_events.c#221`
I81 **Map of the Wood** | Tier 2 regional reward. Also in Forest chests. | Open the pause map. | Draws the area outlines. | Shares the map record in Pack. | mGBA · cache grant on seed 3, site 118. · `src/legacy_items_metadata.inc#74 · src/handoff_events.c#216`
I82 **Compass** | Tier 2 regional reward. | Check the map after earning it. | Enables the same marker flag as the Astrolabe. | Unify the names or explain the shared effect. | Source review · `src/legacy_items_metadata.inc#84 · src/handoff_events.c#217`
I83 **Large Bomb Bag** | Tier 0 regional reward. | Acquire Blightseeds first. | Maximum stock grows from 30 to 50, then 70, then 99. | Show the capacity change at pickup. | Source review · `src/legacy_items_metadata.inc#104 · src/handoff_events.c#161`
I84 **Large Quiver** | Tier 0 regional reward. | Acquire Thorn Bow first. | Maximum stock grows from 50 to 65, then 80, then 99. | Show the capacity change at pickup. | Source review · `src/legacy_items_metadata.inc#105 · src/handoff_events.c#162`
I85 **Arrow Butterfly** | Tier 0 regional reward. | Acquire Thorn Bow first. | Halves recovery for both arrow types from 16 updates to 8. |  | Source review · `src/legacy_items_metadata.inc#115 · src/handoff_events.c#190`
I86 **Dig Butterfly** | Tier 0 regional reward. | Acquire Mole Mitts first. | Halves recovery from 12 updates to 6 and doubles eligible coin sites. Some become ten-gilt purses. |  | Source review · `src/legacy_items_metadata.inc#116 · src/handoff_events.c#191`
I87 **Swim Butterfly** | Tier 0 regional reward. | Acquire Flippers first. | Raises swim speed from 0.75 to 1 pixel per update. |  | Source review · `src/legacy_items_metadata.inc#117 · src/handoff_events.c#192`

### Run effects

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
I88 **Keen Edge** | Tier 1 regional reward. | Applies immediately for the run. | Adds 1 to outgoing damage before charm multipliers. |  | Source review · `src/legacy_items_metadata.inc#55 · src/handoff_events.c#213`
I89 **Broken Bargain** | Tier 1 regional reward. | Applies immediately for the run. | Reduces Peddler prices to 75%, rounded down. A 10-gilt purchase costs 7. |  | mGBA · cache grant on seed 42, site 115. · `src/legacy_items_metadata.inc#56 · src/handoff_events.c#208`
I90 **Ember Scripture** | Tier 1 regional reward. | Applies immediately for the run. | Immunity to burning. |  | Source review · `src/legacy_items_metadata.inc#60 · src/handoff_events.c#202`
I91 **Rime Scripture** | Tier 1 regional reward. | Applies immediately for the run. | Immunity to freezing. |  | mGBA · cache grant on seed 33, site 93. · `src/legacy_items_metadata.inc#61 · src/handoff_events.c#203`
I92 **Storm Scripture** | Tier 1 regional reward. | Applies immediately for the run. | Immunity to shock. |  | mGBA · cache grant on seed 18, site 91. · `src/legacy_items_metadata.inc#62 · src/handoff_events.c#204`
I93 **Gilt Trophy** | Tier 1 regional reward. | Applies immediately for the run. | Adds a chance of an extra coin on drop rolls. |  | Source review · `src/legacy_items_metadata.inc#64 · src/handoff_events.c#205`
I94 **Merciful Medal** | Tier 1 regional reward. | Applies immediately for the run. | Adds a chance of an extra heart on drop rolls. |  | Source review · `src/legacy_items_metadata.inc#65 · src/handoff_events.c#207`
I95 **Collector's Nut** | Tier 1 regional reward. | Applies immediately for the run. | Raises the trading card drop chance from about 30% to 45%. |  | Source review · `src/legacy_items_metadata.inc#94 · src/handoff_events.c#206`
I96 **Lucky Shells** | Tier 1 regional reward. | Applies immediately for the run. | Adds 30 shells. Also improves purse drops and raises the top reward tier from 10% to 20% on mixed rolls. |  | mGBA · cache grant on seed 24, site 113. · `src/legacy_items_metadata.inc#100 · src/handoff_events.c#209`
I97 **Heavy Brioche** | Tier 1 regional reward. | Applies immediately for the run. | Doubles the knockback dealt by the sword. |  | Source review · `src/legacy_items_metadata.inc#107 · src/handoff_events.c#90`
I98 **Fleet Croissant** | Tier 1 regional reward. | Applies immediately for the run. | Raises walking speed by 50%. | The similar Golden Croissant grants protection instead of speed. | mGBA · cache grant on seed 1, site 117. · `src/legacy_items_metadata.inc#108 · src/handoff_events.c#197`
I99 **Steadfast Cake** | Tier 1 regional reward. | Applies immediately for the run. | Prevents knockback from enemy blows. |  | Source review · `src/legacy_items_metadata.inc#110 · src/handoff_events.c#198`
I100 **Golden Croissant · Fleet** | Clear successive regional field waves. | Advance the wave counter to 5. | Adds 120 updates of protection on entry to later rooms. | The counter starts at 1 and increments before this check. The five-wave notice appears after four clears. No separate journal sprite. | mGBA · four successive waves on seed 0xB4A7 · `src/handoff_field.inc#366`

### Curses

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
I101 **Restless Morsel** | Tier 1 regional reward. | Applies immediately when awarded. | Enemies move 50% faster. | Preview the penalty and let Bloom decline. | Source review · `src/legacy_items_metadata.inc#57 · src/handoff_events.c#200`
I102 **Hasty Mushroom** | Tier 1 regional reward. | Applies immediately when awarded. | Shortens affected enemy attack delays by a third. | Preview the penalty and let Bloom decline. | Source review · `src/legacy_items_metadata.inc#59 · src/handoff_events.c#201`
I103 **Feather Pie** | Tier 1 regional reward. | Applies immediately when awarded. | Doubles knockback received unless Steadfast is active. | Preview the penalty and let Bloom decline. | Source review · `src/legacy_items_metadata.inc#109 · src/handoff_events.c#199`
I104 **Dull Edge** | Tier 1 regional reward. | Applies immediately when awarded. | Reduces outgoing damage by 1 before charms, with a minimum hit of 1. | The Item Cache applied the curse with no warning or explanation. | mGBA · cache grant on seed 29, site 110. · `src/legacy_items_metadata.inc#8 · src/handoff_events.c#214`
I105 **Rot Orb** | Tier 2 regional reward. | Applies immediately when awarded. | Periodically drains 1 HP when above 2 HP. | Preview the penalty and let Bloom decline. | Source review · `src/legacy_items_metadata.inc#27 · src/handoff_events.c#210`
I106 **Blur Orb** | Tier 2 regional reward. | Applies immediately when awarded. | Applies a mosaic blur to the background. | The Item Cache applied the curse with no warning or explanation. | mGBA · cache grant on seed 44, site 111. · `src/legacy_items_metadata.inc#28 · src/handoff_events.c#211`
I107 **Dim Orb** | Tier 2 regional reward. | Applies immediately when awarded. | Dims the visible world. | Preview the penalty and let Bloom decline. | Source review · `src/legacy_items_metadata.inc#29 · src/handoff_events.c#212`

### Keys and quest items

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
I108 **Farm Key** | Tier 1 regional reward. | Press A at the matching farm vault in the crypt. | Spends this key to unlock an optional side cache. | The description says quest gate without naming the crypt. | mGBA · cache grant on seed 6, site 93. · `src/legacy_items_metadata.inc#58 · src/handoff_events.c#170`
I109 **Graveyard Key** | Tier 1 regional reward. | Press A at the matching graveyard vault in the crypt. | Spends this key to unlock an optional side cache. | The description says quest gate without naming the crypt. | Source review · `src/legacy_items_metadata.inc#63 · src/handoff_events.c#171`
I110 **Big Key** | Look in the approach to the three vaults. | Pick it up and use A at the matching large-key door. | Opens one vault and spends the key. | The other two vaults require different actions. | Source review · `src/legacy_items_metadata.inc#85`
I111 **Fire Element** | Four-Seal contract, objective 1. | Complete the indicated objective to advance the contract. | Records proof 1 and advances the chain. |  | mGBA · assisted Earth route · `src/legacy_items_metadata.inc#68`
I112 **Water Element** | Four-Seal contract, objective 2. | Complete the indicated objective to advance the contract. | Records proof 2 and advances the chain. |  | mGBA · assisted Earth route · `src/legacy_items_metadata.inc#69`
I113 **Wind Element** | Four-Seal contract, objective 3. | Complete the indicated objective to advance the contract. | Records proof 3 and advances the chain. |  | mGBA · assisted Earth route · `src/legacy_items_metadata.inc#70`
I114 **Earth Element** | Complete all four objectives in the Four-Seal contract. | Collect the physical Earth Element. | Grants 200 score, awards Fourfold Sword and ends the run. | The final weapon arrives immediately before the ending. | mGBA · assisted Earth route · `src/legacy_items_metadata.inc#67`
I115 **Flow Gold Half** | Tier 1 regional reward. | Press A at the Flow stand. | Clears one side of the wall. Completing both stands reveals the central chest. | Show missing pieces at each stand. | Source review · `src/handoff_events.c#172`
I116 **Left Gold Half** | Tier 1 regional reward. | Collect Left, Middle and Right. Press A at the statue stand. | Clears one side of the wall. Completing both stands reveals the central chest. | Show missing pieces at each stand. | Source review · `src/handoff_events.c#173`
I117 **Middle Gold Half** | Tier 1 regional reward. | Collect Left, Middle and Right. Press A at the statue stand. | Clears one side of the wall. Completing both stands reveals the central chest. | Show missing pieces at each stand. | Source review · `src/handoff_events.c#174`
I118 **Right Gold Half** | Tier 1 regional reward. | Collect Left, Middle and Right. Press A at the statue stand. | Clears one side of the wall. Completing both stands reveals the central chest. | Show missing pieces at each stand. | Source review · `src/handoff_events.c#175`

### Refills and counters

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
I119 **20 Gilt** | Mechanism or mobility side cache. | Claim the reward. | Adds 20 gilt up to the 999 limit. |  | Source review · `src/legacy_items_metadata.inc#89`
I120 **50 Gilt** | Tier 0 regional reward. | Claim the reward. | Adds 50 gilt up to the 999 limit. |  | mGBA · cache grant on seed 2, site 87. · `src/legacy_items_metadata.inc#90 · src/handoff_events.c#140`
I121 **100 Gilt** | Tier 1 regional reward. Also trade Quill Moth to the Moss Archivist or claim the nearby cache. | Claim the reward. | Adds 100 gilt up to the 999 limit. |  | mGBA · cache grant on seed 32, site 108. · `src/legacy_items_metadata.inc#91 · src/handoff_events.c#153`
I122 **200 Gilt** | Tier 2 regional reward. Also earned from the Golden Rope encounter. | Claim the reward. | Adds 200 gilt up to the 999 limit. |  | mGBA · cache grant on seed 12, site 91. · `src/legacy_items_metadata.inc#92 · src/handoff_events.c#155`
I123 **5 Blightseeds** | Billious Peddler in the Drain. | Own the seed bag and pay 15 gilt at the normal price. | Adds up to 5 seeds. | The shop offers seeds before the bag is owned, then refuses the sale. | Source review · `src/legacy_items_metadata.inc#96`
I124 **10 Arrows** | Billious Peddler in the Drain. | Own the bow and pay 10 gilt at the normal price. | Adds up to 10 arrows. |  | Source review · `src/legacy_items_metadata.inc#113`
I125 **5 Arrows** | Emergency stock in the three-tool seal chamber. | Enter with bow ownership and no arrows. Collect the bundle. | Restores up to 5 arrows. |  | Source review · `src/legacy_items_metadata.inc#97`
I126 **Fairy** | Fairy Well or a defeated Spark. | Touch to heal or use a nearby empty bottle to catch. | Restores four hearts immediately or stores a life-saving fairy. | Moving too close can spend the heal before bottling. | Source review · `src/legacy_items_metadata.inc#99`
I127 **Heart Container** | Tier 2 regional reward. The same effect is available from Forest chests and the Nun. | Claim the reward. | Adds one full heart and heals. |  | Source review · `src/legacy_items_metadata.inc#101 · src/handoff_events.c#156`
I128 **Heart Piece** | Tier 0 regional reward. Also in Cream chests, regional stranger rooms and the Golden Rope encounter. | Collect four quarters. | Adds one full heart. |  | mGBA · cache grant on seed 3, site 113. · `src/legacy_items_metadata.inc#102 · src/handoff_events.c#141`

### Archived items

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
I129 **Empty Bottle** | Older profile with a recorded discovery. | No current award route identified for this record. | The active Glass Bottle serves this purpose. | Hidden on fresh profiles. | Archived · source review · `src/legacy_items_metadata.inc#35`
I130 **Ward Shell** | Older profile with a recorded discovery. | No current award route identified for this record. | Would award a shell and 180 updates of protection. | Hidden on fresh profiles. | Archived · source review · `src/legacy_items_metadata.inc#66`
I131 **Area Map** | Older profile with a recorded discovery. | No current award route identified for this record. | Map of the Wood supplies the same map effect. | Hidden on fresh profiles. | Archived · source review · `src/legacy_items_metadata.inc#83`
I132 **Small Key** | Older profile with a recorded discovery. | No current award route identified for this record. | Forest doors use the ordinary Small Key counter. | Hidden on fresh profiles. | Archived · source review · `src/legacy_items_metadata.inc#86`
I133 **1 Gilt** | Older profile with a recorded discovery. | No current award route identified for this record. | The live Gilt drop awards one coin. | Hidden on fresh profiles. | Archived · source review · `src/legacy_items_metadata.inc#87`
I134 **5 Gilt** | Older profile with a recorded discovery. | No current award route identified for this record. | The old five-gilt award remains defined. | Hidden on fresh profiles. | Archived · source review · `src/legacy_items_metadata.inc#88`
I135 **Shaped Half** | Older profile with a recorded discovery. | No current award route identified for this record. | The former shaped-half trading system gave way to cards. | Hidden on fresh profiles. | Archived · source review · `src/legacy_items_metadata.inc#95`
I136 **Heart** | Older profile with a recorded discovery. | No current award route identified for this record. | Loose Heart pickups still heal one heart. | Hidden on fresh profiles. | Archived · source review · `src/legacy_items_metadata.inc#98`
I137 **Half Pouch** | Older profile with a recorded discovery. | No current award route identified for this record. | The old half pouch is preserved for earlier saves. | Hidden on fresh profiles. | Archived · source review · `src/legacy_items_metadata.inc#106`
I138 **10 Blightseeds** | Older profile with a recorded discovery. | No current award route identified for this record. | An old ten-seed refill record. | Hidden on fresh profiles. | Archived · source review · `src/legacy_items_metadata.inc#111`
I139 **30 Blightseeds** | Older profile with a recorded discovery. | No current award route identified for this record. | An old thirty-seed refill record. | Hidden on fresh profiles. | Archived · source review · `src/legacy_items_metadata.inc#112`
I140 **30 Arrows** | Older profile with a recorded discovery. | No current award route identified for this record. | An old thirty-arrow refill record. | Hidden on fresh profiles. | Archived · source review · `src/legacy_items_metadata.inc#114`

### Trading cards

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
I141 **Bloom card** | Common. This rarity accounts for 56% of enemy card drops and 42% of chest, quest and event cards. | Pick up the drop or receive a direct bonus. View the card in the album. | Collection credit. No current trader requests it. | Each rarity has four pictures. A ground card shows only the rarity. | Source review · `src/trading_cards.c#14`
I142 **Billious Peddler card** | Common. This rarity accounts for 56% of enemy card drops and 42% of chest, quest and event cards. | Pick up the drop or receive a direct bonus. View the card in the album. | Collection credit. No current trader requests it. | Each rarity has four pictures. A ground card shows only the rarity. | Source review · `src/trading_cards.c#15`
I143 **Blightseeds card** | Common. This rarity accounts for 56% of enemy card drops and 42% of chest, quest and event cards. | At the Drain counter, select the Peddler’s trade. Use Select near the trader and spend one copy. | Boomerang, or 100 gilt if already owned. | Each rarity has four pictures. A ground card shows only the rarity. | Source review · `src/trading_cards.c#16`
I144 **Healthy Tree card** | Common. This rarity accounts for 56% of enemy card drops and 42% of chest, quest and event cards. | Pick up the drop or receive a direct bonus. View the card in the album. | Collection credit. No current trader requests it. | Each rarity has four pictures. A ground card shows only the rarity. | Source review · `src/trading_cards.c#17`
I145 **Pale Gatekeeper card** | Uncommon. This rarity accounts for 25% of enemy card drops and 30% of chest, quest and event cards. | Pick up the drop or receive a direct bonus. View the card in the album. | Collection credit. No current trader requests it. | Each rarity has four pictures. A ground card shows only the rarity. | Source review · `src/trading_cards.c#18`
I146 **Grail Lamp card** | Uncommon. This rarity accounts for 25% of enemy card drops and 30% of chest, quest and event cards. | Pick up the drop or receive a direct bonus. View the card in the album. | Collection credit. No current trader requests it. | Each rarity has four pictures. A ground card shows only the rarity. | Source review · `src/trading_cards.c#19`
I147 **Thorn Bow card** | Uncommon. This rarity accounts for 25% of enemy card drops and 30% of chest, quest and event cards. | Pick up the drop or receive a direct bonus. View the card in the album. | Collection credit. No current trader requests it. | Each rarity has four pictures. A ground card shows only the rarity. | Source review · `src/trading_cards.c#20`
I148 **Quill Moth card** | Uncommon. This rarity accounts for 25% of enemy card drops and 30% of chest, quest and event cards. | Trade with the Moss Archivist after four enemy defeats. Use Select near the trader and spend one copy. | 100 gilt and access to a nearby cache. | Each rarity has four pictures. A ground card shows only the rarity. | Source review · `src/trading_cards.c#21`
I149 **Blighted Tree card** | Rare. This rarity accounts for 13% of enemy card drops and 18% of chest, quest and event cards. | Return to the Brook Locksmith on the second quiet visit or the third visit. Use Select near the trader and spend one copy. | Unlocks a nearby pocket. | Each rarity has four pictures. A ground card shows only the rarity. | Source review · `src/trading_cards.c#22`
I150 **Petal Cloak card** | Rare. This rarity accounts for 13% of enemy card drops and 18% of chest, quest and event cards. | Pick up the drop or receive a direct bonus. View the card in the album. | Collection credit. No current trader requests it. | Each rarity has four pictures. A ground card shows only the rarity. | Source review · `src/trading_cards.c#23`
I151 **Moth Confessor card** | Rare. This rarity accounts for 13% of enemy card drops and 18% of chest, quest and event cards. | Pick up the drop or receive a direct bonus. View the card in the album. | Collection credit. No current trader requests it. | Each rarity has four pictures. A ground card shows only the rarity. | Source review · `src/trading_cards.c#24`
I152 **Pacci Cane card** | Rare. This rarity accounts for 13% of enemy card drops and 18% of chest, quest and event cards. | Pick up the drop or receive a direct bonus. View the card in the album. | Collection credit. No current trader requests it. | Each rarity has four pictures. A ground card shows only the rarity. | Source review · `src/trading_cards.c#25`
I153 **Blight Heart card** | Ultra-rare. This rarity accounts for 6% of enemy card drops and 10% of chest, quest and event cards. | Trade with the Rind Collector after fifteen enemy defeats. Use Select near the trader and spend one copy. | Triggers a Golden Rope encounter. | Each rarity has four pictures. A ground card shows only the rarity. | Source review · `src/trading_cards.c#26`
I154 **Summit Guardian card** | Ultra-rare. This rarity accounts for 6% of enemy card drops and 10% of chest, quest and event cards. | Pick up the drop or receive a direct bonus. View the card in the album. | Collection credit. No current trader requests it. | Each rarity has four pictures. A ground card shows only the rarity. | Source review · `src/trading_cards.c#27`
I155 **Grip Bracelet card** | Ultra-rare. This rarity accounts for 6% of enemy card drops and 10% of chest, quest and event cards. | Pick up the drop or receive a direct bonus. View the card in the album. | Collection credit. No current trader requests it. | Each rarity has four pictures. A ground card shows only the rarity. | Source review · `src/trading_cards.c#28`
I156 **Golden Rope card** | Ultra-rare. This rarity accounts for 6% of enemy card drops and 10% of chest, quest and event cards. | Pick up the drop or receive a direct bonus. View the card in the album. | Collection credit. No current trader requests it. | Each rarity has four pictures. A ground card shows only the rarity. | Source review · `src/trading_cards.c#29`

## Mystery rooms

### Forest mysteries

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
R01 **The sealed jar** | Look among six jars for a gold seal. | Face the marked jar. Press R to lift it and reveal the chest. Press R again to toss it. Approach the chest from below. | Small rooms pay 10 gilt. Medium rooms give a heart piece. | The wax mark gets lost among six gold rims. Give the sealed jar a bright contrasting ribbon. | mGBA · ordinary and marked jars tested · `src/myst.c#218`
R02 **The brass latch** | The chest starts locked. Find the raised brass floor plate. | Step squarely on the plate while grounded. Walk up to the chest from below. | Small rooms pay 10 gilt. Medium rooms give a heart piece. Large rooms give a small key and 20 gilt. | A visible clasp that snaps open would connect the plate to the distant chest. | mGBA · locked chest denied, plate pressed, 10 gilt collected · `src/myst.c#237`
R03 **The Forest Stranger** | Bring 10 gilt to the keeper. | Stand nearby and press A to buy the gift once. | One heart piece for 10 gilt. | After purchase the clue describes a claimed chest, even though there is no chest here. Keep the price on the sign and show a sold marker. | mGBA · purchase reduced gilt from 25 to 15 · `src/myst.c#548`
R04 **The healing pool** | Enter the lily pool with missing health. | Step onto the central lily. Staying there also restores 2 HP every 16 updates after the initial heal. | Full healing on the first activation. No chest. | The regional lily requires A. Use one trigger in both rooms and show healing particles around the player. | mGBA · confirmed return to full health · `src/myst.c#466`
R05 **Enemy waves** | Check the seals near the book. Optional fights lock the exit. | Clear two waves in small or medium rooms, three in large rooms. Each wave adds a foe. Walk up to the chest. | Required trial 2 gives the Grail Lamp. Small rooms pay 10 gilt. Medium rooms give a heart piece. Large rooms give a small key and 20 gilt. | The seals move out of view during combat. Keep the current wave and remaining foes on screen. | mGBA · three waves advanced using assisted enemy removal · `src/myst.c#426`
R06 **Hold out** | Enter the sealed arena and watch four progress marks. | Stay alive for 900, 1,200 or 1,500 updates according to room size. The remaining foes disappear. Approach the chest. | Small rooms pay 10 gilt. Medium rooms give a heart piece. Large rooms give a small key and 20 gilt. | The marks look like floor switches. Show a countdown with a distinct clock symbol. | mGBA · assisted timer and completion check · `src/myst.c#429`
R07 **The knight and its escort** | Draw the knight into a charge. Two beetles guard it. | Dodge, strike the recovering knight and defeat both guards. Approach the chest. | Required trial 3 gives the Petal Cloak. The large optional room pays a small key and 20 gilt. | Give the guards matching crests or show a three-enemy counter so the final beetle is clearly required. | mGBA · encounter and reward progression checked with assisted enemy removal · `src/myst.c#441`
R08 **Four pressure plates** | Find the four raised brass plates. | Stand on each plate while grounded, in any order. All four stay down. Approach the chest. | Required trial 1 gives Blightseed Bombs. Medium rooms give a heart piece. Large rooms give a small key and 20 gilt. | Brass plates teach several incompatible rules across regions. Give these latching plates a lock emblem. | mGBA · all four plates activated · `src/myst.c#445`
R09 **Forest censers** | Look for shallow bowls above the center and to either side in a thicket chamber. | Aim the Grail Lamp or Fire Rod at all three bowls. There is no time limit. Approach the chest from below. | Medium rooms give a heart piece. Large rooms give a small key and 20 gilt. | Tiny pale flecks disappear against the floor while decorative lamps glow brightly. Enlarge the rim, add a tall wick and a cold smoke puff, then count lit bowls. Mention both tools in the clue. | mGBA · lit all three with each tool · `src/myst.c#458`
R10 **The boulder hall** | Bring the Root Gauntlet to the large thicket chamber. | Face each of the four heavy rocks. Press R to lift and R again to throw. Approach the chest. | One small key and 20 gilt. | Show the gauntlet symbol when a lift fails so players can distinguish a heavy rock from scenery. | mGBA · four rocks cleared with equipment supplied · `src/myst.c#269`

### Mountain trials

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
R11 **Four Seals** | Read the four symbols on the tablet from left to right. | Step on the matching plates in order. Gold marks track progress. A wrong step resets the sequence. Go through the north shutter and press A at the chest. | Blightseed Bombs and a refill to at least 12. | The player can cover the middle symbols while reading. Copy the sequence into the clue panel or move the tablet up a tile. | mGBA · tested the reset, solved the order and collected the tool after a revisit · `src/cream_trials.inc#87`
R12 **Three Wicks** | Enter the arena and watch the three wicks. | Defeat a beetle and slime, a spitter and beetle, then all three types together. Each cleared wave lights a wick. Press A at the north chest. | Grail Lamp. | Players can mistake these automatic wave indicators for fire targets. Put the wicks on a banner with a wave number. | mGBA · defeated three waves and collected the Lamp · `src/cream_trials.inc#11`
R13 **The Turned Guard** | The guard has frontal armor. Bait a lunge. | Sidestep, strike the exposed flank during recovery and repeat until the guard falls. Press A at the north chest. | Petal Cloak and Pacci Cane. | Show the reach of the lunge before it launches and flash a small break in the armor on recovery. | mGBA · observed the parry, defeated the guard and collected both tools · `src/cream_trials.inc#129`

### Regional chambers

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
R14 **Item Cache** | Look for a gold sparkle near the center. | Stand by the sparkle and press A. | One regional reward, delivered directly. | An isolated sparkle resembles a passing effect. Give it a persistent physical base and a nearby A prompt. | mGBA · collected a heart piece · `src/handoff_events.c#1283`
R15 **Champion** | Approach the lone Dark Nut. | Draw out a swing, dodge and attack from behind until the champion falls. | One tier 1 regional reward. Press A at the chest. | Flag the open side during recovery and distinguish this champion from the mountain trial guard. | mGBA · six assisted rear sword hits, then 100 gilt collected · `src/handoff_events.c#1386`
R16 **Regional Stranger** | Bring 10 gilt to the keeper. | Stand nearby and press A to buy the gift. | One heart piece. A second reward became available on re-entry. | A chest appears under the keeper. A does nothing there until the chamber reloads. Then A grants a free regional prize. Clear the pending prize at purchase or explicitly offer a separate bonus. | mGBA · 25 gilt fell to 15, then a Flow gold half was awarded on return · `src/handoff_events.c#1285`
R17 **Three Waves** | Enter the chamber and approach the enemies. | Defeat three waves. Enemy types vary with difficulty. The south stairs allow retreat. | One regional reward from the center chest. Press A to collect. | Keep a wave number visible and highlight the stairs if withdrawal is allowed. | mGBA · defeated three waves and collected the prize with assisted positioning and health · `src/handoff_events.c#1388`
R18 **The hidden pot** | Search six widely scattered jars for the gold seal. | Face the sealed pot and use R to lift it. The lift reveals the chest. | One regional reward from the center chest. Press A to collect. | A directional glint on the sealed rim would help when only part of the room fits on screen. | mGBA · tried an ordinary pot and cleared the marked pot · `src/handoff_events.c#1150`
R19 **Fairy Well** | Follow the fairies to the lily. | Press A by the lily to heal. The first use puts a chest on that same tile. Press A again to claim it. | Healing plus a one-time regional reward. | The Forest pool activates on contact. Here the player needs two presses. Make both lilies heal on contact and place the chest alongside. | mGBA · healed and claimed on consecutive presses · `src/handoff_events.c#1284`
R20 **Memory Learn** | Move north until four plates come into view. | Watch the looping sequence of four flashes in order. The game records the lesson after 240 updates, even if the plates are off screen. | Enables Memory Recall. No chest. | The entire demonstration can finish behind the camera. Start when all plates are visible, allow A to replay and confirm the player saw the pattern. | mGBA · the lesson registered while standing still at the entrance · `src/handoff_events.c#1201`
R21 **Memory Recall** | Visit Memory Learn first and remember its four flashes. | Step onto the matching plates in sequence. Leave a plate and return to repeat a number. A wrong step resets progress. | One regional reward from the center chest. Press A to collect. | Add four progress slots and flash the failed step on a mistake. Repeated numbers are especially hard to read. | mGBA · reproduced 4, 4, 3, 2 with assisted positioning · `src/handoff_events.c#1207`
R22 **Floor plates** | Check the book to identify the rule before stepping on the plates. | Latch all four in any order, toggle adjacent pairs by stepping on 1 and 3, or run left to right with 180 updates per step. Errors or timeouts reset the timed run. | One regional reward from the center chest. Press A to collect. | Solved plates rise again on return even with a pending chest. Retain the solved display and give the three modes distinct symbols. | mGBA · left-to-right clear and chamber reload · `src/handoff_events.c#1215`
R23 **Block Template** | Compare the 5 × 5 work area with the three target squares to the east. | Stand next to a block and press A to push it. Stripes limit movement to one axis. Copy the target pattern. Select resets the board. | One regional reward from the center chest. Press A to collect. | Tiny rug patches on a separate grid are hard to compare with the board. Put the target outlines directly under the blocks. | mGBA · solved board 765 in five assisted pushes. Checked all 768 stored solutions separately. · `src/handoff_events.c#379`
R24 **Block Maze** | Locate the gold goal and movable blocks. | Push with A, respecting striped axes. Select resets. The last push that creates a path can finish the room before the player steps on the goal. | One regional reward from the center chest. Press A to collect. | The clue asks the player to reach the target. Say “Open a path” or wait for the player to arrive. | mGBA · solved board 1520 in two assisted pushes. Checked all 760 stored solutions separately. · `src/handoff_events.c#379`
R25 **Regional censers** | Go north to a row of three dark posts on floor medallions. The outer two are 256 pixels apart. | Face each post and use the Grail Lamp or Fire Rod to light it. There is no time limit. | One regional reward from the center chest. Press A to collect. | All three are off screen on entry. Once solved they return dark, even after payment. Preserve the lit state, match the Forest bowl silhouette and add a count with arrows to missing targets. | mGBA · both tools, chest, return before and after collection, and relighting tested · `src/handoff_events.c#1159`
R26 **Clean-up** | Look for webs, dust or both. | Burn six webs with the Lamp or Fire Rod, clear six dust piles with the Gust Jar, or clear all twelve if both sets appear. | One regional reward from the center chest. Press A to collect. | Without fire the room can request dust even without a jar. Show a missing-tool hint and a count for each material. | mGBA · six webs burned with the Lamp and prize collected · `src/handoff_events.c#1012`
R27 **Survival** | Enter the arena. The exit allows retreat. | Stay alive for 1,200 updates. Press A by the chest while avoiding surviving enemies. | One regional reward. | Three enemies remained after collection. Clear them on the final tick as in the Forest and show a countdown. | mGBA · assisted health, timed completion and collection · `src/handoff_events.c#1389`
R28 **Portal Trial** | Approach the portal arena. | Clear three waves. Press A at the center chest, then A again at the same spot to travel if a non-blue pocket is available. | Regional reward and pocket access. If both Ocarina and Cloak are missing, the trial supplies a Cloak. | The chest covers the travel point. Reveal a distinct portal after collection and show where it leads. | mGBA · early travel denied, three waves cleared and paired portal entered · `src/handoff_events.c#1290`
R29 **Secret Pocket** | Travel from a completed Portal Trial, or unlock a blue pocket by fusion. | Defeat three waves. After completion use A at the south portal to leave. | One regional reward from the center chest. Press A to collect. | Match the return portal to its entrance and name the destination before transport. | mGBA · portal return tested. Separately cleared the pocket and claimed the prize with assisted positioning and health. · `src/handoff_events.c#1301`
R30 **Boss trial** | Identify the Great Curd Jelly, Storm Curd Jelly or Great Brine Octorok. | Peel a jelly’s coat with gusts or repeated attacks, avoiding charged contact. Strike the Octorok between recoveries. Fire at the frozen tail is optional. | Tier 2 regional reward. Press A at the chest. | The generic hint asks for a strike during recovery, when the Octorok is immune. Signal the vulnerable phase for each boss separately. | mGBA · sword cleared the Great Brine Octorok and A collected the prize with assisted positioning and health · `src/handoff_events.c#1143`
R31 **Golden Fusion** | Bring the Flow half and all three statue halves to the two brass stands. | Use A at both stands in either order. The barrier opens. Use A between them for the prize. | One regional reward. | Put four ownership marks on the stands and dim only missing halves so the next errand is clear. | mGBA · tested missing halves, opened both barriers, collected the prize and revisited · `src/handoff_events.c#1302`

### Mechanism rooms

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
R32 **Storeroom** | Find the statue two squares below the pressure plate. | Face the statue, hold R and walk north to push it onto the plate. Leave it there and walk through the north gate. | Step on the gold mark for one tier 1 regional reward. | Add a groove between the statue and plate to distinguish it from the other movable furniture. | mGBA · gate blocked walking and Cloak, then opened after pushing the statue · `src/handoff_objects.c#174`
R33 **Three vaults** | Identify the guardian, Big Key and fire doors. The room provides a Big Key. | Defeat both guardians for the main vault. Press R at the key door. Aim Lamp or Rod fire directly at the center door. | Step on the gold mark for one tier 1 regional reward. The two side prizes pay 20 gilt each. | Lighting the pedestal or switch leaves the door shut. Tie them to the door or remove them. Killing a guardian can also reset a paid cache. Store the cache flags separately from enemy counts. | mGBA · tested all three fire targets and reproduced a second 20-gilt payout · `src/handoff_objects.c#180`
R34 **Ferry** | Wait on the bank beside the water, pit or lava. | Board the broad middle of the moving platform. Ride north and step off at the far bank. | Step on the gold mark for one tier 1 regional reward. | Highlight the safe boarding strip and flash the landing lip when the ferry docks. | mGBA · entrance and clue checked. Solution reviewed in code. · `src/handoff_objects.c#187`
R35 **Wind gallery** | Wait for the steam to pause. | Step into the rising swirl to cross the pit. Avoid the rotating fire bar and chain on the far bank. | Step on the gold mark for one tier 1 regional reward. | Point the swirl toward its landing tile. Telegraph steam with a brief puff before it can hurt the player. | mGBA · entrance and clue checked. Solution reviewed in code. · `src/handoff_objects.c#193`
R36 **Dry garden** | Bring a bottle filled with water. | Press R facing the loose stair, pour water onto the root and press R facing the vane. Go through the north seal. | Step on the gold mark for one tier 1 regional reward. | The eligibility check accepts an empty bottle. Show a water droplet at the root and a refill hint if needed. | mGBA · revealed the ladder, watered the root and turned the vane · `src/handoff_objects.c#199`
R37 **Paired stairs** | Find the paired stair or violet pad. | Face a connector and press R to reach the upper pocket. Keep moving across trapdoors. Return through a matching connector. | Step on the gold mark for one tier 1 regional reward. | Use matching endpoint symbols on each pair and show a crack just before each trapdoor falls. | mGBA · entrance and clue checked. Solution reviewed in code. · `src/handoff_objects.c#203`
R38 **Raised bridge** | Locate the handle on the near bank. | Press R facing the handle. Walk north across the raised span. | Step on the gold mark for one tier 1 regional reward. | A few broken planks leading toward the handle would make the missing crossing easier to spot. | mGBA · raised the bridge and walked to the prize · `src/handoff_objects.c#210`
R39 **Lever crypt** | Bring Power Bracelets or the Fourfold Sword. | Use R at all three handles. The heavy one needs the bracelets or an active sword copy. Use R with the Farm and Graveyard Keys at their optional vaults. | Step on the gold mark for one tier 1 regional reward. Each side vault offers 20 gilt. | Add a weight icon to the heavy handle and put the matching key emblem over each optional doorway. | mGBA · entrance and clue checked. Solution reviewed in code. · `src/handoff_objects.c#214`
R40 **Mirror shrine** | Equip the Mirror Shield and stand south of the ray. | Face north and hold the shield up to reflect the beam into its receiver. Walk through the opened gate. | Step on the gold mark for one tier 1 regional reward. | Add a facing mark to the correct floor tile and a bright line from the beam to the receiver. | mGBA · reflected the ray and walked through the opened gate · `src/handoff_objects.c#225`
R41 **Echo Roots** | Bring the Fourfold Sword to the pink pads. | Charge the sword and walk across the pads to form copies. Cover three plates at once. Stand on the jar and press R to shrink for the side gap or grow again. | Step on the gold mark for one tier 1 regional reward. The small passage holds a 20-gilt bonus. | Line up the formation pads with the pressure plates using faint tracks. Mark the small gap with the jar symbol. | mGBA · shrank and grew, formed copies and opened the gate · `src/handoff_objects.c#229`
R42 **Three tool seals** | Equip the Cane of Pacci and a bow. | Flip the pot with the cane, shoot the eye, then strike the far handle with a sword, boomerang or clod launched by the Gust Jar. | Step on the gold mark for one tier 1 regional reward. | Three small emblems above the gate could distinguish the actual locks from the extra light switch and door. | mGBA · sword, arrow and cane activated the three separate locks · `src/handoff_objects.c#236`
R43 **Frozen cellar** | Bring the Fire Rod or both Mineral Water and the Grail Lamp. | Melt the large ice with the Rod or Mineral Water. Use Lamp or Rod on the frozen flower. Burn the web or use the Gust Jar. | Step on the gold mark for one tier 1 regional reward. | Mark the large ice differently from the flower. Players need a clear cue that the Lamp works on only one of them. | mGBA · three Fire Rod hits on separate targets released the gate · `src/handoff_objects.c#243`

### Traversal rooms

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
R44 **Railway** | Find the cart beside a round stop. | Use A to board. Press A again to request a stop. Riding to the far station unlocks the cache. | Press A at the unlocked cache for 100 gilt. | Show a queued-stop icon above the cart so a delayed dismount feels intentional. | mGBA · interior entrance and exit checked. Field crossing and one-time payment tested. · `src/handoff_mobility.c#124`
R45 **Overpass** | Find the ramp leading onto the upper span. | Walk from ramp to opposite ramp for the main reward. Cross beneath the span on the low bank for the second one. | Press A at the unlocked cache for 100 gilt. The lower cache pays another 20 gilt. | Add shadows beneath the deck and different symbols at the high and low approaches. | mGBA · interior entrance and exit checked. Field crossing and one-time payment tested. · `src/handoff_mobility.c#129`
R46 **Parachute shelf** | Stand on the arrow at the launch shelf. | Press R to launch. Steer left and right, hold Up to slow the descent or use A to fold. Land on the lower shelf. | Press A at the unlocked cache for 100 gilt. | Show the landing zone and a short strip of steering hints during the first descent. | mGBA · interior entrance and exit checked. Field crossing and one-time payment tested. · `src/handoff_mobility.c#133`

## NPCs and services

### The Drain

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
N01 **Drain Wizard** | North bank, east of the mountain ladder. | Face the Wizard and press A. Advance the pages with A. | Gives Forest trial or Heart advice plus the current regional seal objective. | The portrait and staff stand out. Link the second page to the matching map marker so players can act on the coordinates. | Tested · opening dialogue · `src/npc.c:400 and src/handoff_events.c · handoff_chain_text`
N02 **Billious Peddler · Healing Petal** | Face the frog at the west counter and press A. | Select Healing Petal and press A with 10 gilt and missing health. | Restores up to two hearts. Full health blocks payment. Broken Bargain lowers the price to 7. | The new start has zero gilt and full health. A disabled row with a full-health hint would explain the first rejection. | Tested · controlled health and wallet · `src/npc.c:418–472`
N03 **Billious Peddler · Blightseeds** | The second counter row is visible before Bloom owns a seed bag. | Earn the bomb bag, then buy the bundle for 15 gilt. | Adds up to five bombs. Broken Bargain lowers the price to 11. A full bag blocks payment. | The bag requirement appears only after trying to buy. Show a lock with the trial name before purchase. | Tested · new game and upgraded bag · `src/npc.c:427–471`
N04 **Billious Peddler · Arrows** | The third row appears when Bloom owns the bow. | Pay 10 gilt with space in the quiver. | Adds up to ten arrows. Broken Bargain lowers the price to 7. A full quiver blocks payment. | Buying at 98 of 99 still charges the whole bundle price for one arrow. Preview the effective quantity for both ammunition types. | Tested · quiver, wallet and discount fixtures · `src/npc.c:427–471 and src/handoff_events.c · handoff_shop_price`
N05 **Trophy Case** | Stand immediately south of the brass case beside the Wizard and face north. | Press A. L and R change tabs. A inspects, Select filters and Start opens Run Options from the index. | Tracks milestones, items, creatures and cards. Run Options can save an expedition or change its challenge settings. | The case is a service object. The small lettering on its sign competes with the bookshelf. Give it an A prompt on approach. | Tested · physical case, challenge settings and cold Continue · `src/cabinet.c:30 and src/arcade.c:469`

### Card traders

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
N06 **Trade prompt and card selection** | An available trader displays a floating card. A opens ordinary conversation or the shop. | Approach within 30 pixels on both axes and press Select. Browse with the D-pad and offer with A. B cancels. | The matching card spends one copy. Wrong offers preserve the collection. Each trader pays once per expedition. | The full bubble appears at 52 pixels. Select failed at 52, 45, 36 and 31 pixels south of the Peddler but worked at 30, 29 and 25. Use a distant teaser and show Select only in range. | Tested · eight measured positions and a wrong offer · `src/card_traders.c:17,75–79,109–151 and src/card_ui.c · trade`
N07 **Billious Peddler · card exchange** | The frog is ready on the first visit, even with an empty album. | Offer the common Blightseeds card, distinct from bomb ammunition. | Boomerang. Owning it already changes payment to 100 gilt. | The counter explains Select. The card screen names the request but does not disclose the reward before spending. Add the reward to the match prompt. | Tested · normal award. Duplicate fallback verified in code · `src/card_traders.c:27–36,119–137`
N08 **Moss Archivist** | A Forest field trader. Four enemy defeats unlock trading. A explains the requirement. | Offer the uncommon Quill Moth card, then press A at the nearby cache. | 100 gilt directly and 100 more from the separate cache, subject to the wallet cap. | The green portrait and book distinguish this trader in the menu. Carry those features onto the small field sprite. | Tested · threshold, trade, cache and repeat prevention · `src/card_traders.c:27–75 and src/handoff_field.inc:270–273`
N09 **Brook Locksmith** | Another Forest trader. No trade on visit one. On visit two, the shop rests for the last 120 of each 480 run updates. Visit three removes the time gate. | Offer the rare Blighted Tree card. Return to the nearby pocket entrance. | Opens a real pocket door and keeps it unlocked. | A visit counts when the room loads. The player cannot tell whether to wait or leave from the sprite alone. Add a resting pose and a distinct blue key. | Tested · first refusal, timed rest, reopening and door access · `src/card_traders.c:62–108 and src/regional_content.c · regional_content_door_open`
N10 **Rind Collector** | A Cream terrace trader. Defeat 15 enemies before trading. | Offer the ultra-rare Blight Heart card. Fight the Golden Rope released on that terrace. | The 64 HP golden enemy awards 200 gilt and one Heart Piece. The encounter persists until won. A bridge also opens on layouts with an island. | The field sprite matches both Forest traders. Give the Collector a red hood and show the golden enemy reward before the player commits the rare card. | Tested · kill gate, trade, encounter, return and cold Continue · `src/card_traders.c:27–75 and src/handoff_field.inc:331–337`
N11 **Rind Collector · island cache** | Some Cream layouts have a small island beside the trader. Seed 4 places it in cell 11. | Complete the Blight Heart trade, cross the raised bridge and collect the separately spawned item. | A one-time item at the field cache. On seed 4 it was Sword Beam at (408, 270), ten tiles east of the crossing. | Leaving before pickup can erase the reward. The game marks it claimed when it spawns. Keep the rolled reward pending until collection and point to the actual cache. | Tested · matched collect and leave branches, seed 4 · `src/handoff_field.inc:86–91,339–340 and src/legacy_items.c:307–313,416–423`

### Forest folk

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
N12 **Hermit Knight** | Find the snail knight in his glade and face him. | Press A to accept. Clear every foe in this glade and speak again. | One key, two large gilt pickups worth 20 total and a quest card. Pick up the loose rewards. | The knight and the Forest heart seller share the same world sprite and portrait. Give the seller a coin purse and a Heart Piece sign. | Tested · dialogue and quest probe · `src/npc.c:41,390,474–502 and src/objects.c:312`
N13 **Weeping Nun** | Look for the purple-robed figure in the Forest. | Press A for the direction and room coordinates. Bring back the marked relic and speak again. | Consumes the relic, adds a permanent heart for the run, refills health and awards a quest card. | Her portrait and direction are clear. Preserve the room coordinates in the active quest display so players can recover them away from the giver. | Tested · dialogue, relic retrieval and health increase · `src/npc.c:503–532`
N14 **Blind Gardener** | Find the blindfolded keeper near the four unlit censers. | Press A for the count. Use the Grail Lamp facing each censer. Speak again when all four burn. | One key, 10 gilt on the ground and a quest card. | This is a four-censer field task. The dark fixtures need silhouettes and flame sockets that read against the Forest floor. Add a fourth visible counter mark. | Tested · four successful ignitions and key payout · `src/npc.c:533–560 and src/objects.c:312`
N15 **Stranger · Forest shrine** | The keeper inside a Forest mystery room uses the Hermit Knight sprite. | Face the keeper and press A with 10 gilt. The purchase is immediate. | One Heart Piece and an event card. Four pieces add one heart and refill health. A repeat visit cannot buy another. | The first A spends money if affordable. Show the price and ask for a choice before taking it. Differentiate this keeper from the Knight. | Tested · 9 gilt refused, 10 accepted, repeat blocked · `src/npc.c:561 and src/myst.c:549–557`

### Regional contacts

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
N16 **Local task giver** | One rotating regional task is chosen per seed. A small hooded figure marks its field location. | Approach and press A to start immediately. Talk again for instructions. Follow the specific task in the quest list. | Most field tasks grant points, a card and a reward at a separate cache. Courier delivery pays directly. | The same sprite is used for the three traders, a courier destination and a heart seller. Add visible job badges and a brief before accepting a timed task. | Tested · Scavenger dialogue and completion · `src/regional_content.c:222–232 and src/handoff_field.inc:92–116,255–268,387`
N17 **Courier recipient** | The active courier directs Bloom to the other region’s entry room. | Bring the parcel to the destination figure and press A within 18 pixels. | Parcel removed, 30 points, one reward and quest credit. | The recipient looks like the giver. Show a sealed envelope above the destination until delivery and keep the route hint visible. | Tested · cross-region delivery after a cold Continue · `src/handoff_field.inc:117,233–238,387`
N18 **Stranger · regional chamber** | A hooded merchant stands on the central disc. The book gives the price. | Approach and press A with 10 gilt. | One immediate Heart Piece and an event card. A separate random prize becomes claimable after leaving and re-entering. | The keeper covers the chest. A second A says the stranger is at peace. Remove the extra chest or expose it at a distinct tile and make it usable immediately. | Tested · seed 0xB4A7, Forest cell 0, site 88, including re-entry · `src/handoff_events.c · finish, claim and HS_NPC`

### Cream guides

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
N19 **Terrace guide · Marked rock** | A local guide on a Cream terrace. A seed selects the appearance and advice. | Stand beside the guide on the same level and press A. Advance to the second page. | The Grip Bracelet supports climbing. Hits can cause a fall and some drops cross several terraces. | Add a wall-mark symbol to the dialogue so players can connect the advice to the climbable surface. | Tested · guide dialogue on 0x04E5367B · `src/cream_runtime.c:393–405,470–473`
N20 **Terrace guide · Purple silk** | A local guide on a Cream terrace. A seed selects the appearance and advice. | Stand beside the guide on the same level and press A. Advance to the second page. | A flame clears silk. Bright veins indicate the approach to the peak. | Give the guide a flame badge and refer to the actual lamp or rod the player can equip. | Tested · guide dialogue on 0xB4A7 · `src/cream_runtime.c:393–405,470–473`
N21 **Terrace guide · Cave and summit** | A local guide on a Cream terrace. A seed selects the appearance and advice. | Stand beside the guide on the same level and press A. Advance to the second page. | Caves connect distant shelves. Use Pacci on the Wyrm’s head, then attack the core. | The final hint omits the counterattack. Show the charge pose and tell Bloom to dodge before recasting. | Tested · guide dialogue on 0xB4A7 · `src/cream_runtime.c:393–405,470–473`

### Retired content

Code and name | Where | Action | Result | Review | Evidence and source
--- | --- | --- | --- | --- | ---
N22 **Former Annex service desks** | Older material lists a gift desk, Three Beds, Peddler Exchange, Card & Seal Broker, Trophy & Entitlements, Quiet Hint, optional challenges and a four-step contract desk. | The Annex lobby has no normal player entrance. The new build removes the gift selection. | The Drain hosts the Wizard, Peddler and Trophy Case. Current traders, quests, contracts and challenges occur in the playable regions. | Keep the old desks out of onboarding and public feature counts. Do not direct players to an inn or six-item shop. | Retired · source and active route review · `README.md · The Drain and src/handoff_events.c · HS_HUB`
