# QUICKSTART Roadmap

> **New to this project? Read `docs/HANDOFF.md` first.** It and its three
> companions (`HANDOFF_GAME.md`, `HANDOFF_STATUS.md`, `HANDOFF_ISSUES.md`)
> summarise the game, the current state, the known traps and the working
> constraints. This roadmap is the authoritative long-form record - the
> handoff tells you which entry of it to read.


Streamlined for the forward-direction reassessment (Aug 2026). This
document is forward-looking only: it holds the vision, the outstanding
work, and the open problems. Everything already shipped - the completed
feature log, the architecture reference, the resolved-bug writeups - is
stashed verbatim in `docs/QUICKSTART_ARCHIVE.md` (code comments citing
"roadmap sec N" refer to the numbering there). Measured room data lives in
`docs/QUICKSTART_ROOM_SURVEY.md`, budgets in `docs/QUICKSTART_BUDGET.md`,
the reusable-content catalog in `docs/QUICKSTART_VANILLA_INVENTORY.md`.

## 1. Vision and direction

**The game.** A roguelite inside the vanilla Minish Cap world. Each run:
an item-selection phase in the hub, then out into the overworld to
explore, power up, and find the run's objective; heavy randomization
around a small mandatory spine; lots of optional ? events.

**The meta loop is the game.** Early save-file: limited item variety,
limited regions, limited ? event kinds, capped difficulty - room to learn
the vocabulary. Aggregated score across runs crosses benchmarks that
unlock new items, powerups, event kinds, quests, and regions. Wins raise
difficulty and deepen the run.

**Kinstones are the key economy.** Enemies drop pieces; fusing at a gated
door opens a new ? room for the rest of the run. Always-open doors keep
some events reachable regardless. The economy tightens as difficulty
rises: abundant early, grind-worthy later.

**The overworld keeps its vanilla layout**; the randomization lives
behind the doors - which room a door leads to and what happens inside it.
Same map every run, different world behind it.

**Where the build stands, in one line:** the run loop (hub, free-roam
seven-region ring, endless waves, bosses, Earth Element hunt, win/reset),
the kinstone economy, three ? room systems with nine event kinds, the
shop, quests, fourteen charms/curses, the map and compass, the hub inn's
rest, the hub trophy case browsing all 70 obtainable things, and a
six-tier enemy roster driving composition-built waves are live and
probe-verified; what follows is what is NOT yet built.

**Tooling note:** `emu.py`'s `snap()` now works against both mgba python
builds. The pip wheel (0.10.2) exposes `Image.save_png(file)` where a
source build exposes `to_pil()`, and every screenshot probe was failing on
the wheel until the helper learned both.

**Shipped since the last roadmap pass (Aug 2026), for orientation:** F10's
MAP and COMPASS; the hub inn's REST half; D2's persistent living-enemy
count; the switch-puzzle repair (placement off the doorway, and the
sprite-less lever replaced with a real crystal switch); the difficulty
rework (size-normalized escalation, per-family live caps, a GFX sheet
budget in place of the kind cap, ten composition archetypes, a retuned
curve); and the roster expansion to six tiers - 57 of the game's 102 enemy
ids, an Elites tier that doubles as the miniboss pool, and weapon gating
for enemies a sword cannot kill. The reasoning behind the last two lives
in the Wave Composition Study artifact.

**High-level goals for the next phase, in priority terms:**

1. **Make the win condition worthy of the meta loop** - win-condition
   variety (F7) is the single biggest missing piece of the vision, and it
   is blocked on the key-item reachability logic, which is therefore the
   most important unstarted design work in the project.
2. **Make the meta loop visible** - largely DONE now. The MAP and COMPASS
   (F10) shipped, so a run can be read off the pause screen, and the
   trophy case shipped, so the player can browse all 70 things this mode
   can give them and read what each one does. What is left is the
   entitlement half: while `QUICKSTART_UNLOCKS_ENABLED` is 0 the case
   shows what has been FOUND, not what has been unlocked.
3. **Content breadth as data entry** - the tables, checker, and budget
   docs exist precisely so new events, quests, and regions are rows plus
   surveys. Spend breadth effort only through that machinery.
4. **Depth before breadth stays the rule.** The ring stays at seven
   regions until a full playthrough is smooth. Every fix is a general
   mechanism, not a per-room special case.
5. **Measurement before allowlists.** Nothing spawns somewhere it has not
   been watched working; nothing is tuned without a probe.

## 2. Outstanding features

Ordered roughly by how much of the vision each unblocks.

### 2.0 The Fountain of Sacrifice (SHIPPED Aug 2026)

**Built as designed below, plus per-run rotation.** What shipped: the
graveyard Great Fairy chamber skips its site dispatch and runs the
sacrifice instead. A Zelda-sprite host at the fountain edge explains the
deal (custom strings 229-233). Eight items are strewn as liftable
`SHOP_ITEM` props on fixed pedestal spots; WHICH eight rotates per run -
the top 8 of the player's eligible inventory ranked by an avalanche hash
of (run_seed, item id), so two runs with near-identical seeds still get
different spreads (a plain xor hash measurably did not rotate - the
multiply-xorshift-multiply mix is load-bearing). Eligibility excludes all
swords, bottles, quest keys, and the Earth Element. Carrying a prop into
the summoning-circle box consumes it: inventory slot zeroed (equipped
slots included), the ItemForSale teardown mirrored, and the tier-scaled
return resolved on the spot - commons roll punish/nothing/common,
uncommons small-punish/uncommon/rare, rares always pay and can pay
double. Props the player puts down (outside the circle) respawn on their
pedestals via the same maintain loop the shop uses.

The original research record, kept for the design rationale:

The user's pitch: in a Great Fairy fountain room, the player's items lie
strewn across the floor; a sprite asks for a sacrifice; the player picks
one up and gives it to the fountain, loses it, and receives a tier-scaled
return - commons risk punishment or nothing, uncommons break even or
better, rares only ever pay out (up to two rares).

**Every part of it maps onto machinery this mode already ships, verified
by probe:**

- *Items strewn as carryable props*: `SHOP_ITEM` (ItemForSale) renders
  ANY item id as a liftable pedestal prop - the run's own shop spawns
  them dynamically (`QuickStartSpawnShopItem`) and the player lifts and
  carries them in play every day. Probed: three arbitrary item ids
  spawned and rendered as props inside the graveyard fairy chamber
  (scratchpad sacrifice_strew.png). Strewing the inventory = enumerate
  owned eligible items, spawn one prop each.
- *"Throw it into the fountain"*: ItemForSale has no throw arc (its drop
  snaps it home - sub_080819B4), so v1 should trigger on CARRY-INTO-THE
  -POOL-BOX: while `gPlayerEntity.carriedEntity` is one of our props and
  the player stands in the fountain-edge box, pressing the drop button
  consumes it - splash FX + SFX_WATER_SPLASH, delete prop, done. Reads
  as tossing it in, needs zero new engine mechanics. (A true pot-style
  throw arc means a new carry class or patching ItemForSale's drop path
  - possible, not worth v1.)
- *Losing the item*: SetInventoryValue(item, 0) - the F1c handicap
  system already strips and restores whole kits including button slots,
  so removal incl. the equipped-item edge is proven code.
- *Tier of the offering*: sQuickStartTiers carries every item's
  COMMON/UNCOMMON/RARE band - direct lookup, the same table the
  boomerang-shadowing check reads.
- *The returns*: QuickStartDrawAtTier for prizes (two rares = two calls,
  dropped at the player's feet like everything now); the F1c stake
  machinery already implements the punishments (rupee loss, heart loss,
  charm loss); heart-container loss is a stats.maxHealth write.
- *The asking sprite*: the proven talkable-NPC + TEXT_CUSTOM strings
  (merchant/sign machinery), not a live GREAT_FAIRY object (unverified
  AI).

**The two real constraints found:**

1. *GFX budget*: each unique strewn item costs a sprite sheet; a full
   20-item inventory will not fit the 44-slot table. Strew a curated
   draw of at most ~8-10 eligible items per visit (fairy rooms are
   otherwise empty, so that fits comfortably), or rotate per visit.
2. *Curation*: never strew the sword (an endless-wave run without one
   can brick), active quest keys, or the Earth Element. An ELIGIBLE
   predicate over the tier table's categories covers this.

**Suggested placement**: upgrade the existing QS_EVENT_FAIRY site kind -
the site-kind field is full at 8, and the plain two-heal-fairies payout
is the weakest event in the vocabulary; the fountain-sacrifice is a
strict upgrade for the same bit, and its extra byte can roll
"plain fairies vs sacrifice" per site if both should coexist.

### 2.1 Win-condition variety (F7) - SHIPPED (Aug 2026), carriers live

**The banked design is built.** Every run rolls a WIN CARRIER alongside
the element region - an even three-way draw from the run seed through the
avalanche mix (measured first with Random() % 3: over 18 pinned
sequential seeds it returned only {WAVE, QUEST}, alternating with seed
parity, and BOSS never landed once - the fountain's near-identical-seeds
lesson, again):

- **WAVE** - the classic, byte-for-byte: clear the element region's
  first wave and the Element drops at the reward spot.
- **BOSS** - the element region's wave loop deals a Chuchu Boss from its
  very first wave and keeps dealing one until it falls; the kill latches
  a per-run bit, feeds `gSave.boss_kills` (the score formula's feeder at
  last), fires the "It is freed!" hint, and the Element appears. The
  element-REGION draw is restricted at roll time to the boss allowlist
  (with an any-candidate pre-check so the roll can never spin on an empty
  distance-2 intersection - unsatisfiable falls back to WAVE). Beaten
  detection is a sighting-then-absence latch (room flag 45 + the corpse
  filter), guarded against quest population swaps.
- **QUEST** - the run's pot quest is forced to host in the element region
  and completing it (unfailable - the pot hunt has no clock) frees the
  Element. The completion hint tells the player where to look, because
  unlike a wave clear they may be far from the reward spot.

The final-region Ezlo hint names the actual trigger per carrier (strings
12/234/235). Both non-wave unlocks persist for the run once earned; the
boss deal self-heals through the existing owed/deferral machinery and
re-deals on every fresh visit until beaten. Both roadmap bars hold:
no carrier can stall the run, and every carrier's payout spot is the
region's own verified reward spot.

**What this deliberately does NOT yet include**: the ? room carrier (the
fourth of the banked design - it needs a per-site reachability argument
the key-item runtime will eventually provide), and the full route-bill
runtime (roll a route per run, price its kit) - the reachability MODEL
below stands ready for both.

The original prerequisite record:

- **The prerequisite - key-item reachability logic. THE MODEL NOW EXISTS**
  (user survey, Aug 2026), in `tools/quickstart/overworld_paths.py`. The
  user's framing is what unlocked it: *standing at one entrance of an
  overworld region, what does the player need to reach another entrance of
  the same region?* Everything else - which regions a run visits, where
  its win conditions sit, which key items it must therefore hand out -
  falls out of that.
  **Three tables.** PORTS+LINKS: where each region's entrances are and what
  is on the other side. Not invented - every port is a real
  `WARP_TYPE_BORDER` row in transitions.c or a real scroll seam between
  two AREA_HYRULE_FIELD rooms read out of `gAreaRoomHeaders`, and the
  user's compass naming lands on them exactly (their "ENE" is
  `TRANSITION_SHAPE_BORDER_EAST_NORTH`). All 19 ports of the four
  surveyed regions matched a real edge, with nothing left over.
  TRAVERSAL: the user's survey, entered verbatim, and DIRECTED - Lon Lon's
  ESE->WNW wants Roc's Cape while WNW->ESE takes Cape, Flippers or the
  Pacci Cane, and nothing in Trilby reaches its North exit at all.
  GATES: regions that cost an item to stand in whatever route you take
  (Royal Valley/Lantern, Lake Hylia/Flippers, Crenel/Grip Ring, Castor
  Wilds/Cape or Ladder).
  **Requirements are disjunctive normal form** - alternative terms, each a
  set of items all of which are needed. AND-ing multiplies out and drops
  superset terms, so a route's bill comes out as the shortest kits that
  actually work. A generated route reports its bill directly: three
  regions from Castle Garden costs nothing, or a sword, or Cape/Flippers,
  or bombs+sword; five regions converges on bombs+sword+Cape/Flippers.
  **What it found, and what shipped because of it.** The model showed that
  five NHF traversals - between them every route to the WNW port, which is
  the only door to Royal Valley - were priced in a level-3 blade the
  weapon ladder never reached: the tier table stopped at
  `ITEM_RED_SWORD`. Nothing about either table looks wrong on its own;
  side by side, a region falls off the map. **The Tempered Sword
  (`ITEM_BLUE_SWORD`) is now a RARE drop gated behind the White Sword**
  (`QS_REQ_RED_SWORD`), so the ladder can only be climbed upward - the run
  cannot deal the third rung first and then equip a downgrade over it.
  Every traversal in the survey is now walkable with a kit a run can
  assemble.
  Adding it meant a catalog row, and the catalog's name and description
  strings are indexed arithmetically off `gCustomStrings`, so the fourteen
  non-catalog strings above them moved up by two. The three sites that
  refer to those by literal number (the Tingle payout, `sQuickStartHintPool`,
  and the wind-crest sign script) moved with them, and all seven moved
  strings were read back out of the built ROM to confirm they resolve to
  the right text.
  **The survey is now complete but for two pairs** (EH `W->N`, WW `E->N`),
  after the user filled in NHF's WSW row, all of SHF, and one crossing each
  for Eastern Hills and Western Wood. Castle Garden costs nothing to
  cross; Castor Wilds is gated on Cape or Pegasus Boots (not a Ladder -
  that is not an item) and its SWS exit is open now that its Kinstone gate
  is being removed, though nothing yet records what lies on the other side
  of it.
  What is left to build once the table is complete: the runtime half - roll
  a route per run from the run seed, distribute the win conditions along
  it, and refuse to place one behind a bill the run cannot fill.
- **Banked design from the paused attempt** (reverted cleanly): a per-run
  2-bit carrier draw (wave/boss/quest/? room), each carrier restricting
  the element-region draw to regions where it can pay out; boss carrier
  forces the boss wave until beaten with a self-healing counter gate;
  quest carrier puts the Element in the pot quest's hidden pot; a global
  Element despawn refresh; per-carrier Ezlo final-hint variants. Every
  carrier must clear two bars: a "cannot stall the run" argument and a
  "provably reachable" argument.

### 2.2 The meta layer's missing surfaces

- **The unlock system is currently SWITCHED OFF** (user's call, Aug 2026:
  "all items/rooms/features should be available random options at all
  levels"). `QUICKSTART_UNLOCKS_ENABLED` is 0, so `QuickStartIsUnlocked`
  returns TRUE for everything; the rules table, the score and win counters
  and every call site are untouched, so turning it back on is one line.
  Note what this means for the vision: the meta loop's *content* gating is
  gone, and only the difficulty counter still varies with wins. Both items
  below are therefore paused rather than dropped.
- ~~Unlocks viewer (B4 / #52)~~ **SHIPPED, as Carlov's trophy case** (the
  user's call, Aug 2026: repurpose the vanilla trophy case so the player
  can browse everything they have unlocked, with a description of what
  each thing DOES). What went in:
  - **A 70-row catalog** (`sQuickStartCatalog`, game.c) covering
    everything this mode can hand the player: the Earth Element, the
    ordinary pickups (hearts, three rupee sizes, bomb and arrow refills,
    Kinstone pieces, fairies), the nine reward-tier rewards, fifteen
    weapons and tools, nine key items, all eight sword skills, six stat
    upgrades, and all fourteen charms and curses. Grouped by category,
    because the vanilla list has no headings of its own and grouping IS
    the structure the player sees.
  - **A discovery ledger in `gSave.figurines`** - vanilla's 288-bit
    figurine bitset, which this mode never used (no Carlov, no lotto,
    `figurineCount` never leaves 0). That choice is what made the re-skin
    small: the menu's own ownership test is `ReadBit(gSave.figurines,
    idx)` and needed no change at all. On persistence, now PROVEN through
    a power cycle (`tools/quickstart/ledger_cycle.py`): set a ledger bit,
    call the game's own WriteSaveFile, hard-reset the core (EWRAM wiped,
    EEPROM kept), walk the boot flow again - the bit comes back, a
    neighbor byte stays 0, and the bit is verifiably absent between the
    reset and the reload, so it came from EEPROM rather than surviving
    RAM. The case can honestly be described as a permanent record, with
    the ordinary save-semantics caveat: a discovery reaches EEPROM at the
    NEXT save write (run start and the win path both call WriteSaveFile),
    so powering off mid-run loses discoveries made since the last one.
    No code path in the tree clears the array - the run wipe covers
    `gSave.inventory`, `gSave.kinstones` and named flag ranges only.
  - **Marking at the one chokepoint** - `GiveItem`, via the existing
    `QuickStartNoteFoodItem` hook, so ground pickups, chest payouts, hub
    selections and scripted gives all record themselves. The three bottle
    charms are marked separately in `QuickStartNoteCharm`, because a
    charm arrives as a filled BOTTLE and the id GiveItem sees is a
    bottle.
  - **The case itself is the vanilla object**, FIGURINE_DEVICE type 0,
    standing on Floor 3 at tile (3,3) - the west end of the spawn room's
    hall, clear of the sign, the item row and the arrival spot. It keeps
    its own "Check" prompt and its own MenuFadeIn(7, 0xff); only its
    SHOP07_TANA story gating had to be bypassed.
  - **Deferred: the picture pane.** It draws `gFigurines[idx]`, per-
    figurine art, which for an item catalog would show an arbitrary
    figurine per row - worse than nothing, so it is suppressed under
    QUICKSTART. The obvious follow-up is the item's own inventory icon
    (`DrawDirect` + `gSpriteAnimations_322`, as the pause menu does), but
    that sheet is not among the ones this screen loads and half the
    catalog - hearts, rupees, refills, skills - has no inventory icon at
    all.
  - **One real bug found and fixed on the way**: the case registers in
    the SHARED interaction candidate list once at init, because Carlov's
    back room has nothing else competing for a slot. The hub's spawn room
    does, and once the case lost its slot it was dead for the visit -
    checkable-looking and permanently silent. Measured: it opened on a
    clean boot and never again after a single ground-item pickup in the
    same room. It now re-arms whenever it finds itself off the list.
  - Note for whoever adds a catalog row: the name block, the description
    block and the table are three parallel lists indexed arithmetically.
    A compile-time check catches the pair running past the 256-entry
    `gCustomStrings` ceiling (the catalog uses 61-200 of it), but nothing
    can catch them falling out of order.
  - Still true: with `QUICKSTART_UNLOCKS_ENABLED` at 0 the case shows
    DISCOVERY, not entitlement - a row lights when the player has held
    the thing, which is what a trophy case has always meant. If the
    unlock system comes back, a second dimension (locked/unlocked vs
    found/not-found) is a design question to answer then.
- **Unlock benchmark values.** PAUSED. The thresholds were always
  placeholder and were never tuned against real play (Decision 2), which
  is part of why switching the system off costs so little today.

### 2.3 Quests

- ~~Scavenger hunt's other two hide modes (F1)~~ **SHIPPED, both.** The
  thief no longer always bolts from the giver: a third of hunts hide it
  under a BUSH (cut it out) and a third BURY it in soft earth (Mole
  Mitts), decided when the giver spawns in the host room - the roll
  happens wherever the player first walks, so the host's tiles are only
  scannable then. Hidden hunts start the clock with NOTHING released:
  35 seconds (vs the chase's 25) covering the search, the region's own
  wave still up ("searching under fire" is the mode's texture), and the
  pack - thief AND swarm - bursts out of the hide tile the moment it
  transforms. Never found = the same FAILED branch, F1c stake included.
  **The survey work turned into predicates, not tables.** A
  slash-everything diff over North Hyrule Field
  (solid-before/open-after is what separates a bush from trampled grass)
  identified tile types 427-431 (collision 0x0f) as THE cuttable-shrub
  class - present by the hundreds in every named region
  (`tools/quickstart/hide_survey.py`) - and diggable ground is simply
  `actTiles == TILE_ACT_DIG (0xd)`, which exists ONLY in the three
  Eastern Hills rooms, so buried is rare by geography on top of its Mole
  Mitts gate. The runtime picker ring-scans from the quest's own drawn
  spot for the nearest qualifying tile and degrades mode by mode down to
  the carrier chase, so no region needed a hand-built table and a region
  with no bushes simply never offers one.
  **Detection is the predicate itself**: the monitor re-tests the
  recorded tile each frame, and "no longer a bush / no longer diggable"
  IS the find - no new event plumbing, and a room reload correctly
  regrows an unfound hiding place. Verified end to end in the emulator
  (`tools/quickstart/hide_check.py`): bush mode rolls, hides at a real
  bush tile, Begin arms the search clock with no Keaton out,
  transforming the tile releases thief-plus-swarm there, the kill wins
  and pays, and the timeout control fails with the stake path; the
  buried leg does the same in Eastern Hills off a real 0xd tile with
  Mole Mitts granted. The sword's power to transform exactly these tile
  types is the diff probe's own already-proven half.
- ~~Quest clocks are too generous~~ **SHIPPED** (the user, Aug 2026: "the
  quests need to be more difficult in general"). The Keaton chase went
  60s -> 25s ("about half or less"); the hunt quest went 45s -> 30s AND
  4-8 enemies -> 7-13, which takes it from ~7 seconds per kill to ~2.3 at
  the top of the curve. Both offer texts quote the new number, and the
  pack ceiling is still inside the entity budget because the pack is one
  kind and the placer already stops at the GFX reserve. What is NOT tuned
  is what happens on a LOSS - that is F1c below, and it is the half that
  makes a tight clock mean something.
- ~~Difficulty-scaled failure stakes (F1c)~~ **SHIPPED**, on both timed
  quests at once (they share the clock, the mark bit and now the stake).
  The ladder: difficulty 0-3 free, 4-7 costs 50 rupees, 8-11 costs 100
  rupees and half your current hearts, 12 costs 200 rupees, half your
  hearts, and one held food charm - or, with no charm to take, a run-long
  curse goes on instead. Both announced rules hold: the giver scripts
  branch on `QuickStartStakeIs*` and show the tier's own stake line after
  the offer (strings 217-219), and `QuickStartApplyFailureStake()`
  returns the failure string for the strongest thing it actually took
  (220-223), so a broke player is never told they lost rupees they never
  had. The tier is LATCHED at quest start (the freed 75-76 hunt-slot
  bits) so a stake can't grow after it was announced. Taking a charm is
  the top tier's item loss on purpose: charms can never strand a run the
  way traversal items could, and the cleared inventory bit puts the charm
  back in the draw pool. Health never goes below two hearts, and a player
  at two hearts or less is spared the health hit entirely. Verified by
  calling the shipped functions in the ROM at all four tiers plus both
  edge cases (charmless tier 3 -> curse; low-health tier 2 -> spared) -
  six for six. The cage puzzle's timeout is the natural next caller.
  One build trap found: this libgcc has no `__umodsi3`, so an unsigned
  modulo is a LINK error - mask to 15 bits and use signed `%`.
- ~~Hide-and-seek stealth quest (F2)~~ **SHIPPED, as "the watch".** A
  giver posts a line of watchmen across their region and asks the player to
  reach their partner on the far side without being seen. 40 seconds; get
  there and the partner pays a RARE draw at the player's feet; get caught
  in a cone, or run out of clock, and the shared F1c stake applies. It is
  the fourth quest sibling and the first that is not a fight - the region's
  own wave is suspended for the duration (`QuickStartQuestSwapActive`),
  because sneaking past sentries while a wave chases you is a fight with
  extra steps.

  **The watchmen do not walk, they TURN**, and that is a deliberate
  departure from the brief below. Sweeping sentries beat patrolling ones on
  three counts, and the third decided it: a facing is *readable* on a GBA
  screen where a moving cone is not; a stationary sentry cannot walk into a
  wall, off a ledge or into an arena's one-tile neck, none of which the
  region offset tables were surveyed to guarantee; and a sweep needs **no
  per-entity state at all**. game.o gets no .data/.bss, so there is nowhere
  to keep a patrol cursor - but a facing that is a pure function of the
  frame counter and the sentry's own fixed tile needs no storage, and is
  therefore exactly reload-safe: leave the region and come back and every
  sentry resumes the facing it would have had, because nothing was stored
  to go stale. Identity is position, like the fusers and the other two
  givers.

  Everything - giver, watchmen, partner - is the ZELDA npc kind, so the
  whole quest costs **one gfx sheet**. State is bank 11 offsets 143-156,
  the run the extension slots gave back when they moved into the QUICKSTART
  window, and the host is a plain five-bit field because the block was
  allocated after the pool passed sixteen rows.

  Verified end to end in the emulator
  (`tools/quickstart/stealth_check.py`), four legs: the giver spawns in the
  drawn host region; Begin places the line and the partner with a live
  `GUARD_LINE_OF_SIGHT` emitter parented to each watchman; the sentries
  sweep through all four facings over 420 frames; and both endings fire -
  standing in a cone flips the quest FAILED, standing with the partner
  flips it WON. The research record that made it cheap:

- **F2 research. ANSWERED: YES, it transplants** - and to exactly the entity kind the fake would have
  used. Vanilla's guard sight is not AI in the guard at all: it is a
  self-contained projectile pair (`GUARD_LINE_OF_SIGHT`, projectile 12).
  An invisible emitter rides its parent's position and, while the parent
  is on screen, fires a short-lived invisible ray every 4 ticks in the
  parent's `knockbackDirection` (with a small angular jitter); rays die
  on wall tiles - real occlusion - and a ray touching the player writes
  `parent->type = 0xff`. That byte IS the "spotted!" signal; everything
  else in the vanilla sneak rooms is scripted response.
  Verified live (`tools/quickstart/los_check.py`): attached to a plain
  ZELDA npc - the same kind every quest giver already is - in an
  ordinary room, the player is spotted standing in the facing line and
  NOT spotted standing behind, and the effective sight range brackets
  between 60 and 70px (call it four tiles), which is vanilla's own
  close-quarters sneaking feel. Two wiring notes for the build: the
  parent must have a real `collisionLayer` (offset 0x38 - probes that
  write 0x1d are setting gustJarTolerance and measuring nothing), and
  the emitter needs `parent` plus `subtimer=60` set at spawn, exactly as
  guard.c does. The build is now: patrol rows from a table (walk the
  NPC, keep knockbackDirection = walk direction), the emitter attached,
  and the quest monitor polling the patroller's type byte for 0xff.

### 2.4 Events and puzzles

- ~~The switch puzzle's window is trivial, and switches spawn under the
  cage pots~~ **SHIPPED** (both halves of a user report, Aug 2026). The
  window is no longer a flat 8-seconds-falling-to-4: it is priced in
  TILES OF TRAVEL from the switch that was pulled to the cage, measured
  against Link's real walking speed (1.20 px/frame, ~14 frames per tile -
  `walkspeed.py`), times a per-tile allowance that tightens from 22
  frames at difficulty 0 to 15 at difficulty 12. Measured over 24 forced
  deals: slack runs 1.55x-1.91x a straight walk at difficulty 0 and
  1.05x-1.30x at difficulty 12, where the old window was 3-8x whatever
  the deal happened to require. The decoy variant, which used to open the
  cage permanently on a correct guess, now runs the same clock at DOUBLE
  length - its pull is one-shot, so a lapse there cannot be re-pulled.
  The placement half: switches are dealt at least 5 tiles from the cage
  (relaxing to a hard floor of 2 in rooms too cramped for it), the cage
  ring now refuses to spawn a pot on a switch tile, and the switch search
  clamps to the outer-3 door band rather than the cage's 5.5-tile margin -
  that margin is sized for a 3x3 ring and was collapsing every small cave
  onto the 2-tile floor. Same 24 deals: zero buried switches.
- **Switch puzzles 3-6** (pilot order agreed with the user; 1 and 2
  shipped): ~~*hold everything down*~~ **#3 SHIPPED as the LINGER
  PLATES**, the third deal of the switch site's per-visit roll (an even
  three-way now: gate / decoy / plates). Two pressure plates, one dealt
  ahead of the player and one across the cage; both must be down AT
  ONCE, and a plate stays down 300 frames (tightening 12/difficulty
  step) after the player steps off - the linger IS the clock, and the
  sprint between the plates crosses the prize. One honest deviation from
  the sketch: "thrown weights" died on contact with vanilla - a thrown
  pot SHATTERS, and the only vanilla plate-weights are pushable statues,
  which can wedge irreversibly in a dealt room - so the simultaneity
  pressure moved into the linger instead, and nothing in the puzzle can
  soft-lock (a short deal in a cramped room degrades the same way every
  cage does: trap pots are liftable). Built as a type2-gated variant
  inside vanilla's own pressurePlate.c - type2 = linger>>4, vanilla
  plates (type2 0) untouched - with the same room-flag plumbing the
  switches use (bits 104-105). Verified end to end in the emulator
  (tools/quickstart/plates_check.py): the deal renders (PRESSURE_PLATE
  is a real entity sprite - doctrine 6 satisfied, screenshot taken),
  stepping on presses, both-down opens the cage, and the control run
  that waits out the linger finds the cage still shut. Two probe traps
  reconfirmed on the way: an open textbox makes PlayerCanBeMoved()
  false, so IsCollidingPlayer refuses a player standing squarely ON the
  plate - dismiss hints before measuring; and in a SMALL room the
  mirrored anchor clamps onto the first one, dealing the plates adjacent
  (trivial but survivable - larger rooms spread them).
  ~~*watch the eyes*~~ **#4 SHIPPED as the BLINK SEQUENCE**, the fourth
  deal of the site's per-visit roll (now an even four-way). Three switches
  blink one after another; repeat the order to open the cage; a wrong press
  darkens everything and starts over, and at difficulty 8+ it also costs
  the F1c stake, once per visit.

  **The display and the input share one channel, and that is the whole
  design.** A LIGHTABLE_SWITCH's frameIndex is mirrored from its flag every
  frame (`sub_0809EABC`, called from Action1), so writing the flag from C
  *lights the switch* - the blink comes free, with no new object and no new
  sprite, which matters because doctrine 6 says a fixture that is not a
  real entity sprite will not render in overworld tilesets. But the
  player's hit toggles that same flag. So the loop is split and only one
  side owns the flags at a time: 192 frames of SHOW (three 48-frame blinks
  plus a dark beat) where the game writes them and progress is pinned at
  zero, then 432 frames of INPUT where the player does.

  The clock is `gRoomTransition.frameCount`, which free-runs and is never
  reset, so the sequence **loops forever** rather than playing once. That
  is deliberate and it is also forced: there is nowhere to store a "the
  show started at frame N" timestamp - game.o gets no .data/.bss and the
  site's own eight-flag window is full - and a looping show is kinder
  anyway. Running out of the input window mid-sequence resets progress,
  which is the pressure.

  Two pieces of storage came from noticing something was already there.
  The **variant** is two bits, not two booleans: `flagBase + 1` (decoy) and
  `flagBase + 7` (plates) had a fourth combination that was simply never
  dealt, so a fourth puzzle needed no new room flag. The **puzzle's own
  state** (drawn permutation, progress, stake-taken) went to room flags
  108-113, above the four switch/plate toggle bits - `gRoomVars.flags` has
  416 bits against an origin of 256, so that is free room rather than a
  squeeze. A room that cannot hold three switches degrades to the
  single-switch gate, the same way the linger plates already do.

  Still open: *the burning wick* (HELD until key-item logic - fire-gated by
  design), *overworld switch links* (a plate in one named region opens a
  grate in another; ambitious, gives the compass something to point at).
- **Phase D cheap events** - ~~survive-N-seconds~~ **SHIPPED** as the
  pilot, exactly as recommended (smallest diff, reuses the wave spawner
  and the quests' HUD clock). It shares QS_EVENT_WAVES' kind value the way
  the two switch puzzles share QS_EVENT_GATE's: one combat-room visit in
  three deals "stand your ground" instead of the 3-wave gauntlet, decided
  per visit (the room state is per-visit anyway). The clock is 20s + 1s
  per difficulty point - it scales UP because the pressure does: the
  spawner re-runs whenever the room thins below three live enemies, capped
  by the same global 28-enemy budget as everything else. Win = the clock,
  not the body count; the survivors scatter and the prize drops from the
  same QS_CAT_DROP pool a chest pays. Three sharp edges handled: the
  variant is never dealt while a timed quest owns the shared clock; a
  seam crossing (Grimblade) resumes the live attempt rather than
  re-flipping it; and an abandoned attempt's clock is swept by the ring
  monitor the moment the player is seen back in a region room (one
  documented cosmetic leak: warping straight home freezes the HUD clock
  until the next region visit). Verified in the emulator end to end: deal
  rate, ticking, enemy spawns, the win branch clearing the room and
  dropping the prize, and the abandon sweep.
  Still open from the same list: switch rooms, bombable-wall treasure,
  pot-room variants, boss-rush. One constraint any switch-driven event
  inherits: build it on LIGHTABLE_SWITCH, never HITTABLE_LEVER - the
  lever has no sprite at all and paints its art as room tiles, so it only
  renders in dungeon tilesets (see doctrine 6).
- ~~Tingle's kinstone events~~ **SHIPPED** (the user, Aug 2026: "Tingle
  should be there and the player can fuse Kinstones with them. If they
  fuse correctly, they should receive a heart container"). Built on the
  fuser machinery rather than as a new system - a Tingle is a fuser with
  a different sprite and our own payout, so it scatters over the same
  per-region spot list, uses the same script and hitbox, and retires the
  same way once fused. Standing in Trilby Highlands, so the region that
  gained a dig-cave event also gained a reason to walk it.
  - **Which fusion is the design.** KINSTONE_2A, whose vanilla world
    event adds another Goron to the line in Goron Cave's main chamber -
    a content-site room whose vanilla occupants are swept every frame.
    The fusion's own payload is therefore inert here, which is what a
    fusion should be when the reward is ours to give. This mode listed
    2A as an ordinary fuser once and dropped it for being pointless;
    pointless is the property being reused.
  - The sprite is the real `TINGLE_SIBLINGS`, whose definition carries
    four forms each with a genuine entity sprite. `StartCutscene` sets
    ENT_SCRIPTED, which routes its update down the same scripted branch
    the ZELDA fusers take, so none of its vanilla talking logic gets a
    say.
  - Verified: Tingle stands at Trilby local (40,584); forcing the fusion
    latches the payout bit and drops a Heart Container at (40,612).
  - Open, if more Tingles are wanted: only four `GF_TINGLE_PAID_BIT`
    slots exist, and each new one needs a fusion whose vanilla payload is
    equally inert - that search is the work, not the wiring.
- **Mole Mitts dig caves as ? event sites - the first one SHIPPED, and
  the recipe for the rest** (the user, Aug 2026: "convert this mole mitts
  cave to a ? event... a general way of implementing ? events in mole
  mitt caves as we add more overworld regions"). A dig cave turns out to
  need no new machinery at all: it is an ordinary content-site row. What
  it needs is two measurements, and both have to be taken rather than
  read off the map data:
  1. **The reachable interior, flooded from the arrival tile.**
     `AREA_DIG_CAVES` is a single 480x960 map shared by four rooms, so a
     raw collision dump spans rooms the player cannot walk to and will
     happily suggest a content spot in a different room. Trilby's flooded
     to 27 tiles, tx 7-18 by ty 3-8 against a room origin of (0,640) - a
     winding corridor with ZERO tiles of full 3x3 elbow room, which is
     what makes it a KINDS_SMALL site: a pot cage or a wave has nowhere
     to stand. Expect most dig caves to come out this cramped.
  2. **Whether its overworld mouth sits in a one-way pocket**, because if
     it does, the cave's exit is also the region's descent (see the
     Trilby ladder entry in Known bugs).
  Shipped row: `{ AREA_DIG_CAVES, ROOM_DIG_CAVES_TRILBY_HIGHLANDS,
  QUICKSTART_KINDS_SMALL, 184, 104 }`, checker-verified ("landed, spots
  OK, 1 chest spawn verified"). `tools/quickstart/digcave_survey.py` is
  the survey - re-run it per cave rather than guessing.
  One trap worth carrying: the first spot tried was the cave's far end,
  which a "put it as deep as possible" rule picks - and the invariant
  checker rejected it, correctly, because a wall segment separates it
  from the entrance's own run and only a side passage joins them. In a
  27-tile corridor "deep" is three tiles. Take the spot from the run the
  arrival opens into, and let the checker have the last word.
- **Phase D medium events**: kill-quota bounties (counters exist; needs a
  giver NPC), carry-item-to-NPC (open question: do held objects survive a
  room transition? if not, keep giver and receiver in one region), Great
  Fairy fountain gamble, Mole Mitts dig rooms, more Minish-layer sites.

### 2.4b Wave composition - what is left after the Aug 2026 rework

The escalation clock, per-kind live caps, the sheet budget, the archetype
builder and the retuned curve all shipped together; the study behind them
is the Wave Composition Study artifact. What it identified and did NOT
build:

**FRAME RATE (Aug 2026, user report: "the game is slowing down
significantly on certain enemy waves... specifically in the very large
areas, like North/South Hyrule field", with drops "into the single
frames-per-second" on an iPhone 15). FIXED, and the number that fixes it
is measured.**

The measurement needs no instrumentation. `main.c`'s loop does
`gMain.ticks++`, runs the frame, then waits for VBlank; when the work
overruns, that wait lands on the VBlank *after* next, so ticks advances
once per two hardware frames. `60 * ticks / frames` is therefore the real
frame rate, read out of RAM - `tools/quickstart/fps_probe.py`. Control for
the method: a room load, which certainly overruns, reads 54.8fps with 26
stalled frames of 300.

North Hyrule Field, difficulty 12, live enemy count *held fixed* for the
window, player walking so the room scrolls:

| enemies | entities | avg fps | worst 30-frame window |
|--------:|---------:|--------:|----------------------:|
| 16 | 33 | 60.0 | 60.0 |
| 24 | 41 | 60.0 | 60.0 |
| 28 | 45 | 60.0 | 60.0 |
| 32 | 49 | 59.4 | 54.0 |
| 36 | 53 | 57.2 | 44.0 |
| 40 | 57 | 54.6 | 34.0 |
| 44 | 61 | 52.0 | 30.0 |
| 50 | 67 | 52.0 | 30.0 |

Three findings, in order of usefulness:

1. **The knee is between 28 and 32 enemies**, and past 44 it pins at 30fps
   because the frame has simply doubled. `QUICKSTART_MAX_LIVE_ENEMIES` is
   28 - a GLOBAL ceiling, because the frame budget belongs to the console
   rather than to any room, and it counts what is already alive rather
   than just this wave's own head count (waves overlap; two capped waves
   stacked are an uncapped room).
2. **Scrolling is the other half of it.** At 50 enemies standing still the
   room can still hold 60fps; walking - the tile-buffer rebuild and BG DMA
   a scrolling room does every frame - is what pushes the same wave over.
   That is exactly why the report named the large areas: small rooms do
   not scroll, so enemy work has the whole frame to itself.
3. **It was one room's problem.** North Hyrule Field is the biggest in the
   ring (775 squares against South Hyrule Field's 651) and the only region
   whose waves actually reached the old cap of 50; South Hyrule Field tops
   out at 29 by itself and Lon Lon at 30, which is why those two measured
   clean and this one did not. VARIETY turned out not to matter at all -
   the 50-enemy waves were fifty of ONE kind (a swarm archetype at 150%),
   and cost the same per body as mixed waves of the same size.

After: every region holds 60.0fps walking and 60.0 walking diagonally,
room-locked, at difficulty 12. Two rooms (Lon Lon, Western Woods North)
sit at 59.6-59.7 with three or four stalled frames in 600 - visible only
to the counter.

A method note worth keeping: the first "after" run showed Castle Garden at
10fps and Lon Lon holding 48 enemies, which looked like the fix failing.
Both were the player walking out of the room mid-sample - a room load, not
a frame cost. Frame-rate samples have to assert the room did not change.

- ~~Themed draws~~ **SHIPPED.** One wave in four rolls a theme (fire,
  ice, undead, bug, aviary) and every archetype slot prefers roster
  entries tagged with it - on-theme-and-on-role first, then on-theme,
  then the old role/any ladder - so the cast reads as a designed
  encounter while the shape still owns the structure. Thirty rows are
  tagged; the tags are honest where the bestiary is (bugs, birds, ghosts
  and bones, things on fire) and visual where it is not (the ICE set
  beyond the ice Wizzrobe is the blue/cold cast, because a wave of blue
  things led by an ice mage reads as an ice encounter, which is a
  theme's whole job). A preference, never a guarantee: a tier with
  nothing on-theme degrades to the ordinary draw, so a theme can never
  starve a wave or smuggle in power. The `theme` field trails the struct
  so only tagged rows spell it. Verified by calling the shipped
  QuickStartDrawRole from the emulator (callrom grew stack-argument
  support for it): 40 of 40 themed draws returned on-theme entries at a
  tier where the theme exists on every level; the theme-0 control drew
  the ordinary mix.
- **Weapon-gated enemies are a mechanic worth using on purpose.** Spark
  (boomerang) and Lakitu (Cane of Pacci) currently only appear once the
  player holds their answer, which keeps waves clearable. The same field
  could gate a whole encounter behind a tool as a reward for having found
  it - but note the reverse risk: it makes those enemies invisible on runs
  that never draw the item, so it is a rationing tool, not a difficulty one.
- **Grow the Elite roster.** Seven entries, four of them Darknut forms.
  Wall Master would fit thematically if its warp destination were ever
  defined for our rooms, and Octorok Boss could serve if the entity cost
  of its macro were acceptable in a cleared room.
- **Elite points.** The study proposed a per-difficulty allowance pricing
  heavies against each other (Darknut 3, Wizzrobe 2, ...). Shipped instead
  as per-family live caps, which covers the reported problem more simply.
  Revisit only if heavies need to trade off against EACH OTHER rather than
  each having its own ceiling.
- ~~Per-region sheet budgets~~ **SHIPPED**, with Castle Garden as its
  first and so far only row (8 sheets against the global 12). The table
  is `sQuickStartRegionSheetBudgets`; adding a region is one row. Re-run
  the checker's `--gfx` tier after any roster or archetype change - that
  tier is what caught this, and it is the cheapest of the three emulator
  tiers to run on its own.
- **Archetype tuning by measurement.** Weights were chosen by judgement,
  not measured play. Once a full run is played at the new curve, revisit
  which shapes appear too often or too rarely.

### 2.5 Bosses

- **Multi-boss and boss+wave combos (F6).** Measured: two bosses fit a
  cleared room, three are marginal, none fit a live diff-12 wave.
  **THE GATE IS OPEN, and it immediately found something.**
  `tools/quickstart/boss_kill.py` engages a family for real and kills it.
  The dual-engaged case measures CLEAN in two of the three allowlisted
  rooms - Castle Garden and Eastern Hills North: two families, both at
  intro stage 9 and out of subAction 0, both zeroed on the same frame,
  both fully gone, player still responsive, same room. No softlock, so
  #125 stays not-reproduced against ENGAGED bosses now, not just idle ones.

  **Lon Lon Ranch does NOT pass the dual case**, and the failure is
  specific: with one family it engages at frame 1027 and dies clean like
  everywhere else, but with two, the second family never finishes its
  intro (measured to 5000 frames: stages [7, 2], subActions [0, 3] - one
  live, one parked in the intro dispatcher). The two Helpers are distinct
  (0x020364f0 and 0x02036530), so it is NOT a shared-scratch collision;
  the likely suspect is the +/-48px dual placement around that region's
  reward spot. **Multi-boss must not ship for Lon Lon until that is
  understood** - and the room-by-room split is the reason the gate was
  worth opening rather than assuming.

  Escort-roster combos ship as a per-boss field once measured (blue
  chuchu + ice wizzrobes is the thematic shortlist head).

  **The recorded diagnosis of why the harness could not do this was
  wrong, and the truth is much simpler.** The note said the engaged fight
  ignores sword taps at 1 hp because "the peel wants real contact windows
  the dumb driver doesn't hit". Measured: the family had never engaged at
  all. Its intro is a nine-stage machine on the body's `Helper` (unk_03),
  and stages 1 and 2 are gated on the PLAYER'S action byte -
  `sub_08026328` waits for `action != PLAYER_ROOMTRANSITION`,
  `sub_08026358` for `action != PLAYER_ROOM_EXIT`. A warped-in player sits
  in PLAYER_ROOMTRANSITION (action 22) and never leaves on its own, so the
  intro parked at stage 1 *for as long as anyone watched* - 1500 frames -
  and every piece stayed at action 1 / subAction 0. subAction 0 is the
  intro dispatcher and is the one subAction that never calls the peel
  handler, so no sword tap could ever have registered. The old driver was
  hitting an inert stack.

  The fix is one line of driver: **walk**. Give the player ordinary
  movement input and action 22 drops to 1, the intro runs 1 -> 3 -> 5 -> 9,
  and the fight engages at ~frame 1027.

  This also revises trap #1 from the region-vetting entry below. An
  undismissed textbox does freeze the stage machine, but pressing A was
  only ever fixing this by accident - it nudges the player out of the
  transition action. The general rule is the useful one: **the boss intro
  will not start until the player is in a normal action state**, and
  warping alone never puts them there.

  What is real in that harness and what is not, because a probe that blurs
  it is worthless: the engagement is real (the shipped intro machine,
  driven by ordinary input); the peel is real (contacts written the way
  the collision system writes them, with the shipped `sub_08027AA4` doing
  everything downstream, and iframes respected so a contact counts once
  per swing); the FINAL BLOW is `health := 0`, because the collision
  system rather than the receiving entity subtracts health, so a forged
  contact cannot do it. Everything after the zero is the shipped death
  path, which is what the dual question is about.

  One race worth knowing: a peel in flight writes
  `super->child->health = 0xff`, so a single zero landing on the wrong
  frame is undone and the family walks away immortal - killing after a
  300-frame peel worked while killing after 1200 frames left all five
  pieces standing. The driver re-zeros for half a second to cover it.

  And one near-miss worth recording as doctrine: the first run of the
  responsiveness check reported the player FROZEN after the kill, which
  would have been a softlock finding. A no-boss control in the same room
  refused three of the same four directions - the spot is simply hemmed
  in. **Test all four directions and pass on any**; a one-direction
  movement check invents softlocks.
- **New boss forms.** Octorok Boss is the next-cheapest per the vanilla
  inventory's boss ladder. Gleerok/Mazaal/Big Octorok each need a damage
  audit, an arena audit (Mazaal is a multi-entity macro and wants a
  dedicated room), and a budget measurement. None are "just spawn it" -
  the blue chuchu, the cheapest case, surfaced three latent bugs.
- ~~Boss spawns for the paused regions~~ **Lon Lon Ranch and Eastern
  Hills North ADDED** (the two named candidates), vetted with
  `tools/quickstart/boss_region.py` to PARITY with Castle Garden - the
  control everyone has watched work in real play. Per room: the family
  composes at the reward spot, the intro finishes and the fight engages
  at the same frame count as the control, a mid-intro seam scroll
  neither locks the game nor strands the player (both directions), and
  the mid-fight screenshot shows the boss actually fighting in the room.
  The small seam-scroll rooms (EH South 480x208, EH Center 480x256) stay
  boss-free; EH North is 480x544.
  **Three traps the harness ate so the next vetting doesn't:** (1) an
  undismissed textbox freezes the boss's whole stage machine while the
  player can still walk - a probe that never presses A measures a paused
  game, and the "boss" it sees is an invisible, inert, sword-carvable
  stack that looks exactly like "this room can't host it". (2) Standing
  inside the boss gets the player swallowed, and out here the swallow's
  spit-out has no arena respawn - measured, it dumped the player at
  world (0,0) in a DIFFERENT room. Real players fight from sword range,
  so the driver does too - but this is a real vanilla-mechanism edge
  worth its own look someday. (3) A fence between the entrance and a
  seam reads as a lockup to a blind march - pick crossing columns from
  the collision map.
  **Bar not yet met by the harness anywhere, control included:** killing
  an ENGAGED boss by script. The engaged fight ignores plain sword taps
  at 1 hp (the peel wants real contact windows the dumb driver doesn't
  hit); Castle Garden fails this leg identically, so it measures the
  harness, not the rooms.
- **Boss cadence sanity check.** The deferred-spawn fix made the 10% roll
  real for the first time; mid-region bosses were previously ~never.
  After some play, reassess whether 10% + deferral FEELS right (Decision 6).

### 2.6 Economy and items

- **Kinstone drop curve (C4).** Both rate cuts so far are flat
  placeholders. The probe to build: play N seeds' worth of waves with the
  real droptable, count pieces by shape, measure stall risk (every gate
  shape maps to exactly one piece id, so a run can in principle stall on
  one unlucky shape). Then set the curve so expected pieces cover ~60-70%
  of a region's gates per run. Kinstone specificity model is Decision 3.
- **Sword upgrades in the pools - the level-2 sword is IN** (uncommon
  weapons/tools, per the user, Aug 2026), and every reward spawner now
  goes through the shared `QuickStartSpawnRewardEntity` /
  `QuickStartRewardDelivered` pair. The Green/Blue/Four Sword are one row
  each in `QuickStartItemNeedsDirectGrant` whenever they are wanted.
  Correction worth carrying: this file long asserted that equipment has no
  ground-item form and that `CreateObject(GROUND_ITEM, ITEM_RED_SWORD)`
  never creates an entity. A clean-room probe disproved it - the entity is
  created and the sword sprite renders on the floor. The swords stay on
  the grant path anyway, because that is already how the miniboss payout
  delivers one and because GiveItem is the unambiguous way to make an
  equipment upgrade apply.
- ~~Last unused charm idea (F4)~~ **SHIPPED.** Rare-reward-chance-up is
  the Mysterious Shells (`ITEM_SHELLS`), a vanilla collectible this mode
  never used. It re-cuts the tier roll from 60/30/10 to 40/40/20 - rare
  loot doubles - and is one read in `QuickStartDrawItem`, exactly as
  predicted. That closes the original F4 wish list; boss-chance-up stays
  deliberately rejected. Note for the next charm: the food flag block had
  to move (496-508 was about to collide with the D2 alive counts) and now
  lives at 581+, and the announcement strings are no longer contiguous -
  the fourteenth uses string 59 because 46 is the inn's first bed offer.
- **Carlov's lotto machine as a shell sink - A FEATURE TO BUILD (the
  user's call, Aug 2026; research DONE, see below).** Yes, and the gamble
  curve underneath it is good enough to keep as-is.

  **Read this first: the Mysterious Shells are currently doing another
  job.** The luck charm IS `ITEM_SHELLS` - this mode carries all fourteen
  charms and curses on vanilla item ids that had no other role, and the
  shells were the fourteenth (`QuickStartNoteFoodItem`, `case
  ITEM_SHELLS: n = 13`). Vanilla's `GiveItem` still runs that item's own
  metadata action afterwards (`case 0x0e` -> `ModShells`), so **every
  luck-charm pickup silently banks one shell** - measured: shells 0 -> 1,
  charm bit 0 -> 1, figurineCount untouched. Harmless while nothing reads
  the counter; it becomes a design question the moment the machine
  exists, because one shell per charm pickup is far too slow to feed a
  gamble. Decide at build time: either shells get a real drop row of
  their own and the charm moves to some other unused item id, or the
  charm stays the coin and the machine's prices are set to that scarcity.

  What the machine is
  (`src/object/figurineDevice.c`, 828 lines):
  - `FIGURINE_DEVICE`, object id 34, **gfx 81 / sprite 183** - it carries
    a real entity sprite, so unlike the lever it renders in any tileset
    (doctrine 6). It also stamps `SPECIAL_TILE_34` across its three base
    tiles for collision, which is engine-special, not tileset art. It
    costs one GFX sheet slot wherever it stands.
  - **The bet IS the odds, one for one.** Base success chance is
    `100 * (unclaimed / available)` (`sub_0808826C`), and each extra
    shell wagered adds one percentage point
    (`newChance = prevChance + shellDifference`), capped at 100 and at
    the player's purse. UP/DOWN adjust the bet, R jumps by ten. A floor
    (15/12/9/6%) keeps a nearly-complete collection from being hopeless.
    That is a ready-made "spend a currency, buy your own odds" gamble -
    it needs no design work, only a new prize pool.
  - **The draw itself is one function**, `FigurineDevice_Draw`: it rolls
    `Random() % 100 < chance`, then walks the bit array for the first
    unowned (win) or owned (dud) index. A QUICKSTART branch there that
    calls `QuickStartDrawItem` and the shared reward helpers is the whole
    repurposing job. The state machine around it (bet prompt, pull,
    reveal, Carlov's lines) is untouched.
  - **The shells economy already exists in this mode.** The luck charm is
    `ITEM_SHELLS`, and its metadata action (`case 0x0e`, itemUtils.c)
    runs `ModShells` - so every luck-charm pickup is also banking one
    shell today, invisibly. Worth deciding deliberately: either the
    machine is the reason shells accumulate (then shells want their own
    drop row, not just the charm), or the charm keeps being the only
    source and the machine is a rare treat.
  - The two real costs: the reveal expects a FIGURINE index to display a
    figurine sprite, so either the prize shows a borrowed figurine
    picture or the reveal is replaced with an Ezlo line; and the machine
    is gated by `SHOP07_TANA` / `SHOP07_COMPLETE` local flags plus
    `gSave.available_figurines`, all of which a QUICKSTART placement has
    to set or bypass.
  Recommended home if built: the hub, beside the shop - a shell sink
  belongs where the player already spends.
- **Chest item control - choose and change what any chest holds (per the
  user, a feature to implement; research DONE).** Every chest kind is
  controllable. Small chests (SPECIAL_CHEST): contents come from the
  per-room `gSmallChests` RAM table (8 rows: tile, item, subtype,
  opened-flag) - inject a row and spawn the chest, which is exactly what
  the shipped chest lottery already does; a vanilla small chest's
  contents can be overwritten by rewriting its row after room load. Big
  chests (CHEST_SPAWNER, including every kinstone-fusion-revealed
  chest): the open handler (`sub_08084074`, chestSpawner.c) resolves the
  item from a BIG_CHEST tile-entity row in ROM room data matched by
  local flag - one QUICKSTART override table consulted there puts any
  fusion chest's contents under our control, and spawning a fresh
  always-open big chest is CHEST_SPAWNER type 4 plus an override row.
  The build: the override table + hook, an injection/overwrite helper
  the reward systems can call (tier-table draws included, so a chest can
  hold a rolled prize), and one probe check that CreateItemEntity-granted
  equipment (swords) survives the chest path. First clients once built:
  the fusion chests' payouts, the inn's two reward chests, and the
  chest-lottery prize finally living IN its chest.

### 2.7 The hub

- **The inn (Floor 2).** Rest is an INNKEEPER now, not three beds you had
  to stand on (the user, Aug 2026: "walking up to the beds and 'talking'
  to them is not intuitive"). It is vanilla's own inn, moved: Hyrule
  Town's Happy Hearth is run by Emma through `script_Emma`, one textbox
  offering three rooms at three prices with the choice returning through
  a JumpTable - all of which is reused, along with the TEXT_HAPPY_HEARTH
  dialogue. Ours are the prices (50/200/500, pushed in with
  SetMessageValue so the numbers shown are the ones charged) and what
  renting does: vanilla's branches walk the player off to a rented
  bedroom, ours heal 25%/50%/100% on the spot and play the sleep fade.
  The old alcove R-press is deleted.
  - **The keeper is a ZELDA-kind NPC, not the Emma sprite**, and that is
    a measured retreat. Emma was tried first and never answered: her own
    update calls `InitScriptForNPC` on action 0, which re-points her at
    the script her ROOM DATA names - and an NPC built with CreateNPC was
    placed by no room data, so the script `StartCutscene` had just
    attached went with it. Forcing her past that branch did not help.
    What the user asked to reuse is the inn, not the innkeeper's face.
    Giving her Emma's sprite is a follow-up for whoever works out what
    else her action-0 branch wants.
  - `MessageNoOverlap`, not vanilla's `MessageFromTarget`: the latter
    wants message-target state a room-data NPC has.
  - **Verified:** the keeper stands at Floor 2 local (120,104) and
    talking to her opens TEXT_HAPPY_HEARTH message 0x01 (textIndex
    0x4501) - the Happy Hearth greeting, rendered. **NOT verified:** the
    three-way choice, the charge and the heal, because no probe in this
    harness can advance a textbox - a control test on the known-good
    wind-crest signpost showed its box sitting in state 0x04 through
    eight A taps exactly like the innkeeper's. Every earlier NPC probe in
    this project only ever proved a box OPENS. The branch structure is
    copied from vanilla's working script and the three rest functions are
    linked (an undefined Call target would fail the link), but the rent
    path wants a playtest before it is trusted with the player's rupees.
    If it misbehaves, the user's own fallback - three sprites at the ends
    of the beds - is a smaller change than this one was.
  - Still open: the chest half of the spec - the two chest props between
    the alcoves holding a COMMON and an UNCOMMON reward - which rides the
    answered chest research above.
- ~~A permanent ocarina reminder outside the tower~~ **SHIPPED** (the
  user, Aug 2026). A seventh wanderer stands on the Cloud Tops at
  (488,440), one tile south of the wind crest itself at (488,424), so it
  is on the path anyone walking up to warp home already takes. It rides
  the hint table for the spawner and sweep-immunity that come with it,
  but its script names its own string rather than drawing from the pool -
  this line has to be said EVERY run, because it is the only place the
  game states out loud that a trip into the ring is not one-way.
  Verified: it stands there and speaks string 214 (textIndex 0xfed6).
  A probe note worth keeping: `AREA_CLOUD_TOPS` is 8, and a warp that
  misses lands in area 7 without complaining. Two earlier passes of this
  survey read `here() == (7,0)`, carried on regardless, and produced both
  a collision map of the wrong room and a confident "the signpost did not
  spawn". Assert the room before trusting anything measured in it.
- ~~Hint pool drawn per run (F5)~~ **SHIPPED.** Eighteen hints, six
  wanderers, dealt fresh each run: strings 20-25 (the original six) plus
  twelve new ones written against what the mode does NOW - the trophy
  case, Tingle, the dig caves, the switch-puzzle clock, one-attempt
  quests, charms-vs-curses - none of which existed when the first six
  were authored.
  - **Without replacement, without a shuffle or any storage.** Walking
    the pool with a fixed stride from a per-run base visits distinct
    entries as long as stride and pool size are coprime; 18 and 5 are, so
    six spots always draw six different hints. A compile-time check
    enforces that for whoever grows the pool - at 20 hints the stride
    would start repeating and the build stops instead.
  - The base comes from `gSave.run_seed`, not a rolled flag: already
    per-run, already saved, already what every other per-run draw derives
    from. A3's seed pin therefore reproduces the hint deal too.
  - The six scripts no longer name a string. They `Call
    QuickStartHubHintPick` (which works out which spot it is speaking for
    from the NPC's own position and sets `intVariable`) then
    `MessageNoOverlapVar` - the same pair vanilla uses for its own
    table-driven dialogue, and the reason the pool can live in game.c
    next to the spot table instead of being baked into six .inc files.
  - Verified end to end: seed 0x22 predicts string 212 for spot 0, and
    talking to that wanderer in the tower entrance resolves textIndex
    0xfed4 - TEXT_CUSTOM 212 - and renders it.

### 2.8 World structure

- ~~2-door pool door rewiring~~ **MOOT - the pool system is RETIRED**
  (user's call, Aug 2026: "we should be setting all entrances/exits/rooms
  as vanilla rooms now... retire that system ENTIRELY. Connections should
  now only be their vanilla connections, or they should be blocked
  entrances entirely"). Nothing draws a room from a pool any more, so
  there are no synthetic door pairs left to rewire and
  `docs/QUICKSTART_2DOOR_MAP.md` is history rather than a work plan.
  What that turned off, and what replaced it:
  - **North Hyrule Field's river crossing** (the two-way connector the
    user named). Off. Its west bank is inert ground now; its east bank
    turns out to have a REAL vanilla cave entrance behind it, which now
    fires normally into `AREA_CAVES` - verified, the room renders and has
    its ladder back.
  - **Castle Garden's northwest ladder** - BLOCKED, per the user. It was
    the last place the 1-door pool was still used for its original
    purpose; its vanilla destination is the Great Fairy cellar, which
    opens into Hyrule Castle, so blocking beat both alternatives.
  - **The shop's connection stays** (user's explicit call), and so does
    the hub hole. Neither is a ? room pool draw.
  - The pool tables, the room lists and the bank-position survey data are
    kept in-tree behind `QUICKSTART_POOL_CONNECTORS_ENABLED` rather than
    deleted: the coordinates are hand-walked ground truth, and a real
    river crossing would want exactly those two spots.
- **Regions beyond the ring (E).** Castor Wilds / Royal Valley each mean:
  un-block a border, extend the ring-room test, survey, add fusers,
  re-run region_crossings.py + the checker. The adjacency map and distance-2 element
  rule absorb new regions as one enum row plus edges. Routine now - a
  breadth call, not an engineering risk.
- ~~ROYAL VALLEY: surveyed and ready to wire~~ **IN THE POOL** (user, Aug
  2026). The ring is eight regions now. It is a one-way valve - in from
  North Hyrule Field at E, out to Trilby at S, no way back - and the
  room's own geometry is why.
  **Three components, not one** (`tools/quickstart/royal_valley_survey.py`).
  Main is 30x63 tiles holding three separate walkable spaces: the 42-tile
  pocket where NHF's `WEST_NORTH` border lands (tx 19-29, ty 36-40); the
  242-tile graveyard with Trilby's border in it (tx 4-28, ty 43-62); and a
  262-tile top part (tx 2-26, ty 23-40). The pocket drops into the
  graveyard over a ONE-TILE neck at tx 20, ty 41-42 whose collision reads
  0x29 rather than open floor - a ledge, downhill only. The top part is
  reachable only by solving the Lost Woods maze, and it does NOT contain
  the NHF border, so it is not a way back either. That is the user's
  "E to S free, S to E impossible", derived from the map rather than
  asserted.
  **The row, ready to paste**: the graveyard is the component on the
  route, so content belongs there - `roomSquares` 242, `maxEnemies` 18
  (242/13, the survey formula), 28 spawn spots with full 3x3 clearance at
  least three tiles apart, all listed by the survey. The top part would
  support 262/20 and 26 spots if it is ever wanted as bonus space behind
  the maze.
  **What wiring it needs, in order.**
  1. `transitions.c`: un-block North Hyrule Field's `WEST_NORTH` row (it is
     `#ifndef QUICKSTART` today). Royal Valley's OWN borders are unguarded
     already, so the ways out work the moment the player is inside.
     **Trilby's north row is open now**, per the user, and it had to be:
     that crossing was one-way in the worst possible direction. Royal
     Valley's row into Trilby lands the player at y=16 inside a **48-tile
     pocket** (tx 4-16, ty 0-4) that is a walkable component of its own -
     Trilby has 24 separate components and this one touches none of the
     other 23. Leaving Royal Valley was therefore a trap, not a shortcut.
     Opening the row needed a second thing as well: containment cancels a
     region room's transitions to anywhere unblessed, and Royal Valley is not
     in the pool yet, so `QuickStartIsPocketInteriorRoom` names it
     explicitly for now. That naming retires the day the region joins the
     pool. Both directions walked end to end.
     **Where it lands is a LEDGE, and that is fine** - corrected by the
     user after a collision flood said otherwise. The row puts the player
     at Trilby's y=16 in a 48-tile pocket at the top of the map that reads
     as a sealed component; walking off its south edge at tx 14, 15 or 16
     drops them to ty 9, inside the region's 334-tile main body. So Royal
     Valley connects to the Trilby region properly: drop in, walk back
     north to return.
  2. `game.c`: a `sQuickStartRegionPool` row, a `QS_REGION_*` enum entry, its
     adjacency edges (NHF and Trilby), and the pool-index mapping.
  3. ~~Containment decisions~~ **PARTLY DONE.** Four of Main's five vanilla
     doors are content sites now (user's call): **Dampe's house**, the
     **Great Fairy**, and the **two graves**. Each is a clean pocket with a
     border straight back to Main, all four checker-verified. The **Royal
     Crypt stays blocked**, also per the user - no site row, so containment
     keeps its door shut. Gina's grave is worth knowing about: its exit
     list carries a SECOND border, to Castle Garden Main, and Castle Garden
     is a region room, so the pocket rule lets that through - the room is a
     real shortcut out of Royal Valley rather than a dead end.
     Still open: **the Lost Woods maze**. Both its doors are unblessed, so
     the puzzle is scenery until someone decides otherwise.
  4. **The Lantern gate needs somewhere to live.** The route model treats
     it as the area's entry cost; nothing in the game enforces it yet, and
     a run that walks in without one wants checking before this ships.
  **What it buys**: Royal Valley turns up in 71 of 300 four-region routes
  and carries the heaviest bill in the graph - bombs + Lantern + Spin +
  the level-3 blade. That whole class of route was impossible before the
  Tempered Sword went in the pool this same session.
  **As shipped**: pool row 12 of a state block sized for exactly 12,
  `roomSquares` 242 and `maxEnemies` 18 over the graveyard component,
  entrance (296,856) and reward (184,904), 28 surveyed spawn spots. It is
  the eighth named region (`QS_REGION_RV`), adjacent to North Hyrule Field
  and Trilby. North Hyrule Field's `WEST_NORTH` border is open, which is
  the only way in. `QuickStartIsNamedRegionRoom` names it, so the temporary
  pocket-interior exception added for the Trilby seam is retired.
  Measured after wiring: mixed waves of 9-11 enemies at difficulty 0
  through 12, a steady 60fps walking, at least 12 free GFX slots at every
  difficulty, and the checker green.
  **Still open, and now live rather than theoretical**: the region is
  DARK - screenshotted, it paints the Lantern's small-radius overlay - and
  nothing gates the pool draw on holding a Lantern. A run drawn here
  without one plays in the dark. That is the first concrete thing the
  key-item reachability work has to decide.
  **The upper valley was empty, and is not any more** (user report). Royal
  Valley Main is FOUR separate walkable spaces, not the three the first
  survey found: 366 tiles north of the graveyard gate, 262 in the middle
  behind the Lost Woods maze, the 242-tile graveyard, and the 42-tile
  arrival pocket. Every spawn spot was in the graveyard, so the north was
  unpopulated by construction. It has 27 spots now, filtered by a gated
  zone (`sQuickStartGatedZones`) asking for the Graveyard Key - so nothing
  spawns behind the gate until the player can open it, and no wave becomes
  unclearable. The middle stays empty deliberately: the maze doors are
  still cancelled by containment, so anything placed there would be an
  enemy nobody can reach.
- **OVERWORLD KEYS ARE A HUNT NOW** (user, Aug 2026: "I want to restore the
  vanilla behavior of these keys and make it a goal for the player in our
  game to hunt down these keys").
  The Lon Lon Key used to be handed out at boot for a door that did not
  check it, while `QuickStartUnlockRanchHouseDoors` forced both ranch house
  doors open unconditionally. Both halves are gone: the key is a drop, the
  doors stay on vanilla's own script until the run finds one, and the two
  ranch house ? rooms are behind it again. The Graveyard Key gates Royal
  Valley's northern 366 tiles the same way.
  **Where a key may drop is the whole design.** The user's rule - "the key
  must not drop inside the region where it's needed... it could
  accidentally be placed somewhere inaccessible, for example as part of a ?
  room that is behind the door the key unlocks" - is enforced by
  `sQuickStartKeyRegions`, which names the REGIONS each key may appear in:
  the Lon Lon Key in North Hyrule Field, Trilby and Eastern Hills; the
  Graveyard Key in North Hyrule Field, Trilby and Royal Valley itself.
  Royal Valley is on its own list deliberately and safely - every spot
  outside the gate is in the valley's lower half, the gated zone keeps
  placements out of the north until the key is already held, and an owned
  key never draws again.
  **? rooms are wired in** (user: "now wire the ? rooms into the key drop
  regions too"), which closes the third of the user's three drop sources.
  A pocket interior is its own room, so a rule written against
  `gRoomControls` stopped applying the moment the player walked through a
  door - a cave hanging off Lon Lon Ranch looked like nowhere in
  particular. `sQuickStartRoomOwners` is that missing map: 49 pocket rooms,
  each with the region-bit mask of whatever region's door leads into it.
  It is DERIVED, not hand-listed - `tools/quickstart/room_owner.py` walks
  each named region's own `WARP_TYPE_AREA` doors transitively (never back
  out through a region room, or every pocket ends up owned by everything),
  its Minish holes via the SpecialWarpManager property chain, its
  `sQuickStartLinks` boxes, and the two scroll seams that carry no row
  anywhere. The walk partitions cleanly: no pocket in the pool comes out
  reachable from two regions.
  **Owning a region is not sufficient.** A pocket can be inside an allowed
  region and still sit behind that key's own gate, which is the exact
  accident the rule exists to prevent. Royal Valley Main is four
  disconnected pieces, and of its four ? rooms only the Great Fairy is in
  the lower half the player can walk out of - both graves are behind the
  graveyard gate and Dampe's house is behind the Lost Woods maze - so all
  three carry `sealedBy`. The ranch house halves carry it against the Lon
  Lon Key. (Melari's Mine's south-west room used to be the one content site
  with no owner at all, because the mine hung off nothing; the mine is a
  Mount Crenel pocket again and the room is owned by CREN.)
  **Verified against the ROM, not against a model.**
  `tools/quickstart/key_regions.py` warps into 17 rooms and calls the
  shipped `QuickStartKeyRegionAllowed` directly, expected answer per case,
  plus an ungated item each time so a room that refuses everything cannot
  pass as a room that correctly refuses keys. Earlier: the boot inventory
  no longer carries the Lon Lon Key, and the gated zone provably controls
  where enemies spawn (zone asking for an item the player always holds, 6
  of 11 enemies north of the gate; asking for the key, none). The doors
  themselves still want a playtest.
- **A test build exists for walking gated routes**: `make
  quickstart-testkit` starts the player holding the Blue Sword, bombs and
  the Spin Attack - the kit North Hyrule Field's WNW border asks for, and
  so the only way to reach Royal Valley on foot without first winning
  those items. Off in every normal build (`QUICKSTART_TESTKIT`).
  Deliberately NOT the Four Sword: holding it makes `sub_080AF284`
  (movement.c, from Castle Garden's state change) replace Castle Garden's
  entire exit list, which would take the region's borders with it.
- **The Minish layer as a parallel network (#102) - the SURVEY IS DONE and
  its findings are wired** (the user, Aug 2026: sweep every Minish hole,
  room and treehouse in the ring and add the unwired ones as ? rooms).
  `minish_sweep.py` walks every exit the eleven region rooms have, filters
  to the Minish-layer areas and cross-references
  `sQuickStartRoomContentSites`. Result: 26 Minish-layer exits, and only
  six destinations with nothing in them.
  - **Five are now content sites**: North Hyrule Field's four Boomerang
    tree hollows (each behind its own kinstone fusion, each with a ladder
    down to a Boomerang chamber quadrant that was ALREADY a site) and its
    fairy-fountain tree. All five are 240x160 hollows with 27-37
    reachable tiles and not one tile of full 3x3 clearance, so they are
    KINDS_SMALL and their spots ask only for a plus-shape. Checker-
    verified, all five: "landed, spots OK, 1 chest spawn verified".
  - **The tree ladders are real ladders again.** Each hollow's ladder down
    into the chamber used to be a position box on the floor in front of it,
    so the player never climbed anything - they walked near the ladder and
    the room changed under them (the user, Aug 2026: "we want the player to
    actually descend the ladder, like in vanilla"). The vanilla row was
    always right; the collision under the ladder art reads 0x0c, which
    stopped the player at y=95, the last pixel of the tile and six outside
    the door's own +-6 rect at y=84. Right tile, wrong pixel. Opening that
    one tile's collision alongside its actTile (`SetCollisionData`, which
    touches neither art nor tile type) lets the vanilla door fire, with the
    tile's own type still feeding `gRoomTransition.stairs_idx` so the climb
    plays. All four verified: walk up, descend; arrive back, stand still,
    walk out south. The boxes are gone.
  - **The Boomerang trees were the risk, and it is checked, not assumed.**
    Their ladders are what reach a chamber this mode already fills, so a
    site that swept their contents would strand four existing sites plus
    a RARE drop. `QuickStartClearVanillaRoomContent` deletes enemies,
    NPCs and a six-object whitelist; the only object standing in these
    rooms is an ARCHWAY (id 79), which is not on it.
  - **The fairy-fountain tree DOES cost something**, and the trade is
    deliberate: FAIRY and GREAT_FAIRY *are* on that whitelist, so wiring
    it deletes the vanilla Great Fairy and replaces a fixed free heal
    with a drawn event (the mode's own FAIRY kind can still roll there).
    Revisit if free heals turn out to matter more than variety.
  - **The sixth is `AREA_MINISH_WOODS`, deliberately left out.** It is
    not a room but a whole area behind a BORDER exit from Eastern Hills
    South and North - opening it is the "regions beyond the ring"
    decision below, with everything that entails (survey, fusers,
    region_crossings.py, the checker), not a room wiring. It is the natural next
    region if the ring grows.
  - What remains of #102 is the part still blocked behind #103: the
    holes and entrances the user is collecting that do not fire at all.
    Those are not missing SITES - they are missing transitions, and the
    sweep above cannot see them because a door that never fires has no
    exit row to find.
- **Difficulty option research (#51).** An options-menu entry writing a
  save field is small; the real question is design: does difficulty still
  auto-escalate on wins if the player can also set it? (Decision 5.)

## 3. Known bugs and issues

Open defects and unexplained reports, roughly by player impact.

### BARTGAME: the HUD redrawn, its items at full size (Oct 2026)

The user liked the boxes and asked for the HUD in the same style, with
the items shown as the pause page shows them, in their detailed 32-pixel
icons rather than the 16-pixel sprites, and the slots made larger if
needed. The same process: the HUD's VRAM and OAM budget studied, the
layout mocked over captured rooms and judged in three rounds before the
engine (a heavy frame first, then the thin inset one with the slots by
the mini-map, R moved to the purse's line, the key drawn again with a
bow and two teeth), then the engine, then captures from the ROM.

The art, drawn by hand in `art/ui_kit.py`:
- `hud_tl`, `hud_t`, `hud_l`: the boxes' double gold line, thinner, set
  two pixels in from the tile's edge so a margin of the room shows round
  each panel; `key`, for the keys on the purse's line. The kit is 51
  tiles now.
- The hearts (full, half, empty) and R's glove in a palette of their own
  (`HUD_PAL`, BG slot 15, `PAL_SLOT_HUD`, was `PAL_SLOT_TEXT`): the kit's
  navies, three heart reds, a gleam, cream and slate. Every pixel is
  set, the panel's navy where nothing is drawn.
- The sprites' copy of the kit's palette (`OBJ_PAL`, OBJ slot 'uikit')
  has the map's greens where the parchment and its ink are, for the
  mini-map; the A, B and L badges are sprites in it.
- `art/hud.py`, `art/font.py`, the old 'hud' palette from the boards
  (`style.PAL_HUD` and the UI crops), `ui_ink[]` and the pack's HUD
  tiles (`pack_tiles.hud_tiles`) are gone: nothing drew them any more.

The engine (`src/text.c`):
- A band 32 pixels tall. At the left a panel ten tiles wide, a tile more
  for each heart past eight, with up to ten hearts over the purse: the
  coin, the gilt, the key and the keys in the UI's face, one canvas of
  six tiles kept at BG0 56 to 61; the R badge and the glove at its end.
  At the right three slots of 4x4 tiles at tiles 14, 18 and 22 for A, B
  and L, and the mini-map's at 26.
- A slot's icon is the pause page's own `icon32` frame, copied from ROM
  into OBJ VRAM 876 to 923 when its button takes another item; the badge
  on its corner; the seeds' or arrows' count in a canvas set into OBJ
  VRAM 924 to 935, cream outlined in black, set again when it changes.
  `hud_draw` lays the panels on BG0 every frame and draws its sprites
  first in OAM after the box's, so nothing of the world cuts into them.
- BG0's charblock: 0 clear, 1 to 4 the hearts and the glove, 5 to 55 the
  kit, 56 to 61 the purse, the pool from 62 to 383. A page over the
  whole screen (the shop, the pause pages, the title, the win) takes the
  purse's tiles too (`bg0_pool_reset_full`), and the purse is set again
  after it.
- OBJ VRAM: the sheets stop at 876 (they stopped at 936). The measured
  peak is 832 tiles, in the boss room and in the Drain with the pause
  page open, over four seeds, every cell of the wood, every kind of
  mystery room and the shop.
- A canvas can be set into a fixed place of BG0 (`vwf_canvas_at`) or
  into OBJ VRAM (`vwf_canvas_obj`).
- The mini-map: the five by five cells at four pixels each on the navy
  grid, green with a lit rim where the Bloom has been, gold at the
  Heart, a red dot where she stands and a cream one at the way in while
  she is below; packed straight to 4bpp.
- The gardener's dark rooms: the UI's sprites are copied as the OBJ
  window (`dark_spare` in `game.c`, WINOUT 0x1F3F), so the brightness
  drop leaves the HUD's icons and a speaker's face lit and nothing else.
  The copies go first in OAM: mGBA picks a sprite's darkened palette as
  it draws it, and needs the window there before.
- The pause page's small icons by the button badges are its only user
  of the 16-pixel item sprites; the function moved into `menu.c`.

Every probe passes: critical path 14/14, quests 12/12, lift 14/14, guard
11/11, mysteries 28/28, wood 22/22, menu 21/21, hall 15/15, the
comparison ROM's critical path 14/14, and the world check over 19,999
seeds clean. `tools/hud_shots.py` captures the HUD in the hall at the
start, with ten hearts and both counts, with the lamp, cloak and cap,
with nothing held, in the wood and in the dark; the captures are in
`docs/hud/`.

Got wrong on the way: the hearts and the hand were see-through and
showed the room inside the panel until they were drawn on its navy; a
first window over the whole band kept the HUD lit in the dark but lit
the room between the panels too; the OBJ window did nothing while its
copies came after the sprites they spare; a capture script of mine left
a DISPCNT write behind and hid the HUD in the wood, which looked like a
bug. The hall probe read the hero's priority from OAM slot 0, which is
the HUD's now; it finds the hero by its tile, and waits for the camera
after a teleport (the old check read whatever was in slot 0 and passed
by chance).

Open: an icon drawn wide (the bow, the cap, the sword's tip) runs over
its slot's frame; that is the look chosen, not a fault. The sword and
shield sheets stay resident (24 tiles) for the pause page's small icons
alone. `docs/engine_contract/` is as of 718efd8; its script says what
OBJ VRAM and the palette slots hold now.

### BARTGAME: the boxes, the shop and the pause pages redrawn (Oct 2026)

The user liked the keepers and asked next for the dialogue boxes, the
pause menus and the map, after two new reference images: a dialogue box
with a framed portrait and a name plate, a merchant's shop, an inventory
page and a map page. The same process as the Drain and the keepers: the
references studied, an art direction and a kit drawn by hand, mockups
judged before the engine, then the engine, then captures from the ROM.
The shop was redone too (it is in the reference, and the Peddler's words
open it), and the portraits were redrawn at 48x48 to fill the new box.

The art, all drawn by hand:
- `art/ui_kit.py`: 47 tiles of 8x8 in a palette of fifteen (slot 13):
  navy panels in a double gold line with studs, a divider, name plates,
  item slots (gold when chosen, dashed when empty), tabs (gold when
  open), button badges, the shop's rows, a parchment bubble with its tail
  and the join, a coin, a rule. A frame is a corner, an edge and a side;
  the engine turns them for the other three. The pause map's palette is
  here too (slot 12): navy ground and grid, three greens and a pale path,
  water and its light, a ledge brown, the blight and its light, gold.
  Three marks for sprites in the kit's colours (OBJ slot 15): the box's
  arrow, the shop's pointer, a corner of the map's cursor.
- `art/ui_font.py`: the UI's own face, proportional, nine rows
  (capitals seven), ASCII and a coin and a heart.
- `art/faces.py`: six busts of 48x48, painted in shapes through a light
  from the upper left and finished with letter drawings: the Bloom
  surprised, the Peddler, the Gatekeeper, the Hermit Knight, the Weeping
  Nun, the Blind Gardener, after their sprites in the game (the Hermit
  bald with his long beard and rusted plate, the Gardener in his green
  hood, as they walk, not as the pack's portraits had them). Each has a
  palette of its own; the keepers' are their sprites'. The pack's 32x32
  portrait sheet is no longer built.

The engine:
- `src/vwf.c`: the words set a pixel at a time into canvases, runs of
  BG0's tiles held from a pool (93 to 383) with EWRAM buffers, copied at
  once or at the VBlank. A byte under a space changes the ink (`INK_*` in
  `vwf.h`): highlight, red, gold, dim. Lines wrap by their width.
  `src/ui.c` lays the kit's frames, plates and tabs into BG0's map or
  BG3's.
- BG0's charblock: 0 clear, 1 to 10 the HUD's figures, the HUD's tiles,
  the kit, then the pool. The box font, the bold font, the plank
  backdrop and the carved frames are gone, and the gold text palette
  (slot 14 is free).
- The box: rows 13 to 19; with a speaker, the face at the left behind a
  divider and the name in gold on a plate whose foot is drawn over the
  box's edge in the same canvas. Three lines at 13 pixels, two letters
  a frame. The arrow that waits is a sprite now; the old one was a tile
  over the last column and covered its letter.
- The face: one 64x64 sprite at OBJ tile 944, the marks at 936, the
  mini-map at 1008; the sheets stop at 936 (the measured peak is 820
  with the pause icons), and start at 56, the old face's 16 tiles free.
  The box's sprites go first in OAM: between sprites the order decides,
  not the priority bits, so a sprite of the world under the box could
  have cut into the face.
- The shop: the whole screen on BG3's backdrop (the kit loaded into
  charblock 3 with its clear pixels navy; the room maps are drawn again
  on the way out, as after the pause menu), the words on BG0, the face,
  the icons and the pointer as sprites. The world is not drawn behind
  it. A ware has a description, an effect in red and what the hero
  carries of it; a price is red when the purse cannot pay it.
- The pause pages: the tabs drawn into a canvas on BG0 five pixels under
  the frame's edge, so the slots and the map clear them; four slots to a
  row with counts in the corners; A, B and L at the right; the chosen
  one at the foot. The key items' page has the hearts and pieces at the
  right. The map: cells of 32x22 (each cell's top and bottom rows are
  left out, so the picture fits under the tabs), the ways green with a
  lit rim above and left and a shadow below and right, the cell under
  the cursor in four gold corners, its name and the share seen at the
  right, a legend of the marks. A looks closer at five pixels a tile
  (it was six).
- The title and the win in the new face, the win's tally in a panel
  under a gold plate. Item names in the messages are in the highlight
  now, not in capitals; the buttons in gold.
- `textbox_open_menu` (never called) is gone. `VQ_MAX` is 16: a page
  queues up to eight canvases.

Measured: a look at the map draws in 7 frames (the first version took
22); the first look at a map of every cell takes 48 frames once a run,
for the room generator's 25 previews, which are kept for the run now
(the old page paid about that at every opening). Every probe passes:
critical path 14/14, quests 12/12, lift 14/14, guard 11/11, mysteries
28/28, wood 22/22, menu 21/21, hall 15/15, the comparison ROM's
critical path 14/14, and the world check over 19,999 seeds clean.
`tools/ui_shots.py` captures the box, the shop, the Peddler after a
sale, the three pages and the map with and without the Map and the
Astrolabe; the captures are in `docs/ui/`.

Got wrong on the way: the faces' light ran from the lower right (a sign
in `lit()`) until the Nun's face showed it; the first full map's drawing
swallowed the capture script's presses; the win's canvases were clear
on a screen of BG0 alone and showed black until filled with navy; the
coin glyph in the shop read as a cross, and the kit's coin is drawn
into the canvas at a pixel instead.

Open: the HUD is as it was (it was not asked for); its box, arrow,
cursor and rule tiles are built but no longer drawn, and so is the
pack's cursor sheet. `docs/engine_contract/` is as of 718efd8; its
script now says what BG0, BG3, OBJ VRAM and the palette slots hold.

### BARTGAME: the Drain's keepers drawn by hand, alive (Oct 2026)

The user liked the redrawn Drain and asked next for the Billious Peddler
and the Pale Gatekeeper: redesigned the same way, from the same
illustration, and given idles that move a little or keep them busy at
their stalls, so the game feels alive.

Both are drawn by hand at the hall's scale in `art/sw_folk.py`, in parts
(letter drawings over a palette each), and every frame is the parts put
together:
- The Peddler: hunched in a purple hood specked with gold, its tip
  flopped back; a beak of a pink nose curving down past a frown; yellow
  eyes under an angry brow; a pointed ear with a gold ring; a chain of
  red gems; lavender sleeves; a coin under his hand. Two sprites of
  64x32, head over body: 5 head frames, 14 body frames.
- The Gatekeeper: a tall hat with a hooked tip and a gold band; grey
  hair; a gaunt face in its shadow with red eyes and a hooked nose; a
  dark robe trimmed in gold with a brooch, stars and a crescent; a
  twisted gold staff and an orb. One sprite of 64x64 with 6 frames, and
  a wisp of 16x16 with 4.
Each has an OBJ palette of its own. `peddler` takes folk32's slot (13)
and `gatekeeper` is a new one (14), 15 in all. The pack's `folk32`
sheet stays in the pack, unbuilt.

The idles, in `src/npc.c`:
- The Peddler breathes: his head sprite sits a pixel lower every 64
  frames. He blinks every 2.5 to 5 s, and looks left when the hero comes
  round to his left. Every 3 to 7 s he does one of his acts. These are
  `PEDDLER_ACTS`, steps of body, face and frames held, emitted by the
  build as `peddler_acts`:
  - he spins his coin four turns, slowing, and slaps it flat with a
    grin (twice as often as the others);
  - he rubs his hands, grinning;
  - he drums his fingers.
  A customer stops him, and he grins while the shop is open.
- The Gatekeeper breathes, her hat and head a pixel lower, and blinks.
  Every 5 to 10 s she kindles a light over her raised palm for 80
  frames. Her wisp burns in four frames. Every eight frames her orb's
  glow steps through eight colours in two entries of her palette
  (`ORB_GLOW`), held bright while her light burns.
- A local Rng drives the idles, so the game's own random numbers are
  untouched.
- Their frames stream into tiles held for them (`sprite_alloc`, new),
  queued for the VBlank like the hero's. All 29 frames cost 128 tiles;
  the wisp's 16 tiles are resident.

The stall changed to take him:
- the awning rides higher and shorter, 26 to 39 (was 34 to 52), to
  clear his hood;
- the counter's top is on the ground layer and only its cloth on the
  overlay, so his hands and his coin lie over it; nothing of him but
  hands, cuffs and coin comes below the counter's back edge;
- the coins went to the counter's left end, the red flask to its right.
The sewer set now holds 999 pieces and 370 metatiles, 38 animated, with
106 pixels remapped.

Drawing order: the folk nearer the viewer than the hero are drawn
before him (`npcs_draw_front`), so a hero behind the Gatekeeper is
hidden by her robe.

What was got wrong on the way:
- The first passes, from shaded ellipses, were blobs. The keepers are
  placed pixel by pixel, the face first, over many passes, with a
  zoomed grid and the screen-size view side by side.
- The Gatekeeper's face read as a white mask and her nose as a slash.
  Her face went into the shadow of her brim: red eyes, and only the
  nose's ridge lit, hooking to a shadowed tip.
- The Peddler's tap was one pixel nobody would see. It is now two
  frames of drumming fingers.
- hall_probe's OAM reads came back signed; they are masked.

`tools/hall_probe.py` adds two checks, 15/15 in all:
- ALIVE: in 15 s the Peddler shows 10 distinct head and body frames;
  in 10 s the Gatekeeper shows 4, her wisp 4 and her orb 5 colours.
- BEHIND: the OAM order around her.
All the probes, the comparison build's critical path and verify-world
pass. The captures and GIFs are in `docs/drain/` (`keepers_sheet.png`,
`peddler.gif`, `gatekeeper.gif`). The contact sheet and hall source
preview were rendered with `bartgame/tools/folk_preview.py` in
the archived revision `dc014244`. The dialogue portraits still came
from the earlier pack at this stage.

### BARTGAME: the Drain redrawn from scratch (Oct 2026)

The user made us the artist and gave an illustration of a sewer hall to
work from, not to copy: GBA art, crisp, high quality, drawn anew. The
sewer comes first; the Bloom's sprites stay; the UI, the menus, the
dialogue boxes, the title and the wood come later.

The hall is painted whole at native resolution (`art/sw_hall.py`, with
`sw_paint.py`'s colours and lit tubes and `sw_props.py`'s hand-drawn
props), 30x20 metatiles, for every tick of a 24-tick clock, and cut
into cells (`sw_cut.py`, `sw_drain.py`). The layout follows the
illustration's ideas:
- a four-row back wall: brick, brass pipes, a barred arch with its
  falls, banners, lanterns, the drain hole with a ladder and vines;
- the Peddler's stall, the basin and the Gatekeeper's corner (canopy,
  candles, books, crates, a crow, a rug);
- a railed channel with a grate bridge, the great drain and its
  grates, a railed front edge, spouts into the water below, lily pads;
- brass pipes down both side walls.
The objects moved down one row with the taller wall: spawn (12,16),
drain hole (9,2), Gatekeeper (21,5), Peddler (4,5). The Peddler stands
behind his counter: the counter is on the overlay, and the floor in
front of it is a new type, `FRONT`, where the hero is drawn over the
overlay (OAM priority 1).

What was got wrong on the way, and measured:
- Packing palettes freely from the painting needed 26, then 25 even
  with a palette per 8x8 piece (the build now takes `qpals`). The cause
  was the variety of colours per piece, not the packer. The fix was 11
  hand-set palettes (`sw_cut.TEMPLATES`) and painting to them: one
  hue-shifted grey for all stone and iron, one white, the banner's teal
  from the water. A piece that fits none is remapped to the nearest
  colours and reported; 125 pixels are now.
- The 8x8 pieces ran to 1,089 of 1,024. Strips with different periods
  (copings 64, floor 96, water 48, posts 32), a rail gleam every 15 px
  and absolute-position noise made cells unique. With every repeat
  dividing 96, the right side wall mirrored, and the basin's rings and
  the spouts' splashes kept to their own cells, the sewer set holds
  1,007 pieces, 376 metatiles, 38 animated.
- `probe.enter_forest` walked a fixed key script from the spawn; it now
  finds the hall's EXIT cell and walks up into it.
  `tools/hall_probe.py` (new) walks the whole way by path from the
  spawn to the hole, the Peddler and the Gatekeeper, opens the shop,
  talks, checks the drawing order and that nothing makes the hero fall.
  `wood_probe` knows the new spawn and counter.

All eight probes, the comparison build's critical path and
verify-world pass. `tools/hall_shots.py` captures the views and the
whole hall from the ROM; its captures are in `docs/drain/`. The engine
contract's Drain scene (`docs/engine_contract/`) describes the hall
before this.

### BARTGAME: the Drain art pilot taken out (Oct 2026)

The user judged the pilot's art bad and went back to the game as it was
before it. `make pilot`, `src/pilot.c`, `tools/pilot_capture.py`, the
pilot pack and its captures are removed; the main ROM never held them.
The one fix from that batch stays: under `make -j` the asset rule ran
twice at once, and `assets.h` now hangs off `assets.c`.

### BARTGAME: the Drain art pilot, captured from the ROM (Oct 2026)

The artist's native Drain pilot is in, as delivered, in
`bartgame/art/ref/drain_pilot/`. It is 659 4bpp characters, two 32x32
maps, 13 BG banks and three OBJ sprites, built from engine commit
`718efd8`. Its two source reference PNGs are left out.
`tools/build_assets.py` takes it byte for byte. It checks each file's
size, every map entry's piece and bank, and each sprite's tile count.

`make pilot` builds `bartgame_drainpilot.gba`, which boots into
`src/pilot.c`:

- charblock 0, screenblocks 28 (BG2) and 24 (BG1), 32x32 while shown;
- scroll (0,0), BG banks 0-12, with 13-15 kept;
- no HUD, no world actors, no collision;
- the pilot's OBJ banks 0-2 in banks 13-15, since the game holds 0-13.
  Leaving puts bank 13 back.

Start fades to the title and Select comes back. The main ROM leaves the
pilot out; only its linker stubs reorder. The hall is untouched.

`tools/pilot_capture.py` captures the raw mGBA frame and reads back the
hardware:

- VRAM, palette RAM, OAM and the registers all match the files byte for
  byte.
- Against `master_240x160.png`, 16,674 of 38,400 pixels differ by 1 at
  tolerance 0, and 0 at tolerance 1.
- Against the master in mGBA's colour expansion, 0 differ. The same holds
  for the room layers and the ground.
- The 1-step gap is the colour expansion. The artist's verifier uses
  `round(c*255/31)` and mGBA uses `(c<<3)|(c>>2)`; they differ at
  c = 3, 7, 24 and 28.

The pack's `build_pilot.py` needed OpenCV. With it installed, the script
rewrote every file byte for byte and `verify_exports.py` passed. The
capture is in `docs/engine_contract/pilot/` and the result for the artist
in `docs/BARTGAME_DRAIN_PILOT_CAPTURE.md`. All seven probes, the
comparison build's critical path and verify-world pass.

A fix on the way: under `make -j`, the asset rule ran twice at once, and
a compile could read a half-written `assets.h` (`unknown type name
'RoomDef'`). `assets.h` now hangs off `assets.c`, so it runs once. The
ROMs are byte-identical.

### BARTGAME: an engine contract and golden scenes for the artist (Oct 2026)

The artist agent's fidelity plan asked for the engine's facts.
`docs/BARTGAME_ENGINE_CONTRACT.md` answers it, with data in
`docs/engine_contract/`:

- `engine_asset_contract.json` (written by `tools/engine_contract.py`)
  holds every metatile with its hardware 8x8 entries, banks, type,
  collision, layer and art source, plus the area budgets and the
  platform facts.
- `key_migration.json` covers the three tile specs: v1 (117 entries,
  which the pack V3 was drawn for), v2 (99, the PDF) and v3 (103,
  laid now).
- There are three fixed scenes (drain, living, blighted, seed 0xB4A7),
  captured raw from the ROM by `tools/golden_capture.py`, with layouts
  read from RAM, VRAM, palette RAM and OAM.

`tools/compose_frame.py` draws the same scenes straight from the pack's
PNGs. Against the engine's room capture, `tools/compare_frames.py` finds
0 of 38,400 pixels different at tolerance 0 in all three. The renderer
draws the pack exactly; the fidelity gap is in the art as delivered.
The contract gives the pilot (the Drain at camera 0,0) and the layers,
palettes and comparison a master must go through.

### BARTGAME: the environment art pack V3, exactly (Oct 2026)

The user's redesigned pack for the wood, the mystery rooms and the
Drain is in, as delivered in `bartgame/art/ref/pack_v3/` (assets,
manifest, palettes, previews, handoff; its build scripts and reference
boards left out). It was drawn for the first tile spec (117 entries,
328 tiles, 12 palette groups). `art/env_pack.py` lays every entry over
its metatiles last, in both builds, index for index: every pixel is one
of its group's 15 colours (checked) and every ground tile is opaque
(checked). Tiles the first spec had no entry for take pack art: the
mystery crowns are the wall, their floor edges the floor. The hall now
lays the pack's single waterfall, grate and counter tiles repeated and
a one-tile arch.

At the user's choice, blighted rooms are built from the pack's blight
set again (floor, pits now and then, vein for the trail, sick canopy,
blight walls) instead of last round's twin palettes, which are removed
(`tiles_blight`, `pals_blight`). The pack draws edges in living grass
only, so blighted rooms have none, and nothing the pack draws on grass
is scattered there. Sick rooms lay the pack's stained ground in patches
(`lay_rot`). The blighted tree is the pack's 2x3 again. The spring is
on the overlay. Trail and verge corner nicks are no longer laid (the
pack has none). At the user's choice the hall stays decluttered; the
pack's marks and clutter are imported but not laid. The wood uses 6
palettes (873 pieces), the mystery rooms 5, the Drain 4.

All seven probes, the comparison build's critical path and verify-world
pass. The tile spec marks all 103 laid entries delivered and lists what
the pack lacks: a blighted crown, edges in the blight, corner nicks,
things on blight ground, soft edges for the stained ground.

Open, in the pack's art as delivered: things on grass (rocks, boulders,
censers, chests, flagstones, tree trunks) sit on squares darker than
the plain grass; the three grass variants differ in tone, so the grid
shows; the blight floor's tiles show their edges; the water's banks and
the bridges are a bright cream that outshines the floor; in blighted
rooms the chest, censers, mouths, thorns and cliffs stand on grass.

### BARTGAME: the wood painted and blended, the blight in twin palettes (Oct 2026)

Each area now loads its own BG palettes: up to 13 groups in slots 0..12
when the area is entered (`tiles_load`), with the pause menu's planks,
the gold text and the text and HUD fixed in 13..15. The pause menu was
drawn in the wrong colours in the last delivery (its slot was fixed at
8, which the merged palettes had taken); it is in slot 13 now.

The living wood, the blight and the mystery rooms are painted in code
(`art/wood_art.py`, with the terrain painter `art/paint.py`): calm
floors lighter than lumped, darker walls; every edge drawn (trail
edges and nicks, verges and nicks, shores, banks); one colour table
with groups computed from use. A blighted room is a living room in a
blighted twin of each group (`wood_art.BLIGHT`, `tiles_blight()` after
`roomgen_build`), so it has every edge the wood has; the atlas's
blight floors, walls and sick canopy are laid no more. Sick rooms get
soft blobs of rot (`lay_rot`, 47 tiles, sides and free corners) that
fade into the grass; only where every tile round is ground off the
trail, and never one tile wide. The crystals, snags, pool and the
blighted tree's foot are repainted on grass so they take the twin
palette. Alcoves dug late redraw the edges round them
(`refresh_edges`). The mystery rooms are boxes with crowns, a floor
shaded toward each wall (15 edge tiles a style, `myst_ground()`) and a
spring per style; the thicket is the wood's own grass and canopy. The
Drain's hall lays only plain slabs, plain bricks with its lanterns,
banners, pipes and two drips, the stall with one crate, the rug, the
channel, the drain, the pools and three glints; the floor's mottle is
two closer tones (`tile_art.CALM`).

`tools/roomgrids.py` dumps rooms from the ROM as tile names (`dump`,
`myst`) and renders them from the art in seconds; 75 wood rooms and 9
mystery rooms were reviewed that way and in game. All seven probes,
the comparison build's critical path and verify-world pass. The tile
spec marks the painted tiles as drafts and lists the rot, the corner
families, the mystery edges, crowns and springs.

Open: stage 1 rooms often get no rot (their one or two small blobs are
thinned away by the strip rule); the canopy's two variants still show
a faint repeat over a whole screen; the Drain's atlas tiles keep their
own floor bits, which the calmer mottle only partly matches.

### BARTGAME: the Drain and the blight from the tile atlases (Oct 2026)

Two illustrated atlases came for the tile spec: the whole Drain, and the
blight of the wood with its sparkles and mist. They are kept as
delivered in `bartgame/art/ref/tile_art/` and imported by
`tools/import_tiles.py` (106 tiles, 8 palette groups) into
`art/tile_art/tiles.json`, which `art/tile_art.py` applies last in both
builds. The board palettes they replace are retired and the two board
palettes that duplicated others (`wood`, `cliff`) share their slots, so
12 of the 14 tile slots are used (14 in the comparison build).

Engine and layout: the hall's waterfall is the atlas's 3x2 piece, its
arch, grate and counter 2x1 pieces; the blighted tree is 3x4 and the
blighted rooms now place it (one chunk in sixteen tries; it was never
placed before, though the spec listed it); the blighted floors are
weighted so the plain rot is the ground and the pits and veins accents,
and the vein, which the blighted rooms lay along every trail, is the
plain rot with only the atlas vein's bright cracks. The Makefile now
rebuilds the assets when `art/tile_art/tiles.json` changes.

Choices: the atlas's wall drip has 3 frames, not 4; its glints are the
lower row of each group; the 8th wall mark (a second rust) is unused;
the cells are not all square, so each is squeezed to its tile. The tile
spec marks the delivered entries (53 of 117) and its palette budget is
now 4 groups for the living wood and the mystery rooms together.

Open: the living wood and the mystery rooms are still the board and
hand-drawn tiles. If their delivery needs more than 4 palettes, the game
should load palettes per area (each area would then have its own 14).
The bones and the fairy ring are still green-grass tiles in the blighted
rooms (one of the spec's additions).

### BARTGAME: a tile spec for the artist (Oct 2026)

The tiles are the weakest art left: most are crops of the style boards
scaled down, or hand-drawn and remapped, and read as noise in game (the
Drain's water reads as brickwork). `docs/BARTGAME_TILE_SPEC.md` lists
every background tile the game places in the wood, its mystery rooms
and the Drain for an artist to redraw: 117 entries, 328 tiles (232 in
the wood, 27 in the mystery rooms, 69 in the Drain), each with its
size, layer, palette group, frames, collision and joins, the current
art at 3x in `docs/tile_spec/`, and room views. It sets a budget of 12
background palettes (wood 6, mystery rooms 2, Drain 4) and 1,023 8x8
pieces per area (the wood's list is 928). Eight tiles the game never
places are left out (`moss_shade`, `relic`, `fence`, `pit_inner`,
`ledge_n`, `path_edge_n`, `sw_floor_slime`, `sw_ladder`). The Drain's
lantern is asked for with 2 frames; it has 1 now.

Open: an importer for the delivery (one PNG per entry in a folder per
group), and the optional additions the spec lists (gates by
orientation, a blighted crown, edge families in the blight, pool banks
on every side in the Drain, a fairy ring on blight), each of which needs
a small engine change to use.

### BARTGAME: the illustrated sprites in (Oct 2026)

Eight illustrated sheets came after the fixed pack (the Bloom, the folk,
the hub's two, the portraits, the small items, the pickups, the 32px
icons, the shields), kept in `bartgame/art/ref/pack_art/`.
`tools/import_pack.py` now runs in two stages: the fixed pack's exact
strips as before, then `tools/pack_art.py` cuts the illustrations (cells
by known counts per row, area-averaged downscaling that keeps outlines,
weighted k-means palettes in Lab) into the hero, folk, folk32, portrait,
items, pick32, icon32 and shield sheets. Five OBJ palette slots come
back (gear, items, pick, icons, folk32).

Engine: the Bloom is 64x32, centred on her flower head; her frames draw
the sword and the leaf shield, so the separate blade and shield over
her are gone (the hit box is unchanged, and the sword and shield sheets
are now HUD icons only); a lifted load is drawn over her where the
carry frames hold their barrel, across her back facing north; the coin
in the item-get pose is erased so the real prize shows; small folk
stream their one frame into a cache of eight. `docs/BARTGAME_ART_SPEC.md`
describes the new contract.

Choices and gaps: the art has no exact pose for some frames, so the
back walk is one step and its mirror, the back swing's wind-up is the
back idle and its blow and follow-through share one pose, the back leap is the back idle raised a pixel, and the
back carry's second step mirrors its first (cell 36 draws the barrel on
her back). Fourteen Bloom cells are spare. Pickups use the first of
their four turns; folk use their first pose only. The `hubcap` icon is
the art's mushroom bell. The two new folk and the upgraded shield are
imported but unused, as before. The importer needs numpy.

### BARTGAME: the fixed sprite pack (Oct 2026)

The pack's fixed delivery (revision native-4bpp-fixed-2026-10-25)
replaces the first one in `bartgame/art/ref/pack/`. Every sheet is now a
4-bit indexed strip at the engine's frame size, so `tools/import_pack.py`
copies them index for index and no longer cuts illustrations; the
weighted k-means and area downscaling are gone with them (in git history
if a pack of illustrations comes again). The OBJ palettes are the pack's
nine groups again (the gear, items, pick, icons and folk32 slots are
dropped); the folk are 16x32 again; the hub uses the pack's `folk32`. The
pack's HUD tiles are in both builds, quantized into the engine's HUD
palette; its 8x8 slot squares are opened out into the engine's four
corner tiles and its right-pointing arrow turned to point down.

Still open: the two folk the pack adds (Sister Mary Grace, Brother Mark)
and its upgraded shield, shield menu symbols and standalone gilt
diamond are imported but have no place in the game; the Bloom's
portraits keep a white beard, which the pack's changelog calls the
old-man Bloom; the pack's tiles are still first-pass terrain (its
changelog says so), so the default build keeps the board tiles and
`make pack-tiles` builds the comparison ROM.

### BARTGAME: the sprite pack in (Oct 2026)

Every sprite sheet now comes from the BARTGAME GBA sprite pack
(`bartgame/art/ref/pack/`, imported by `tools/import_pack.py` into
`art/pack/`). Exact 4-bit strips go in index for index; the seven
revised sheets are large illustrations whose file names are crossed in
the pack (hero.png holds the pickups, pick32.png the Bloom, items.png
the shields, shield.png the folk, npc.png the small items), cut cell by
cell, area-averaged to their frames with outlines kept, and quantized
per group by weighted k-means in Lab. Five new OBJ palettes (gear,
items, pick, icons, folk32); a palette per portrait loaded with the
speaker; only the speaker's face resident at OBJ tiles 40..55
(`OBJ_TILE_FIRST_FREE` 56); folk at 32x32; the CPU-drawn mini-map
writes through `ui_ink[]` into the pack's ui palette. The title's
tagline reads "a game from the drain". `make pack-tiles` builds a
comparison ROM with the pack's own tiles and HUD.

Open points from the pack, for the artist: the portraits of the Peddler
(a bearded man) and the Gatekeeper (a guard with a spear) do not match
their sprites (a beaked hooded figure, a violet-robed wizard); the
Bloom's portraits have a white beard; the Bloom's illustration has no
back view of the leap (jump_n is the back idle raised a pixel) and no
rising frame after the roll (the curl frame is reused); the carry pose
holds the load at the chest while the engine draws it overhead. Sister
Mary Grace, Brother Mark and the upgraded green shield are in the pack
but not in the game. The monster, effect, mark and `folk32` sheets are
the pack's first pass (`folk32` is replaced by the revised folk). The
pack's tiles and HUD are placeholders (no letters on the button
badges, an empty bomb tile, khaki sewer water), so the default build
keeps the board tiles. The Bloom's frame choices are in `bloom()` in
`tools/import_pack.py`.

### BARTGAME: the style boards cut into the game (Oct 2026)

The four boards (`bartgame/art/ref/`) are sampled into assets by
`art/sample.py` and `art/style.py`: a crop keyed from the sheet grey,
scaled to its GBA size, quantized to a palette derived from the crops
it serves (median cut, crops weighted equally; sprites keep the
fifteen colours farthest apart). The Bloom is now 32x32 (OBJ tiles
0..15; the sword at 16, the shield at 28, `OBJ_TILE_FIRST_FREE` 40),
her sheet from the boards with the missing states made in
`art/hero32.py`. The Peddler (front view) and the Gatekeeper come from
the sheets, the three portraits from the boards. Tiles that the boards
cover replace the drawn ones by name in `art/tiles_style.py`; the rest
(shores, verges, doors, pits, the mystery sets, monsters, items) are
remapped into the board palettes by nearest colour. The HUD keeps its
drawn tiles in the UI board's colours; `bg0_frame` draws every box
with the HUD's gold frame on navy instead of the carved planks.

Known soft spots: the drawn shore and verge tiles were coloured for
the old forest palette and now read a little flat after the remap;
the board's hearts, coin and slots do not scale to 8x8 cleanly, so
those stay drawn; the Peddler's idle with the sack is too busy at
32 pixels (`FOLK_SRC['peddler']`), so the hub uses his front view;
the carry pose's raised arms are plain bars. A board crop is a box in
`art/style.py`; move the box, rebuild.

### BARTGAME: one rotted plank, big items, bare pages, the Map and the Astrolabe (Oct 2026)

The pause backdrop is one 240x160 plank generated in `art/planks.py`
(grain periodic every 32 pixels so a row's tiles repeat; a knot, a
crack, rot with mould and mushrooms, grime), deduplicated to 140 tiles
and laid on BG3 from `planks_map`. The pages lost their bars, titles,
footers, legend and the save hint: the items page keeps the HUD's top
row, the others show nothing but their wells and words, in a bold font
(`font.render_bold`, the glyphs a pixel wider, 95 more tiles in BG0's
charblock). Items and pickups are 24 pixels in 32-pixel sprites
(`art/items32.py`: `pick32` on the ground, `icon32` for the menu and the
item-get; the small `items` sheet stays for the HUD and the shop). The
zoom is 180x126 at six pixels a tile (368 tiles; with the plank's 140
that is 508 of charblock 3's 512). The divide in the zoom's pixel loop
cost a B press; it is a counter table now.

Marks clear when their business is done (a mystery's MF_DONE, a quest's
CF_QUEST_DONE, a chest's CF_CHEST_OPEN, a shrine's CF_SHRINE_USED, the
relic's taking). The Map (`ITEM2_MAP`, a chest of the first stage) draws
every cell; the Astrolabe (`ITEM2_ASTROLABE`, any free room) adds chests
(at their spot once visited, else the room's middle), the Heart, and the
barriers: `gate_mark` from the world's gates and `world_gate_open`, dots
on the overview's N and W edges, marks at the doors in the zoom. Both
chests are placed after the relic's room so the fetch quest never loses
its relic (verify-world back to 19,996 of 19,999 with all three quests).
Saving is automatic at a win and a death; Select does nothing.

### BARTGAME: the pause menu on planks, the drawn map, the save file (Oct 2026)

`src/menu.c` holds the pause menu now (out of game.c): three pages on
BG3, which draws from charblock 3 (the room maps' block, given back by
`room_render` on the way out) at screenblock 22 in the new `menu` BG
palette (slot 8). ITEMS is a grid of four to a row with a scroll and a
description panel; KEY ITEMS shows the pieces of heart and the worn
things; THE WOOD draws the map from `roomgen_preview` (seed, plan,
expand, lanes and falls, nothing after: the mask and the trail lines)
at a pixel a tile, and a cell at four pixels a tile on A, with marks
cached per visited cell in `World.mark` (mouth, NPC, chest, relic,
shrine). The boxes' frames are carved wood tiles in the menu palette
(`bg0_frame`), after the font and HUD tiles in BG0's charblock.

`src/save.c`: one checksummed record in SRAM (the World, the
PlayerState, the counts), written by Select on any pause page, read
by the title, which offers CONTINUE and NEW GAME when it is there; a
continued run wakes in the drain. The ROM carries "SRAM_V113".

What was measured: the map page took 15 frames to draw and ate button
presses. Two causes: `%` in the plank pattern and in `rng_range` and
`rand_range` (the ARM7 has no divider; libgcc's modulo costs hundreds
of cycles), now multiply-and-shift (every room changed, all probes
pass, verify-world 0 bad, three seeds in 20,000 short one quest where
it was none); and a per-pixel picture buffer, now tile words written
straight from the masks. Both pages draw within a frame.
`tools/menu_probe.py`: 21 checks, including save, reset, continue.

### BARTGAME: chunk-built rooms, the bow, the Drain Cap, open knights (Oct 2026)

The forest generator plans each room on a 10x7 grid of 3x3-tile chunks
(roomgen.c: `plan`, `expand`, the `K_*` kinds and `C_*` sides). Strokes
lay the plan: door landings, three or four rectangular clearings
rounded by the trees with lakes in the wide ones, winding chunk paths
with widths that vary by the chunk and pockets of glade along them,
a river or a cliff. Every chunk expands into the mask; the old tile
passes (shores, verges, trail edges, canopy faces) draw the seams, and
the door lanes are carved six deep so the way in is always open to
where the chunk paths take over. Dressing is by the chunk: designed
pieces (a tree, a bush ring, a rock fall, a ruined wall between
pillars, a thorn hedge, dead trees with bones, a crystal cluster...)
with the usual closes-no-way tests; single thorns, dead trees, ruin
walls and crystals are no longer scattered. Quest givers now want two
open tiles below them (`ensure_npc_spot`): the gardener once stood at
a lake's edge and could not be spoken to from below.

Mechanics: knights take the sword from any side; a swing gathers
pickups it reaches and turns seeds and spores back the way the hero
faces (a shard it breaks); the carried load is held with both arms up
(nine `carry_*` frames) and a swing drops it; the Thorn Bow (chest of
the first stage, `CHEST_BOW`) with twenty arrows, `PJ_ARROW` at 3 px a
frame for 2, drops of 1, 5 and 10 once owned, the Peddler's third ware;
the Drain Cap (`ITEM2_HUBCAP`, in the pack from the start, on no
button) opens a 32x32 mouth under the hero (`FX_MOUTH`, `PS_SWALLOWED`),
fades, and drops him from the drain's ceiling onto his spawn
(`player_drop_in`). `gPl` grew `arrows` and `items2` at its end, so
probe offsets held. `tools/wood_probe.py` plays all of it: 22 checks.

The keys: a run has 1.14 locked doors on average (verify-world), on
side branches, and keys come from key chests, the gardener and large
mystery rooms, so a player can finish with several unused. Not changed.

### BARTGAME: the drain's grime and glint, the hub's two drawn large, a tumbling roll (Oct 2026)

Thirty metatiles joined the sewer set: stained, cracked and mossed
slabs, a puddle, bones, glowing fungus, a drip that rings on the floor;
bricks cracked, mossed, chained, dripping, webbed, scratched, rusted, a
barred window, a skull in a niche; scum, bubbles and glints on the
channel, mossed banks; and three transparent glint overlays that wink
over anything wet. The hub room was relaid with them and gained an
overlay layer (rooms.py). Fungus, bones, drips and puddles keep to the
foot of the walls and the pools, and glints lie only on water, walls
and the rug: anything bright on open floor read as a pickup. The sewer set is 277 of 1,024 subtiles.

The Pale Gatekeeper and the Billious Peddler are drawn at 32x32 on a
sheet of their own (`folk32`, two frames each: a blink; her orb pulses,
his hands rub). The roll has seven frames: a duck, the curled bloom
turning through four angles (the crown and the boots travel round the
ball, three ticks a frame), a squash on landing, the rise.

Not verified: how the overlay glints look over the waterfall at speed
on hardware; mGBA shows them fine. The two big sprites stand on the
same tall hitbox as before, so talking to them is unchanged.

### BARTGAME: a tileset per area (Oct 2026)

The one global tileset stood at 961 of the 1,024 subtiles a background
can address (ten bits of tile index, both layers on one character
base). Now `build_assets.py` makes three: forest (every metatile not
of the sewer or the mystery rooms), sewer (`sw_*` and whatever the
hub's room uses) and myst (the three styles, the overlay things, and
what an event may put down: torches, the boulder, chests, the sparkle,
plain moss for `ground_under`). A metatile keeps its global id; each
set has `metatile_map_<set>` with its own entries, zero where the set
lacks it, and its own animation table; `tilesets[]` describes them.
`tiles_load(set)` copies the set into charblocks 0 and 1 and points
`map_write` and `tiles_animate` at it; the sewer, forest and mystery
loaders call it before they build. Counts: forest 692, sewer 162,
myst 146. Every probe as before: mystery 28/28, critical 18/18,
quests 12/12, guard 11/11, hands 14/14.


### BARTGAME: knights at five hits (Oct 2026)

The user: knights should die after five hits of the regular sword. The
sword deals 2, so the knight's hp went 12 to 10; the mystery rooms'
captain, scaled as twice a knight, 30 to 20 (ten hits). The blocked
hits from the front do not count, as before. Mystery probe 28/28,
quests 12/12, critical path 18/18.


### BARTGAME: the mystery rooms, the swing, the shield in front (Oct 2026)

Three asks. **The shield drew behind the Bloom**: the OAM is drawn
lowest entry on top, and `player_draw` allocated the hero's entry
before the shield's; swapped for south, east and west, and kept the
other way for north, where the shield's back belongs behind him. **The
swing barely moved the body**: three poses per facing now, a wind-up
(`atk_*1`, the sword hand raised high, the head a pixel up), the blow
(the old pose) and a follow-through (`atk_*3`, the arm swung across
the body, the head a pixel down), picked by `sword_phase`; facing south
the blade travels from the hero's left to his right, so the south
poses are mirrored, and facing east it comes down over the head, so
the east wind-up starts high and right.

**The mystery rooms.** After the romhack's ? rooms (the roadmap's
"? event variety" and "combat rebalance" entries: pools by room size,
quiet kinds and gauntlets in the small pool, miniboss and gate puzzle
only where there is floor, fairies rare, no free prizes). Here:
`gWorld.myst[cell]` packs kind, size and style; `myst_generate` gives
two cells in five one (never the entry, the goal or the gardener's
dark garden): a size (small 4/10, medium 3/10, large 3/10), a style
(cave, hollow, thicket), and a kind from the size's pool of sixteen:
small: pots 3, chest 3, stranger 3, spring 1, waves 4, survive 2;
medium: pots 2, chest 2, stranger 2, spring 1, waves 4, survive 2,
plates 2, censers 1; large: waves 4, survive 2, captain 4, plates 2,
censers 1, boulders 1, chest 1, spring 1. Censers and boulders stand
on grass, so those rooms are thickets. The forest generator puts the
mouth in a wall face with reached ground below it (`gSpots.mouth`), a
MYST-typed tile: the arch of a cave, a hollow in the trunks, a gap in
the brambles. `check_exits` sends the hero into `AREA_MYST`;
`load_myst` builds the room (`myst_build`: 12x9, 18x12 or 24x16 of the
style's wall, face, two floors, props and glows off the lane and the
middle, the event's furniture, the way out in the bottom wall, shut
for a fight) and stands him over the way out facing in. Leaving puts
him under the mouth (`SIDE_MOUTH`). Switches, pots and chests are
floor tiles carrying the type under one overlay drawing, so one
drawing serves all three styles; lifting a pot clears its overlay.
`myst_update` runs the event: waves of 2 + size (+1 after the first),
two waves or three in a large room, 45 frames of quiet between; the
survive clock 15, 20 or 25 seconds with a monster every 90 frames up
to 3 + size alive; the captain a knight with 30 hp and 4 damage and
two beetles; plates pressed by the feet; censers through
`room_torches_unlit`; boulders counted when lifted; the pots' prize
pot through `myst_tile_cleared`; the spring heals on touch. `finish`
opens the way out, sets a chest at the middle and marks nothing until
the chest is opened: ten gilt, a piece of heart (`player_heart_piece`)
or a key and twenty gilt by size, then `MF_DONE`. The stranger
(`NPC_STRANGER`, the hermit's sprite and portrait) trades ten gilt for
a piece once. Done rooms rebuild quiet with an opened chest. Art: for
each style a wall mass, a face, two floors, a prop, a glow and a way
out (`mystery()`), the three mouths, the overlay switch, plate, pot,
chest and open chest, the spring. Tileset 961 of 1024, 58 animated.

**Measured.** `tools/myst_probe.py` forces each kind on one cell,
walks in through the mouth, plays it and leaves: 28/28 (chest ten
gilt; the prize pot; four plates and a piece of heart; three waves
behind a shut door and a key; the captain's 30 hp; the clock; the
spring; the stranger's trade; censers; boulders). Critical path 18/18,
quests 12/12, guard 11/11, hands 14/14, verify-world clean.

**Got wrong on the way.** The probes' `dismiss` stopped as soon as the
hero's state read normal, which it does under an open box, so the
spring's words stayed open and the next walk went nowhere; it now
waits for the box itself. The rooms were sparse at two props and glows
a size; four plus three a size now.

**Open.** The tileset is at 961 of 1024 subtiles; the next tile family
needs a budget pass (the sewer set is the obvious place to save).
Mystery rooms do not show on the mini-map or the pause map. A done
room's spring still heals (by design); a died-in fight restarts from
the hub, as every death does.


### BARTGAME: the transitions (Oct 2026)

The user: the hard boundaries between tile kinds (grass straight into
water, ground into trees, trees into water) should each have a drawn
transition, a small ledge, a sandy beachhead, foliage into the water,
possibly across tiles; for walls, water, ground and foliage, not for
single things like boulders, trees and chests.

**The tiles.** Three families of fifteen, one per combination of the
sides N=1 E=2 S=4 W=8, built by `edged()` from painters per side, with
the E/W and S painters mirrored from the W/N ones, all on one turf
(`turf(50)`) so a variant's untouched quarters share subtiles: the set
costs 44 subtiles, not 240. `shore_1..f`: water on that side; a strip
of sand (path light with path mid specks), a dark soil lip, a row of
grass dark, reeds of grass light and bright dipping in. `shore_c1..f`:
water at a corner only; a nick of sand and soil. `verge_1..f`: the
canopy on that side; under a wall (N) the shadow band of the old
`moss_shade` with fallen leaves in path browns; against its sides (E,
W) a dark strip of undergrowth with leaf tips; above a crown (S) ferns
rising from a dark row. `pedge_1..f`: on the trail, grass creeping one
to three pixels over the edge on that side with a ragged dark seam.
The water side already had its banks and corners (`water_1..f`,
`water_c1..f`), so ground to water is now a two-tile transition: reeds
and sand on the ground, a dark line and drifting foam on the water.

**The generator.** After the ground is laid and before the dressing, in
living rooms (not blighted, not sick), every plain grass tile (ids up
to `moss_blight2`) with water or a fall on a side becomes the shore of
that mask; with water at a corner only, the nick; with the canopy on a
side, or a cliff above, the verge. Every trail tile (`P_MID`) with
plain floor (not trail) on a side gets the creeping-grass edge. The
old shade pass is gone (the verge's N painter is it). The canopy's
face (`canopy_s`, trunks) now also shows over water, so a wall meets
a lake with trunks at the water's edge rather than a flat leaf mass.
`is_plain` takes the shore and verge ids, so bushes and stones may
still stand by the water or against a wall. Tileset 841 of 1024, 57
animated.

**Found on the way.** On the pinned seed the cloak's chest stood on a
one-tile causeway with water right below it, so it could not be opened
from the front at all; the old wide-margin water check had let the
probe stand there, the new edge check drops him in. Chests, like
censers, now take `ensure_fronted_spot`: clearance first, then any
spot that blocks nothing, always with open, reached ground south of
it. Critical path 18/18 on three seeds after, quests 12/12, hands
14/14, guard 11/11.

**Open.** Sick rooms (stained grass) and blighted rooms keep hard
edges: their ground is on the blight palette, and the shore and verge
families are forest-palette grass. A blight-palette set would be the
same painters on a stained base. Water against a bridge keeps the
water's bank line only. The trail's edge has no diagonal-only case.


### BARTGAME: the shield, the water's edge, going under (Oct 2026)

The user: start with a sword on B and a shield on L; the shield blocks
most attacks and projectiles while used, with the Bloom shown holding
it, wooden to begin with; proper animations for drowning and for
falling into a hole; and the hit detection at water and holes, which
only drowned the hero deep inside a wide pool, should trip the moment
the feet cross a tile's edge.

**The loadout.** `ITEM_SHIELD` (0x40), `EQ_SHIELD`; a new game owns
sword and shield, equip A none, B sword, L shield. `player_has_item`
knows it; the pause table lists the Bark Shield ("Planks bound in
brass. Held up, it turns bites and seeds."), and the owned row draws
every holdable through `hud_equip_icon`, which draws the shield from a
new resident `shield` sheet at OBJ tiles 20..31 (three frames: front,
side, back) after the sword's 8..19.

**The guard.** While the shield's button is held in the normal state
(and nothing is carried), `gPl.shield_up` is set: walk speed halves,
the facing stays where it was, the hero wears the `guard_s/n/e` frames
(hunched one pixel), and the shield is drawn before him (front view
south, side view east and west, its back behind him north, drawn under
him then). Rolling, lifting, falling and hurt drop the guard.
`player_hurt` now returns whether the blow landed: with the shield up,
a blow whose push direction lies within five thirty-seconds of the
facing turned round (so, from the front) is turned: a clang before
the hero, the bump sound, a six-frame shove of 0.75 px, no damage, no
invulnerability. Every attack goes through `player_hurt` (bites,
knight swings, seeds, spores, blasts), so all of them are turned from
the front; from the sides and behind they land.

**Going under.** `check_floor` tests the feet point two pixels above
the feet, with no inner margin: the frame it reads water or a pit, the
hero goes under. `start_fall` now takes the kind and the tile, drops
the carry and the guard, and draws the hero into the tile's middle so
the animation sits in the water or the hole. Six hero frames: `drown_1`
(the bloom flailing, arms up, a ring of water), `drown_2` (only the
petals above the ring), `drown_3` (rings), and `fall_1/2/3` (the hurt
pose, then the same shrunk to half and to a quarter, sinking). Water
shows its three for 32 of the 36 frames; a hole its three for 24, then
nothing until the return.

**Measured.** The new `tools/guard_probe.py`: the loadout; walking into
a pond the hero goes under with his feet one pixel before the tile's
edge (x 271 of 272) and comes back a quarter heart down; the chasm
gate without the cloak drops him in and brings him back; a beetle set
at his front while he guards costs nothing, at his back a quarter
heart. 11/11. Critical path 18/18 on two seeds, quests 12/12, hands
14/14.

**Got wrong on the way.** The probes pressed A for the sword and B for
the items, and the patch that moved them aborted on an unrelated
assertion before reaching them, so every thorn gate failed and the
menu probe put the shield on L; retargeted, all pass. The probes'
`equip_b` now writes slot A (the free one) and keeps its name.


### BARTGAME: waterfalls and the lit walls (Oct 2026)

Two more pieces of the forest board. **Waterfalls:** `raise_terrace`
keeps its row in `sTerraceRow`; `add_waterfalls` picks one or two
places where four ledges run together, turns the middle two into
`M_FALL`, gathers a pool of water on the high ground behind them
(floor tiles that carry no trail) and a pool two deep under them as
far as the ground allows. `waterfall` is a stone-palette tile of three
frames, streaks of lit water scrolling down a dark face under a
foaming lip; `water_foam` is the churn under it (water whose north
neighbour is a fall), and the bank mask treats a fall as water so no
line is drawn between them. A fall is WATER-typed: walk into it and
you take the quarter heart and the way back, like any water. **The
lit walls:** in a blighted room every wall face (a wall tile with
ground below it) is `blight_wall`, `blight_wall2` or, one in five,
`blight_wall_lit`: old stone blocks on the blight palette's bark greys,
violet light climbing them from the ground, a crystal set in the lit
ones with a glow that pulses. Tileset 797 of 1024, 57 animated.
Critical path, quests and hands probes as before.


### BARTGAME: the sickness, after the forest board (Oct 2026)

The user: more dynamism and variety in the forest's things (several
larger trees, rocks that belong to the scenery, mossed over, buried,
in the roots of trees), and the art pulled back toward the vision
board as closely as the GBA allows: the sparkle, the blight, the
darkness, the disgust, the beauty, the glamour; a forest falling into
a deep sickness, not a stale one.

**The board, read again.** Its forest is dark: a canopy of blue-black
with lit green clusters, ground of olive with bright grass clumps and
warm soil, deep navy water with cyan sparkle, amber lanterns hung in
gnarled trees, white four-point stars on the grass, and on its right
half the rot: purple ground that glows, black dead trees veined with
magenta, crystal clusters, grey stone walls lit violet, a drifting
purple mist. Palettes moved toward it: grass deep/dark/mid/light/bright
'#14301c' '#20482a' '#3a6a2c' '#5c9c3a' '#a4dc4c' (GRASS_MID darker,
so every prop's grass-through follows), soil '#4e3c20'..'#b49c58',
canopy '#0a1a1c' '#103428' '#1a5438' '#2e864c' '#60c060', water
'#081a48' '#103478' '#1c6cc0' foam '#a8f4ff', blight '#200c38'..'#ffb4ff'
with a brighter glow. An eighth BG palette, `cliff`: stone deep..bright,
moss dark..light, soil dark..light, cream, lichen violet, grass mid and
bright, so a rock can sit in textured turf with a ring of soil and a
cap of moss instead of on a flat square of one green.

**Variety.** Rocks in three shapes on the cliff palette (`rock` sunk in
moss with tufts over its foot, `rock2` buried flat with grass over its
edge, `rock3` two stones stacked with lichen), the liftable small stone
and the boulder redrawn the same way, the great boulder with a sapling
rooted in its crack, and `treerock` (2x2): a stone wedged in the roots
of a stump. Trees: `tree2` (2x3, a lantern hung in the crown with its
glow on the leaves), `gtree2` (3x4, lopsided, a lantern under its low
branch, a knot), and `btree` (2x3 on the blight palette): a black
twisted trunk, bare branches clawing up on the overlay, magenta veins,
glow at the tips. `scatter_rocks` picks a shape per rock; `place_tree`
takes the room's kind (the dead tree in the rot, else one in three
with a lantern); `place_great_tree` picks a shape; a treerock stands in
two rooms of five. Ledges and pits moved to the cliff palette with a
mossy brow and a foot of soil.

**The sickness by depth.** `sick` (stage 2): grass stained violet
(`blight_ground0/1`) split by glowing cracks (`blight_ground2`), one
canopy tile in five sick. `blighted` (stage 3, the arena): the floor a
mix of `blight_floor` (purple with patches), the new `blight_floor2`
(dark purple, pits of black, short seams of light that pulse),
`blight_ground2` and the veins; the canopy `canopy_blight` or the new
`canopy_blight2` (leaves veined with light, two frames); fourteen
`blight_mist` overlays (sparse motes that drift) and the dead trees.
The living rooms get `sparkle_white` overlays (four-point stars that
wink, ten a room) beside the gold motes, 22 tall grass clumps and 16
flower tiles. Turf gets eight bright tips a tile instead of four.
Tileset 780 of 1024 tiles, 54 animated.

**Got wrong on the way.** The first `blight_floor2` carried two long
cracks per tile; tiled, they read as a rain of slashes. Shortened to
three two-pixel seams. The water stayed too bright a blue for the dark
wood and went two shades deeper.

**Measured.** Critical path with the boss 18/18 on 0xB4A7, 0x1234 and
0x7777; the quests 12/12 on 0x28c, 0x1234 and 0x3; the hands 14/14.
Every room of the pinned seed rendered and read against the board.

**Probes hardened on the way.** `cross` held the direction for the
whole 160 frames, so after the room changed the hero walked on into
whatever the new room had in front of the door; in cell 17 of 0x28c
that was water, he was mid-fall when the probe placed him at the next
gate, and the fall snapped him back. `walk_until_new_room` releases
the key the frame the room changes, and `teleport` now sets the state
to normal and the safe ground to the spot. The censers: three of the
four in cell 18 of 0x28c had a wall or a cliff below them, and the
probe only lit from below; the generator now wants open, reached
ground south of a censer (the hero's natural side), and the probe
tries the other sides too, clearing the room's monsters first, since a
bite cancels the swing.


### BARTGAME: the pause menu, the hands and the winding wood (Oct 2026)

The user asked for three things: a pause menu after the Minish Cap's,
with up to three items equipped to A, B and L and R kept for rolling
and for picking up bushes, pots and small rocks (bigger things later,
with an upgrade); art closer to the vision board's richness, textures,
deep colors and bright shimmering lights; and forest rooms that are
paths and winding mazes with open areas and tight squeezes, not flat
boxes with things scattered in them.

**The buttons.** `gPl.equip[SLOT_A..SLOT_L]` holds an `EQ_*` per button
(none, sword, bombs, lamp, cloak); `player_equip_keys(eq)` returns the
key bits of whichever buttons hold the thing, so the sword swings on
whatever button it sits on and `items.c` fires the bombs, the lamp and
the cloak the same way. A new item takes the first free of B and L. The
pause menu (Start) has two pages, R turns them: ITEMS shows the three
buttons with their icons, the R hand marked "lift", the row of owned
things with a lit frame on the cursor and the chosen one's name in
gold and two lines of description; A, B or L puts the item on that
button, `player_equip_set` clearing it from any other. Worn things
(the gauntlet, the relic) only bump. THE WOOD is the old map page with
the quests and the run's numbers. The HUD shows the three slots with
their icons, lit when held, the bomb count under the slot that holds
them, and the R hand.

**The hands.** Tile types `LIFT1` (bush, small rock, pot) and `LIFT2`
(boulder); both solid. R before one of them, standing still, lifts it:
`room_lift` swaps the tile for the ground next to it and returns the
kind; `PS_LIFT` holds the item-get pose for twelve frames and
`PS_CARRY` walks with the thing drawn over the head from the `lift`
sheet. R again throws it: an `OBJ_THROWN` actor at 2.5 px a frame from
z 24 with gravity 1/8, breaking in a puff on the ground, a wall, the
room's edge or a hittable monster (two damage for a bush or a pot, four
for a stone), with a 25% drop. A boulder needs the Rot Gauntlet
(`ITEM_GAUNTLET`), the second lock's reward, with a guaranteed
`CHEST_GAUNTLET` in some free room. The sword cuts bushes; a bomb
breaks any LIFT1 tile. Hurt or falling drops what is carried (it is
lost). R while walking still rolls.

**The wood.** `roomgen.c` rewritten; rooms are 32x24 (`FOREST_W/H`),
the BG maps were already 64x64 tiles. A room starts as solid canopy in
a carve mask (wall, floor, water, bridge-h, bridge-v, ledge, ramp): a
two-wide corridor three deep from each open door; three to five
elliptical clearings (3-6 by 2-4); from each door's inner end a winding
path to its nearest clearing, the clearings chained, a fourth link for
a loop. `carve_path` steps one tile at a time toward the target along
the longer axis three times in four, carving a w by w block where w
changes every few steps among 1, 1, 2, 2, 2, 3, and marks each tile
with the direction it ran and the middle line, which becomes a soil
trail. A clearing with rx >= 4 and ry >= 3 is a lake one time in three
(always in a pond room): a ring of water round an island, the paths
already through it left dry. A path that steps onto water lays a plank
in the direction it moves and keeps its axis until it is off the
water, so bridges run straight from shore to island. A river (one room
in three, every pond room) meanders two tiles wide, its position
wandering one tile every four; it only shows where it crosses open
ground, two tiles under the trees on either side, so a bridge always
spans water and the canopy is not cut by blue bands; where it crosses a
marked path both its rows become planks across. A dry room (one in
three, every ruins and boneyard) raises a terrace: on one of the rows
7, 8, 13, 14 or 15 (never the side doors' rows) every floor tile with
floor above becomes a south ledge the hero can drop from, except one,
the ramp; the high ground then joins the low only through the ramp and
the drops. The canopy is auto-tiled from the mask: a trunk face where
ground lies below, a lit crown where ground lies above, a hanging
lantern one time in six where a face lies two rows down, fireflies in
the leaves one tile in seven; grass with a wall or a cliff above it is
the darker `moss_shade`. Door gates, the approach clearing and the flood
repair from the first door are as before, with water on the repair's
way getting planks. Dressing: one or two 2x3 trees in a clearing of
rx >= 4, a lantern post at a clearing's heart; 4-7 bushes, 1-3 small
stones, stumps, logs, lantern posts, tall grass and flowers; the
archetype's thorns, pillars, ruin walls, statue, bones, pools,
crystals, dead trees. Every solid is placed only where `simple_spot`
holds: the floor round the tile forms a single run round its ring of
eight, so whatever went through it can go round it, and no bush, torch
or tree trunk ever closes a way. Three rooms in five dig an alcove: a
pocket two tiles into the wall beside a path, a bush or a boulder
across its mouth, a sparkle on the hoard tile, where `spawn_cell_objects`
puts a placed ten-gilt pickup (`v[2]`, no fading) until `CELL_LOOTED`
(bit 4 of `Cell.opened`) marks it taken. Monster spots: density + 2.
Floor coverage over the pinned seed's 25 rooms: 119 to 313 of 768
tiles; 20 of 24 non-arena rooms have water, 3 have a cliff.

**The art.** `marks()` now textures its base: grass gets seven dark
dashes and four lit tips per tile, soil five and five, seeded by the
marks' positions, so moss0-2, the stains, the flowers, the bones and
the trunk grass all carry it. `moss_flowers2` (gold and cream),
`moss_shade`, `bridge_v` (the planks transposed), `canopy_glint` (two
frames, the lights trade places), and water in sixteen variants
(`MT_WATER + mask`, N=1 E=2 S=4 W=8 for ground on that side): a dark
bank line and a fringe of foam that drifts between the frames; lilies
only on open water. Fireflies: `FX_FIREFLY` actors, six per living
room, each on its own loop (`x += SIN(ph)`, `y += SIN(2ph+64)/2`), a
white spark in a gold glow that swells and goes dark 24 frames in 128.
Palette: grass deep and leaf deepest a shade deeper, lantern bright a
shade brighter. Tileset 465 of 1024 tiles, 31 animated.

**Set pieces.** The user's note mid-round: everything was one tile;
things should span tiles, with art that uses the area. So, painted
whole and sliced row-major into `name_0..` by `piece()`: the great tree
(3x4: a crown of ten lit leaf masses 48 wide on the overlay over
whatever lies behind it, a trunk with a dark hollow, roots over three
tiles of turf; the trunk tile solid in its top half, the root tiles
ground), the flower meadow (3x3: forty blossoms thickest round a flat
stone at the heart and thinning to the rim, so it blends into the
turf), clover (2x2), the fairy ring (2x2: eight glowing mushrooms round
a violet stain, the blighted rooms' meadow), the great boulder (2x2: a
lit sphere with moss on its crown, a crack, a shadow), the hollow log
(2x1), the lily raft (2x2 animated: broad pads and a gold lotus on open
water), the ends of a cliff (`ledge_s_w/e`: the stone stops and the
grass wraps) and lake corners (`water_c1..f`: a nick of bank and foam
where ground touches open water diagonally). The generator places a
great tree in two rooms of three (two in a grove) with `place_great_tree`
(crown tiles free of overlays and doors, roots on plain ground, the
trunk a simple spot), a meadow or a fairy ring in every clearing of
rx >= 4 and ry >= 3, one great boulder and one hollow log in half the
rooms through `simple_block` (the single-run test round a block's
ring), one or two clover or fairy rings anywhere, a raft on each lake
where two by two of water has water on every side, caps on every
cliff's ends. `is_grass` became `is_plain`, which also takes the blight
grounds: before that the blighted rooms got none of their crystals and
dead trees, since `scatter_solid` only took grass. Tileset 676 of 1024
tiles, 50 animated.

**Measured.** Critical path with the boss 18/18 on 0xB4A7, 0x1234 and
0x7777; the quests 12/12 on 0x28c, 0x1234 and 0x3; the new
`tools/lift_probe.py` 14/14 (roll, lift a bush, the ground bare, throw
as an object, it breaks, a boulder bumps without the gauntlet and lifts
with it, the alcove opens, Start opens the menu, RIGHT then L puts the
bombs on L, Start closes, L drops a bomb); 64 beetles at lag 1.000;
`make verify-world` 20,000 seeds clean. Every room of the pinned seed
rendered from RAM (`tools/roomdump.py` through a warp of the
transition's statics) and checked by eye.

**Got wrong on the way.** The boss roamed over the canopy: its clamp
was the room rectangle, and the arena is now an ellipse of floor in
the middle of a 512x384 room, so the probe could not reach it (11
swings in 400 steps); `clamp_in_room` now pulls it a pixel a frame
toward the middle when outside an ellipse 80 px in from the sides.
The first rivers converted wall tiles too, which drew blue bands
straight through the canopy. The first clearings (2-5 by 2-3, two to
four of them) left floor at 13-28% and the rooms read as corridors.
The probe's roll test pressed R through `hold`, whose `set_keys`
replaces the held d-pad, so the hero stood still; both keys are held
together now. The quest probe clears a hunt room's monsters through
RAM before each crossing, which finishes the hunt and opens a box in
mid-walk; the probes now close any box before walking and before
talking, and walk again if the room did not change. With the corridors
funnelling monsters into the door lanes, a bite at the thorn gate (hp
24 to 12) stopped the sword cutting it and the crossing failed; the
critical path probe now clears the room's monsters before every
crossing, as the quest probe already did: it tests gates, not fights.
The lift probe looked for the thrown object four frames after the
press, by which time a bush thrown at a near wall had already broken;
it looks on the next frame now.

**The boxes were see-through (follow-up).** The user: the scene showed
behind the menu text instead of a solid black ground. The font's glyph
tiles kept index 0 behind the strokes and a space was tile 0, so inside
a box every letter cell and every blank showed the layers under BG0,
the hero's sprite included; the frame's fill tiles were the only
opaque ones. `text_init` now builds a second copy of the font at
`FONT_BOX` with the box fill (E) behind every glyph; `bg0_print`,
`bg0_print_gold` and `bg0_print_num` use it and fill spaces, and the
HUD's numbers and the title's PRESS START use `bg0_print_hud` and
`bg0_print_num_hud`, the plain font over the world. The rule, cursor,
arrow, unknown-map, hand, coin, button and slot tiles fill their
transparent pixels too. Checked by counting colours inside the pause
box: before, 1,769 pixels of grass green among the fill; after, none.

**Two more (follow-up).** The dialogue box and the shop still showed
the scene through their letters: the typewriter in `textbox_update`
put glyphs with `bg0_put` and the plain font index, bypassing the box
font; it uses `FONT_BOX` now, and a count of stone greys inside the box
went from 994 pixels to none. And the sword's swing showed stray pixels
on its last frame: the blade sheet is three frames of four tiles at OBJ
tiles 8..19, and the HUD's mini-map was drawn into tiles 16..31, so the
map's parchment overwrote the third frame. The map lives in the last
sixteen OBJ tiles now (`OBJ_TILE_MINIMAP` 1008) and the sheet allocator
stops below it.

**Open.** A one-wide plank path that turns a corner over water shows
planks of both directions meeting at the corner. Islands are rare
(rx >= 4 and ry >= 3 clearings). Props drawn on the wood and stone
palettes sit on a flat patch of the single grass tone, which shows a
little against the textured turf. The terrace is a single cliff row;
no east or west ledges yet. The thrown object does not hurt the hero's
own bombs or trigger switches.


### BARTGAME: the concept boards become the game (Oct 2026)

The user uploaded four boards: a UI design board, a forest scene, the
sewer hub, and a sprite and tile sheet ("The Bloom", "The Billious
Peddler", "The Pale Gatekeeper"), and asked for every sprite and piece
of artwork upgraded to match them.

**Art.** Eleven palettes rebuilt around the boards' colors: teal water
that glows, amber lanterns, warm grey stone, violet blight with magenta
cracks, gold frames. Ninety-nine metatiles: lush grass, tall grass,
blue and pink flowers, tan paths, canopy walls with hanging lanterns,
fences, logs, a plank bridge, lily pads, stone cliffs, a hare statue
for the shrines, a stone arch for the way down; a blight set for the
deep rooms (stained grass, glowing cracks, crystals, dead trees, a sick
canopy); a sewer of flagstones with moss, wet bricks, a waterfall, a
two-tile round drain, pipes, ladders, candles, lanterns, banners,
barrels, crates, skulls, the Peddler's red awning and the Gatekeeper's
rune rug, all standing on flagstones drawn in the props palette. The
hub room was laid out again after the board. The hero is a chibi
flower-child built by the painter (eight petals round a lit face),
with 22 frames; the five NPCs were redrawn; seven 32x32 portraits.

**Interface.** The HUD has gold item slots between L and R with the
chosen item lit, the sword on A, a purse and keys, and a mini-map
sprite the CPU draws into OBJ VRAM. Dialogue boxes show the speaker's
name in gold (palette 14 is the HUD palette with gold ink) and a
portrait sprite over the frame. The shop is a list with icons, prices
and a description. Start opens a pause screen with the map, a legend,
the items with icons, the quests and the counters.

**What went wrong.** Random mixing of green-based and purple-based
floor tiles made a checkerboard: the deep rooms now use one base per
room. Prop tiles on a flat grey square looked pasted on: the props
palette got the floor's two stone tones. The shop's descriptions ran
past the frame and wrote glyphs into column 29, visible beside later
boxes: prints clip at the frame now and the copy is shorter. The
probes' walk into the wood was hard-wired to the old hub and drowned
in the new channel: one shared `enter_forest` in `tools/probe.py`.

### BARTGAME: the art redrawn (Oct 2026)

The user: "massively improve the quality of the art work ... very
clear, crisp textures and sprites ... much more vibrant, much more
stylized ... a mix between the movie Excalibur and the Legend of Zelda
... Rework all of the sprites and the animations."

Everything drawn is new. Eleven 16-color palettes replace four: every
material has a dark hue outline, three tones and a gleam, shadows lean
blue and lights lean gold. The ground is hand-placed tufts, flowers,
blight stains and pebbles instead of speckle noise; the canopy walls are
leaf masses of overlapping lit blobs that wrap at the tile edge so they
seam; the wall face is thick dark trunks under a leaf fringe; trunk,
stump and thorn tiles moved to the grass palette so they sit on real
grass. The hero is a chunky outlined plant-knight: a poppy bloom with a
pale face and a gold stamen crest, a leaf cape over a chrome gorget and
breastplate, a gold belt, root boots, with new jump and item-get frames
wired into `player.c`. The monsters, the chrome thorn knight with its
crimson tabard and violet shield, the five NPCs, the one-eyed Blight
Heart, the pickups, the Grail and every effect were redrawn. The HUD,
the text box and the map got new tiles; the font is a hand-drawn 5x7
instead of a thresholded TrueType; the title is a painted night over the
wood with the Grail burning above a bevelled gold name.

**How it is made.** `art/px.py` holds the painter: letter legends to hex
rows, automatic outlines, flips, compose, and a canvas with lit blobs
and shaded balls (one lighting rule for every round thing: beetles,
slimes, bombs, the heart). `tools/preview.py` and a scratch renderer
showed every sheet at 6x between passes; the first pass of nearly every
sprite needed one more (eyes too small, a profile that read as a hood,
a wall face that read as a fence, a sewer whose floor matched its
walls). The room generator's floor mix went from 40% accent tiles to
22% so the sprites read.

**Measured on the new ROM**: critical path 18/18 on three seeds, quests
12/12, lag 1.000 with 65 beetles, 20,000 mazes clean on the host. The
world tileset is 226 of 1024 tiles, the sprites 559 OBJ tiles, the title
379.

### BARTGAME: the new game, first demo (Oct 2026)

The user: "build the game ... a working demo of the game that has a hub
world and 1 overworld map area. The hub world is a sewer. The overworld
map area is a mystical forest that has been overtaken by a blight ...
Build everything: the engine, the sprites, the animation, everything."

It lives in `bartgame/`, its own tree with its own README. Nothing in the
decomp is used at run time; `tools/bin/gbafix` writes the header. What
was built: a from-scratch engine (Thumb C, no libc, PSG sound), a Python
art pipeline, the Drain hub with a sage and a shop, a 5x5 maze generated
from the title's seed with crack, web and chasm gates and their key
items always placed before them, six room archetypes, five monster AIs
ported from TMC's numbers, bombs, lamp, cloak, keys, three quest kinds,
shrines, the Blight Heart boss, title, map, win and death screens.

**Measured in mGBA**, by probes that read RAM by linker symbol:
`tools/critical_path.py --boss` walks the key chain to the win screen,
18/18; `tools/quest_probe.py` plays the three quests, 12/12;
`tools/perf_probe.py` holds lag 1.000 with 65 beetles, 25 knights or 41
spitters live.

**What went wrong on the way.** The Makefile tracked no header
dependencies, so a padded struct never recompiled and a probe read actors
at the wrong stride; `-MMD -MP` fixed it. A `grep` for "error" hid make's
"Error 1", so two ROMs tested were stale and an hour went to NPCs that
"did not spawn". A metatile built from a clump helper used '0' where it
meant transparent and drew whole floors black. The title's tiles share the
world's charblock and the animated-tile DMA kept writing over them. Two
"failures" were the probes: a swarm knocked a standing hero onto the exit
stairs, and extra A presses re-opened a dialogue so the box ate the jump.

**Beyond the pinned seed.** Running the critical path on five more seeds
found four generator defects the pinned seed never showed. Two key gates
could land on one path edge when the path was short. A locked door could
stand in front of a key item: the lock check looked only at the first
room behind the door, not the whole branch. A key chest could sit in the
lane the hero walks on entering, so it opened itself and its text box ate
every later input. The spanning tree, a straight-biased depth-first walk,
put 18 to 21 of the 25 rooms on the way to the Heart, which left too few
side branches for locks at all. Now the gates take distinct, spread
edges; a lock is refused if anything the run needs lies anywhere beyond
it; spots keep out of the four door lanes; the tree grows from a random
open cell a third of the time (mean path 13, about 12 side rooms, 1.1
locks per run). `make verify-world` compiles `world.c` for the host and
checks twenty thousand seeds: every key item, key chest and the goal
reachable in order without a lock, all three quests present. The cloak
jump grew from 32 to 40 px: with a one-tile chasm at the room's edge, the
north landing window was 10 px wide. The probe itself stood a tile too
far from west doors (the one side the generator did not keep clear) and
let monsters bite the hero off a chest; both fixed.

### The new game builds its own engine: `12_FROM_SCRATCH_ENGINE.md` (Oct 2026)

The user: the new agent "will be building the engine from scratch ... should
play like TMC in terms of controls and player/sprite mechanics (like
player/enemy speeds, bounce, roll, fire rate, etc etc) ... built from the
ground up to have the absolute highest performance possible on the GBA ...
a much greater ceiling for on-screen enemies, sprites, animations, and
content than what TMC can offer us."

That overturns the handoff's "fork the decomp" advice. The new doc says what
the agent needs from TMC: the feel spec, the behavior vocabulary, and TMC's
measured ceilings. The README and docs 01-04, 07-11 now mark themselves as
spec or reference.

**Two tools, under `tools/newgame/`.** `extract_feel.py` writes TMC's
mechanics as data: 213 enemy forms, 131 hitboxes, 5,220 collision-matrix
cells and 158 player animations with their keyframe cues. The matrix and
the animations come from the vanilla ROM. `feel_trace.py` records one enemy
frame by frame beside a standing player.

**What went wrong on the way.**

- **The first extraction was silently misaligned.** Rows whose hitbox was
  not named `gHitbox_*`, or carried a cast, failed the regex and were
  dropped. Every later id shifted, and row 0x46 "Bow Moblin" carried
  Lakitu Cloud's values. The Bow Moblin's sheet then read as swap while the
  ROM showed it shared. The parser now holds each row's place and stops on
  one it cannot read: 102 ids, 213 forms.
- **The first traces read nothing.** The region's endless wave refilled the
  room with Octoroks, and a message box froze everything. The tracer now
  pins its enemy by address, culls the refills, and dismisses messages.
- **The first shot count was 0, and it was the probe.** The tracer matched
  projectiles by parent, and `EnemyCreateProjectile` sets no parent. Shots
  are now counted by appearance in the emptied room. The Octorok also spits
  only at the end of a walk while facing the player. Spawned 64 px south of
  the player over 10,800 frames: 10 rocks at 2.5 px/frame, at least 98
  frames apart, 320 median.

**A handoff claim corrected, measured.** "Every live enemy holds its own
GFX slot, so nineteen of one kind hold nineteen" (`HANDOFF_ISSUES.md` §4)
is true only of swap-sheet kinds: 36 of 213 forms. Counting the slots each
live instance points at, with a two-kind control showing two slots:

| kind | sheet | instances | slots |
|---|---|---|---|
| Octorok | fixed | 1, 6, 8 | one 3-slot sheet |
| Keese | fixed | 12 | one sheet |
| Bow Moblin | fixed | 1, 6 | one 8-slot sheet |
| Stalfos | swap | 1, 6 | 8, 18 |
| Keaton | swap | 1, 6 | 7, 12 |
| Darknut | swap | 1, 4 | 8, 14 |

**Feel facts read from the source** and written into the doc:

- The roll's speed follows its animation cues: 2.0, then +0.125 a frame,
  then 3.0, then 0, over 25 frames.
- Gravity is 0.125 px/frame². A cape jump is about 33 frames and 17 px.
- A typical enemy contact knocks the player back 1.5 px/frame for 8 frames,
  with 30 invulnerable frames.
- The sword's charge to a spin is 80 frames, 40 with Fast Spin.
- There is no hit pause: nothing outside `main.c` sets `pauseFrames`.

### Handoff for the new game: `docs/newgame/` (Oct 2026)

The user is starting a new game on this engine: the same mechanics, its
own sprites and map, a hub plus nine procedurally generated areas, tuned
for the most enemies the GBA can run. They asked for handoff documents
covering everything the next agent needs. Twelve documents are in
`docs/newgame/`. Start with `00_README.md`.

No ROM code changed. The documents were written from the source and the
existing records. Three claims were checked against the source before
they went in:

- **Ledges are act tiles by direction** (`sub_08079550`,
  `gUnk_0811C1E8`): north 43/65/78/76, east 44/66/76/77, south 42/64/79/77,
  west 45/67/78/79. The decomp names some of their surfaces conveyors,
  and that name is unverified.
- **The Mole Mitts dig wall faces with act 0x56** (collision 0x0f-0x16).
  Soft earth is act 0x0d.
- **Fixed GFX sheets are shared by reference count. Swap sheets cost one
  slot per instance** (`src/vram.c`). That is the main lever for big
  enemy counts.

The generator plugs into one place: `LoadRoomGfx`'s `LoadMapData(map)`
call. Every other piece of room state the game uses at play time is
already in RAM (`mapData`, collision, act tiles,
`gArea.roomResInfos[].exits` and `.properties`). About 31 KB of EWRAM is
free above `gEndOfEwram` (0x02038560).

### Hyrule Castle is the sixteenth region (Oct 2026)

The user: "integrate ... Hyrule Castle (the normal one, NOT dark hyrule
castle) ... the same as the overworld regions, with enemy waves scattered
throughout the rooms. For now, we will not be doing ANY wave clear rewards
... identify a few rooms that would work as ? rooms ... scatter some
kinstone fusers throughout Hyrule castle, and find some spots to spawn
things like pot quests, Zelda quest sprites, and boulder puzzles if we can
fit them."

The castle has five real rooms (rooms 5-7 of `AREA_HYRULE_CASTLE` are
empty). `room_shot.py` (new) stitches a whole room into one picture;
`castle_survey.py` (new) floods each wave room from every arrival it has.

| room | what it is | in the game |
|---|---|---|
| 0 | the entrance hall, two side chambers, the garden's north gate below | pool row 20, waves |
| 1 | the ring hall round the inner courtyard (the courtyard itself is walled off) | pool row 21, waves |
| 3 | the lower hall: the cellar's west border, doors up to rooms 0 and 1, the sanctuary door | pool row 22, waves |
| 2 | the King's throne room: King Daltus, Minister Potho, the smith, six guards | ? room, site 119 |
| 4 | Zelda's bedroom | left out: walled off from the throne room, nothing walks in |
| sanctuary entrance | the courtyard garden behind the castle | ? room, site 120 |
| cellar 0 | the tunnel under the garden's north-west hedge | ? room, site 121 |

**The region.** `QS_REGION_HC`, last in the enum, adjacent to the garden
only. Each wave room is one floor component from every arrival (333, 404
and 592 tiles), spots by farthest-point spread, 100% of the floor within
96px of one. The three rows are waves as scenery
(`QuickStartRegionAllowsWave`): no clear reward, no WAVE step, no WAVE
carrier. There is no boss: `QuickStartRegionAllowsBoss` names no castle room.
The castle is never the drop (`QuickStartRegionDropWeight` 0, and the
re-draw skips it), so every other region's drop odds are unchanged. Its
per-row state takes window offsets 17-58. Its hint lines are bank 2's last
two (254 region, 255 Element). That bank is full now.

**What had to change to walk it:**

- The halls' doors down into the lower hall are `LOCKED_DOOR` objects
  waiting on flag 0, which nothing sets, so the lower hall was one-way. The
  castle's quirk hook opens them: the saved floor tile goes back and the
  door is deleted. The same hook sweeps the guards.
- The garden's hedge ladder into the cellar was blocked on the user's
  earlier call ("block that entrance for now"). It is reopened, and both
  cellar rooms are blessed pocket rooms. The cellar's door into the lower
  hall is vanilla's button puzzle (global flag 69).
- The courtyard's own door into the Elemental Sanctuary is refused:
  `AREA_SANCTUARY_ENTRANCE` is a contained area now.

**Fusers.** Three spot rows, nine spots each, kept clear of doors, puzzle
boards and reserved tiles. The castle owns no fusion, so the garden's two
travel in, and so do North Hyrule Field's six by a castle rule in
`QuickStartFuserPlacements`. The invariant mirror has the same rule. The
first run showed none standing: the castle's sweep called
`QuickStartIsOurNpc(ent, -1)`, which spares only Zelda faces, so a fuser
wearing another face of the cast was deleted the frame it stood up. Hyrule
Town's sweep had the same latent bug. Both now pass the room's fuser index.

**Quests.** The pot quest and the ZELDA-sprite quests (hunt, scavenger
hunt, stealth, courier) draw their host from every pool row and their spots
from its wave table, so the castle hosts them with no extra rows. Boulder
puzzles need generated boards. `block_puzzles.py --append` (new) builds them
for new owners only and leaves the shipped 112 frames untouched. The
captures the shipped header was built from are not in this checkout, and a
fresh capture no longer reproduces it, so a full regeneration would have
reshuffled every room's puzzles.

The first castle build put a maze over the ring hall door's landing in the
lower hall. The ROM read it as solved the moment it was dealt (found by the
reset rule in `block_probe.py`, 35/36). The generator now reserves every
door and border landing into a room, plus the ring round it.

**Reach and the simulator.** The castle is node 43 in `world_reach.py`,
appended so no node moves. `reach.h` was regenerated: 44 nodes, castle to
garden and back free through the gate. `sim.py` parses the area-wide no-wave
rule and the zero drop weight.

| check | result |
|---|---|
| `castle_probe.py` (new): rows, waves dealt and replaced, nothing paid, swept, 17 crossings walked with containment live, the cellar ladder, the sanctuary door refused, the three sites, every quest kind in every wave room | 39/39 |
| `chain_audit.py --sites 119:122`: every kind the three ? rooms deal, finished | 18/18 |
| `block_puzzles.py --verify-append`: 15 frames, 103 contents replayed solved | 0 problems |
| `block_probe.py --rules` on the castle's frames, every content | 103/103, every rule held (was 35/36 on 3 a frame before the landing reserve) |
| `invariant_check.py --regions`: fuser tier, castle and town | 5 castle fusers and 3 town fusers standing; 0 failures |
| `lantern_probe.py --kind cleanup --sites 119-121`: the 12 Gust Jar layouts the castle's ? rooms gained (`lantern_rooms.py`, additive) | 12/12 to DONE |
| `site_roll_validate.py`, all 122 sites | 1830/1830 |
| `chain_roll_validate.py --cases 500` | 500/500 |
| `sim_validate.py` | 402/402 |
| regressions: `town_probe` 18/18, `well_probe` 7/7, `finale_probe` 7/7, `win_probe` 4/4, `memory_probe` 9/9, `inn_probe` 7/7, `difficulty_probe` 5/5, `veilfalls_probe` 17/17, `scenario_probe` 15/15, invariants (static) clean, `reach.h` and `portals.h` up to date | pass |

The landing reserve is opt-in (`Floor(r, landings=True)`, the block
generator only): `portal_rooms.py` shares `Floor`, and with the reserve its
Boomerang tree tiles moved off the ones the ROM sweep measured.
`scenario_probe.py` hosted the carry quest in Lon Lon Ranch, which has had no
carry pair since the quest was rebuilt for one room, so its giver never
stood (14/15 before this, on any build since). It hosts it in North Hyrule
Field now, pair forced.

### Hyrule Town's well: the fall no longer freezes, the underground joins the town (Oct 2026)

The user: "The player can currently fall into the well in Hyrule Town, but
the game freezes from there... Let's go ahead and incorporate that room into
our game." The well is a hole, not a door: a hole manager in the square
(gHoleTransitions row 60, a 3x3 box at tiles (47, 39)) drops the player into
`ROOM_HYRULE_TOWN_UNDERGROUND_1`, the well room. Its rim is solid, so the way
in is a jump. Neither underground room was in a region, so the field
containment cancelled the fall's transition after `PlayerFall` had already
hidden the player, who then stayed undrawn in `PLAYER_FALL` for good.

Both underground rooms are now Hyrule Town region rooms
(`QuickStartRegionOfRoom`, `room_owner.py` RING, `traversal_audit.py`), and
the underground is policed like the other region areas. What that opens:

- the well room's ladder, back up beside the well;
- the well room's east passage into the main underground room;
- the main room's ladder, which comes out by a chimney on a walled house
  roof in the square's north-east. Its only exit is down the same chimney,
  so it is a loop, not a trap.

The main room's two other doors (the school's cellar, the town dig cave)
are cancelled like every other door out of a region. No pool row names the
underground, so it deals no waves. Its one tile chest is restocked from the
economy like every vanilla chest.

| check (`well_probe.py`, new) | before | after |
|---|---|---|
| FALL: into the well room, visible and walking | fail: undrawn in PLAYER_FALL | pass |
| LADDER: the well room back to the square | fail | pass |
| PASSAGE: the well room into the main room | fail | pass |
| HATCH and CHIMNEY: up to the roof and back down | fail | pass |
| SHUT: a door out of the region is cancelled | fail | pass |

`town_probe.py` now leaves the chimney out of DOORS (it crosses into the
underground): 30 of 30 other doors refused.

### The win chain is four steps: three trials, then the Element (Oct 2026)

The user: "reduce the win chain length to 4, with the reward for the fourth
event being the earth element, resulting in a win." `QUICKSTART_CHAIN_STEPS`
is 4 and `QUICKSTART_CHAIN_PRE_STEPS` 3. The fourth step is the carrier,
as the fifth was: finishing it drops the Earth Element and taking it wins.
Everything that counted steps already read the two constants. The portal
pair's start step is now `% (PRE_STEPS - 1)`, so it still fits before the
carrier. The finale texts and the compass say "three trials". `sim.py`
reads `PRE_STEPS` from game.c, and so do the probes that force the trials
(`finale_probe`, `win_probe`, `chain_probe`, `chain_end_probe`).

| check | result |
|---|---|
| `chain_roll_validate.py --cases 500`, ROM against sim | 500/500 agree |
| `finale_probe.py`, the finale drawn after the third trial | 7/7 |
| `win_probe.py --seeds 1:4`, the Element taken, run reset | 3/3 WIN |
| `chain_end_probe.py --seeds 1:9`, whole runs driven | 5/8 WIN; 3 stuck at an ITEM step, the probe's known limit |

### A death demotes the difficulty one step, floor 1 (Oct 2026)

The user: "if the player dies, they are demoted a level of difficulty, with
a floor at difficulty 1", the win's promotion in reverse.

- **The demotion.** `QuickStartOnPlayerDeath`, called once per death from
  the game-over task's first state (`GameOver_Init`, gameOverTask.c), steps
  the counter down one unless it is at 1. A bottled fairy's revive is not a
  death and never gets there.
- **The build's starting difficulty is now a start, not a floor.**
  `QUICKSTART_START_DIFFICULTY` was read through on every call as a floor,
  which would have held the d3 build at 3 however often the player died.
  The first run on a save now writes it once (`QuickStartSeedDifficulty`,
  latched by `GF_DIFFICULTY_SEEDED`, flag 704, which no run-start clear
  touches). It only ever raises, so a save already past 3 keeps its level.

| check (`difficulty_probe.py`, new) | result |
|---|---|
| SEED: a new save on the d3 build starts at 3 | pass |
| DEATH: three deaths (fairy bottles emptied) read 3, 2, 1, 1 | pass |
| FLOOR: a death at 1 stays at 1 | pass |
| CONTINUE: back in the game at the demoted value | pass |
| KEPT: a save at 5 keeps 5 on its first seeded run | pass |

### The inn's rest no longer freezes on white (Oct 2026)

The user: paying for the inn "fades to white and then freezes on white,
with no way for the player to exit". `QuickStartInnRest` borrowed the win
path's fade, `SetFade(FADE_IN_OUT | FADE_BLACK_WHITE | FADE_INSTANT, 8)`.
`FADE_IN_OUT` is only the fade out: it ends on white and holds there until
someone fades back in. The win path gets that fade-in from the room reload
that follows it; the inn reloads nothing. Measured: still white with the
fade idle 240 frames after the rest. The rest now raises room flag 119,
and `QuickStartInnFadeMonitor` fades back in from white once the fade out
is done. `inn_probe.py` gains REST (white reached, healed, back in, the
player walks): 7/7.

### Sites 47 and 65 were never broken: the testbed's memory pair (Oct 2026)

The user asked to fix the two "broken sites": the North Hyrule Field fairy
fountain tree (47) and the Minish crack by the Wind Ruins (65). Traced, the
sites are fine. The testbed is not:

- **Every testbed boot runs on one run seed**, `0x2ccfce0f`, whatever the
  scenario (measured over SITE, CHAIN and REGION boots).
- **That seed's blink-memory pair is exactly sites 47 and 65**, the lesson
  and the recital.
- **`QuickStartContentSiteRoll` deals the memory roles before it reads a
  scenario's kind.** Every probe that asked either room for a wave room, a
  torch room or a cleanup room got the memory event. Its first-frame deal
  and then its waiting looked like "runs one frame and stops", and of
  course no wave spawned.
- **In a real run the pair is drawn from the run seed** over the eligible
  sites: 2,609 different pairs over 3,000 simulated seeds, the commonest
  four times. 47 and 65 deal whatever they roll.

Fixed in the testbed: `QuickStartMemorySiteCompute` keeps the site a SITE or
CHAIN scenario tests out of the pair. A plain run's pair is unchanged.
Then the exclusions were lifted:

| table | before | after |
|---|---|---|
| portal tiles | 47 and 65 left out as broken | 47 added (62 tiles); 65 is a Minish crack, which portals skip anyway |
| torch and cleanup layouts | 47 and 65 left out as broken | still none, now for the ordinary reasons: neither tileset draws a floor torch, and the floors (23 and 29 reachable tiles) are too small for a six-piece cleanup room |

| check | result |
|---|---|
| `chain_audit.py`, sites 47 and 65, every kind it drives (waves, miniboss, NPC, item drop, chest lottery, fairy) | 6/6 at each |
| `portal_probe.py`, site 47 as portal A: dealt, asleep, fought, lit, ridden | pass |
| `memory_probe.py` (its pair moves when a scenario names one of its rooms) | 9/9 |
| `site_force_probe.py` / `chain_roll_validate.py` / `site_roll_validate.py` / `portal_probe.py` pockets | 20/20, 500/500, 1,785/1,785, 3/3 plus patience |

The torch survey and the floor capture were re-run in this container: the
lantern generator reproduced the committed table byte for byte before the
exclusion was lifted.

### A forced ? room kind no longer switches mid-visit (Oct 2026)

The user asked to fix "the Veil Falls hallway wave room that spawns
nothing". Traced frame by frame, the room was not the fault. A win-chain
step can force a site's kind:

- a portal pair's A and its landing room fight;
- a torch or cleanup EVENT step deals its kind.

The step can be dealt while the player stands in that very room. The force
applied from that frame on, so the room's kind switched under a running
event. At the hallway the room had dealt its own roll, a cleanup room: its
"dealt" flag and its hazard waves were up. Eight frames later the wave room
took over, read that flag as a survive clock already running with zero
seconds left, deleted the enemies and paid its prize. No fight happened.

In real play this happens whenever such a step is dealt in the room it
forces: a WAVE, BOSS, QUEST or ITEM step finished in a ? room still
running, or any step paid there.

Fixed in two places:

- **`QuickStartSiteForce` fixes the force for a visit.** The dispatcher's
  first ask in a visit latches it in room flags 127-129, and the next
  visit reads the live chain again. A site sharing its room keeps the live
  answer, since nothing forces such a site.
- **The testbed deals a CHAIN scenario's step at run start**, before its
  room loads, so the probes measure the forced room from its first frame.

Two more things the same ordering had hidden, both fixed:

- **The portal census measured the wrong room.** It caught each room
  after its own roll, so a pot lottery's pots (the Heart Piece hallway,
  the Trilby keese cave) read as vanilla objects and kept portals out.
  Re-measured as portal A, a fight from the first frame: the table has 61
  portal tiles (was 52).
- **The furniture sweep deleted the pad.** Grimblade's dojo, the ranch
  house's east room and the Veil Falls cave exit clear every object once
  per visit (`QuickStart2DoorClearRoomObstacles`), and portal A's pad was
  laid four frames before that sweep ran. Warp points are now exempt, as
  the sweep already exempts Minish doors.

| check | before (delivered ROM) | after |
|---|---|---|
| a portal pair written into the chain while the player stands in a room with another kind, 11 rooms | 11 switched to a wave room mid-visit, 4 paid their prize at once with no enemy | 0 switched, 0 paid |
| `site_force_probe.py` (new): the visit keeps its kind, the next visit takes the force | (n/a) | 12/12 |
| the hallway, as portal A | dealt a cleanup room, then paid a wave prize for nothing | a three-wave fight from the first frame, 7 enemies |
| `portal_probe.py --sweep` | 50/50, site 107 left out | 59/59, site 107 back |

### Wind Ruins: the tektite statue no longer traps an Armos-room drop (Oct 2026)

The user's report: a one-way passage in the Wind Ruins, a statue that lifts
only when the room's enemies die, and runs dropped on its far side cannot
reach them. Measured (`ruins_statue_probe.py`, new):

- Vanilla's way through the Ruins is one-way. From the Entrance it runs
  through the ladder room and up into the Triple Tektites room. Killing its
  three tektites (`LOST_02_00`) lifts the statue over the ladder up to the
  Beanstalk room. From there it goes on to the Fortress Entrance and the
  Armos room (`RUINS_BELOW_FORTRESS_ENTRANCE`, the region's second pool row).
- A run dropped in the Armos room starts on the far side. Walking back, it
  climbs down the Beanstalk ladder onto the statue with the tektites below
  it: stuck on the ladder (the control run below).
- The Armos room's own two kill-to-open gates (`LOST_05_00`, `LOST_05_01`)
  were never the problem: the region sweep deletes their enemies and the
  fights end on their own (the flags read set after landing).

Fixed as the user asked, by the drop: `QuickStartRuinsStatueMonitor` sets
`LOST_02_00` whenever the player is in the Ruins and the run's drop (the
usable one, where it really lands) is the Armos room, so the statue is
never there. A run that comes in from the Entrance, or through the Wind
Ruins portal (which lands at the Entrance), keeps the vanilla fight.

| run | result |
|---|---|
| FIX: dropped in the Armos room | flag set at the drop; walked out to the Ruins Entrance |
| CONTROL: same landing, drop recorded as the Entrance | stuck on the ladder above the statue |
| ENTRANCE: dropped at the Entrance | flag clear, four tektites in their room |

The walk is room by room on the live collision grid. Twice the player is
stood further on inside a room, past vanilla ground the walker cannot read:
the Fortress Entrance's grass and the Beanstalk room's ledges. The statue
is in neither room.

### Portal ? rooms: built for three pockets (Oct 2026)

The user approved the batch ("That batch order works, go ahead and build
it"). A third win-chain pair: an EVENT at portal A, a ? room the player can
reach, then an ITEM step for the pocket's escape item, paid by the next
prize won inside the pocket. Full write-up: "What was built" in
`docs/QUICKSTART_PORTAL_POCKETS.md`.

- **Pockets.** The Wind Ruins (one-way, lands at the region entrance,
  escape Boots or Cape), Castor Wilds' far bank (two-way, lands in Darknut
  Hall, Boots or Cape), the Lake Hylia ladder pocket (two-way, lands in the
  Mayor's cabin, Flippers). Table in `include/quickstart/portals.h`, from
  `portal_rooms.py`, which also places each site's portal tile.
- **Rules, as the user set them.** One run in three, at most one pair; A
  deals a fight and its portal wakes when the fight is won; A stays lit for
  the run; the Ocarina is the way home from every landing; after three
  prizes won outside the pocket the fourth pays the item anywhere.
- **Runtime.** Vanilla warp points (`QuickStartPortalMonitor`), a
  containment exception for a lit portal's own warp, the landing ? room's
  fight forced while the item is owed (a miniboss's fixed reward would
  bypass the draw), the pocket seeded into the reach flood once lit, Ezlo
  lines for A and for each pocket, the compass on the landing room.
- **Veil Falls is not built.** Nothing on the plateau pays a prize with
  the boot kit: its region row pays no clear and its ? rooms want the
  Lantern or the Grip Ring. It needs a payout of its own first.
- **Found on the way.** The captured floors (`block_rooms.json`) hold no
  objects, so a portal tile can sit under a pot (the first census mistook a
  pot lottery in the Heart Piece hallway for vanilla pots; corrected in "A
  forced ? room kind no longer switches mid-visit"); `portal_probe.py --census` measures each room's objects
  and Minish size in the ROM, and the generator steers clear. A warp point
  spawns a second WARP_POINT entity as it lights (its effect), which reads
  as a duplicate pad in an entity scan. `chain_audit.drive`'s health-0 kill
  leaves a player held by a Like Like CAPTURED for good (a probe artifact;
  `portal_probe.release`).
- **Measured.** `portal_probe.py` 3/3 pockets end to end plus the patience
  rule; `--sweep` 50/50 portal A sites; `chain_roll_validate.py` 500/500 with 89 pairs
  dealt; `site_roll_validate.py` 1,785/1,785. Simulated over 2,000 runs: a pair in
  29.1% of runs; chain steps in the Wind Ruins 0.21% to 0.84%, finales
  there 0.05% to 0.45%.

### Portal ? rooms into unreachable pockets: researched (Oct 2026, built since: above)

The user asked for portal pairs: a ? room the player can reach sends them
into a pocket they cannot walk to (the Wind Ruins, Castor Wilds' far bank,
the top of Veil Falls or Mount Crenel, upper Royal Valley), and the item
that gets them out is won inside it. Two-way and one-way variants; never a
true trap; never a crutch in place of items. Research only, written up in
`docs/QUICKSTART_PORTAL_POCKETS.md` with the design, the edge cases, the
scope and five questions.

Found:

- The hub's pads are vanilla `WARP_POINT`s: any room and tile is data, and
  they sleep until a flag lights them. A portal needs an exception in each
  containment function, nothing else.
- **The Ocarina is a universal way out.** It is in the boot kit and always
  flies home, from any overworld area (measured from the Wind Ruins; it
  does nothing in a cave). So no overworld pocket is ever a true trap, and
  the one rule is that every landing walks to an overworld room.
- Everything a pocket offers retries (waves, ? rooms; death respawns at the
  landing). Only the three timed quests fail for good.
- The prize override a portal needs already exists: the keyed pair's
  region-bound payout with its patience rule (the fourth prize pays it
  anywhere).
- `portal_pockets.py` lists the reach graph's pockets. Best: the Wind Ruins
  (escape: Boots or Cape; region rows to win it from), Veil Falls' drop
  plateau (Lantern; everything above the falls also wants the Grip Ring), Castor Wilds' far bank (Boots or Cape; Darknut Hall),
  the Lake Hylia ladder pocket (Flippers), the Royal Valley graveyard
  (Graveyard Key). The Wind Ruins take 0.22% of all chain sends today.
- The reach graph gives Mount Crenel's summit a free way down, from
  `gen_reach.py`'s defaults (halves stitched free, ring adjacencies at entry
  price), while the walked survey prices the descent at the Grip Ring. It is
  harmless today (the summit is only reached with the ring) and needs one
  `link()` row before a portal lands there.

### The Veil Falls cave's 1F hallway "spawns nobody": closed, it was not the room (Oct 2026)

The entry above this batch logged site 107 (`VEIL_FALLS_CAVES_HALLWAY_1F`)
as a wave room that spawns nobody. That was wrong. The room's wave room
spawns a full wave (7 enemies, with the boot kit, the test kit or every
item). The real fault is in the next entry up: a forced kind arriving
mid-visit. The portal sweep's testbed dealt its chain a few frames after
the room had dealt its own roll, a cleanup room. Site 107 is a portal A
again.

### Two ? room sites run their event one frame (Oct 2026; closed: the testbed, not the sites, see above)

Found by `lantern_probe.py` at the North Hyrule Field fairy fountain tree
(site 47, `TREE_INTERIORS_NORTH_HYRULE_FIELD_FAIRY_FOUNTAIN`) and the
Minish crack by the Wind Ruins (site 65, `MINISH_CRACKS_RUINS_ENTRANCE`).
The site's event runs on the first frame of a visit: its deal flag is
set, and what it dealt is gone the next frame. After that the dispatcher
never reaches the event again. Calling `QuickStartSetupEventContent`
directly from the harness works (it dealt six webs that stayed), and
`QuickStartSetupContentSite(47)` called directly does nothing, so the
early exit is inside the dispatcher or before it. Not the new kinds'
fault: the plain wave room spawns no enemies at either site. The tree's
containment comment says its event "moved down the staircase into the
cave", yet its site row is still in `sQuickStartRoomContentSites`; that is
the first lead. The torch and cleanup generator builds nothing at either
site (`BROKEN_SITES`) until it is fixed.

### Lantern and Gust Jar ? rooms: built (Oct 2026)

The user asked for two ? room events to give the Lantern and the Gust Jar
work, both under endless waves. Built: **light every torch** with the
Lantern (`QS_EVENT_TORCHES`), and **clean the room** of spider webs and
dust clouds with the Gust Jar (`QS_EVENT_CLEANUP`). Full record:
`docs/QUICKSTART_LANTERN_GUST_EVENTS.md`.

The user's answers, as built:

- Dealt whatever the player holds, "as a reason to go find it". Half the
  win chain's EVENT steps at a site with a layout force one of the two
  there (`chain_detail` 0x80 + the kind).
- The Lantern burns webs, so it can finish a cleanup room. Without the
  Gust Jar no dust cloud is dealt.
- The Mount Crenel debris is `REMOVABLE_DUST`; standing in it did no
  damage. Not used (three outdoor sites only).
- Torch rooms only where a torch draws. The rest are left out, with a note.
- Waves refill below three live enemies, through the win, until the prize
  is taken.

What it is:

| part | detail |
|---|---|
| Roll | one in six each, at sites with a layout; 16.2% of ? room rolls over 300 simulated seeds (torches 6.2%, cleanup 10.0%) |
| Layouts | `lantern_rooms.py`: 466, proven offline. Torches at 45 sites (spread, cluster, hidden), cleanup at 75 (scatter, walls) |
| Darkness | 0x100 to pitch black, darker with difficulty, never past vanilla's dim without a Lantern; each lit torch gives back its share |
| Timed torches | vanilla's `LIGHT_LEVEL_SET_MANAGER` type 3: burn out and puff unless all are lit at once |
| Waves | half hazards, half pursuers; an elite now and then from enemy difficulty 5 |
| Hazards | measured by `hazard_probe.py`: Beetle (slows), blue ChuChu (shocks a sword), Ghini and Like Like (hold), Fire Wizzrobe (burns), Ice Wizzrobe (freezes) |
| Fallback | a room that could not take its layout deals the item drop |

Found on the way:

- **Tile edits made by the ? room code never reached the screen in a room
  that does not scroll.** The code runs after the frame's
  `UpdateScrollVram`, and the next frame uploads the stale buffers. The
  torch painter and the chest painter now call `UpdateScrollVram` at once.
- **A tileset can list a tile and draw nothing.** The Minish houses list the
  torch. `lantern_gust_survey.py --draw` checks the screen: 59 of 119 sites
  draw one.
- **The jar needs room to pull.** A web comes away only as the player is
  pulled back, so its stand tile and the two tiles behind must be plain
  floor, and the player must not be pressed against it. A dust cloud comes only
  with the player 23 to 36 px below its centre.

Measured: `lantern_rooms.py --verify` 466 layouts, 0 problems.
`lantern_probe.py` played every layout in the ROM to DONE (dealt, seen,
lit or cleared, won, waves standing after the win, prize taken): 466/466.
The 234 torch layouts passed on the full sweep before the last cleanup
change, which left them byte for byte the same; the 232 cleanup layouts
passed on the final build. With the Lantern alone (no Gust Jar, so no
clouds), one cleanup layout per site: 56/56. `block_probe.py` 6/6 after
the chest painter's refresh change.
At difficulty 12 a black room rose from light 0x0 to 0xff as its torches
were lit. A CHAIN scenario with detail 0x8a dealt torches at its site, 0x8b
webs, 0 the site's own roll. `site_roll_validate.py` 833/833.
`lantern_gust_spike.py` 12/12.

### Hyrule Town: more enemies, fusers in the square (Oct 2026)

The user: "Hyrule Town is too empty. Can we add significantly more enemies
to this area? We need more content inside Hyrule Town in general."

**Enemies.** The town was sized at 259 squares, a ceiling of 19 live
enemies. `town_survey.py` had divided its 2,331 tiles by 9; every other
region counts 32x32 squares (tiles / 4), which is 582. The define is now
700, which takes the hardware ceiling of 28 (`QUICKSTART_MAX_LIVE_ENEMIES`),
North Field's own. The town has no cast to pay for, and the entity, GFX and
palette reserves (the entry below) bound what the square cannot afford.

**Fusers.** The town owned no fusion, so nobody stood in it. It now has a
row in `sQuickStartFuserSpots` (nine of its own surveyed wave spots, clear
of the gates, the drop, the boss tile and the block-puzzle boards), so the
four neighbouring fields' fusions travel into the square
(`QuickStartFuserPlacements`). `block_puzzles.py --verify` re-checks every
town puzzle against the new reserved tiles: 0 problems.

**Measured** (`shf_probe.py --row 19`, difficulty 3, four seeds): peak
live enemies 27, 21, 11 and 27, up from 19 and 16 before; the 11 is a
seed whose block maze puts 26 rocks in the square, and the entity reserve
holds the wave back for them. Worst frame rate 50-54 fps, no lost death,
no full palette table. `town_probe.py` 18/18 (its gate walks now clear
enemies standing in the lane first). **Next for the town**, not
done here: the 31 house doors are refused by containment, so the houses
are the obvious place for ? rooms. That needs room ownership, containment
exceptions, site rows and hint lines, the reach model and the simulator,
the same scope as Veil Falls' content. It is the next step if the square
still reads empty.

### South Hyrule Field: frozen deaths, fuser colours, slowdown (Oct 2026)

The user's report: killed enemies freeze, drop nothing and vanish seconds
later; kinstone fuser sprites glitch; the field slows down depending on
which enemies spawned. Asked: GFX budget, RAM, or something else?

**It is the entity table and the palette table, not GFX and not RAM.**
`shf_probe.py` (new) watches every table frame by frame. Findings, with the
full numbers in `docs/QUICKSTART_BUDGET.md` section 6:

- A death needs a DEATH_FX entity (`EnemyCreateDeathFX`). At 71 of 72 the
  engine refuses it, and the enemy stands on its 255-frame timer with no
  drop. That is the frozen sprite exactly. The table reached 71 with 27
  enemies, 12 Pesto carrying 12 dirt balls and 19-22 uncollected drops.
  The live-enemy ceiling never counted projectiles.
- Nine dynamic OBJ palettes. A failed load silently draws in palette 0,
  the player's. One seed held all nine on 747 of 3,000 frames: the wave
  took three at entry, then a fuser face and a tingle placed on the same
  frame both read two free and took the last two.
- No fuser ever drew from a stale GFX slot in any run. The fusion menu's
  art overwrites OBJ tiles 0x40-0x2CF, but the menu's exit re-uploads
  every loaded slot.

**Fixes:** enemy spawns stop 16 slots short of the table
(`QUICKSTART_ENTITY_RESERVE`, at each kind's true cost); projectiles count
in the wave budget; Pesto and Spear Moblin cost 2; a new enemy kind needs a
palette to spare, counting kinds spawned but not yet initialised; fuser
faces and tingles wait for a spare palette; past eight timed drops the
oldest blinks out (rewards and kinstones never); a death that still finds
the table full evicts the oldest drop or a projectile, or vanishes in 10
frames instead of 255.

**Found on the way, and fixed:** a wave deal that places nothing is retried
the very next frame, and the deal is expensive. While a reserve held, that
retry ran every frame: Hyrule Town with a block quest up fell to one game
frame in four (15 fps) with no enemy on screen. The deal now refuses up
front, before any work, when no enemy could be created at all. A room with
no enemy alive always gets its first kind if any palette is free. A
placement refused for a palette goes to a kind already standing in the
room, so the wave keeps its head count. The town went from 14 fps back to
54, and that seed's wave from 11 enemies back to 21.

**Result**, four seeds at difficulty 3: peak entities 71/56/64/64 became
57/56/60/59; palette-full frames 747/116/0/0 became 0; no death lost.
In the synthetic every-enemy-at-once case, lost deaths fell from 27% to
1 in 744 (0.1%), and that one vanishes in 10 frames instead of 255.

**Open: the slowdown is real and depends on the cast, not yet explained.**
The field probe never fell below 50 fps in ordinary play. But staging one
kind at a time (16 of it, raw through the measurement mailbox, in the
Lake Hylia REGION scenario with the full test kit and its block quest up)
gives game frames per 300 video frames:

| staged kind | game frames / 300 |
|---|---|
| none (the wave only) | 300 |
| Keese | 260 |
| Tektite | 256 |
| Peahat | 198 |
| Rope | 170 |

The same 16 Ropes in a plain Lake Hylia boot run 294; with the empty kit
or the test kit, 252-256 (and no block quest rolled). Taking the block
rocks' updates away did not help (157). So it is neither the rock count
nor the enemy count alone: some kinds cost far more than others in some
states, and the 28-enemy ceiling prices them all the same. Next: a
per-kind CPU price measured this way over the whole roster, charged like
`QuickStartKindEntityCost`, and the kit's part pinned down.

### Sword variants: one table, every draw (Oct 2026)

The Rusted Blade showed as a lantern on the HUD and in the menu, and its
swing kept the plain blade's colour. The user asked for a fix that scales
to more variants. A variant is now one row of `sQuickStartSwordVariants`
(its item id, the sword whose art it borrows, its tint). Every place a
sword is drawn asks `QuickStartGroundLook` and `QuickStartItemTint`: the
floor and item-get, the HUD buttons (`ui.c`), the pause menu's grid, slots
and name line (`pauseMenu.c`), the swing's form and palette
(`playerItem.c`), and the trophy case. Item-sheet icons force palette 4, so
their OAM entries are patched into a shared tinted slot. Adding a variant
takes a free sword item id, a row, and a tint tier.
`sword_variant_probe.py` checks HUD, swing and menu per row: 3/3.

### Block puzzles: a pool per room, a new puzzle each run (Oct 2026)

The user: the puzzles should be generated each run, or drawn from a pool
big enough that playthroughs differ. The first build had at most six fixed
layouts per room. Now every room holds a pool, and a run draws from it by
its seed. Write-up: `docs/QUICKSTART_BLOCK_PUZZLES.md`.

A **frame** is where a puzzle sits (board, reference, maze walls, switch,
prize); each carries up to 32 **contents** (a goal shape and start, or a
maze's inner walls and rocks), each proved solvable offline with a floor
on its push count. 1,528 puzzles in 112 frames, 24 ? room sites and 10
field rows, median 38 per room. The draw is uniform over a room's whole
pool: the chance two runs deal the same puzzle in a room is 2.8% at the
median (frame-first drawing made it 14%). Generating on the GBA was
weighed and passed over: its scrambles are solvable but their difficulty
unknown.

Checks: `block_puzzles.py --verify` decodes every content as the game
does and replays its solution under the game's rules, 1,528/1,528;
`block_probe.py --rules` plays two contents per frame in the ROM, 224/224;
`block_runpick.py` lets 23 sites deal their own draw in ordinary runs,
23/23 as predicted. Site rolls 1,785/1,785, invariant check 0 failures,
chain rolls 300/300, sim 402/402, courier 6/6, inn 6/6.

Three defects in the first build, found on the way: a maze's reset switch
often stood on the tile in front of its way in, once in a pocket its own
walls sealed (the first probe set the player down and never noticed); a
large template's solution could match the shape halfway, where the game
locks it; and Grimblade's dojo templates were refused for a reference
square that cut the room. Coverage is 24 sites, down from 31: seven had
only the unreachable-switch layouts.

### Block puzzles: templates and mazes, ? rooms and a field quest (Oct 2026)

The user's mechanics sheet, both variants, built and played in the ROM.
Full write-up: `docs/QUICKSTART_BLOCK_PUZZLES.md`.

**Template**: push the brown rocks into the shape the gray reference
shows; a match turns them gold, locks them and pays a prize. **Maze**:
push rocks clear of a walled grid to reach a chest (or, in a field, a
door). The rocks are vanilla `PUSHABLE_ROCK`s, which already enforce the
sheet's push rules (one tile, from the far side, no pulling, no chains).
One hook in the push code adds three more: fixed rocks never move, blue
rocks move only side to side and red ones only up and down, nothing leaves
its board. A crystal switch beside every puzzle puts the rocks back.

Every layout is generated and solved offline (`block_rooms.py` captures
the floors, `block_puzzles.py` scrambles or searches backwards and proves
the push count): 162 instances in 31 ? room sites and 11 region rows. In
a run a site with instances deals the new kind `QS_EVENT_BLOCKS` one time
in three (8.2% of all site rolls); the sim mirrors it and
`site_roll_validate.py` agrees 1,785/1,785. The block quest puts one field
instance in one row per run, pays a RARE draw and counts as the side
quest.

`block_probe.py --rules` plays every instance from the solver's push list
on the delivered ROM: 162/162 solved and paid, every reset restores every
rock, and fixed, axis and board-edge pushes are all refused. Five traps on
the way: rocks on the mode's reward and fuser tiles (now reserved), walkable
shallow water beside a maze, crumbling floor (act 0x08) under a solution,
a same-frame respawn that came back empty in busy fields, and a testbed
ordinal that overflowed. Invariant check 0 failures, chain rolls 300/300,
sim 402/402, courier 6/6, inn 6/6.

Not built: one-way rocks (down only, right only), M and XL templates (no
floor fits one), and anything in nine field rows. Nobody has played one
by hand.

### Rare regions boosted, two scrub ? rooms, the town in the reach graph (Oct 2026)

The user's follow-up to the simulation study, in four parts.

**The study's first four findings were simulator bugs, not game bugs**
(the Boomerang chamber, ? prizes paying key items, the fifth step, the
recital rule). The game already behaved; the model was fixed in the study
commit. One more turned up here: the model counted Mount Crenel's base
as a boss arena (`QuickStartRegionAllowsBoss` names it to say FALSE), so
the study's 12% of boss steps "in Crenel" were never real.
`chain_roll_validate.py` (new) caught it: it asks the ROM's
`QuickStartChainRollStep` to deal steps for random seeds, drop rows,
loadouts and step indices and compares each with the model, 800 of 800.

**Both business scrubs are ? rooms** (sites 117 and 118, appended so no
other index moves): the Trilby push-stone cave's bottle scrub, reached
through the bombable east wall of its right chamber (a scroll seam, now
stated in `room_owner.SEAMS`), and Mount Crenel base's bomb scrub.
SMALL class, spots measured on the live collision grid. `chain_audit.py
--sites 117:119` 12/12; a full chain-end run (seed 7) finished its last
step in the Crenel room. Visited in 0.9% and 9.8% of runs; the Trilby
room sits behind the bombs and is reachable in 24%. Growing the site
table ran it into the inn's and the courier's raw flags (bits 118-139);
the invariant checker caught it, they moved to raw 660-681, and a
build-time guard now stops the site block short of them.

**The town is the only way between its four neighbours.** The reach
survey already routed Lon Lon, Trilby and North Hyrule Field through
Hyrule Town, but South Hyrule Field's north gate still linked straight
to North Hyrule Field as well, the bridge the town replaced. Removed in
`world_reach.py`; `reach.h` regenerated (the SHF entrances now link to
the town). Reach is unchanged, because the town's gates are free:
`sim_validate.py` 402/402.

**The rare-region boost.** The user: "boost the less-common rooms like RV,
WR, and Lake Hylia ... not an even split, but much more than their
current frequency." Three levers, all in `game.c` and parsed by `sim.py`:

- `QuickStartRegionBoost`: a candidate in Royal Valley or the Ruins counts
  8 times, in Lake Hylia 3, wherever the chain picks (a step's site or
  row, an escalation's site, the finale's row).
- The escalation seek: an escalation roll first looks, round-robin, for a
  reach item that opens a site in a boosted region.
- `QuickStartRegionDropWeight`: the three are twice as likely a start.
  This is the strongest lever: a Royal Valley drop sends the player into
  the valley 0.73 times a run, any other start 0.04.

Share of all requirements, 500,000 runs per cohort:

| region | before | after |
|---|---|---|
| Lake Hylia | 1.5% | 9.4% |
| Royal Valley | 0.75% | 3.1% |
| Wind Ruins | 0.06% | 0.22% |

Royal Valley and the Ruins are held down by reach, not by the pick: the
valley costs the bombs AND the bracelets, and three of its four sites
want the graveyard key; the Ruins sit behind the swamp kit and the
statues, and both their sites are statue-sealed. A cheaper toll or a
second way in would move them further.

**Deferred, per the user:** a Lamp kit rule for a Veil Falls drop. Still
an island in 54% of Veil Falls drops; see the study entry below.

### The simulation study: 1,000,000 runs (Oct 2026)

The user asked for rooms visited and reachable, the win chains and how
often each shape comes up, where each requirement must be met, where the
player is sent, what items every run hands over, which ? room kinds are
dealt, and which rooms off the overworld the build never uses. The answer
is `docs/QUICKSTART_SIM_STUDY.md`, made by `sim_study.py` (new) from
500,000 runs per cohort, and `room_census.py` (new).

The simulator was wrong in four places, all fixed before the run:

- **The Boomerang chamber was never dealt.** `QuickStartSiteRetired`
  retires ONE of its five sites by its content spot; the model read only
  the room and retired all five.
- **? room prizes grow the reach.** `QS_CAT_DROP` has carried
  `QS_CAT_KEY` since key items joined every drop pool; the model still said
  a ? room could not pay a key item. The macro is parsed now.
- **A phantom fifth step.** The model rolled five steps; the game rolls
  four and then the finale (`QUICKSTART_CHAIN_PRE_STEPS`).
- **The memory recital rule** (a step on the recital wants the lesson's
  room in reach too) was missing from the EVENT test.

? room kinds and prizes are no longer modelled as odds: the site roll is
seeded from (run seed, site), so `sim.site_roll` replays it.
`site_roll_validate.py` (new) asks the ROM for every site over 23 seeds:
2,691 of 2,691 agree. `sim_validate.py`: 402 of 402.

What it found, by impact:

1. **A Veil Falls drop is an island.** 3.9% of runs drop there; 62% of
   those never reach one room outside Veil Falls, median 6 rooms all run.
   Their chains are mostly ITEM steps and the finale falls back to the drop
   row. Leaving needs the Lamp and the Source of the Flow
   (`QS_REACH_LANTERN + QS_REACH_SOURCE_FLOW` on every edge out of the
   drop node). The drop re-draw (`QuickStartDropRegionIndexUsable`) has kit
   rules for Castor Wilds, the Ruins and Lake Hylia, none for Veil Falls.
   A Lamp rule there is the obvious fix; the user's call.
2. **A QUEST step is almost never dealt: 0.16% of runs.** The spread
   pass skips QUEST (`QuickStartChainRollStep`, pass 0), and EVENT nearly
   always has a candidate in pass 0, so QUEST is reached only when nothing
   else qualifies. Quests live on only as the finale (24.7% of runs).
3. **Rooms the overworld leads to that no requirement can name.**
   `room_census.py` walks doors, links, Minish holes and scroll seams out
   of every region room and asks the ROM's containment at each policed
   door: 254 rooms hang off a region, 148 are incorporated. Both rooms the
   user suspected are real: the Trilby push-stone cave's east wall opens on
   `CAVES_BOTTLE_BUSINESS_SCRUB` (the rooms share an edge; surveyed at
   Bombs), and Mount Crenel's base has a door to
   `CRENEL_CAVES_BOMB_BUSINESS_SCRUB` (surveyed free). Both are walkable,
   priced and blessed by containment, and host no ? room site, so no run is
   ever sent there. 41 more surveyed rooms are in the same state (all of Minish
   Village, the Crenel caves, the Wilds' north cave, the dojo ante rooms).
   `CRENEL_CAVES_RUPEE_FAIRY_FOUINTAIN` and Lon Lon's secret cave can be
   entered and are not even surveyed.
4. **Five ? room sites can never be dealt.** Four Crenel caves sites
   (chuchu pot chest, fairy fountain, spiny chu puzzle, water heart piece)
   and Deepwood's entrance have no survey row, so the chain cannot price
   them. Goron Cave Main, the Witch Hut and the Eastern Hills beanstalk are
   never reachable at all.
5. **The Ruins' fortress pocket row.** Pool row 14
   (`RUINS_BELOW_FORTRESS_ENTRANCE`) hangs off the Ruins entrance node, and
   the survey prices the room itself "never". A WAVE step or the finale is
   dealt there in 0.06% of runs.

Everything else is in the report: chain shapes (265 ordered, the top
three are four EVENTs and a BOSS, WAVE or QUEST finale), regions and rooms
by requirement kind (every EVENT is indoors, every WAVE, BOSS, QUEST and
finale is on a field screen), items by source, and ? room kinds.

### The carry quest, one room: built (Oct 2026)

The user answered the plan's four questions (a lost parcel comes back to
where it was last picked up; unreachable dry ground counts as lost; the
"flaming skulls" are the red and blue Wisps, and the Flying Skull too; a
giver at the start and a receiver at the end), and it is built. Design
and measurements: `docs/QUICKSTART_CARRY_SINGLE_ROOM.md` section 10.

A giver stands at A, a receiver at B, both for the whole run, in one room
of North Hyrule Field, Minish Woods, Mount Crenel's base or Castor Wilds
(Veil Falls has no pair: its ledges cut it into pieces too short to carry
across). Talking to the giver puts the parcel, a pot that never breaks,
three tiles off. Lifting it starts the first wave; carrying it past
half-way starts the second; walking up to the receiver with it, or
throwing it to their feet, delivers: a RARE draw, and the run's side quest
for the win chain. A parcel lost to water, a pit, lava, the Castor murk
or dry ground outside the pair's piece reappears where it was lifted, and
Ezlo says so once.

`carry_pairs.py` (new) makes the pairs from live collision: per arrival
piece of the carry grid (open, no hazard act tiles, bushes and ledges as
walls), at least 24 tiles and 60% of the piece's longest walk apart, past
two survey places, the parcel's home outside the giver's talk box, clear
of the room's own NPCs. Seven pairs, 28 to 65 tiles of carry. Each pair
carries its piece as a 512-byte bitmap, so the game's "is this landing
good" is one bit: a full-room flood measured 1.3 million instructions,
4.7 frames of stall on every landing.

`carry_room_probe.py` (new) plays every pair with key presses: giver and
receiver standing, accept, lift (first wave counted by role), carry along
the piece to B (second wave), deliver: all seven pairs 5/5. A walk with
the waves free to hit took 1 to 6 re-lifts per pair; the proving walk
holds Link's invulnerability frames up so the path, not the fight, is
what is tested. `--throws` 3/3: thrown into the swamp it comes back to
the lift spot with Ezlo's line; thrown onto good ground it stays (3 tiles
out); the dry-ground rule on the held parcel sends it back. No room
offers a real throw onto unreachable dry ground (cliff faces stop a
thrown pot, and no pit or channel by a carry piece has dry ground just
beyond it), so that case is tested on the rule, not the throw.

`carry_measure.py` (new) measured the engine facts the build rests on: a
pot must stand on a tile centre or its lift hitbox and its solid tile do
not line up; walking on into a pot shoves it a tile; R mid-lift drops it;
`carriedEntity` is the held-object item and the pot is its child; deep
water and pits are already solid in the collision map, the swamp is not
(672 of Castor Wilds' 1927 open tiles).

Bugs met on the way and fixed: the parcel spawned beside the giver could
not be lifted (the giver's 40x40 talk box answered R first); a pot
dropped mid-lift would have stood the parcel on Link's own tile, shutting
its solid tile around him; a parcel broken where it rests would have
stood its replacement on its own marker tile, which deletes a pot. The
courier keeps the old quest's "neighbouring reachable region" picker,
renamed `QuickStartPickNeighbourRow`. The old cross-room code and
`carry_probe.py` are gone.

### The carry quest is sidelined; a single-room version is planned (Oct 2026)

The user: the carry quest still does not work across room transitions;
sideline it, or restrict it to one room. No run offers it any more.
`QuickStartCarryMonitor` returns before standing the giver up unless a
QUEST/CARRY scenario forces it, so `carry_probe.py` and the old code stay
testable. The single-room design is in `docs/QUICKSTART_CARRY_SINGLE_ROOM.md`:
an unbreakable vanilla pot as the parcel (so it can be thrown), the
engine's own hazard check for landings (pit, deep water, lava and the
swamp, which is the Castor Wilds murk), a per-room carry map computed
offline for "reachable while carrying", pairs of A and B that cross at
least two survey places and are proved by a probe that walks them, and
enemy waves mixing pursuers, shooters and movement-impairers. Four
questions for the user close it.

### The Rusted Blade has a look: the Smith's Sword in rust (Oct 2026)

The user: use an existing blade sprite, recoloured brownish red. The
Rusted Blade (ITEM_UNUSED_SWORD) borrows the Smith's Sword's ground row in
`objectDefinitions.c` (now in the variant list) and its frame
(`QuickStartGroundLook`, read by `sub_08080CB4` in scroll.c). It is drawn
in a rust copy of the item palette.

**Measured on the way: item-sheet frames force palette 4.** The swords,
tools and most items draw from sprite 322, whose frames carry an absolute
palette. The draw routine (intr.s) clears the entity's palette bits for
such frames and uses the frame's palette, 4. So giving the entity a
tinted palette, which is how the green and gold pastries work (their
sheet does not force a palette), changed nothing on screen: palette 13
held the rust colours in RAM and the OAM entry still said 4. The fix
re-points the blade's OAM entries after `DrawEntities` and before
`CopyOAM` (`QuickStartPatchItemOam`, found by the tiles they draw). The
trophy case does the same after its `DrawDirect`.

The pickup no longer plays vanilla's item-get scene. Its text for this id
was "The power of the Water Element has infused your blade!", over the
untinted sword held high. It takes the charms' quiet path instead, and
the curse line announces it (measured: the Blunt bit set, "CURSE: a blunt
edge" shown). Screenshots: on the floor beside a Smith's Sword, and in the
case. `trophy_probe.py` 5/5 (new RUST check: the pane's entries use the
tinted palette 6); `blessing_probe.py` 14/14, `inn_probe.py` 6/6 and
`hub_probe.py` 5/5 after the tint change.

The three orbs still have no art; what they should look like is the
user's call.

### The trophy case shows each item's sprite (Oct 2026)

The user: when the player browses the trophy case's list, the sprite of the
item should appear with its description, where vanilla shows the
figurine. The earlier answer, nine items standing on the floor of the
selection hall ("the trophy shelf", below), misread that and is gone.

**How.** The pane is drawn by hand in `figurineMenu.c`, the way vanilla
draws the figurine: on a row change the item's graphics go to
OBJ_VRAM0+0x4000 (the figurine art's own block, tile 0x200) and its palette
to object palette 6, and DrawDirect puts the frame up every frame. What to
draw comes from the item's GROUND_ITEM object definition, so the picture
is the sprite the player picked up. Streamed items copy one frame's tiles
from the sprite sheet; fixed ones (the pastries, the books, the medal)
copy their whole block from the global graphics, decompressing where
flagged; hearts, rupees and refills draw from the shared sprites the
screen keeps loaded. A real GROUND_ITEM entity in the menu was tried first
and failed: the pane stayed blank and the cursor row's text turned to
garbage (the menu's graphics slots and the room's stashed entities, which
stay in the entity array while the menu runs).

**A second bug, found in the screenshots.** Rows 69 to 77 named the wrong
item. The names and descriptions ran Humble Pie, Dog Food, Mushroom, then
the orbs and the swords; the table runs orbs, swords, then the three food
curses. A Humble Pie lit the row called "Duelist's Blade". The strings are
reordered to match the table, not the other way round, so the found-flags
already in saves stay on the right items.

**And a third, not fixed: four charms drop invisible.** The three orbs and
the Rusted Blade are unused item ids with no ground sprite (their object
definition is empty). Spawned through the reward path they lie on the
floor with sprite index 0 and draw nothing (measured: a heart piece beside
them, the control, draws). Their trophy rows stay empty for the same
reason. What they should look like is a design call: an element or a
kinstone of the same colour would be mistaken for the real thing.

`trophy_probe.py` (new) 4/4: the menu opens; a row not found shows
nothing; all 72 found rows with art put a sprite in the pane, the four
without art leave it empty; the charm rows carry their own names. Also
fixed: three probes read the ledger at gSave+0xD0, as `save.h`'s comment
says, but it sits at 0xCE (it ends where the inventory starts, 0xF2).

### The dungeon reach map, probe-made (Oct 2026, P3 section 7)

The plan's first P3 step: what a probe can see of every dungeon room before
anyone walks it. `dungeon_reach.py` (new) lands in every room of the
dungeons and the castle (at a real arrival point from transitions.c where
one exists, else in the middle), floods the live collision, and splits the
open floor into the parts a player can walk between with nothing in hand.
For each part it records the room edges it reaches (dungeon rooms join by
scrolling at their edges, not by transitions, which is why most have no
arrival point at all), the transitions.c exits, and the small-key and boss
doors it touches. Output: `docs/QUICKSTART_DUNGEON_REACH.md` and
`docs/dungeon_reach.json`.

| area | room ids | unnamed slots | landed | split into parts |
|---|---|---|---|---|
| Deepwood Shrine (+ boss, entry) | 35 | 14 | 19 | 18 |
| Cave of Flames | 33 | 15 | 16 | 9 |
| Fortress of Winds (+ top) | 41 | 16 | 25 | 19 |
| Temple of Droplets | 64 | 24 | 40 | 30 |
| Royal Crypt | 9 | 4 | 5 | 5 |
| Palace of Winds | 52 | 1 | 50 | 39 |
| Hyrule Castle | 8 | 5 | 3 | 3 |
| Dark Hyrule Castle (+ outside) | 72 | 6 | 66 | 53 |

Five named rooms did not hold a warp (Deepwood's boss and entry rooms, two
Cave of Flames rooms, one Palace platform ride); everything else landed. A
split room is where the user's walk starts: what joins its parts - a key
door, a switch, a block, a clone puzzle - is the part a probe cannot see.
The Cave of Flames is the most open (9 of 16 rooms split), which with
Deepwood is what the plan's census said: the two dungeons the mode can pay
end to end.

**Not built: Deepwood and the Cave of Flames as regions, and the castle's
entry.** Three things stand in the way, measured rather than guessed: the
region machinery assumes one overworld field room as a pool row with
border crossings (a dungeon room joins its neighbours by scrolling); a
region needs seven hint lines and text bank two is full at 256 (the
puzzles already moved to bank three); and every split room needs the walk
above before the reach model can price it.

### Switch puzzles: three new ? room kinds with a solver (Oct 2026, P2 section 6.1)

The plan asked for puzzle kinds each with a SOLVED flag, a testbed
scenario and a solver probe. Three are built, as one new site kind
(`QS_EVENT_PUZZLE`, value 8, never stored: the site roll recomputes it) with
the variant in the extra byte. All three stand on the LIGHTABLE_SWITCH
fixture the blink memory pair proved, because it draws from fixed graphics
in every room; blocks, torches and levers are tileset art and do not, which
is why the plan's push-stone, torch and dig puzzles are not among them. No
cage and no pots, the retired switch site's two failures.

| kind | what the player does | a wrong move |
|---|---|---|
| ECHO | watch three switches light in an order once, then strike them in that order | a wave, and the order is shown again |
| LIGHTS | lights-out on a row of three: a strike flips the struck switch and its neighbours; light all three | nothing (every pattern of three is solvable) |
| RACE | a lit switch goes dark after a fuse; light all three at once | the fuse runs out |

Each says what it wants once as it deals (three lines in text bank three,
since bank two is full at 256). A solve drops the site's prize at the
content spot; taking it is DONE, which is what the chain reads. A site is
dealt a puzzle when it would have been a gauntlet, one roll in four by a
hash of its own (the shared stream and every other site's roll are
unchanged), and only where it stands alone in its room, ungated, and not
in a room that cannot seat three switches (the Great Fairy rooms and the
Minish bow path, measured). Twenty seeds deal 229 puzzles over 97 eligible
sites, about eleven a run.

**What the sweep found and fixed on the way** (`puzzle_probe.py --all`):
the race's first fuse was a flat 150 frames, and a room whose switches
stand 128 px apart needs a walk of over 170 - unsolvable on foot. The fuse
is now 60 frames plus two per pixel of the widest gap. In cramped rooms
the switches land closer than a spin attack's reach (35 px, measured), so
a race there would be one swing: those deals play as lights-out instead
(53 of the sweep's race deals). And in three Minish-scale rooms a wrong
echo brings no wave, because the wave placer keeps clear of the player and
three switches and finds no tile; the show still replays.

**Measured.** `puzzle_probe.py --all` 940/940 over all 97 eligible sites
(two skipped: the probe seed's memory pair stands there and outranks any
roll). The solver watches the echo's show and writes the order down,
searches the lights' strikes from what it sees, and races at walking pace
using the walk the fuse is sized for; then it takes the prize. Two probe
lessons: an entity off the screen is not updated, so a strike is forged
only after walking the player to the switch; and a teleport keeps the old
collision layer, so the solver takes the layer of what it teleports onto.

### Gregal's ghost (Oct 2026, P2 section 6.2)

The guide's second port, and it needed almost nothing new: Gregal lies
sick in the tower's shop floor in vanilla, with the evil spirit over him,
but only before `WARP_EVENT_END`, which this mode sets at run start. Under
QUICKSTART `roomInit.c` loads his scene until he is cured this run
(`SORA_ELDER_RECOVER`, a local flag, wiped each run), the hub sweep spares
him on that floor, and the Gust Jar does the rest with vanilla's own
objects. Two script changes: his cure waited on two sync flags from a
tribesperson who only takes that script before `WARP_EVENT_END` (and whom
the sweep removes), so the waits are skipped; and his thanks (100 shells,
which here would be three seconds of invincibility) is ours: a line and a
RARE draw at the feet. Percy's monster lady is not ported: Percy's house
in the Western Wood is ? room site 42, whose content clears the house's
vanilla cast (the disguised Moblin and the two torch managers), and her
quest is keyed to the Pegasus Boots story (the DASHBOOTS flag and the
boots in the bag); porting it means giving that site a kind of its own.

`gregal_probe.py` (new) 6/6: Gregal and the spirit on the shop floor; the
real jar catches the spirit (its hold count falls from 240 to 156 as it
crosses the cone); with Link kept under it as it circles, it yields in 242
frames; talking then pays a draw once; he is gone later in the run.

### Hub travel (Oct 2026, P2 section 8)

**Travel.** From the draft on Floor 3 to the hole in Cloud Tops was four
transitions down the tower's staircase. Two warp pads make it two: one at
the east end of the selection hall goes straight to the shop hall on
Floor 1, and one in the shop goes straight out to the tower door in Cloud
Tops, a few steps above the hole. The inn is the one stair between them.
They are vanilla's WARP_POINT (spin, then a transition to the room and
tile it carries), asleep and undrawn until the draft is over, so the draft
cannot be skipped.

A trophy shelf of nine found items on the selection hall's floor shipped
with this and was removed the next session: it misread the request (see
"The trophy case shows each item's sprite").

`hub_probe.py` (new) 5/5: a pad in each hall; the selection hall's pad
does nothing while the draft runs; after it, the pad lands in the shop
hall (56 frames) and the shop's pad at the tower door (114 frames).
Screenshots of both pads.

**One more blessing-tier case** found while rerunning `blessing_probe.py`
in a busy room: with every object palette slot taken (Castle Garden had
slots 6-14 held by its cast and drops), a second tinted pastry got no slot
and stayed in plain colours. A plain-looking GREEN pastry would hide its
curse. The tint now recolours the pastry's own palette in place when the
pastry is its only user, and when even that is impossible (a shared
palette) a green pastry turns back into the curse's own item (the pie,
the dog food or the mushroom). The probe forges a full palette table to
prove the last case; it is 14/14.

### Dungeon keys are per run (Oct 2026, P3)

The run-start wipe cleared every area's local flags, which shuts the
dungeon doors again, but small keys and the big key live in
`gSave.dungeonKeys` and `gSave.dungeonItems`, per-dungeon inventory that
no wipe touched. A key from the Cave of Flames' entrance site stayed in
the bag for every later run. Both arrays are zeroed at run start now.
`win_probe.py` plants a small key and a big key before the win and
follows the reset back into the next run's hub: the bag is empty there,
6/6 seeds. (Read at the win itself the bag is still full: the wipe runs
on the way back in through the title, which is where the probe looks.)

### The inn's blessing table (Oct 2026, P2 section 8)

"Make the inn the place where the run's blessings are chosen": the first
visit of each run lays a brioche, a croissant and a cake on the inn floor,
one of them GOLD (the run seed picks which). Take one and the other two
are cleared away. It is free; the beds stay the rupee sink. The table
stands on the open floor south of the stair door: below the keeper is her
counter, and the first placement there put the pastries where the player
is respawned on contact (measured). `inn_probe.py` (new) 6/6: the table,
one gold, a screenshot, the gold cake taken pays its blessing and its
extras and clears the rest, no second table that run, a new run lays it
again, and the dungeon key bag starts empty.

### The courier: the first ported vanilla errand (Oct 2026, P2 section 6.2)

A giver in one region hands over a parcel and a receiver in a neighbouring
region takes it and pays a RARE draw. Three of vanilla's delivery errands
are its skins, in text: the Smith's sword for Minister Potho, a library
book, the Wake-Up Mushroom for Rem. It is the two-NPC, two-region shape no
quest here had. The parcel is a flag, not an object (the carry quest's
held prop does not survive an area change, and the vanilla quest items
are charms and curses in this mode), and Ezlo names the receiver's region
when it is taken, against the kit held at that moment. Both ends use the
ZELDA face, the one every quest giver here uses. Delivering counts as the
run's side quest for the chain's QUEST step and the QUEST carrier, like
the carry quest. State lives in bank 12 raw 119-140, inside the run-start
wipe; nine lines in text bank three.

`courier_probe.py` (new) 6/6, by talking: a giver in Castle Garden and no
receiver yet; one talk takes the parcel and puts the receiver in North
Hyrule Field; a second talk changes nothing; the receiver stands in NHF;
talking to it delivers, the kit changes and the side quest reads done; a
second talk pays nothing more. The NPCs are told apart by the script they
run, read through each NPC's script context. Gregal's ghost and Percy's
monster lady are not ported yet (HANDOFF_STATUS).

### Blessing tiers: one pastry, three colours (Oct 2026)

The plan's P2 section 9, from the user's "green brioche curse, gold
better". Each pastry is one sprite in three tiers:

| tier | how it comes | what it does |
|---|---|---|
| brown | as before | the blessing it always was |
| GREEN | every curse drop: the pie is a green brioche, dog food a green croissant, the mushroom a green cake | the curse it replaced (knockback taken, fast enemies, fast fire); the trophy case records the curse |
| GOLD | a blessing pastry, one roll in four | the blessing and an extra: brioche a heart container and a full heal; croissant two seconds untouchable on every room entry (food charm 20, window offset 16); cake the rupee and heart drop charms |

A curse is a gamble you can see coming if you look. The tier rides in
the ground item's type2, which the pickup already passes to `GiveItem`,
so the floor path and the held-up item both carry it
(`QuickStartNoteFoodItemTier`). The reward spawner rolls it
(`QuickStartPastryTier`). The colour is a recoloured copy of the item's
own palette in a slot of its own, claimed from the engine's palette
manager under an id no real palette uses (`0xF000 | tier << 8 | source`),
shared by every pastry of that tier and freed with the last one
(`QuickStartTintItem`, called for ground and held items from
`sub_08080CB4`). Six new lines, 248-253, announce the tiers.

**Measured.** `blessing_probe.py` (new) 13/13: the three curses spawn as
green blessings; 49 of 200 brioches came up gold; the green and gold cakes
draw from their own slots and read green (G sums 301 against R 73) and
gold (R 338, G 253, B 39) beside the plain cake; a screenshot of the
three side by side; a green brioche sets the pie's curse and not the
brioche; a gold brioche gives a heart and a full heal; a gold croissant
gives the fleet charm, and with it a room entry starts the shell clock at
120 (0 without); a gold cake taken off the floor pays both drop charms;
no tinted slot is still held once the pastries are gone. Shells 3/3 and
scenario 15/15 on the same ROM. `scroll.c` now carries QUICKSTART code,
so it joined `VARIANT_OBJS` (the invariant check caught it).

### Hyrule Town is the fifteenth region (Oct 2026)

The plan's P2 section 5: the town as a locked monster plaza. The town had
been stitched out of the ring by four QUICKSTART "bridge" rows in
`transitions.c` (North Field's south edge went straight to South Field,
Lon Lon's west pocket straight to Trilby). Those rows are gone and the
vanilla town borders are back, so the town now sits between the four
fields it touches, and North/South Field and Lon Lon/Trilby are no longer
adjacent to each other.

What the town is now:

| part | how |
|---|---|
| region | `QS_REGION_HT`, ring 14, pool row 19 of 20; entrance (520, 664), boss spot (504, 488) |
| monsters | 34 hand-placed wave spots on open ground, 259 squares for the density table |
| the cast | swept every frame the town is current (`QuickStartHyruleTownQuirkHook`), as Veil Falls' Gorons are |
| doors | all 31 refused by containment; only the four gates leave the square |
| ? rooms | none (no sites); the town carries waves, bosses, drops and the finale |
| flags | the region's ext slot at window offsets 2-15, inside the run start's bank-12 wipe |
| hints | its own lines, 241-247 (region, five pairs, the Element), addressed by `QuickStartRegionHintLine`, `QuickStartPairHintLine` and the new `QuickStartElementHintLine` |
| reach | `world_reach.py`, `gen_reach.py`, `overworld_paths.py` and the simulator know the town; `reach.h` regenerated (43 nodes) |

Trilby's fuser spot at (456, 552) stood on the town gate's approach and
blocked it; it moved to (408, 584).

**Measured.** `town_probe.py` (new) 18/18: lands in the square, reads as
region 14, no vanilla NPC standing, waves dealt and replaced (13 first,
108 killed), the first clear pays, pause works, the town's own hint
lines, 31 of 31 doors refused, all eight gate walks with containment
live, and the BOSS scenario composes a boss there. The regressions on
the town ROM: finale 7/7, scenario 15/15, memory 9/9, Veil Falls 17/17,
win 6/6, invariants clean, `reach.h` up to date, and the model and the
ROM agree on all 402 reach questions. The simulator puts the town in
98% of runs (182 rooms now, from 181) and the report is regenerated.

`win_probe.py` read the score after landing in the Element's row; on
seed 2 a forced QUEST carrier hands the Element over on the landing, so
the win was the baseline and read as a FAIL. It reads the score first
now. `region_crossings.py` swaps its four bridge cases for the four town
gates and moves Lon Lon to Lake Hylia from the walls to the crossings
(that border has been a real crossing since the lake joined the ring).

### The performance dips: one lookup, asked per site per frame (Oct 2026)

The user named three slow places: the Boomerang cave, Trilby's push-stone
cave and Lon Lon Ranch. The plan expected entity load (the Aug 2026
lag rounds found it past ~45 live entities). The census says otherwise.

**Measured** (`perf_census.py`: the true frame rate from `gMain.ticks`, the
worst 30-frame window, and a census of everything alive, with every ? room
kind forced through the testbed at difficulty 3 and 5):

| room | before | entities | after |
|---|---|---|---|
| Boomerang cave, every site and kind | 18-20 fps | 14-22 | 60 |
| Trilby's push-block cave | 30 fps | 5-10 | 60 |
| Lon Lon Ranch (region row) | 60 fps | 41-45 | 60 |
| Graveyard Great Fairy (the fountain) | 30 fps | 10 | 60 |

Nineteen entities at 20 fps and forty-five at 60 is not an entity
problem. `pc_profile.py` (the program counter sampled every 97
instructions, attributed to functions) put **57% of every frame** in
`QuickStartMemorySite`, `QuickStartMemorySiteEligible` and
`QuickStartSiteRetired`. Each site's kind roll asks "is this site the
memory pair's recital?", and the answer walks the 117-row site table four
times - per site, per frame. Five sites in the Boomerang cave, two in
Trilby's: 20 fps and 30. The answer is a pure function of the run seed
and the scenario, so it is cached now, in two spare save bytes (0x86 the
cache key, 0xCC the two sites).

Two smaller costs went with it: `QuickStartTileBelongsToSite` scanned all
117 rows per tile during a gauntlet (15% of a frame) and now scans only the
owner's neighbours - a room's sites are contiguous in the table, and
`invariant_check` asserts that; and the Fountain of Sacrifice ranked the
whole item table eight times a frame, once per pedestal, and now ranks it
once.

**The sweep** (`perf_census.py --all`: every site and every region row,
300 frames at difficulty 5): 140 samples, one under 55 fps (the fountain,
fixed above), none after. Lon Lon was never slow standing at its entrance
in the census; if the user's report was a fight there, the boss arena plus a
full wave is the next thing to census.

**A latent bug the probes found on the way.** The memory pair could be
dealt to a Great Fairy room, where the site dispatch never runs (the
fairies keep their vanilla content) - the lesson was never shown and a chain
step on it could not finish. Retiring sites 7 and 72 shifted the draw onto
Minish Woods' fairy and `memory_probe` caught it. Great Fairy rooms are out
of the pair's draw. `memory_probe` 9/9 (one check now accepts a prize taken
in the same frames it dropped).

### P0 and P1 of the redesign: the chain can end, and says where (Oct 2026)

The user, on the plan (`docs/QUICKSTART_REDESIGN_PLAN.md`): "Yes, implement
the element draw as reach from the current state. The element drop should
not be planned at the start of the run, it should be computed once the
player completes the step prior to it. With that feedback, go ahead and
build P0-P3." This entry is P0 and P1 built and measured, one P2 item
(the seashells), and an honest list of what P2 and P3 still need. Every
item below was built against a probe that fails without it; the probes
are listed at the end.

**P0.1 - the finale is drawn from live reach when the fourth trial
completes.** `QuickStartRollElementRegion`, called by the chain monitor
the frame step 4 is met: a flood from what the player holds at that
moment (`QuickStartReachCompute` with `QuickStartHeldReachMask`), the
seed's carrier preference (`QuickStartWinCarrierPreferred`) kept when the
reach can host it and otherwise the next carrier in a fixed order, and the
row drawn in four relaxation passes (unused and near, then not the drop,
then anything). The drop roll (`QuickStartRollDropRegionOnce`) no longer
touches the element. Ezlo says the region the moment it is drawn ("The
four trials are done. The Element waits in ..."), and the compass receipt
says the same line, or "the compass is quiet" before that moment. Measured:
0 of 50,000 simulated runs end with the Element unreachable (was 10%);
`finale_probe.py` 7/7.

**P0.2 - dead sites.** Sites 81 and 116 (region rooms) were retired in the
scoping batch; `invariant_check.py` has the `emu_site_dispatch` tier for
it. This batch retires three more, found by the completion audit below:
site 72 (the Cave of Flames' entrance room: its spot is on the upper
floor layer, nothing placed there can be touched from the floor the player
arrives on) and Boomerang site 7 (its spot is directly above the cave's
exit stairs: standing on it leaves the room). The simulator parses
`QuickStartSiteRetired`, so it follows.

**P0.3 - the completion audit, `chain_audit.py`.** Every ? room site x
every kind the testbed can force (six of eight: the pot lottery and the
memory pair have their own probes), each booted through the SITE scenario,
driven to its end with a player's inputs and the site's DONE bit read
back. Across 117 sites and six kinds, 708 cells: 612 PASS (21 of them by standing on a reward the walk could not reach, listed by the probe), 36 RETIRED, 21 GATED (the Goron chambers), 21 VANILLA (the Great Fairy rooms), 6 MEMORY, 4 NOSPAWN, 1 PRE-DONE, and 7 left FAIL or LEFT - the Boomerang chamber's fairy and NPC cells and Trilby's site 14 NPC, where the driver cannot reach a fairy over the pits or stand below a ladder-top spot (the game side of site 5 was checked by hand: standing on the spot completes it). What it found, and what changed for each:

- *The fairy kind never completed.* `QuickStartSetupEventContent`'s FAIRY
  branch never returned TRUE. It does now when fewer than two of the
  event's own fairies remain; the event's fairies carry type2 0x51 so a
  room's own (the Boomerang cave keeps four, type2 1) and an enemy's
  dropped one (type2 0, which also blinks out on its own) are not counted.
- *Chest rows over walls.* Site 85's spot is a one-tile corridor: the
  middle chest sat in it and the two outer ones over rock, so the lottery
  had one guess. `QuickStartFindChestRowNear` now looks within three tiles
  for three open tiles with three open tiles below (a chest is opened from
  below), and a spot with no such row deals the item drop instead. Decided
  ONCE per visit (room flag 5 of the site's window): the first version
  re-searched every frame, and the painted chest tiles are solid, so the
  frame after placement it fell through to the item drop and the winning
  chest's flag was never read - every moved row failed the audit until that
  was fixed.
- *Landings on exit stairs.* Boomerang sites 7 and 8 have the cave's
  stairs a tile and a half south of the spot, where the testbed lands;
  `QuickStartSiteLandsNorth` lands those north. (Site 7 was then retired
  anyway - the spot itself is unusable, see P0.2.)
- *The second Zelda, and fairies with no slot.* A room allows one Zelda,
  so the Boomerang chamber's second NPC site never spawned hers; the
  Minish bomb house had no sprite slot for the fairies; a full table can
  refuse a chest. Each now marks room flag 5 and the visit deals the item
  drop in its place (a ground item needs no sprite sheet). The audit's
  driver follows the fallback.
- *The keyed step's region rule* (P0.4): a door key the chain asks for is
  paid by the next prize in the key's own regions, and a player who never
  goes there waited forever. After three prizes drawn elsewhere the fourth
  pays the key wherever it is drawn (`QUICKSTART_CHAIN_KEY_PATIENCE`),
  except inside the room the key seals.

**P1.1 - the hint names the room.** `gCustomStrings3` (TEXT_CUSTOM3, 117
lines, one per site row): an EVENT step's Ezlo line on the deal and on
Select names the room ("the cave under Trilby's cliff"), not the region
with ten rooms in it. The region lines stay for WAVE and BOSS steps.

**P1.2 - spread, and drops by region.** A step avoids the regions earlier
steps sit in while anything else qualifies (`QuickStartChainUsedRegions`,
a first pass with the rule and a second without), and the drop is drawn
over regions and then over the region's rows. Measured over 50,000 runs:
two of a run's four trials share a region in 3.6% of runs (was the norm);
the drop lands in each region between 0.8% and 11.9% of runs (the spread
that remains is the usability re-draw). One side effect to know: a
one-row region's few sites are picked MORE often now (the ranch house
hosts 5.4% of placed requirements), because the rule steers steps toward
regions no earlier step used.

**P1.3 - escalation pairs.** `QuickStartChainRollEscalation`: one roll in
four while a step is left, a reach item round-robin from its own hash and
the step (the twelve from the bracelets to the ocarina), an ITEM step for
it and an EVENT step at a site the item's flood opens that the live one
does not - so the room really is one the item unlocks. The ITEM step is
paid by the very next prize drawn anywhere (`QuickStartDrawItem`), as is a
plain "find X" fallback step now (it used to wait on the draw's luck).
Ezlo names the item and that the next prize pays it (gCustomStrings2
229-240). Measured: an escalation pair in 31% of runs; ITEM steps in 37%
of runs (was 9%); the strict cohort's reach grows 42.5 to 45.7 rooms where
it was flat. Tunable by `QUICKSTART_CHAIN_ESC_MOD`.

**P1.4 - the chain-end probe, `chain_end_probe.py`.** A plain run per
seed with the real starting kit, every dealt step driven with the audit's
inputs and a warp between rooms, the finale read back and the Element
picked up. It found a freeze before it found anything else: the roll of
a step after the first asked `QuickStartChainEventOk` for every site, and
that test asked `QuickStartMemorySite` - two walks of the site table - per
site, so the monitor's advance ran for seconds with the game frozen (the
probe's ROM call never returned within its budget). The reach test now
comes first and the memory-pair test is asked only for the sites inside
reach. Results: the probe drives whole runs now - seeds 4 and 5 completed all four trials and reached the finale, seed 3 reached its fourth trial - and its remaining failures are its own: an ITEM step paid by a region clear needs a region the probe can warp to with its first clear unspent; the warp from an interior to a field room is refused; and a "(0, 0)" reading after an event is the run reset, which the probe reads as the title screen. The finale itself has its own probe, `win_probe.py`: the four trials forced done, the carrier driven in the Element's row, the Element taken and the run reset with the score - 6 of 6 seeds WIN, over WAVE, BOSS and (forced) QUEST carriers. That is the first measured win of this mode's end to end.

**P1.5 - reach lock-down, the part that needs no walk.** `RUINS/ENTRANCE`
has a survey row (the region's own start, free by definition); the rest of
§3.3 of the plan is walks the user has to do.

**P2 - seashells.** A single Mysterious Shell is an enemy drop again (the
vanilla gate that hid shells until the Element was held is off under
QUICKSTART, and the enemy tables carry a shell weight of 60, between a
common and an uncommon rupee) and taking one gives three seconds of
invincibility: `CalculateDamage` returns the player's own health while
`gSave.stats.shells` - vanilla's shell count, never used or shown by this
mode, repurposed as the clock - runs; the sprite blinks every four frames
and SFX_SECRET plays on the pickup. The luck charm, which was this item
id, is the pocketful (ITEM_SHELLS30) now. `shell_probe.py` 3/3.

**What P2 and P3 still need** (not built): the performance census in the
Boomerang cave, Trilby's push-stone cave and Lon Lon (`fps_probe` and an
entity census, then fixes); Hyrule Town as a locked monster plaza with no
? rooms; blessing tiers with recoloured sprites; the six puzzle kinds with
solver probes; the three quest ports; the hub (travel, inn, trophy
sprites); the dungeon reach probe, per-run small keys, Deepwood and the
Cave of Flames as regions, the castle. Each is sized in the plan's §11.

**Probes:** `finale_probe.py` 7/7, `scenario_probe.py` 15/15,
`sim_validate.py` 402/402, `shell_probe.py` 3/3, `win_probe.py` 6/6, `chain_audit.py`
612 of 708 cells PASS (7 FAIL, the rest not applicable), `chain_end_probe.py`
2 of 5 seeds to the finale (its own limits listed above). The
simulator mirrors P0.1, P1.2 and P1.3 (`sim.py`: `roll_finale`, the
`avoid` passes, `ESC_ITEMS`/`ESC_MOD`); the fourth-pass report is
`docs/QUICKSTART_SIM_REPORT.md`.


### The redesign plan, and two steps the chain could deal but never finish (Oct 2026)

The user: "I have not been able to actually achieve a win condition in
many playthroughs, so I think something is broken there." Scoping for the
redesign is `docs/QUICKSTART_REDESIGN_PLAN.md`: the user's list against
what exists, the measured causes, the proposed chain, and an order of
work. Two measurements from that scoping stand on their own:

- **Sites 81 (Mount Crenel Center) and 116 (Veil Falls Top) could be dealt
  as chain EVENT steps and could never fire.** Both rooms are named region
  rooms (`QuickStartIsNamedRegionRoom`), where the room monitor runs the
  region loop and never the content-site dispatch - the trap the handoff
  notes already recorded for site 82. Asked the ROM for every site row; those
  two were the live ones. Dealt in 1,141 of 50,000 simulated runs (2.3%).
  Retired in `QuickStartSiteRetired`; the simulator parses that function,
  so it follows. The general fix - an invariant that fails a site row in a
  region room - is P0.2 in the plan.
- **The Earth Element lands in a region the run never reaches in 10% of
  simulated runs** (Royal Valley 4%, Lake Hylia 2.7%, the Ruins 1%, Veil
  Falls 0.7%, a tail from entrance pockets). The element region is drawn by
  map distance from the drop, never by reach. P0.1 in the plan; one filter.

### The keyed pair, round-robin and one in ten (Oct 2026)

The user, on the third simulation pass: "Round-robin the four chain keys
and lower the pair roll."

**Before:** `QuickStartChainRollKeyedPair` tried all four keys from a
seed-chosen start and dealt the first eligible one; the Lon Lon key is
nearly always eligible, so it took 95% of pairs, 40% of runs carried an
ITEM step and 49% were sent to the ranch house. **After:** one key per
roll, `(seed hash + step) mod 4`, so each step asks about a different key
and an ineligible key means no pair that step rather than a fallback; and
the roll is one step in ten (`QUICKSTART_CHAIN_PAIR_MOD`, was six). The
simulator mirrors both (`sim.PAIR_MOD`, the same rotation).

**Measured, 50,000 runs** (`docs/QUICKSTART_SIM_REPORT.md` regenerated):
ITEM steps in 9% of runs (was 40%); ranch-house visits in 24% of strict
runs and 20% of rewards runs (was 49%) - the rest of that figure is the
house being an ordinary ? room site. Keyed deals per 25,000 rewards runs:
Lon Lon 1,759 (was 9,370), graveyard 298 (was 431), the flow piece 1, the
statue set 0. The Lon Lon key still leads because it is eligible far more
often; the golden keys are bounded by eligibility (bombs and lantern at
roll time; a Castor boulder pushed), not by the roll. Steps overall: EVENT
54%, WAVE 24%, QUEST 14%, BOSS 5%, ITEM 3%. Nothing else in the report
moved: reach, drops and the dead regions are as the third pass said.

`scenario_probe` 15/15, `sim_validate` 402/402, the vine probe 3/3 on the
rebuilt ROM. `chain_probe.py` gained Veil Falls in its hand-copied
adjacency and reads the pool from the simulator now, but its reach model
still predates the entrance model (it indexes the survey by region, not by
entrance) and it does not run to the end; it stays on the known-stale
list.

### The Crenel vine was never grown (Oct 2026, a user report)

The user: "if the player first spawns above the seed's vine and climbs
down, then everything glitches out. When the seam transitions to the lower
part of the map, the seed is NOT grown and the player is stuck inside the
mountain side wall."

**Measured, and the report is exact.** On the shipped ROM both
`CrenelBeanSprout` entities in `MT_CRENEL/ENTRANCE` sat in action 4 with
the three tiles above the bean at x=17 solid wall (collision 0x0f). A
player below the vine holding UP went nowhere; a player walking down
Center's vine (map data, climbable) came through the seam onto tile
(17,0) of Entrance, solid, and stood inside the mountain. Action 4 is not
"grown": it is the seed in its hole waiting for the water
(`CrenelBeanSprout_Action4` watches for the watered tile and only then
starts the grow cutscene). The run start set `WATERBEAN_OUT` and
`WATERBEAN_PUT`, which are global and only get the bean INTO the hole;
the vine itself is laid when the sprout's `type2` LOCAL flag is set
(`YAMA_04_00` for the Entrance bean, `YAMA_04_01` for the base's), which
the grow cutscene does, and the run start's local-flag sweep wipes both
every run. The earlier note that "both sprouts were measured sitting in
action 4, their grown state" misread the state.

**The fix** is two lines after the sweep, beside the Castor passage flag:
set both local flags (`SetLocalFlagByBank(GetFlagBankOffset(AREA_MT_CRENEL),
YAMA_04_0x)`). With the flag set each sprout takes vanilla's own
"already grown" path at init (`sub_080969A4`): lays the vine's foot and
its climb tiles and deletes itself. `crenel_vine_probe.py` (3/3): no
sprout left, tiles (17,0)-(17,1) are climb tiles over a walkable foot; a
player at (280,56) holding UP is in Center after 18 presses; a player
walking down from Center crosses the seam, takes Ezlo's region line, and
reaches the floor at (280,127). The survey's "pre-paid" reading of the
vine row is now true; its comment and the roadmap paragraph that quoted
the bad measurement are corrected.

### The third simulation pass: 50,000 runs over the entrance-aware world (Oct 2026)

The user asked for "many simulator runs... the same metrics as before"
and a report naming rooms never or rarely reached and flows that are too
common or too rare. `docs/QUICKSTART_SIM_REPORT.md` is regenerated
(25,000 runs per cohort), with a third-pass narrative; the charts in
`docs/sim/` with it. The headline, in short:

- **A bug in the simulator, caught before publishing:** `snapshot` was
  handed the region mask and asked `reach_room_ok` - which indexes
  NODES - about it, so every per-room count taken since the entrance
  model counted about 10 rooms per run and 161 of 181 rooms never
  reached. The second published report predates the entrance model and
  was not affected. Fixed; the study was re-run.
- **The world is smaller than the second pass said**: median 41 of 181
  rooms after the hub (was 59 of 164), because a run holds ONE key item
  from the hub and the entrance-aware table no longer lets a region's
  nodes reach each other for free or counts every boulder as pushed.
  Strict stays flat (42.9 to 43.7); rewards grows to 56.1.
- **The Lon Lon key dominates the chain**: 40% of runs carry an ITEM
  step and 49% are sent to the ranch house. Keyed deals per 25,000
  runs: Lon Lon 9,370, graveyard 431, flow piece 6, statue set 0. The
  pair roll (one in six) nearly always finds the Lon Lon key eligible.
  Levers: a lower pair chance, or a round-robin over the keys from the
  step index instead of letting the first eligible key win.
- **Drops follow pool rows, not regions**: Eastern Hills and Western
  Wood (three rows each) take 20% of drops each and a third of all
  placed requirements between them; Lake Hylia 0.6%, Castor Wilds and
  the Ruins about 1%, Veil Falls 3.2%.
- **The golden gates do what they should** (50% sealed each, never a
  drop or an element behind a sealed one) **and the chain barely uses
  them** (flow pair 6 times, statue set never; 71 pieces from
  region-clear draws). Reasons as in the gates entry: bombs plus lantern
  at roll time, or a Castor boulder pushed.
- **Nearly dead content**: Royal Valley entered 7%, Lake Hylia 9%, the
  Wind Ruins 1%, Veil Falls 21% (mostly the Lon Lon strip); Castor Wilds
  entered 98% with a median 0% of its rooms explorable (swamp kit).
- **Never reached by any loadout, 9 rooms**: the Wind Ruins' three (the
  pool row's own room has NO survey row; the other two are priced
  "never"), the Goron cave (behind Lon Lon's boulder 2, which the model
  never pushes), the two unsurveyed Minish Woods rooms, Mount Crenel's
  dig cave and the falls' heart-piece nook. 12 of 117 sites never
  reachable, four of them Mount Crenel caves with no survey row.
- **Rarest reachable rooms** (strict, under 0.1%): the Waveblade dojo,
  Castor's dig cave and south caves, the Hylia dig caves, the lake
  beanstalk, the Minish paths, the falls' block puzzle and dig cave.

Also fixed on the way: `sim_report.py` read a region table that the
entrance-aware header no longer has (the entry prices now come from the
graph's edges), and its cause classifier knows boulders and the gates.

### The golden kinstone gates: the Source of the Flow and the Castor statues (Oct 2026)

The user: "We should incorporate the golden kinstone fusion (from the
Source of the Flow) as a mechanic in our game... on some runs, the door is
automatically opened and the path through is available. On other runs,
the door is locked and the matching golden kinstone is a receivable item
from another quest, wave drop, boss, ? room, etc. We can incorporate it
into the win chain as well. Let's go ahead and do the same thing for the
fusions between Castor Wilds and the Wind Ruins... three golden
kinstones... statues in the bottom-left corner of the map."

**The roll.** Two gates, `QS_GOLD_GATE_FLOW` (the stone at the mouth of
Veil Falls' cave #1, one piece, `KINSTONE_SOURCE_FLOW`) and
`QS_GOLD_GATE_STATUES` (the three sleeping statues at Castor Wilds'
south-west passage into the Wind Ruins, one piece each). Each is rolled
sealed or open at run start from the run seed (`QuickStartRollGoldGates`,
beside the kinstone wipe; `GF_GOLD_GATE_SEALED_BIT`, window offsets
227-228, which the flag ledger had free) - half the runs each way (5903
and 5988 of 12,000 simulated seeds). Open is exactly what shipped before:
the stone is deleted at its init (`npc4E.c`), the statues are pre-fused
and `HIKYOU_00_SEKIZOU` set. Sealed is vanilla: `npc4E.c` keeps the type
11 stone and it runs its own script (the fusion prompt, its removal once
fused); the statues sleep, their passage tiles are stamped solid by the
statue NPC, and the rock cutscene opens them after the third fusion.
Nothing in this mode drives a door - it only decides whether the vanilla
gate is there.

**The pieces as items.** A kinstone piece is not an inventory item, so the
tier table carries each golden piece under a pseudo id
(`QUICKSTART_ITEM_PIECE(p) = 0x200 | p`, `QUICKSTART_ITEM_GOLD_FLOW/LEFT/
MIDDLE/RIGHT`; `QUICKSTART_ITEM_GOLD_STATUES = 0x300` is the SET the
statues want) as `QS_CAT_KEY`, UNCOMMON. `QuickStartHasItem` is the one
ownership test: in the bag, or fused, or the gate rolled open (so an open
gate's pieces never drop). A reward spawner lays a piece as a kinstone on
the floor (`CreateObject(GROUND_ITEM, ITEM_KINSTONE, piece)`, the enemy
droptable's own form); a chest stores it as `ITEM_KINSTONE` plus the
piece (`QuickStartFillChestSlot`, vanilla's kinstone-chest form). The
pieces never drop in the region they open (`sQuickStartKeyRegions`: the
flow piece in the north field, the ranch, the valley - Gustaf's crypt -
and Trilby; the statue pieces in the wilds, the Western Wood and Trilby),
and the nine cave sites of the falls' pocket 2 and the Ruins' two pocket
sites are `sealedBy` their gate's key (`room_owner.py` SEALED). They are
kept out of the hub offers, the sacrifice strew and the plain ITEM step.

**The win chain.** `sQuickStartChainKeys` is four keys now: the two door
keys and the two gates. The keyed pair deals a sealed gate exactly like a
door key - an ITEM step for the key, then an EVENT at a site the key
seals, priced with the gate's reach bit held - and `QuickStartDrawItem`
pays the wanted key as the next reward in an allowed region, one statue
piece at a time (`QuickStartKeyPayoutItem`). `chain_detail` of a keyed
step is `0xF0 + key index` (a u8 cannot hold the pseudo ids). Ezlo's lines
212-213 name the stone and the statues. Measured in the simulator over
12,000 runs (rewards cohort): the Lon Lon key is dealt 4414 times, the
graveyard key 226, the flow piece ONCE, the statue set never, and the
pieces come out of region-clear draws 25 times. The flow pair wants the
bombs and the lantern held at roll time (the falls' sites sit behind the
North Field's bomb pocket and the dark cave); the statue pair wants a
Castor boulder in its hole, because the user's own survey prices the
statue passage at boulder 1 or 2, and the simulator never pushes a rock.
In play both are live: the held mask reads the boulders and the kit as
they happen.

**The reach model.** Two derived tokens, `QS_REACH_SOURCE_FLOW` and
`QS_REACH_STATUES` (bits 23-24; the boulders moved up to 25-31, the last
of the u32). Held when the gate rolled open or its fusion is done
(`QuickStartGoldGatePassable`: the fused bit for the stone, the passage
flag for the statues). Every `VF@NHF` row past the corridor and the
plateau's own exit carry `SOURCE_FLOW`; Castor Wilds' exit row (39,952)
carries `STATUES` and is now the LINK that prices the Ruins (before, the
Ruins were priced at the swamp kit alone, which missed the boulder the
survey names). A drop and an element never land in a region whose gate is
sealed and unfused (`QuickStartGoldGateRowPassable`; the element roll
pre-counts so it cannot spin). Simulated: 402 of 12,000 drops land in the
falls, 131 in the Ruins.

**Measured** (`veilfalls_probe.py`, 17/17): both gates seal on some
pinned seeds and open on others; open, no stone and the cave opens;
sealed, one stone, the cave stays shut, the mask lacks the bit, the piece
is wanted, a falls drop is re-drawn to row 6; with the fusion written the
stone goes and the cave opens; the spawner lays piece 0x6d as a kinstone;
the statue passage is walkable on the open roll and solid (0x0f) on the
sealed one, and opens with the passage flag. `sim_validate` 402/402,
`scenario_probe` 15/15, `memory_probe` 9/9, `boulder_probe` PASS, the
static invariants and the flag ledger clean.

**Not measured:** a fusion driven through the in-game menu at the stone
or a statue (the probe writes the fused bit, as the fusion would), and
the statues' rock cutscene end to end. Both are vanilla paths this mode
does not touch. **Needs the user:** play a sealed run - find the piece,
fuse it at the stone - and a sealed-statues run to the Ruins.

Along the way: the Veil Falls corrections from the user's second pass
(the Power Bracelets on the block-puzzle room and the ledge chest, the
bomb pocket and the heart-piece nook's fusion confirmed) are in the
survey; `callrom.py` hands registers to mgba as signed int32 and returns
unsigned, since the held mask now uses bit 31; `boulder_probe.py` reads
its bits from the generated header instead of hardcoding 25 and 22.

### Veil Falls is the fourteenth region (Oct 2026)

The user walked Veil Falls from both of its borders (2026-10-06) and
asked for it "100% integrated into our game the same way that the other
regions are": a valid drop region, reachable from its neighbours, its
rooms, quests and events eligible for the win chain, with spawn spots for
pots, enemies and sprites and every kinstone event placed. The answers to
the boulder survey's open questions went in at the same time
(`docs/QUICKSTART_BOULDER_SURVEY_2026-10-06.md`, sections 7 and 8).

**The region.** `QS_REGION_VF`, last in the enum, adjacent to Lon Lon
Ranch and North Hyrule Field; Main and Top are its rooms
(`QuickStartRegionOfRoom`), both areas are policed by containment like
the rest of the ring, and the three border rows that were compiled out -
the ranch's two north halves and the North Field's east - are back in
`transitions.c`. The pool row (the nineteenth) lands the drop at
(296,500), the 68-tile plateau at the foot of the big falls: neither
border landing would do (the North Field corridor is twelve tiles, the
Lon Lon strip a dead end above a one-way ledge), and the walk prices the
plateau as "through cave #1", which a drop is. Reward (392,496), four
drop spots, nine fuser spots at 16px (the sampler relaxed from 48, as on
the Minish Woods shore), eighteen enemy spots sampled over all seven
pieces of land (scratchpad `vf_spots.py`, the spawn_spread sampler).
Waves are scenery only - `QuickStartRegionAllowsWave` says no, as for
Lake Hylia, because the pieces are joined by a Grip Ring climb, water
and a one-way ledge - and the boss allowlist does not include it.

**The nineteenth row needed flag space.** The extension slots for pool
rows 12+ were sixteen bits each in 105 bits of borrowed scraps; seven
would not fit. They are fourteen now (reward 2, wave 6, alive 6): an
extension slot's wave counter stops at 63 (`QUICKSTART_EXT_WAVE_MAX`),
which nothing reaches - the escalation curve tops out far below it.

**Twelve sites** (105 -> 117): cave #1's two rooms, the 1F and 2F
hallways, the 1F secret room, the secret chest, the dark secret
staircase, the block puzzle, the water rupee path, the Splitblade dojo
and its ante room, and the Top screen (a region room that is not the
pool row's own, so the site loop runs there as in Mount Crenel's
Center). Spots measured the Crenel way from each door's arrival
(scratchpad `vf_rooms.py`). Three of them left the 2-door connector
pools to come here (the small pool is 4 rows now, the large 11) - a room
cannot be both a connector drawn for the river cave and a site of the
falls - and `parse_tables.POOL_LISTS` lost the same three. The dig cave
is served by `QuickStartIsDigRoom` and the six-tile heart-piece nook is
no site; both are blessed as pocket interiors so their doors are not
cancelled. The dojo and the 1F secret room are scroll seams
(`room_owner.SEAMS`), and the owners table was regenerated.

**Five fusers**, every fusion the ROM has in the falls
(`gKinstoneWorldEvents -> gWorldEvents`): 1D opens the Splitblade dojo's
archway, 61 lays the gold chest on the top plateau, 4A wakes the golden
enemy there, 1F lays the land in front of dig-cave entrance 2, 13 reveals
the heart-piece nook behind the small upper-left waterfall. KINSTONE_E,
the Biggoron fusion on the Top screen, is deliberately not placed - its
event is the Mirror Shield cutscene - and the quirk hook sweeps the
vanilla Gorons off that screen.

**Cave #1's door is open, and it already was.** Vanilla seals it with the
Source of the Flow stone (NPC 4E type 11) until `KINSTONE_SOURCE_FLOW` is
fused with the stone, using the gold piece King Gustaf's ghost gives in
the Royal Crypt; the stone is deleted at init under QUICKSTART. Measured
on the delivered ROM: a player walked north from (56,560) enters the
cave in eighty frames (`veilfalls_probe.py`, DOOR).

**The whirlwind is gone.** Veil Falls Top's vortex carried a player into
the Cloud Tops - measured, `AREA_CLOUD_TOPS` on arrival - so `bigVortex.c`
deletes it there under QUICKSTART.

**The gold chest on the ledge** the user could not reach is the
block-puzzle cave's doorstep (its south border lands on the ledge, the
ledge's door leads back in), and the way into that cave is cave #1's
upper room's bombable north wall, a scroll seam into the secret chest
room, then two doors. Priced at the lantern and the bombs, marked
INFERRED in the survey. Stepping off the waterfall climb onto the ledge
was tried and does not work.

**Ezlo's lines.** The hint banks are addressed arithmetically off the
region number, with the compass bank at 13 and the pair bank at 26, so a
fourteenth region could not take line 13. `QuickStartRegionHintLine` and
`QuickStartPairHintLine` are the only way the banks are read now; Veil
Falls' six lines are appended at 206-211 and the table assert moved to
212.

**The survey.** `VF` (the drop plateau; rows inferred from the North
Field walk with cave #1's cost taken off everything past the cave),
`VF@NHF` and `VF@LLR` (the user's two lists verbatim, "cave #1" as the
lantern), `VF@POCKET` (the lower strip, from the ranch's gold-chest
pocket) and `LLR@POCKET` (that pocket, which `VF@POCKET` lands in).
41 nodes, 613 destination rows; `gen_reach --check` and
`world_reach --check` clean. The tools that enumerate regions all know
`VF`: `gen_reach`, `sim`, `scenario` (pool short name `VF`),
`invariant_check`, `room_owner`, `traversal_audit`, `overworld_paths`
(pooled now), `spawn_spread` (`VEILFALLS`), `chain_probe`.

**North Hyrule Field's east edge was linked backwards**, found by walking
the borders: its north half (the bomb pocket at (999,112)) is the Veil
Falls crossing and its start (1013,638) the Lon Lon one - borders keep
the global coordinate. The survey's two links are swapped back and
`NHF@VF`, the field entered from the falls, lands in the bomb pocket
with the bombs added to every row (inferred, unwalked).

**Measured on the delivered ROM** (`tools/quickstart/veilfalls_probe.py`,
7/7): cave #1's door takes the player from the corridor into the cave in
80 frames; the Top screen has no vortex and the player stays on it; the
big falls climb with the Grip Ring ((344,470) to (327,214)) and not
without; the drop's piece is 68 tiles with the reward and all nine fuser
spots on it; the twelve site spots are each on their door's piece with
the event present; `QuickStartReachTestRoom` from the falls' pool row
answers cave 0/1 without/with the lantern, the 2F hallway 1 only with
the grip on top, the Splitblade dojo 0 always (pocket 1); all seven
border crossings land in the room the links say. Also on this ROM:
`sim_validate` 402/402, `memory_probe` 9/9, `scenario_probe` 15/15,
`boulder_probe` PASS, `gen_reach --check` and `world_reach --check`
clean. The probes' `dismiss()` presses A only while a textbox is up: a
region's first arrival stacks two or three Ezlo hints, and a fixed count
of blind presses left one open.


### The boulders are the player's again; reach is per entrance (Oct 2026)

The user: "There are several 1-way boulders scattered throughout the game
that we are automatically filling in by default... I want to go back to
NOT filling in the boulder into the hole so that we can exploit this and
make the overworld puzzle-solving aspect of the game even more dynamic and
more fun", with a re-walk of Western Wood North, Trilby Highlands, South
Hyrule Field and Lon Lon Ranch from every entrance, boulders in place.
The full record - what went in, every conflict with the old survey, every
slip in the new lists, and what is still unmeasured - is
`docs/QUICKSTART_BOULDER_SURVEY_2026-10-06.md`.

**The auto-fill is gone.** `QuickStartFillBoulderHoles` drove every
pushable rock in a region room into its hole on arrival; it is retired and
nothing touches the rocks. Measured: Trilby's rock sits at (344,664) on
arrival, and in its hole at (344,648) when its flag is set beforehand.

**Each boulder is a testable fact.** A rock that settles in a hole sets a
local flag of its area (pushableRock.c), the run start wipes those, and
`QuickStartHeldReachMask` reads them: `QS_REACH_BOULDER_*` bits, one per
boulder a survey row names (`world_reach.BOULDER_FLAGS`, decoded from the
MOVEABLE_OBJECT_MANAGER entries in entity_headers.s). `QS_REACH_LLR_NORTH`
is boulder 3 OR the Lon Lon Key - the user's equivalence, one bit.
Measured: the Trilby bit follows flag 0x92; the north-field bit follows
flag 0x7a and the key; Percy's treehouse from the Trilby drop answers
no / yes-with-the-boulder / yes-with-the-bracelets.

**Reach is a graph of entrances now.** A survey key can be an ENTRANCE
(`LLR@E903` is the ranch from the south-east lake landing); the generator
emits nodes (36), priced edges (210: every exit row landing at the far
side's node, `world_reach.LINKS`, plus the old ring reading wherever no
link is spelled out) and rooms per node (548). `QuickStartReachComputeFrom`
floods it from the drop's node; `QuickStartReachRoomOk` and `PoolOk` ask
per node. The sim mirrors it and `sim_validate` agrees with the ROM on
402/402 random (drop, kit, room) questions - the kits now include the
boulder bits.

**What it cost in rooms.** Trilby's south-west pocket (Percy's treehouse,
the rupee, fairy and Keese caves, the seam into Western Wood North) is
"boulder in OR the bracelets" from every entrance but the south; Lon Lon's
north field is "boulder 3 or the key" from the south, west and North Field
landings; Western Wood North's South Field seam lands in a vestibule. The
chain never places a step behind a boulder the run has not pushed, and
places one there the moment it has.

**Trilby's boss arena moved.** It was clamped into the pocket (tiles
(1,36)-(11,58)); with the boulder back that is ground a run without the
bracelets cannot stand on. The arrival component with the boulder in
place is 332 tiles, and its largest clear block is the field between the
entrance and the reward spot, tiles (19,26)-(26,35), 98% walkable; the
clamp is that box and the boss composes at (360,472), two tiles above the
reward.

**Two sites retired** (`QuickStartSiteRetired`; the rows stay so indexes
hold): Goron Cave's stair room, at the user's word ("this should NOT be a
? room"), and Mount Crenel's entrance (site 82), which had never
dispatched at all - it is the Crenel pool row's own room, and a pool
room runs its region monitor instead of the site loop. Found because the
memory event's seeded pick landed on it once site 17 left the eligible
set: a lesson with no switches.

**Measured and not yet explained** (report section 3b): the ranch cave's
lower door (232,436) is in the south half of Lon Lon in a collision
flood with no boulder in, where the walk prices the cave at boulder 3 or
the key. The flood's first reading, that the south-east lake landing
joined the south half with no boulder, was the probe counting empty
holes as floor; with pits excluded it agrees with the walk.


### Gauntlet waves sized to the chamber (Oct 2026)

The user, right after the spawn audit: "Size the gauntlet waves to the
chamber too. We want to go by enemy density per available square,
scaling with difficulty. At very high difficulties we might have an
enemy every 5 squares, while at lower difficulties it could be every 9
squares or every 16 squares."

`QuickStartSpawnWave` now asks `QuickStartChamberTileCount` for the floor
it has: the placer's own flood (player-seeded when it holds the content
spot, anchor-seeded otherwise), restricted to the owning site's share of
a multi-site room. The wave is that floor divided by
`sQuickStartWaveTilesPerEnemy[enemy difficulty]`, plus one body per wave,
never fewer than two, still capped at the room's twelve. The row:

| enemy difficulty | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tiles per enemy | 16 | 15 | 14 | 12 | 11 | 10 | 9 | 8 | 7 | 7 | 6 | 5 | 5 |

Enemy difficulty is the counter less two, so the shipped counter of 3 is
row 1 and the user's "difficulty 5" is row 3. The old flat 4 + d/2 + 2
per wave survives only for a wave whose seeds find no floor at all.

Measured on the shipped ROM with `spawn_audit.py --diff 3` and `--diff
12` (bodies on the frame they appear; at the top of the curve the count
includes the extra entities a multi-body kind brings, so a capped wave of
12 placements can read 15-18):

| room | at counter 3 | at counter 12 |
|---|---|---|
| South Field rupee cave (15x10) | 4/5/6 | 12-cap every wave |
| Grimblade dojo | 5/6/7 | 12-cap every wave |
| Castor Darknut hall (17x13) | 7/8/9 | 12-cap every wave |
| Minish cave north of Lake Hylia | 6/7/8 | 12-cap, 16 on the third |
| Castor Darknut cave, Grip Ring | 2/3/4 | 7/5/5 (the floor fills) |
| Heart Piece hallway (3 wide) | 2/2/3 | 5/3/3 (the floor fills) |
| Lake Woods ladder landing | 2/2/2 | 3/5/2 |

The Boomerang cave and Trilby Highlands still deal waves 1 and 2 into
the killed chamber with the neighbour's enemies standing (now 3 and 2
bodies a wave at the shipped counter, their chambers being 41 and 27
tiles).

The survive variant draws its top-ups through the same sizing, and so do
the memory room's wrong-answer wave and the seam gauntlet.


### The spawn audit: void corners, multi-site gauntlets, a softer curve, three hearts (Oct 2026)

The user, on the shipped build: "The current difficulty on tmc-3d feels
very high. I would say this should be difficulty 5 in terms of the enemies
spawning"; runs should start with three hearts, "one bottle with a fairy
inside, and one empty bottle"; and "some of the ? rooms have enemies that
are spawning into the very corner of the room, usually the upper-right
corner... affecting the winability of certain ? events like three wave
clear rooms. Do an audit on all of the eligible ? rooms."

**The curve.** `QuickStartEnemyDifficulty()` is the run's counter minus
two, floored at zero, and it is what every enemy roster and head count
reads now: the tier table (`QuickStartPickEnemy` / `PickPursuer`), the
live caps, the region escalation base, the gauntlet, survive, hunt, scav,
stealth, dig, roof, memory and challenge counts, the miniboss coven size.
The counter itself - HUD, drop weights, stake tiers, dark-room and fickle
odds, the increment on a win - is untouched, so a save's number still
means what it did. Measured: a pinned counter of 5 answers enemy
difficulty 3, 3 answers 1, 12 answers 10.

**Three hearts, two bottles.** `maxHealth` 24 at run start; bottle 1
holds a fairy, bottle 2 is empty (the empty one is what keeps the rare
band's bottled rewards drawable). Measured from the save after a boot:
health 24/24, bottles [fairy, empty].

**The audit** is `tools/quickstart/spawn_audit.py`: every SMALL/LARGE/ANY
site without a kinstone gate (100 of the 105), booted through the testbed
with the WAVES event forced and a full kit, stepped one frame at a time so
each enemy is recorded on the frame it appears, then killed wave by wave
for three waves. Each body is checked against the game's own flood from
the player's tile, a second flood from the content spot, the open set, and
the room rectangle's rim. First run: 1,872 bodies, 196 flagged, 24 rooms.
Of those, the Great Fairy rooms deal no site event by design, two Crenel
rooms held the seed's quest giver instead of a wave (other seeds deal
waves), Mount Crenel's count is the region's own ambient waves, three
Minish rooms are rim-flagged walkable water or path tiles, and the
Boomerang cave's "void" is its other four chambers. What was left were
two real defects.

**Defect 1: mixed waves opened the escape hatch per kind.** The placer's
fourth pass drops the reachability rule so a wave never places nobody;
it opens when a CALL placed nothing, and a mixed wave is two or three
calls. In a small chamber the first kind filled the floor, the last kind
found no tile at one-tile separation, and the hatch put it on the open
tiles outside the walls - the top rows of the cave's rectangle, both
upper corners of Grip Ring's, the left rim of the Castor Darknut cave,
both void columns beside the Heart Piece hallway, the ladder corridor in
the Lake Woods cave. Always the third wave, always the overflow kind.
That is the user's corner. Now `QuickStartSpawnEnemiesOnOpenTilesEx`
takes `allowHatch`, and `QuickStartSpawnWave` passes it only while the
wave is still empty: a short third wave in a cramped room, never a body
over the wall. And when the player's seed fails outright (a doorway with
four wall neighbours - the Minish water cave south of Lake Hylia, every
wave) the placer floods from the content spot before it gives up on
reachability at all.

**Defect 2: a gauntlet in a multi-site room counted the whole room.**
`QuickStartCountRoomEnemies` is every enemy of ours anywhere; the Boomerang
cave has five sites in four sealed chambers, Trilby Highlands two, Goron
Cave's main room four. Kill a chamber's first wave and the second never
came while a neighbour's miniboss stood - a wave room the player cannot
finish from inside it. `QuickStartCountSiteEnemies` applies the miniboss
kind's own ownership rule (`QuickStartTileBelongsToSite`, nearest site
wins) to the gauntlet's headcount, the survive top-up and the re-entry
sync, and the wave itself is now placed as its site's so it cannot land
in the chamber next door.

**Defect 3: two gauntlets in one room shared the seam record.** The
seam-gauntlet record (FLAG_BANK_11 43-58, the state that survives
Grimblade's scroll seam) was keyed to the ROOM. Whenever two sites in the
Boomerang cave or Trilby Highlands both rolled the gauntlet - the fixed
testbed seed does exactly that - they read each other's state: A cleared
its wave and wrote "wave 1, not spawned", B dealt wave 1 on top of its
own wave 0, A read B's "spawned" and cleared again. A never got a second
wave. Measured with a pure-Python chamber flood and a chamber-only kill
(no ROM call before the kill - see HANDOFF_ISSUES): on the pre-fix ROM
Trilby Highlands' west chamber never received wave 1 while the east
chamber held 8; on the fixed ROM both rooms deal waves 1 and 2 into the
killed chamber within five frames with the neighbour's five enemies still
standing. The record carries a 7-bit site tag now (bits 124-130, the gap
between the inn chests and the Western Wood brush), and
`QuickStartGauntletIsHere(site)` / `Remember(wave, spawned, site)` take
the site.

**Measured after the fixes** (same audit, same rooms): the Heart Piece
hallway deals 3/3/3 instead of 3/7/9 with the overflow in the void, Grip
Ring 5/5/5, Exit to Mines 4/4/4, the Castor Darknut cave 5/5/5, the Lake
Woods ladder landing 2/2/2 - every body on the player's floor, zero
flagged in those rooms. The full pass on the shipped ROM: 1,898 bodies
over 100 rooms, and the only tiles off the player's floor are the three
multi-site rooms' neighbour chambers and Mount Crenel's ambient region
waves; the rest of what flags is the rim tag on walkable Minish path and
beanstalk tiles, and the five rooms that deal no wave by design.

**Not changed, worth knowing.** The rim flag is advisory: Minish path
rooms genuinely walk their top row. (Wave sizes were still the flat 4 +
difficulty/2 + 2 per wave when this shipped; the entry above this one
sizes them to the chamber.)


### Scenario saves with a full kit; the upgrades that never showed; ammo drops (Oct 2026)

The user: "build me a few scenario files" for every boss, the carry quest
and as many ? room trials as reasonable, every one with "a full kit, full
hearts, all items and powerups"; the bomb bag, quiver and joy butterflies
"have never shown up"; and enemies should drop arrows and bombs "much more
often".

**Kit 2 is everything now.** `QuickStartGrantEverythingKit` walks the tier
table and grants every weapon, key item, skill and butterfly (the charms
and curses stay out - they are status effects), takes the stronger half of
each exclusive pair (bombs, magic boomerang), and sets 40 hearts, a full
wallet with 999 rupees, bag and quiver level 3 with 99 each, and red
potions in two bottles - MAPEXPLORE's ceiling. Measured: a BOSS scenario
booted with kit 2 reports every listed item owned.

**`tools/quickstart/make_sav.py`** builds a complete `.sav` around a
scenario with no save to start from: it boots the ROM once, takes the
game's own freshly started SaveFile and SaveHeader out of EWRAM, writes
the scenario in, and lays the image out as `src/save.c` does (signature,
header, file 0 with 'MCZ3' statuses and CalculateChecksum, the other
slots INIT), stored 8-byte-reversed as mGBA keeps this game's EEPROM.
Twenty-three saves ship as a zip: the three bosses (and a green chuchu in
Trilby), the five quests, every ? room kind at the ranch house's ANY site
including the rare drop, the elite miniboss, both NPC moods, the stripped
gauntlet and both memory rooms, and a plain North Field landing. The
memory rooms needed one more line: a SITE scenario dealing kind 7 now puts
the named site in the named role, so the sprite there answers for the
room it stands in. `scenario.py show` reads every file back with its
checksums verifying; what has NOT been done is loading one in the game,
because the harness's mgba cannot attach a save - the README says to try
`--plain` if the file select comes up empty.

**The missing upgrades.** `ITEM_BOMBBAG`, `ITEM_LARGE_QUIVER` and the three
butterflies sat in the forty-row UNCOMMON tier behind a prerequisite: each
was 1-in-40 of a 30% band, under one draw in a hundred, and only once its
weapon was held. All five are COMMON now (prerequisites kept), fifteen
rows at 60%.

**Ammo.** The QUICKSTART drop block added 650 points of rupees to every
enemy's table and nothing to bombs or arrows, which the vanilla rows weigh
in single digits. Each gets 200 the moment its weapon is held.


### The switch puzzles retired; the two-room blink memory event; mixed waves (Oct 2026)

The user: the switch-puzzle ? rooms were "completely broken" - the cage's
pots could be lifted and thrown, the layouts were awkward, the switches did
not work and no enemies came for a wrong switch - so they are retired
outright and the blink puzzle rebuilt across TWO linked rooms; and the
three-wave room should mix its enemies.

**Retired.** `QS_EVENT_GATE` and all four of its variants (closing gate,
decoy switches, linger plates, blink sequence) are gone from the dispatch
and the kind pickers; the sixteenths they took in the ANY picker went to
the pot lottery, the chest lottery and the NPC, and the LARGE picker's one
share to a gauntlet. The puzzle helpers the new event reuses (the switch
spawner, the inboard clamp, the switch-spot finder, the permutation table)
stay; the cage, timer and plate helpers are dead code pending a sweep.

**The blink memory event (`QS_EVENT_MEMORY`, value 7).** Two sites per
run, a pure function of the run seed over the sites that may host anything
(`QuickStartMemorySite`): a LESSON, where three switches north of a Zelda
sprite light one at a time in a seed-drawn order, forever, and a hit changes
nothing but the click (the room rewrites the flags every frame); and a
RECITAL elsewhere - never the same room - where the sprite asks for the
order back. The right three strikes drop a prize a tile south of the
sprite; a wrong one darkens everything, resets, and deals a real wave.

What the win chain sees: both are ordinary EVENT candidates. The lesson is
DONE the moment its sprite has been talked to (the script's own Call), and
alone among sites keeps its content after DONE so the blink stays
watchable; the recital is a candidate only while the lesson's room is also
in reach, and can be brute-forced regardless (six orders, a wave each), so
a step on it is never a wall. Its DONE is the prize taken. The testbed's
SITE scenario deals it as kind 7 with the role in extra bit 0.

Measured (`tools/quickstart/memory_probe.py`, 9/9): distinct rooms;
three switches and a sprite in each; the lesson blinks in the seed's order
and ignores a strike; the lesson latches DONE and keeps its content on a
second visit; a wrong first strike in the recital spawns enemies and
resets; the right order drops the prize and taking it latches DONE. One
trap for anyone probing it: the three switches are NOT left-to-right in
flag order once the spot finder nudges one past its neighbour - read each
switch's own flag id (entity +0x86).

**Mixed waves.** `QuickStartSpawnWave` draws two roster entries for the
first wave and three for later ones and splits the head count between
them (the first draw keeps the remainder; the fallback ring keeps the
first draw). Independent draws, so a wave can still come up all one kind,
just rarely. Measured in the ranch house's gauntlet: wave 0 {48:2, 63:3},
wave 1 {63:2, 20:1, 88:4}, wave 2 {2:3, 89:6}. The same spawner serves
the survive room's pursuers and the recital's punishment wave.


### The wave recentering is gone; Lake Hylia and Lon Lon host no clear challenge (Oct 2026)

The user: "all the enemies in certain areas (like SHF, NHF) will spawn to
a central location after a fixed amount of time. This feature is left over
from previous builds... We need to remove this feature, if it's safe."
Safe for certain in NHF, SHF, EH, WW and Trilby; Lon Lon Ranch has a pocket
reachable only from Veil Falls and Lake Hylia two separate pockets, and
rather than keep the pull there, "don't allow wave clear challenges in
these regions with isolated pockets, the way we are currently doing for
Crenel Heights."

**Done exactly that.** `QuickStartRescueStuckFinalWave` - ninety seconds
of an uncleared wave, then every survivor to the reward spot - is retired
everywhere, both call sites (the per-region loop and the WAVE carrier's
element gate). `QuickStartRegionAllowsWave` now refuses Lake Hylia and Lon
Lon Ranch alongside Mount Crenel's Base: waves still spawn there as
scenery, but there is no clear reward, no chain WAVE step and no WAVE win
carrier in either. The simulator reads that list from the C and follows.

**What a flood cannot tell you.** Two floods were tried to classify every
region's spawn offsets as reachable or pocketed from the landing - the
ROM's own `QuickStartMarkReachableTiles` and a plain collision flood - and
they agree with each other and disagree with the user: both call 25 of
South Hyrule Field's 48 offsets isolated, in a field that is walkable end
to end. One-way ledges are walls to a flood, so "not 4-connected to the
landing" is not "unreachable", and the measurement was set aside; the
region list above is the user's knowledge, not the tool's. Castle Garden,
Royal Valley, Castor Wilds, the Wind Ruins and Minish Woods keep their
clear challenges with no pull behind them - Royal Valley, Castor Wilds and
both Ruins rooms measured zero offsets outside the landing's component or
a gated zone, Castle Garden and Minish Woods did not measure cleanly, and
none of the five was on the user's safe list. If a wave in one of those
ever will not go to zero, that region joins the refusal list; the cost is
one line.


### The Oct 2026 boss batch: any blade, no freeze, fewer, roomier, one reward, keys everywhere

The user: bosses "often not working and happening too often"; the chuchus
and the Big Octorok "sometimes don't take damage from a regular sword hit,
sometimes they do"; the chuchu "gets stuck and frozen and the player has
to leave the room and come back"; the spawns in South Hyrule Field and
Lon Lon Ranch are cramped; a wave-clear chain step pays two key items;
and key items should come from ? rooms and quests too. Every item measured
with the new testbed (`scenario.py boss ROW FORM`) and a free-roam driver.

**Which sword you held decided whether the boss could be hurt.** The
chuchu's peel handler (`sub_08027AA4`) and the Octorok's weapon hook each
listed contact source 4 ("sword") and 16 ("dash sword"). A sword's contact
source is the ITEM's hurtType: the Smith's Sword is 4, the White Sword 5,
the Four Sword 6, a spin attack 0x18-0x1a by blade, a thrust 0xb/0xc, a
charged swing 8-0xa or 0xd. Measured (`chuchu_contact.py`): a Four Sword
swing sets `contactFlags 0x86` on the body - CONTACT_NOW | 6 - and the peel
counter did not move once in 4000 frames of swinging, while the body's
iframes went to -16 on every swing. The earlier "fix" that opened the dead
phases was measured by forging contacts with source 4, which is why it
passed. Both bosses now take ANY player weapon: every source below 0x40
except 0 and the small gust.

**The freeze is the walk home.** After a peel-and-rearmour the body enters
subAction 10, which slides the family sideways to the exact x it spawned
at (`Helper.unk_0e`) and does nothing else until `x == home`. Deepwood's
floor is flat; a field is not, and the first free-roam run sat in that
state for 3586 frames, then 752 more. Ninety frames of not arriving now
makes wherever it stands the new home (the spare `Helper.unk_0d` counts).

**Fewer bosses.** The wave roll is 5% (was 10); the chain deals at most one
BOSS step, none when the win carrier is already BOSS, and only in every
other run (a per-run coin off the chain hash), so a run owes one boss at
most and the roll is the only extra. Simulated over 3000 strict runs: a
required boss in 55% of runs (the carrier's third plus the coin's
half of the rest), against four runs in five before the coin and up to
several per run before the cap. The simulator mirrors all three rules.

**Roomier spawns.** `QuickStartRegion` grew `bossX/bossY`; the Trilby
special case became a row. Measured from the collision map (scratchpad
`open_space.py`: the largest all-open square inside the arrival component
and outside every gated zone): Lon Lon's reward spot had a clearance of
ZERO tiles, South Field's two. Lon Lon's boss stands at (312, 792) and
South Field's at (488, 408), both clearance three; both compose there
(`boss_spots.py`).

**One reward per chain step.** The chain no longer pays its own key item
on top of the step's content; a WAVE step is the region clear's draw and
nothing more. The next step is still rolled against what the player holds,
so placement is unchanged; what changed is the pace of the kit.

**Keys everywhere.** `QS_CAT_DROP` includes `QS_CAT_KEY`, so ? rooms,
quests, gauntlets, the roof and the fairies can all pay a key item at the
tier the table gives it.

**Measured after, free-roam with the Four Sword only, on the testbed's
BOSS scenario in Castle Garden (`tools/quickstart/boss_fight.py`, which
teleports the player beside the body when stuck so what it measures is the
damage path): the green chuchu's whole family dead at frame 4648 (445
swings), the blue's at 7028 (775), the Big Octorok's at 1963 (256) - no
stall anywhere outside vanilla's ~1300-frame entrance. Before the batch
the same driver logged 1281 swings on the blue chuchu with the peel
counter at 0 and 12000 frames on the Octorok without landing a blow, and
the green chuchu spent 3586 of its frames in the walk-home state.

**Tooling:** `parse_tables.region_pool` learned the two new row fields (the
chain probe and the catalogue both read the pool, and three rows had
vanished from it). `chain_probe.py` runs to progress 4 again - the old
ROM's item-get payout had stopped its forced steps from ever advancing -
but its own Python reach model predates the MINISH model and calls two
Minish-house sites unreachable that the ROM (and sim_validate, 402/402)
place inside reach; listed under known-stale tooling.


### The feature testbed and the carry quest (Oct 2026)

The user: "I need a mode where I can test individual features of our game
in an isolated way... every little thing in our game that could come up",
and "a sprite in one part of the map could instruct the player to go fetch
an item from another map region and carry it back to them". Both built as
designed in `docs/QUICKSTART_CARRY_AND_TESTBED.md`, which now carries the
as-built notes and the usage.

**The testbed.** Eight bytes in the save (`SaveFile.scenario_*`, the old
`filler38`) name a scenario; `QuickStartScenarioRunStart` reads them once
at run start and the four dealers consult them when they roll. Kinds:
SITE (a site deals a named event), BOSS (a row deals a named boss form on
every wave), QUEST (a named quest hosted in a named row - pot, hunt, scav,
stealth, carry), CHAIN (step 0 dealt verbatim), REGION (arrive with waves
banked), FUSER (a spot room wears a named face), ROOM (any room, any
tile). A scenario skips the hub, hands out a kit (none / the test kit /
that plus every traversal item), pins the difficulty, pre-rolls the pit's
drop region to the landing's region and lands the player there.
`tools/quickstart/scenario.py` writes the bytes into a `.sav` (or, for
the harness, into EWRAM on boot) and `list`s the catalogue.
`scenario_probe.py` boots every kind: 15/15, with a no-scenario control
landing in the hub. Kind 0 - every save ever written - changes nothing.

**The carry quest.** A fourth quest giver (Zelda-faced, own region, own
bank-11 bits 156-173) asks for a parcel - one of five vanilla trading
props as a `SHOP_ITEM` - lying on the reward spot of a region next door
(adjacency table, preferring a region the kit can reach, chosen at accept
time). Lifting is vanilla's; the seam is bridged by one save byte: stash
on `transitioningOut`, respawn at the feet on the far side and lift it
again through vanilla's own interaction path (the player forced into the
talk state with the lift queued; the prop's init clears `interactType`,
so the lift waits one frame for it; the queued action is then returned to
normal by hand because no shop textbox will do it). While held, the
prop's pedestal is kept under the player, so a hit, a shrink or a fall
drops it at the feet via `sub_080819B4`'s own put-back. Left behind, it
goes home. Delivery is a proximity test at the giver or the script's
first `Call`, pays a RARE draw at the feet, and counts as the run's side
quest (`QuickStartSideQuestDone`: pot OR carry) for the chain's QUEST
step and carrier. `carry_probe.py` plays it end to end: 9/9.

**Measured.** Borders fire while carrying; a forced drop lands within a
tile; the rebuilt hold takes ~100 frames after a seam; all five parcels
draw; a parcel carried into the hub or a fairy's room goes home instead.
**Not measured:** the `.sav` slot write - the harness's mgba crashes with
any save attached (both `autoload_save` and `load_save`), so the checksum
arithmetic is transcribed from `src/save.c` and awaits a real save. The
in-hub console (design doc sec 2.3) is not built.
`invariant_check.py`: 0 failures once its flag ledger learned that
`GF_CARRY_*` is bank 11 (the first full run reported 18 collisions that
were all that one missing line); sim_validate 402/402.


### The two door keys, run vanilla's way, and the keyed chain step (Oct 2026)

The user: the ranch house's back door was open, its front door locked on a
key, and walking from the back room into the front one left Link "walking
continuously while the player is locked out of any controls"; the graveyard
key opened nothing. Both doors should be locked until their key, the keys
should be rewards that turn up somewhere every run, and finding a key then
clearing what it locks should be an option in the win chain. "Research how
this happens in vanilla so that we can properly emulate it."

**What vanilla does.** The ranch house is one global flag, `INLOCK` ("gave
the key to Talon"): clear, the front door is a script-driven `HOUSE_DOOR_EXT`
(`script_LonLonRanchDoor`, waiting on the flag) and the west room loads two
`HOUSE_DOOR_INT` blockers with timer 1, which `HouseDoorInterior_Action1`
reads as never pushable - one across the doorway to the east room, one
inside the front door; set, the script jiggles the door open and hands it
to the plain walk-up type (`sub_0808692C`), and the blockers are not loaded.
The back door was never locked: the north field is reached THROUGH the
house. The graveyard key is a three-state item - 1 Dampe handed it over, 2
Dampe opened the gate (`script_DampeOuside`: value 2 + `sub_0806BEFC`
retiles it) - and Royal Valley's room init loads the closed gate, its
tiles, and Dampe beside it whenever the value is not 2, plus the Takkuri
theft (crows, key-on-the-tree) unless `HAKA_KEY_LOST`/`HAKA_KEY_FOUND` say
that chapter is over.

**The bug, reproduced.** In through the open back door, west through the
doorway, and the seam scroll walks the player into the west room's blocker
at (184,88): `PLAYER_ROOMTRANSITION` pushing on a door that cannot open from
that side. The earlier fix had stripped `ENT_SCRIPTED` off the front door
when the key was held and never touched the blockers, so even a key-holder
could not cross the house.

**What shipped.**
* `INLOCK` follows the key: `QuickStartRanchHouseMonitor` sets it the frame
  the run holds the Lon Lon Key. In the ranch it then takes every scripted
  door (the front door is type2 3, script-driven with no `ENT_SCRIPTED` bit
  at all) off its script the way `sub_0808692C` does - the script itself
  never gets there, because its jiggle waits four times on a sync flag only
  Talon's cutscene sets. Without the key it hands the back door the same
  script, which holds it shut. A door still in action 0 keeps its own init:
  converting a freshly spawned door straight to action 1 left it invisible
  and unpushable (measured). Inside the house with the flag set the
  blockers are deleted, as a load with the flag set would never have made
  them; `QuickStartFixupRoomFixtures` no longer makes those two pushable,
  so a Minish player through the hole gets the west room and nothing past
  it. Survey: `RANCH_HOUSE_EAST` is `LONLON_KEY` now (was boulder or
  Minish). Measured on the shipped ROM: no key, both doors hold the player
  at y 651; key first or key later, either door enters its room, and the
  interior crosses both ways (west room arrival 104,120 -> east room
  25,90 -> west room 183,90, action 1 throughout).
* The graveyard needed one line of state and no code: the run reset sets
  `HAKA_KEY_LOST` and `HAKA_KEY_FOUND` (and clears `INLOCK`), and vanilla's
  own Dampe - who was standing by the gate all along with his script parked
  on `CheckGlobalFlag HAKA_KEY_LOST` - does the rest. Measured: talk to him
  holding the key (value 1), value 2, the gate tiles change and the player
  walks through (local y 400 -> 263). The gated zone behind the gate now
  opens at value 2, not at "held". A ZELDA-faced gatekeeper of our own was
  built first and found standing on top of him; it went. One trap on the way:
  the first draft of the run-reset lines was anchored after
  `SetGlobalFlag(KAKERA_COMPLETE)`, which exists only in the
  `#elif defined(MAPEXPLORE)` branch of `GameTask_Transition` - a
  frame-by-frame trace of the flag bits is what found it.
* **The keyed chain pair** (`QuickStartChainRollKeyedPair`): one roll in six
  while a step is left for the far side of the lock deals an ITEM step for
  one of the two keys and, in the same roll, an EVENT step at a content
  site that key seals (`sQuickStartRoomOwners.sealedBy`: the ranch house's
  two rooms, the graveyard's two), priced against the reach mask WITH the
  key - the one time a sealed site can be dealt before the run holds its
  key. The ITEM kind was the chain's dead branch (0 of 500,000 rolls); it
  is honest now because while the step is current `QuickStartDrawItem` pays
  that key out of the very next reward drawn in one of its own regions
  (`sQuickStartKeyRegions` - a ? room, a clear, a quest, a fairy), and the
  pair is only dealt when those regions overlap what the run can reach.
  Ezlo's line for the step names the key and the regions (strings 195-196,
  compass or not). `QuickStartChainRollStep` returns how many steps it dealt
  and the monitor rolls only what is new. `sim.py` mirrors it (`SEALED`,
  `CHAIN_KEYS`); 10,000 runs put a keyed pair in 39% of runs, 96% of them
  the ranch key - the graveyard pair wants Royal Valley reachable at roll
  time, which it rarely is. Measured on the ROM: 8 of 24 seeds deal
  `ITEM(55) -> EVENT(site 26/27)` with `chain_rolled` 2, and with the pair
  current the draw returns the key in North Hyrule Field (mask 0x2, allowed)
  and the normal item in Castle Garden (allowed 0).

Harness notes from the way there, for `docs/HANDOFF_ISSUES.md`: a warp onto
a solid tile leaves the player unable to move for the rest of the run; the
Castle Garden -> Royal Valley warp does not land (Trilby -> Royal Valley
does); vanilla Dampe only registers as a talk target after he has been off
screen once, so a warp beside him never gets an answer.

### The shoe merchant's fusions, and Mount Crenel populated (Oct 2026)

Two more from the user, the morning after the five.

**Rem could not fuse.** "The player can speak to the sprite, which causes it
to play its default vanilla dialogue, and then the player is frozen in
place." Rem is one of the seven fuser faces, and his NPC handler is the one
whose type-0 init does more than the others': `sub_0806A3D8` (src/npc/rem.c)
calls `StartCutscene(super, &script_Rem)` unconditionally, over the
`script_QuickStartFuser` the spawner had just given him, and `script_Rem`'s
first line registers him as a TALK target. The other six faces init through
`InitScriptForNPC`, which leaves the script pointer alone - which is why
they were fine and he was not. Measured in Trilby with the default run seed
(whose face there is Rem): seven Rem fusers, all `INTERACTION_TALK` with
kinstone 0, none `FUSE`. The fix is a question the handler can ask:
`QuickStartNpcIsOurs(Entity*)` answers from the interaction table, where
every NPC the mode places is registered with game.c's own static hitbox and
no vanilla NPC can be. Rem's init parks ours in action 5 (`nullsub_503`)
and returns; the type-0 update loop still runs `ExecuteScriptForEntity`
every frame, which is all the fuser script needs. After: the same seven
stand in action 5, five of them `FUSE` and two `TALK` with kinstone 0 - the
fickle roll from the batch before, not Rem's script. The function is there
for the next face whose handler does the same thing.

**Crenel's enemies were confined to the ledge.** By design, as the earlier
entry "Where enemies spawn ... the Mount Crenel problem" records: its ten
spots covered the 69-tile arrival component only, because a body on a
component the player cannot reach is a region that can never be cleared.
That premise expired when the mountain's clear rewards, boss and WAVE steps
were all withdrawn (`QuickStartRegionAllowsWave`/`AllowsBoss`); nothing on
Crenel counts the room to zero any more, and the user asked twice. So the
table now covers every land component the room has - the ledge's ten, 14 on
the mountain proper (402 tiles), 7 on the middle shelf (244), one each in
the two pockets the cave network lands in (47, 29): 33 spots, 92% of 777
land tiles within 96px of one, sampled the same way as Trilby's
(`spawn_spread.py`'s sampler run over the union of components). Room squares
go 52 -> 400, half the land, Trilby's ratio. Measured from the Trilby
arrival at d3: 22 enemies, 7 on the ledge, 12 on the mountain, 2 on the
shelf, 1 in a pocket, none on a solid tile. The known consequence is in the
table's comment: a wave with survivors out of reach never reads as cleared,
so a visit deals one wave; the next comes with the next entry. The "two
answers" measurement that was left open (52 vs 198 tiles) is moot - the
flood is over the whole room now.

### Five reported bugs, measured and fixed (Oct 2026)

The user's list, in their order, with what the emulator said before and
after. Every one of these was reproduced before it was touched (doctrine 8),
and two of them turned out to be something other than what the report
assumed.

**1. The starting skill: no dialogue, and the Zelda sprite vanishes.** Two
bugs under one report. The dialogue: a skill taken off the hub floor runs
vanilla's own item-get pair (`CreateItemEntity`'s `LINK_ANIMATION` +
`LINK_HOLDING_ITEM`), which reaches its textbox about ten frames after the
pick - and phase 5 ended with a `RELOAD_ALL` three frames after the pick,
which recycled the pair before it spoke. Measured both ways: with the reload,
`gMessage` never opens and the player's action never leaves `PLAYER_NORMAL`;
without it, "You learned the secret Spin Attack fighting technique!" prints
and closes on A. The reload was the combat room's clean slate and had no job
left, so it is gone. (An explicit `InitItemGetSequence` was tried first and
produced the line twice - the vanilla pair was never broken, only killed.)
The sprite: the "Choose one of these items!" sign is a ZELDA NPC that
`QuickStartDeleteGroundItemsAndSigns` tore down with every row, and only the
phases that spawned a next row put it back - so it vanished after the FIRST
pick, not the third; the user noticed it at the third. It is respawned by
every phase now, and after the last pick it stays with a goodbye line
(`script_QuickStartChosen`, custom string 194). Found along the way:
`QuickStartItemGetCutsceneRunning` has never once returned TRUE - both halves
of the pair are aux player entities, invisible to a `gEntities` scan - so
every phase has advanced two frames after its pick since the hub was built.
Left as it is, documented at the function: the rounds are proven with it
answering FALSE.

**2. Walk out of a wave room and back in, three times, and the reward
drops.** Reproduced exactly (`scratchpad/wave_reentry.py`: enter, warp out
to Castle Garden, re-enter - wave 0, 1, 2, reward, no kills). The seam-
gauntlet record (`GF_SEAM_GAUNTLET_*`, FLAG_BANK_11) survives the room on
purpose, because a seam scroll wipes the room flags mid-fight; but a door is
not a seam. Leaving through one deletes the wave, and the next visit found a
live record whose wave had "no enemies left" - so it cleared, advanced and
dealt the next one. The tell is the enemies: across a seam they persist
(`ENT_PERSIST`; the leash hauls them back), so a record - or a survive clock
- with NONE of ours alive on its first frame in the room is a fight that was
walked out on. `QuickStartSetupWaveRoomContent` reconciles once per visit
(`QUICKSTART_WAVE_ROOM_SYNCED_FLAG`, flagBase+7, the window's last bit):
forget the record, clear `GF_SURVIVE_LIVE` and the clock. After: four
re-entries, wave 0 every time, no item. The survive variant was caught in
the same measurement (every other re-entry rolled it) and resets the same
way.

**3. Tingle's fusion: too many boxes.** Tingle's, then Ezlo's, then the
container's. Ezlo's (`CreateEzloHint` of custom string 203) is cut from
`QuickStartTinglePayout`; the string stays in the table unreferenced.

**4. A chain step's reward can be lost.** The step completed wherever the
last enemy died, Ezlo's hint for the NEXT step played, the item dropped at
the player's feet, and a player who had already walked off left a KEY item
on a floor the room load wiped - with the next step already priced against
owning it. The user's two options were "force it on the player or make it
persistent"; forced is what shipped, and it is vanilla's own hand-over:
`QuickStartChainMonitor` now runs `InitItemGetSequence` (the routine every
swordsman's `GivePlayerItem` runs) - Link holds it up, the item-get line
plays, `GiveItem` lands it, nothing touches the floor. Direct-grant
equipment (swords, keys) keeps its direct grant. Both the payout and
`QuickStartChainHintOnce` wait on one test, `QuickStartPlayerCanBeHandedItem`
(normal action, not busy, not swimming, no queued action, no textbox, no door
firing), which is what puts the hint AFTER the item instead of before.
Measured in Castle Garden: the sequence from our frame context gives the
pose, the text, the item (Bow 0 -> 1) and the player back in 219 frames. One
caveat from the measurement: fired while Ezlo was mid-sentence it did
nothing and left the player stuck - exactly the window the guard refuses.

**5. The Crenel Base boss, squeezed in by the entrance.** Removed, not moved,
and the user leaned that way: the region's arrival component is the 52-tile
ledge, the reward spot the boss spawns at is ten tiles along it, and every
larger space on the mountain is behind the bombable wall or the climb.
`QuickStartRegionAllowsBoss` says no for `ROOM_MT_CRENEL_ENTRANCE`, which the
BOSS carrier, the chain's BOSS step and the wave loop's 10% roll all already
consult - the same way the mountain's wave rewards were withdrawn earlier.
`boss_arena.py` still lists the room as a candidate; it is a parity tool,
not an allowlist.

### Vanilla mechanics re-purposed, and the maze doors walked (Oct 2026)

The user's go-ahead on `docs/QUICKSTART_GUIDE_FINDINGS.md` §4 (everything
but the four shops and Simon's gauntlet) and on the Royal Valley maze
proposal, plus two corrections of theirs: the leaves to Minish Village need
Minish form and nothing else (confirmed in play), and a drained Castle Garden
fountain opens TWO entrances - one for full-size Link and one only a Minish
Link fits through. The survey rows carry both terms now.

Reading the ROM before writing anything: five of the eleven mechanics were
already live (the golden trio in the Elites tier, the three Joy Butterflies as
STAT rows, the thieving crows, cross-region fuser scatter, the item-reactive
enemies) and the Ocarina-as-entrance rule was already the wind-crest
treatment. What shipped new, with its measurement:

* **The maze costs knowledge, not kit.** The route was already a per-run
  function of the seed and the signs already read it out, so the Lantern was
  never the gate. Six rows lost `LANTERN + MAZE` (the valley north of the
  maze and Dampe's house are FREE; the graveyard side costs the key alone;
  the crypt the key and the Bracelets), the gated-zone row asks for the key
  alone, and `QuickStartMazeMonitor` has Ezlo speak each pass's direction
  (custom strings 190-192) to a player with no Lantern. The doors were walked
  in the shipped ROM, since a comment in the zone table claimed containment
  cancelled them: the south door at (120,808) goes in, the maze's south border
  comes out. (The first walk stood the player in the trees at (120,700) and
  went nowhere; the collision dump found the path, which is what a failed
  control is for.) The comment was wrong and is corrected.
* **Fickle fusers, and shared offers.** `QuickStartSpawnRegionFusers` rolls
  each room's second and later fusers against 4% per difficulty point from
  difficulty 2 (0% at 1, 48% at 12 - `QuickStartFuserFickleChance`); a
  fickle one is a talk-only NPC with vanilla's "not in the mood" shrug
  (string 189). The room's first fuser always fuses, so no room goes dark.
  The offers are also permuted per room per run (a keyed Fisher-Yates over
  the room's unfused ids), so the same spot pays different fusions across
  runs - vanilla's shared-fusion shape without its pool bookkeeping.
  Measured with `callrom`: the roll lands 13.2% at d3 and 44.0% at d12 over
  400 draws each; across all 18 regions the ZELDA-faced fuser census goes
  36 fuse / 12 talk at d3 to 30 / 18 at d12. (The first census, filtered on
  the ZELDA id, found nothing - fusers wear cast faces. The interaction
  table's candidate type is the honest reading: 2 fuses, 1 talks.)
* **Dark wave rooms.** 5% per difficulty point (15% at d3, 60% at d12),
  rolled once per visit with the room's variant and applied every settled
  frame (`QuickStartDarkRoomRoll`/`Apply`, room flags 48/49). The engine's
  own darkness: `sub_0805BB00(0x80, 1)`, the Lantern widens the circle, the
  room loads light again. Measured: mean screen brightness 148.5 -> 86.0 on
  apply, unchanged on a control call with the flag clear, idempotent on a
  second call. (The first measurement showed no change at all and was the
  harness - `callrom.call` clobbers the game context; `call_keep` is the one
  that lets frames run afterwards.)
* **The Great Fairies' honesty tests.** The Minish Woods and Crenel fairy
  rooms keep their vanilla fairy and orchestrator (site dispatch skips them),
  the vanilla scripts ask their questions, and the reward branch under
  `QUICKSTART` is ours: a RARE draw at the player's feet
  (`QuickStartFairyHonestyReward`), her thanks (string 193), the vanilla
  fade-out, and the site's DONE bit. Their `IZUMI_*` flags are cleared at run
  start. **The measurement that mattered:** the entity scan found both rooms
  holding the fairy and NO orchestrator - `cutsceneOrchestrator.c` deletes
  every orchestrator under `QUICKSTART`, a Castor Darknut-era sweep. It now
  excepts these two rooms (the graveyard keeps its Fountain of Sacrifice).
  After: both rooms hold both objects, and the payout function drops an item
  when called in the Crenel room. Not yet watched end to end in play; on the
  handoff list.

### The vanilla walkthrough, read against the survey

The user uploaded Banjo2553's 100% walkthrough of the vanilla game (8,730
lines) and asked four things of it: supplement the reachability survey, map
Veil Falls / Hyrule Castle / every dungeon from the guide alone, list the
vanilla mechanics worth re-purposing, and assess whether vanilla's quests can
be ported into the run. The long answer is **`docs/QUICKSTART_GUIDE_FINDINGS.md`**;
this entry records what changed in the build and the two things learned
about method.

**Seven survey rows changed, and every one of them sat on a row the survey
had already marked uncertain or derived.** That was the rule for touching the
walked data with a secondary source: the guide could tie-break a doubt the
survey had recorded, never overturn a measurement, and each change had to be
confirmed in the ROM's own data first.

* **The leaves to Minish Village are free.** The MW block carried the
  Flippers on fourteen rows as "not sure if they're gated by a story flag".
  The guide rides them to the village before the first dungeon with no items;
  `MINISH_PATHS/ToMinishVillage` authors the `LILYPAD_SMALL` objects
  unconditionally and `lilypadSmall.c` tests only `PL_MINISH`. Fourteen rows
  and Minish Village's own room requirement lost the Flippers; since the
  woods have open stumps, `gen_reach` prices the whole village route FREE now.
  The largest single reach change since the MINISH model. **Wants one walk in
  the shipped ROM** - shrink at the MW stump, ride to the village without the
  Flippers - because a wrong answer here strands a chain step.
* **The Minish Woods scrub tree was FREE on a gated door.** The flood that
  priced it reached the door; the door is opened by Fusion #13 and the mode
  clears every fusion bit at boot. Now `FUSION`. The dangerous direction, and
  the kind of error a collision flood cannot see (doctrine 7 again).
* **Castle Garden's fountains are drained by fusions, not entered through
  Minish holes** - world events `KINSTONE_18`/`_35` "remove water" at the two
  doors, both fusers live in CG. Grimblade's dojo (site 16, "never
  reachable") and the castle-cellar ladder were missing outright; both are
  bushes and a sword. The Great Fairy caves in Royal Valley and on Crenel
  Wall - content sites - had no rows; `BOMBS` and `GRIP + BOMBS`.
* The Great Fairy tree in Minish Woods lost a `FUSION` term the survey only
  "believed" was there; no world event lands on that door.

`reach.h` moved by 41 lines, all accounted for. `world_reach.py --check` and
`gen_reach.py --check` are clean; `sim_validate.py` and `invariant_check.py`
were run against the rebuilt difficulty-3 ROM (results recorded in the commit
that follows this entry).

**Seven more corrections are PROPOSED and not applied**, each with the walk
that would settle it (findings doc §1.2). The one worth saying here: **the
Royal Valley maze is a fixed six-move path** (up, left, left, up, right, up)
and the lantern only reads the signs that say so. `MAZE` is knowledge, not
kit. Retiring the token and having Ezlo speak the path is the cheapest change
available against "Royal Valley is dead content".

**The non-ring areas are mapped in `tools/quickstart/guide_reach.py`** - 11
areas, 231 rows, same vocabulary as the survey plus `KEYS(n)`, `BIG_KEY` and
`CLONES(n)`, validated against `roomid.h` (0 naming problems), with a
room-rectangle adjacency reader because dungeon rooms adjoin by door tiles
and have no transition rows. It feeds nothing; it is the map for the day Veil
Falls or a dungeon is opened. Its `--summary` is the finding: **every dungeon
from the third on is built on the sword-level clone**, which this mode cannot
pay - Palace of Winds 97% clone-gated, Dark Hyrule Castle 70%, the Crypt 57%,
the Temple 55%, the Fortress 30%; Deepwood Shrine and the Cave of Flames 0%.
Only the first two dungeons could ever be run end to end with this mode's
items.

**Quest porting: yes, as a fifth sibling of the four quests that already
ship, not as a new system.** The findings doc §6 has the full table -
eleven vanilla quests port cleanly (the courier family is seven of them),
six need geometry surgery, the rest are Hyrule Town or warps. Two
incompatibilities found by reading rather than guessing: the mode has
already spent `ITEM_QST_DOGFOOD`, `_MUSHROOM`, `_BOOK1-3`, `_TINGLE_TROPHY`,
`_CARLOV_MEDAL` and `_BROKEN_SWORD` as charms and curses, so a courier
cannot carry them; and `QuickStartIsOurNpc` deletes any face that is not
ZELDA or the room's fuser, which is every vanilla quest NPC. Sheet costs
were measured by grepping `LoadExtraSpriteData`: Smith, Percy, Talon,
Melari, Syrup and the Hurdy-Gurdy Man are two-sheet faces; Potho, Gregal,
the Moblin Lady, Dampe, Stockwell, Rem, Anju and the rest are one.

**Method, two notes.** First: the vanilla guide is a *third* source on the
world, after the walked survey and the ROM's data, and it is good at a thing
neither of the others is - it says what the player was *carrying* when a
place was reached, which is the price. Second: it could only be trusted
where it could be checked. Every row it changed was confirmed against a
world-event table, an entity list or an object's source before the survey
moved, and the seven rows it could not be checked on are proposals.

### Trilby's boss arena was the wrong pocket

The user: "the bosses are blocked from going all the way down to this part
of the room", of the southwest corner.

They were describing `QuickStartTrilbyQuirkHook`'s clamp, and it is the SAME
naming mix-up the enemy spawn table had. The box was x 32-160, y 576-704 -
tiles (2,36) to (10,44) - and every comment around it calls that "the
enclosed southwest pocket". Measured, it is the MID-WEST pocket. The room's
actual southwest corner is tiles (1,49) to (13,58), a separate body of land
below it, and the clamp was teleporting the boss back out of it every frame.

**The new box is tiles (1,36) to (11,58)**, chosen by measuring four
candidates against the room's own collision rather than by drawing a bigger
rectangle:

    current    x 2-10  y 36-44   78% walkable
    extended A x 1-13  y 36-58   71%
    extended B x 1-11  y 36-58   79%   <- chosen
    extended C x 1-10  y 36-52   88%, but stops short of rows 53-58

B is three times the area at the same density as the old box. The two halves
join along the west edge, which is continuously open from row 36 to row 58,
so the boss walks between them instead of being teleported.

**The clamp now lands on open ground.** Neither box is a clean rectangle -
the OLD one already contained 18 non-walkable tiles and 10 bad boundary
tiles, so it could park a boss inside rock, and tripling the area would only
have made that more likely. After clamping, the hook snaps to the nearest
open tile (`QuickStartFindOpenTileNear`, radius 3) and leaves the boss alone
if nothing is open nearby. That fixes a pre-existing hazard, not just the
one this change would have introduced.

**What is NOT verified, stated plainly.** Three behavioural probes were
written and all three are discarded under the usual rule, because each one
failed identically on its own control:

* borrowing a live enemy and rewriting its id to CHUCHU_BOSS - the entity
  does not survive being re-identified;
* spawning one through `QuickStartCreateWaveBoss` with `call_keep` - same;
* `boss_region.py`, the purpose-built vetting tool, reports "engaged NEVER"
  for Trilby. Rebuilding at the PREVIOUS commit and re-running gives the
  identical line, so that is the harness or a pre-existing condition and not
  a regression from this change. It does report the family composing with
  five pieces in both builds, so the boss still spawns.

So this batch has a measured arena and no in-play confirmation that the boss
now walks into the southwest. The arithmetic and the collision are checked;
the behaviour is for the user to see. `boss_region.py`'s lost engagement
detection is worth its own look - its docstring warns that an open textbox
freezes the boss's stage machine, which is exactly the kind of thing that
drifts.

### The MINISH model, encoded: 58 dead rooms become 8

The first pass at this measured the wrong thing twice and came back asking
the user to confirm a contradiction. They said "Try again." They were right
to: the contradiction was mine, not theirs, and the third measurement
reproduces all four of their own observations independently.

**What the first two passes got wrong.**

* Pass one looked for portal OBJECTS - `JAR_PORTAL`, `MINISH_PORTAL_STONE`,
  `TREE_HIDING_PORTAL` - and concluded the whole ring has five transform
  points, all boots-gated. That contradicted the user on Lon Lon and Eastern
  Hills South.
* Pass two widened to every portal-ish id in `object.inc` and "found" Lon Lon
  a free `MINISH_SIZED_ENTRANCE`. Reading `minishSizedEntrance.c` killed
  that: it tests `gPlayerState.flags & PL_MINISH` before it will fire, so it
  is a Minish-only DOORWAY. Somewhere to go once small is not a way to get
  small.
* The transform point is **not an object at all**. It is
  `MINISH_PORTAL_MANAGER`, manager subtype 3
  (`src/manager/minishPortalManager.c`), which sets `gArea.portal_mode` when
  the player stands in its proximity box. Its `type` field is the `PT_*`
  kind. Both earlier scans read only `object` lines, so they could not have
  seen one.

**The rule, now that the mechanism is right.** A region can shrink if it has
a portal manager with no `TREE_HIDING_PORTAL` sitting on top of it; if every
manager has a tree on it, the price is the Pegasus Boots, because
`treeHidingPortal.c` only opens on `PLAYER_BOUNCE` - a boots dash. Measured
per region by `tools/quickstart/minish_portals.py`:

    FREE   LLR, TRIL, EH, WW, CW, WR, MW, LH, CREN
    BOOTS  CG, NHF, SHF
    NONE   RV

All four of the user's statements check out against that table without being
fitted to it: Lon Lon free (two bare stumps, at (344,544) and (280,48)),
Eastern Hills free through its South third at (72,128), and North Hyrule
Field and Castle Garden both tree-hidden.

**How it is encoded.** `world_reach.MINISH_PORTAL` prices the shrink per ring
region and `gen_reach.expand_minish` substitutes it wherever a survey row
asked for `minish_cap`: a free region drops the token, a boots region turns
it into `boots`, and a region with no portal keeps the untestable bit so its
rows stay shut. Conservative in the one direction that matters - Royal
Valley is not opened on a guess.

**Measured over 50,000 simulated runs**, and the reach model still agrees
with the shipped ROM 402 of 402:

    rooms never reachable      58 of 159  ->   8 of 159
    ? room sites never reached 48 of 105  ->  18 of 105
    reachable rooms, strict    median 38  ->  median 55
    reachable rooms, rewards   median 66  ->  median 72

The untestable `MINISH` bit is now referenced by exactly one line in
reach.h - its own `#define`. Every destination row has been expanded to real
items.

**One live probe is discarded rather than reported as evidence.** A test that
warped the player onto each stump and read `gArea.portal_mode` returned zero
everywhere, including in the negative control, so by the usual rule it says
nothing about the mechanism - wrong struct offsets, most likely. The static
entity-list read stands on its own, and it is corroborated by four
independent observations from someone who has played the rooms.

### The MINISH model, step one: where you can actually shrink

The user answered the open question from the simulation report - yes, MINISH
should be modelled - and described the shape: "In order to reach a Minish
room ... 1) the player must have the Minish cap ... 2) there must be a tree
stump/stone/pot nearby for the player to transform into a Minish ... There
are other regions/rooms, though, where the tree stump/stone/portal is
initially hidden. Sometimes they require another item to reveal ... These
stumps are hidden underneath specials trees that the player must ram with the
Pegasus boots."

**Requirement 1 is free and requirement 2 is the whole gate.** Being Minish
is `PL_MINISH`, a player STATE, not an inventory item - there is no Minish
Cap in `item.h` to test. So what the reach model has been calling `minish_cap`
is really "can this player reach a transform point from here".

**The game ships the distinction as three object types**, so the price is
readable rather than a judgement call: `MINISH_PORTAL_STONE` (116) and
`JAR_PORTAL` (56) stand in the open; `TREE_HIDING_PORTAL` (156) is hidden
until rammed. `treeHidingPortal.c` confirms the ram: its trigger tests
`gPlayerEntity.base.action == PLAYER_BOUNCE`, which is a Pegasus Boots dash,
and `TreeHidingPortal_Init` deletes the tree outright once its flag is set.

`tools/quickstart/minish_portals.py` reads them out of
`data/map/entity_headers.s`, and an emulator scan of the live entity list in
all eighteen region rooms agrees with it exactly.

**What the ring actually has.** Five transform points, every one of them a
tree, every one of them unrevealed at boot (action 0):

    CASTLE_GARDEN_MAIN, HYRULE_FIELD_SOUTH_HYRULE_FIELD,
    HYRULE_FIELD_LON_LON_RANCH, HYRULE_FIELD_NORTH_HYRULE_FIELD,
    LAKE_HYLIA_MAIN

The other thirteen region rooms have none - including Castor Wilds, which
has SEVEN Minish holes and no way to become Minish in the room, and Minish
Woods, which has four.

**Widening the scan to every room in the game is what makes sense of that.**
42 rooms carry a transform point and 37 are free - but the free ones are
`JAR_PORTAL`s inside houses (House Interiors 1-4, Hyrule Town) and
`MINISH_PORTAL_STONE`s in late dungeons (Fortress of Winds, Palace of Winds,
Vaati 3). The overworld's only transform points are those five trees.

**Which gives the model its real shape**, and it is nicer than the flat token
it replaces: a Minish destination costs *the cheapest way to reach any
transform point that connects to it*. The survey already prices reaching
every room, so a jar portal inside the farm house costs whatever the farm
house costs - `[[BOMBS]]` from Eastern Hills North, per that block's own row.
The token stops being a magic bit and becomes ordinary composition.

**Two things the measurement contradicts, and they are recorded rather than
resolved.** The user named Lon Lon Ranch's stump as one "given freely", and
said "the player can reach the Minish room in Eastern Hills South with ONLY
the Minish cap". Measured, Lon Lon's portal is a TREE_HIDING_PORTAL at
(312,352) - boots - and Eastern Hills South has no transform point at all in
any of its rooms. The likely reconciliation is the house jar portals (the
ranch house and the farm house both have one), which would make the access
free-once-inside but priced at whatever the door costs. Confirmed before
encoding, because a wrong price here makes rooms look reachable that are
not - the failure direction the whole conservative-token policy exists to
avoid.

### Mount Crenel keeps its waves and loses its wave rewards

The decision on the previous entry's open question. The user: "disable wave
clear rewards for Mount Crenel entirely. Items should not drop when the
player kills all enemies, and a WAVE CLEAR for any of the Crenel sites
should never be a win requirement."

`QuickStartRegionAllowsWave` is the twin of `QuickStartRegionAllowsBoss`, and
three places now ask it:

* `QuickStartSpawnRegionRewardOnce` pays no clear reward there. The guard
  sits AFTER the element branch on purpose - the Earth Element may still be
  placed in Mount Crenel under a BOSS or QUEST carrier, and neither of those
  depends on emptying the room.
* `QuickStartChainWaveOk` keeps WAVE requirements off it, the same shape as
  the boss allowlist and for the same reason: a requirement a region cannot
  host is a step that can never be finished.
* `QuickStartRollElementRegionOnce` will not put a WAVE-carrier element
  there. That needed a second pre-check as well: the existing comment called
  a wave "the classic fallback, which every room hosts by construction", and
  that stopped being true the moment one room stopped hosting one. Without
  it the element loop could spin forever on a distance-2 mask whose only
  member is the mountain.

Waves still SPAWN on Crenel. The mountain is not meant to be empty and
fighting in it is fine; what is withdrawn is everything that depends on
counting the room to zero.

**Measured in the ROM, with controls.** Forcing a clear in each region and
reading `gSave.reward_drop_x/y` - which only `QuickStartSpawnRegionRewardItem`
writes: Mount Crenel stays (0,0) after a clear, Trilby pays at (360,360),
Lake Hylia at (40,440). The controls are the point: a probe that reports "no
payout" everywhere proves nothing.

Simulated over 4,000 runs with `sim.py` taught the same rule: **0** WAVE
steps placed in Mount Crenel out of 9,956, and **0** WAVE-carrier elements
there, while BOSS (239) and QUEST (115) carriers still use it.

### Where enemies spawn: Trilby, Lake Hylia, and the Mount Crenel problem

Three user reports about spawn coverage, two fixed and one that turns out to
be a design decision rather than a bug.

`tools/quickstart/spawn_spread.py` is the tool: flood the room's collision
from the tile the player actually arrives at, farthest-point sample the LAND
in that component, and report coverage before and after. `--map` prints an
ASCII coverage map with tile indices, which is what located the bare ground
in seconds instead of by eye.

**Land, not "walkable".** Lake Hylia's water is walkable COLLISION, so a
flood alone happily proposes the middle of the lake. Its arrival component
is 1586 tiles and only 617 are land. The act tile is what tells them apart
(`mapActTileToSurfaceType.c`), and the proposer rejects pit, slope, ice,
swamp and both water tiles. Castor Wilds' swamp is the same trap in the
other direction, already known from the drop-site work.

* **Trilby Highlands**: 28 spots covering 66% of its 923 land tiles. The
  bare block was tiles (1,48)-(13,58) - the southwest corner the user named.
  Worth noting the existing rows labelled "the southwest pocket" are a
  DIFFERENT pocket up at rows 35-43, which is why the area read as served.
  48 spots now, **100%**.
* **Lake Hylia**: 16 spots, all inside x 24-296 y 104-456 of a 48x60 room,
  covering 35% of the land. 39 spots now, **93%**. The proposer runs out of
  legal candidates before 48 - that is the lake, not a bug.
* **Eastern Hills North boss spot**: moved from (264,264) to **(128,272)**.
  Measured rather than eyeballed: the largest square of clear, non-water,
  in-component tiles in the room is TEN tiles on a side, spanning x 3-12 by
  y 12-21, and (128,272) is its centre. The old spot was tile (16,16) inside
  a six-tile block on the far side of the dividing wall - and not the field
  the farmhouse looks out on, whose door the survey puts at y 136, directly
  above the new square.

**Mount Crenel cannot be expanded the same way, and the reason is worth
recording.** Its arrival component is **69 tiles of the room's 831**. The
other components - 402, 244, 47 and 29 tiles - are the mountain proper, and
the current ten spots already cover 100% of the strip the player arrives in.

The room holds 21 climb-wall act tiles and none of them bridges two
components. What DOES reach the mountain is the cave network: twelve
transitions land inside this room at scattered coordinates - (312,328) from
CRENEL_CAVES_MUSHROOM_KEESE, (408,232) from HELMASAUR_HALLWAY, (184,424)
from BOMB_BUSINESS_SCRUB, (728,408) from LADDER_TO_SPRING_WATER, and so on.
So a player reaches those components by LEAVING THE ROOM and coming back out
somewhere else, and most of those caves are priced at bombs or the Grip Ring.

That matters because `QuickStartRegionWaveCleared` returns FALSE while ANY
enemy is in the room. One enemy dealt onto the mountain is a region that can
never be cleared for a player without the cave's key - which blocks the
chain step, the region reward, and possibly the run. So the spots were NOT
expanded, and the decision goes to the user: gate the extra spots on the kit
that opens the matching cave, or scope the wave-clear test to the player's
own component. Either is a real mechanic change, not a table edit.

**GFX cost checked.** Spreading spawns across more of a room loads more
sheets. Trilby falls from 15 free slots to 3 and Lake Hylia from 20 to 11;
every region room is still above `QUICKSTART_GFX_HARD_FLOOR`, and the
GFX-aware enemy ceiling from the previous batch is what keeps it that way.

### Lon Lon's two slots, bought properly

The face batch left Lon Lon Ranch one slot under the GFX floor, and the
choice was to live with it or find out where the room's slots actually go.
The user picked finding out. It was the right call: the answer was not the
faces at all.

**Dumping all 44 slots settled the question in one run.** `GfxSlot` carries
`slotCount` and `referenceCount` (include/vram.h), so a dump attributes
every slot to its owner:

* 4 slots pinned by the system (referenceCount 128).
* 8 in status 3, `GFX_SLOT_FOLLOWER` - and these are NOT free, they are the
  tails of multi-slot sheets. Slot 5 has `slotCount` 4 and owns 6, 7 and 8;
  slot 13 has 3 and owns 14 and 15. The accounting is honest and
  `QuickStartReclaimableGfxSlots` is right to exclude them.
* ~10 for the room's own content.
* 2 for the fuser face, shared by all eight fusers (referenceCount 8).
* **19 for 19 enemies, one slot each.**

That last line is the finding. Enemies arrive through `LoadSwapGFX`, not a
shared sheet, so nineteen enemies of a SINGLE kind held nineteen of the
forty-four slots. The per-room `sQuickStartRegionSheetBudgets` lever does not
bind here at all, because it limits distinct KINDS and the cost is per
ENTITY.

**So the ceiling was wrong, not the cast.** `QuickStartRoomEnemyCeiling` was
`14 + roomSquares / 50`, capped at 28. Lon Lon is a big room, so its area
earned it 28; its sprite table can afford about 21 once the room's content
and one face are paid for. The wave took 23 and left 1.

The ceiling now also asks what the table can still spend - what the wave
already holds, plus what is reclaimable, less the hard floor and the sheets
a face still has to buy - with a floor of `QUICKSTART_ENEMY_CEILING_MIN` so a
wave can never be starved into never clearing.

Measured after: Lon Lon goes from 0 free slots to **4**, double the floor,
and its wave peaks at 19 enemies instead of 23. Every other region room is
unchanged and in double digits; the new term only binds where the table is
actually tight. That is the whole point of pricing against the resource
instead of against room area.

### The GFX bill for faces that actually draw

The face batch above broke `invariant_check.py`'s GFX floor in two rooms, and
chasing it down was worth more than the fix.

**North Hyrule Field: two sheets, not one.** Five of the twelve faces call
`LoadExtraSpriteData` and so cost a SECOND sprite sheet - KID (the user's own
"working well" example), CASTLE_MAID, TALON, MUTOH and GORMAN. NHF fell from
7 free slots to 1. The cast is seven now, six of them single-sheet, KID kept
because the user named it: ZELDA, POSTMAN, WHEATON, PITA, REM, ANJU, KID.
TALON and MALON are also out for a second reason - they are Lon Lon Ranch's
own vanilla residents, and `QuickStartIsOurNpc` spares any scripted NPC
wearing the room's drawn face, so drawing Malon in Lon Lon would have spared
the vanilla Malon from the region sweep.

**The tutorial ramp is hand-tuned for a reason.** Generating steps 0-2 from
the same gaussian widened step 0 from `{ 100, 0, 0, 0, 0, 0 }` to
`{ 58, 36, 6, 0, 0, 0 }` - three levels of enemy kinds instead of one, each
kind its own sheet. Those three rows are fixed data again; the brief starts
at difficulty 3 and step 3 is unchanged at 65/26/9.

**Two wrong turns, both instructive.**

* A room flag was claimed for a "wear the plain face" latch without checking
  the number. 46 is already `QUICKSTART_REMAINDERS_SWEPT_FLAG`, so setting it
  made Lon Lon skip `QuickStartResetOtherWaveRemainders` - a wave bug wearing
  a GFX bug's clothes, and it corrupted an hour of measurements. The defines
  are scattered through 24,000 lines; grep `_FLAG [0-9]` before claiming one.
* The plain-face idea was wrong anyway. `git show`-ing the pre-commit build
  and reading the live NPC ids showed Lon Lon used to wear STURGEON - one of
  the four BROKEN faces - and had 2 free slots. The old faces were cheap
  because they were broken: a face whose sheet never loads costs nothing.
  Lon Lon's "pass" was an artifact of the bug the user reported.

**What actually fixed it: wait for the room to finish loading.** The fuser
set was placed the frame the room settled, while the loader still held the
previous room's sheets. Deferring until the room can pay for the face and
still hold `QUICKSTART_GFX_HARD_FLOOR` removed the dip everywhere except Lon
Lon. The first attempt gated on `QuickStartGfxBudgetForNewKind` (more than 4
free) and STARVED Lon Lon, whose ceiling is exactly 4 - eight fusions with no
sprite, forever, because a retry that can never succeed is a deletion. Caught
by counting NPCs after the change rather than trusting the GFX number.

**What is left, and it is a real trade-off, not an oversight.** Lon Lon Ranch
tops out at 4 reclaimable slots and a working face costs 3, so it dips to 1
against a floor of 2 for about a second on entry, then settles at 4. The room
cannot host a face that renders AND keep the floor. The floor exists so a
boss spawn can find sixteen slots; Lon Lon never has sixteen and defers
either way, so the practical cost of the dip is likely nil - but that is a
judgement about the guard, so it is recorded here rather than fixed by
quietly lowering it.

`tools/quickstart/gfx_floor.py` is the tool this produced: the invariant
check's own GFX measurement for one room at one difficulty, so a change can
be iterated in a minute instead of the twenty-five the full sweep takes.

### Faces that actually draw, and a difficulty curve that gates nothing

Two user reports, both about variety, both fixed by measuring instead of
reading tables.

**Four of the eight fuser faces were drawing garbage.** The user: "The 'Kid'
and 'Postman' sprites are working well. The other two are having
visual/GFX glitches." Measured: TPWNSPERSON, BEEDLE, BROCCO and STURGEON are
all broken; ZELDA, KID, POSTMAN and MAID are all fine.

Nothing in the tables predicted which. A broken face is placed, carries a
sprite index, and passes every check `hub_variety.py` makes - it just
renders as scrambled tiles, because its sheet is not in the room's loaded
gfx group and the OAM indexes into whatever is. The first cast was picked by
reading the NPC enum for "ordinary standing townsfolk", which is exactly the
kind of table-reading this project keeps getting caught by.

`tools/quickstart/fuser_faces.py` is the fix for that. It forces each cast
slot by SEARCHING A RUN SEED rather than patching - `QuickStartFuserCastId`
is `(((run_seed >> 3) + roomIndex * 5) & 0x7fff) % count`, so for a fixed
room a seed exists for every slot and the shipped path runs unmodified - then
brings the face to the camera and saves a PNG. Thirty-six candidates were
drawn that way.

The cast is now twelve faces, every one of them looked at:

    ZELDA, KID, POSTMAN, MAID, TALON, MALON,
    MUTOH, GORMAN, WHEATON, PITA, REM, ANJU

Three that render correctly are still excluded, because they bring their own
furniture: Stockwell arrives behind his shop counter, the hurdy-gurdy man
with his organ cart. Both look absurd standing in a field.

One trap on the way: growing the cast from 8 to anything else broke the
link with `undefined reference to '__umodsi3'`. `QuickStartFuserCastId` used
an unsigned `%` by `ARRAY_COUNT`, which agbcc turns into a mask only when
the count is a power of two. Signed modulo on the masked value, the same
shape `QuickStartRegionDropSpot` already uses.

**Difficulty was gating content, not weighting it.** The user: "The
difficulty scaling should not be about what tiers or types of enemies are
possible, but rather the chance that various tiers spawn. At difficulty
three, the majority of enemies should be sampled from the lower tiers, but
we should still be seeing enemies from the higher tiers on occasion."

The old table read `{ 30, 50, 20, 0, 0, 0 }` at difficulty 3. Levels 4 and 5
and the Elites were not rare at the shipped difficulty, they were
IMPOSSIBLE - a hard unlock gate wearing a weighted die's clothes. A player at
the baseline could finish a run having met 42 of the roster's 71 entries and
never learn the other 29 exist.

The curve is generated now, by `tools/quickstart/tier_curve.py`: a discrete
gaussian over the six columns whose peak walks from level 1 at step 0 to
level 4 at step 12, with the Elite column damped to 18% of its natural
weight and a per-column FLOOR. The floor is the part that answers the brief -
a gaussian alone puts 0.4% in level 5 at step 3, and integer rounding turns
that back into the same gate. From step 3 up, no column is ever zero.

Difficulty 3 now deals 65% from levels 1-2, 26% level 3, and 9% from levels
4, 5 and the Elites together.

The Elite column stays tiny at every step, and that is not timidity: four of
its six entries are Darknut forms, so it IS the Darknut dial, and the pile
of five Darknuts the user reported is what the wave rework exists to
prevent. At step 12 it is 4%. Level 5 climbs much higher (35% at the top)
because it holds no Darknut any more - it is Wizzrobes, the golden variants
and the Wisps, eleven entries wide. That is the one number this batch
changed most from the old table's "level 5 tops out at 7%", and the reason
that cap existed no longer applies.

Density is untouched: the user asked about WHICH enemies spawn, not how
many, and that column is tuned against the entity budget.

**Both changes are measured, not asserted.** `tier_curve.py --check`
compares the table in game.c against the generator and asserts the sums, the
floors and that the mean level never falls as difficulty rises.
`tools/quickstart/tier_mix.py` goes further and measures the ROM: it walks
into region rooms, lets the wave spawn, and maps every live enemy back to
its roster level. Over 1,216 live enemies at difficulty 3 across ten rooms
and six seeds it reports L1 30.2%, L2 30.2%, L3 28.1%, L4 9.8%, L5 1.6%,
Elite 0.2%.

Worth noting that the measured mix is NOT the table's own numbers - L1 runs
higher and L2 lower than the weights say. That is the archetype composition
builder and the live caps reshaping waves after the level is rolled, which is
working as designed. The table sets the draw; it does not set the outcome.
The number that matters is that the top three columns are 11.6% of spawns
where they used to be exactly 0.

### The second pass: three of four findings were wrong, and a reader caught them

The 50,000-run report went out with four headline findings. The user read it
and pushed back on three of them, and was right on all three. This entry is
the correction, the fixes it produced, and a re-run at 100,000.

**What was asked for, and shipped.**

* **The quest guard is fixed.** `QuickStartChainCountCandidates` now asks
  `!QuickStartChainAlreadyUsed(step, QS_CHAIN_QUEST, (u8)QuickStartQuestSlot())`,
  matching what `QuickStartChainStore` actually writes. The duplicate-quest
  rate goes 31.7% -> 0.
* **Bombs join `QS_CAT_KEY`.** The row is `QS_CAT_WEAPON | QS_CAT_KEY`, so
  bombs stay a weapon for the shop and the "? room" drop pool and are a key
  item everywhere reach is decided: hub round 1 can offer them and a chain
  ITEM step can grant them. `cat` was already a mask at every call site but
  two - `QuickStartChainPickItem` used `==` and `!=`; both are mask tests
  now. Fourteen bomb-priced rooms come back into the chain's reach,
  including the whole of Mount Crenel's base.

**Correction 1: the reachable world DOES grow.** The user: "If the player
clears a wave or a boss, then they are granted an item. Wouldn't that expand
the reachability for the run?" Yes. `QuickStartSpawnRegionRewardItem` draws
`QuickStartDrawItem(Random() & 0x3f, QS_CAT_ALL)` and `QS_CAT_ALL` includes
key items, so a region clear is the one draw in the mode that can hand one
over - and every WAVE and BOSS step is a region clear. The chain rolls one
step at a time off the live inventory (`QuickStartChainRollStep` is called
from the previous step's completion), so the placer sees those grants.

The first report's `found` cohort was a hand-wave - "one unheld key item per
completed step" - and its `strict` cohort was defined to pick nothing up. Of
course strict was flat; that was a tautology dressed as a finding. The
`rewards` cohort now models the real draw: six bits of seed, 64 equiprobable
outcomes, the real 60/30/10 tier curve, the real `QuickStartTierEntryUsable`
tests including the two region-gated quest keys. Measured: a run goes
**39.6 reachable rooms after the hub to 54.2 by the fourth requirement**.

The ITEM step is still never dealt - 0 in 500,000 requirement rolls - and
that is still worth a decision, because it is the only GUARANTEED grant in
the chain while everything a region clear pays is a draw that might be a
bottle. But it is not load-bearing for growth, which is what the first pass
claimed.

**Correction 2: two region entry prices were wrong, and the cause is
structural.** The user: "Hyrule Castle Garden is always guaranteed to be
reachable - it directly connects to NHF with no item requirement... On the
other hand, Royal Valley requires the power bracelets to be able to reach."
Both correct, and the evidence for both was already in our own tables.

`gen_reach` built `sQuickStartReachRegion` from each survey region's
`room_req`. That field is the cost of moving around INSIDE a region once you
are standing in it - it is not the cost of the crossing. For a region whose
entry price is recorded as an exit row in its NEIGHBOUR's block, the price
was simply never read.

* **Castle Garden had no survey block at all**, so it fell through to
  "never". The one region of the ring that costs nothing to walk into was
  the one region the chain believed it could never reach: 7% of runs,
  which is exactly the share that DROP there. It has a block now (derived
  from transitions.c and the site table, not walked - marked as such), and
  it is reachable in 100% of runs and hosts 5.3% of requirements.
* **Royal Valley was priced FREE** and counted reachable in 100% of runs.
  Its only way in is North Hyrule Field's WNW border, and NHF's own block
  prices the walk to that border at `[[BOMBS, BRACELETS]]` - it is behind
  the TO_GRAVEYARD pocket. Trilby's N port is a link on paper only: TRIL's
  first row is that pocket, marked "only reachable from Royal Valley", so
  the crossing runs one way, out of the valley.

The fix is `world_reach.ENTRY`, a small explicit table of crossing prices
that `gen_reach` prefers over the `room_req` derivation. The report prints
every region's entry price for audit, because that is how these two were
caught.

**A consequence worth a decision: Royal Valley is now nearly dead content.**
Reachable in 7% of runs, hosting 0.2% of requirements. That is the honest
number rather than a bug, but a whole region - graveyard, maze, dojo - is
now something most runs never see. The lever is the toll.

**Correction 3: "reachable" was measuring the wrong thing.** The user: "We
are not simply concerned with whether the player can walk into the entrance
of a region but whether or not they can explore the rooms in that region."
`QuickStartReachPoolOk` asks only whether the player can be INSIDE a region,
and that is also the test the chain uses to decide where a WAVE or BOSS step
may go. Mount Crenel is free to enter and everything past the entrance wants
the Grip Ring, so a region-count metric scored the mountain as wide open.

Every checkpoint now records reachable rooms PER REGION, and the report
carries an "entered is not explored" chart and table. Mount Crenel: enterable
in 100% of runs, median 10% of its rooms actually reachable.

Two honest caveats on that measure, both stated in the report. The
denominator is every room the survey attributes to the region, and a large
share of those are Minish rooms the model can never count, so a low
explorable share is partly about the region and partly about the `MINISH`
token - North Hyrule Field's 8% is mostly the second kind. And the placement
semantics are NOT changed: a wave spawns around the player, so an entrance
strip is arguably fine for one; a boss spawns at the region's fixed reward
spot, so for a boss it matters. That is left as a decision rather than
taken unilaterally.

**What the corrected sweep says.** 100,000 runs (50,000 per cohort) in 1m43s
- the first version's per-region loop re-scanned all 273 destination rows per
room and took 25 minutes for half the sample; indexing the table by room
made it 60x faster with the same answers (`sim_validate.py`: 402/402 against
the ROM). Dead rooms fall from 69 of 154 to **58 of 159**, and `MINISH` is
now 47 of those 58 - the one remaining decision that would move the number.
Run variety is healthy: 61,950 distinct requirement-region sequences, the
most common at 0.01%.

**The doctrine.** Every one of the three errors was a faithful simulation of
what the code does, reported as something it does not mean. The model was
right and the interpretation was wrong, which is the failure mode a
validator cannot catch - `sim_validate.py` agreed with the ROM at every
stage, including while the report was saying the world never grows. What
caught it was a reader who knew the world. So the report now prints its
inputs - the full entry-price table above all - for exactly that kind of
audit, and keeps its own wrong answers on the page under "What the first
pass got wrong" instead of quietly overwriting them.

### 50,000 simulated runs: four things the model says out loud

A full-run simulator now exists. `tools/quickstart/sim.py` reimplements the
parts of the mode that are driven by `gSave.run_seed` and nothing else - the
three hub selection rounds, the drop-region roll and its kit redraw, the
carrier and element-region rolls, the quest slot, and all five iterations of
`QuickStartChainRollStep` - and measures reachability at the five checkpoints
the user asked for: after the item selection and after each of the first four
requirements. `tools/quickstart/sim_validate.py` calls the ROM's own
`QuickStartReachRoomOk` through `callrom` on random (loadout, room) pairs and
the model agrees **302 of 302**, so what follows is the shipped gate's answer,
not a Python approximation of it.

Two cohorts, run 25,000 each. `strict` holds only the three hub picks plus
whatever the chain's own ITEM steps hand over - exactly the placer's view, and
a floor. `found` adds one unheld key item per completed step plus the fusion
bit, standing in for drops picked up on the way - a ceiling. Where they
disagree, the gap IS the finding.

Full write-up and nine charts: `docs/QUICKSTART_SIM_REPORT.md`, `docs/sim/`.
The 70 MB run dump is not committed; `sim.py` regenerates it in about seven
minutes.

**1. The ITEM fallback never fires.** Across 250,000 requirement rolls, the
chain dealt ITEM **zero times**. There is always at least one placed
candidate for one of the other four kinds, so the branch the code calls "the
guaranteed floor and the reason the chain can never wedge" has never once
been taken. It is not wrong - it is unreachable.

**2. Therefore the reachable world does not grow.** This is a direct
consequence of (1), and it is the most important number here.
`QuickStartChainPickItem`'s own comment says an ITEM step exists so that
"finishing the step GROWS the sphere, which is what lets the next step be
placed further out than this one was". With no ITEM steps, no chain step ever
grants a key item, and clearing a WAVE, BOSS, EVENT or QUEST grants nothing
the reach model can see. In the strict cohort the reachable-room count is
**identical at all five checkpoints** - 39.5 rooms, 10.46 regions, start to
finish. The intended escalation is not happening; a run is exactly as large
at the Earth Element as it was walking out of the hub. (The `found` cohort
grows 39.5 -> 66.8, which says the growth that does happen comes from loot
the placer cannot count on, not from the chain.)

**3. 31.7% of runs are dealt the side quest twice.** 15,827 of 50,000. There
is one quest per run, so the second copy is already satisfied when it lands
and the run silently loses a step. The cause is a two-line mismatch: the
guard asks `!QuickStartChainAlreadyUsed(step, QS_CHAIN_QUEST, 0)` but the
store writes `gSave.chain_where[step] = (u8)QuickStartQuestSlot()`, so the
guard only matches when the slot happens to be 0 - 1 case in 18. The
simulation confirms the reading exactly: of the 15,827 duplicate runs,
**zero** had slot 0. The comment above the guard reads "One quest per run",
so the intent is not in question.

**4. 69 of 154 rooms and 58 of 105 ? room sites are never counted
reachable.** Read this one carefully, because the obvious reading is wrong:
these rooms are not sealed in the world, and a player can walk into most of
them. What is true is that `QuickStartReachRoomOk` never returns TRUE for
them under any loadout a run can assemble, so the chain can never place a
requirement there and the mode believes they are out of reach. Two causes
account for 56 of the 69:

* **`MINISH` has no run-time test (42 rooms).** Being Minish is a state, not
  an inventory item, so `QuickStartHeldReachMask` can never set the bit and
  every term containing it is permanently false. That was a deliberate
  conservative choice; this is the first measurement of what it costs.
* **Bombs are not a `QS_CAT_KEY` item (14 rooms).** Neither a round-1 hub
  offer nor a chain ITEM step can ever hand them over, so every bomb-priced
  room is outside the chain's reach. Mount Crenel's base - freshly surveyed,
  blessed and wired up - is the clearest casualty: its entire cave network is
  priced at bombs, so none of it can host a requirement.

The rest: 3 MAZE, 3 BOULDER-ish, 2 UNSURVEYED, 2 with no survey row at all
(`CASTLE_GARDEN/MAIN`, `RUINS/ENTRANCE`), 2 priced `never` outright.

**What the distribution looks like where it does work.** Host regions are led
by Trilby 13.6%, Lake Hylia 13.6% and Eastern Hills 12.7%; the tail is Castor
Wilds 1.3%, Wind Ruins 1.1%, Castle Garden 0.4%. Twelve open-field rooms host
about 6.5% of all requirements each, and twelve ? room sites carry roughly
8.6% each - those are the staleness watchlist. Run-to-run variety in the large
is fine: 38,037 distinct requirement-region sequences across 50,000 runs, the
most common accounting for 0.06%.

Two systems key off the live RNG stream rather than the run seed, so no
seed-driven model can name what a particular run gets; the report gives the
distribution the tables deal instead. ? room kinds in sixteenths: SMALL is
7 WAVES / 3 NPC / 3 POT_LOTTERY / 1 FAIRY, LARGE is 7/6 MINIBOSS/2 GATE/1,
ANY is 4/5/2/1/3/1. Enemy rosters by tier: 10/15/17/12/11 distinct kinds for
levels 1-5, so a difficulty-3 run has roughly forty in play.

Nothing here is fixed yet - this entry is the measurement. (1)+(2) are one
design question (should the chain grant key items, and if the ITEM branch is
meant to be the mechanism, why is it never picked), (3) is a one-line fix,
and (4) is two policy calls: whether bombs join `QS_CAT_KEY`, and whether
`MINISH` becomes testable.

### The 09/28 survey: Minish Woods, walked

The user walked Minish Woods from the west-central seam and sent the
measurements. The region's block in `world_reach.py` was flood-derived
guesswork; it is a real survey now - 27 destinations against the old 11, and
only four still carrying `unsurveyed`. Minish Woods goes from 77% of its
traversal matrix unmeasured to **31%**, which makes it the best-measured
region in the game.

**The shape of the region is not what the flood suggested.** Most of Minish
Woods is not reachable from the seam at all: it is reachable through MINISH
VILLAGE, which is reachable through a Minish path, which wants the Minish Cap
and (probably) the Flippers. Nine destinations inherit that, which is why a
region that looks like open woodland prices most of its contents at two key
items.

Three things the survey changed beyond the table:

* **The Minish Village story is pre-cleared at boot** - entrance scene seen,
  Gentari talked to twice, and Festari moved out of his doorway. The survey
  named that last one as a gate; the mode pays it for the same reason the
  Crenel bean is pre-grown, so the FESTARI row carries no story token.
* **Ezlo's two Minish-portal lectures are marked as already heard**
  (`MORI_00_KOBITO`, `MORI_ENTRANCE_1ST`) - the user's "Ezlo scene that plays
  out whenever Link approaches the tree stump". The portals themselves are
  untouched: the survey routes half the woods through one.
* **A note on the start.** The user described the west-central seam as the
  one "shared by Lon Lon Ranch". The ROM says Eastern Hills - the west border
  rows go to EH North and EH South - and `region_walk.py` has driven both
  directions for real. Lon Lon is flush against the woods' NORTH edge with no
  border row at all. Treated as a slip about which neighbour rather than
  which seam, since the coordinates match the west-central one exactly, but
  worth confirming: if there is a Lon Lon crossing there, the region graph
  gains an edge.

**Minish Village is walkable in `mapexplore` now.** The user could not get in
from the south and described horse carts across the road. The carts are real
(FURNITURE objects at local (500,872) and (540,872)) and deleting all three
of the room's FURNITURE entities changes nothing: their collision is baked
into the room's TILEMAP - the same thing the smithy's "big invisible
barriers" turned out to be. Flooded from the south arrival the pocket was 31
tiles of a 1009-tile room, sealed by two solid rows at ty 54-55.
`MapExploreOpenMinishVillage` opens those rows by collision only, leaving the
art, so the carts are still drawn and simply walked through. After: the same
arrival reaches **952 of 1023** tiles. MAPEXPLORE only - the run still meets
the real wall, and enters the village by the Minish path the survey measured.

**Still unmeasured in the woods:** the Witch's Hut, the north Minish cave,
the fusion beanstalk, and the north border into Lake Hylia. Also flagged: the
business scrub's tree is recorded FREE because the collision flood reaches
it, but KINSTONE_27's world event fires at exactly that door, so it may be
fusion-revealed and the row wrong.

### Four asks: faces, landings, wanderers, and a shelf in the doorway

**The fusers wear eight faces now, not one.** `sQuickStartFuserCast` -
Zelda, a townsperson, a kid, the postman, Beedle, Brocco, Sturgeon, a maid -
and a room draws one per run. ONE PER ROOM rather than one per fuser, and
that is the GFX budget talking rather than taste: every NPC id costs a
sheet, and four faces in a room would cost four in a mode that already
defers boss spawns waiting for sixteen slots. A room-wide draw keeps the
cost at the single sheet the Zelda-only rule had. Nothing in the cast is a
story actor, a swept animal, or an id the mode already means something by.

That broke the sweeps, which is worth naming because the fix is not the
obvious one. `QuickStartClearEasternHillsNpcs` deleted every NPC whose id
was not ZELDA - exact while every QUICKSTART NPC was a Zelda, and fatal to a
fuser the moment it was not. Widening it to the whole cast by id alone would
also have spared a VANILLA townsperson wearing the drawn face, so
`QuickStartIsOurNpc` asks for the scripted bit as well: `StartCutscene` sets
`ENT_SCRIPTED` on everything this file makes talkable or fusable, and a
vanilla NPC standing in a field is not scripted.

Measured, not assumed: `tools/quickstart/hub_variety.py` walks all twelve
fuser rooms and reports which face each drew and whether the NPCs standing
there carry a sprite index. All eight faces turn up, every one renders.

**Two to four landings per region, one drawn per run**, from
`sQuickStartRegionDropSpots` - 65 across the eighteen regions, found by
`drop_spots.py --multi`. The first row of each is the landing the region
always used, so a run can still come out where it did; the rest are spread
as far apart as the floor allows, which is what turns one trajectory into
several.

Every spot is in the SAME connected component as that original landing, and
that is a safety property rather than a limit of the search. The far side of
a bombable wall - the example the request gives - is the more interesting
version and also the one that can end a run before it starts: a player who
draws no bombs and lands on the wrong side has no way out unless that pocket
carries a border of its own. That needs a per-component exit analysis, and
until it exists the cross-component drop stays out.

The clear square follows the drawn landing rather than the pool row's fixed
entrance - otherwise the protected ground and the ground the player falls
onto would be different tiles three runs in four. `drop_spots.py` had to
learn the same thing: it audited the fixed entrance and immediately reported
four regions with an enemy on a landing they were not going to use. It reads
the live run seed and audits what the run actually draws now. All 18 pass.

**The hub's wanderers move and turn.** Four placements each, drawn per run,
every coordinate checked against the live collision map. Most are
deliberately not 3x3 clear - standing against a wall is the thing being
asked for, and a spot with three tiles of air around it is the middle of the
floor - and each carries a facing that puts its back to whatever it stands
against. The wind-crest signpost does not wander: all four of its variants
are the same tile, because it is a landmark. Verified across pinned seeds:
the arrangement changes with the seed and reproduces exactly for the same
one.

The hint pool went from 18 lines to 31. These are the first pool entries in
BANK 2 - bank one is closed at its 256-line ceiling - so the pool became a
table of full `TEXT_INDEX` values rather than bare indices. Two compile-time
asserts did real work here: the pool deals without replacement by walking
with a stride of 5, so a pool of 30 would have dealt one line to two
wanderers, and `QuickStartHintPoolDealsDistinct` refused to build it. Thirty
one it is.

**The shop's heart is out of the doorway**, and finding out why it was there
took reading tile data. The passage into the upper hall is a STAIRCASE:
column tx 3 of rows 8-12 carries act tile 0x29 with collision 0x27, and its
top landing is tile (3,7). The heart sat at (64,120), tile (4,7) - the very
next tile east. The catalog moves two tiles east, which clears tiles 2-4 on
all three rows, and translating the block rather than re-spacing it keeps
the geometry every one of those eight spots was verified in.

The merchant had to move too, and THAT is the part the checker taught us.
Shifting the catalog east put a shelf beside the shopkeeper and the lift
test failed on it - as it had once before, at (176,120). One cause explains
both: `QuickStartMakeNpcTalkable` gives every sign and shopkeeper a
deliberately oversized 40x40 interact box, and a shelf inside it answers R
with dialogue instead of lifting. Both failures were one tile away in one
axis; the six that passed were two clear. So the rule is a spacing rule, the
merchant stands in the north-WEST corner now, and the catalog runs east of
them. Every item lifts.

**A correction to the last batch's write-up.** The claim that
`gPlayerState.floor_type` sticks once the player is in swamp was made with a
probe that wrote the player's position to entity offsets 0x30 and 0x34 -
which are y's LOW half and z's LOW half, not x and y. The integer halves are
0x2e and 0x32 (x is a Q16.16 SplitWord at 0x2c). That probe never moved the
player at all, so it could not have shown what it claimed. Re-run with the
right offsets, the finding HOLDS - 204 sampled positions across Castor Wilds
all read SURFACE_SWAMP while the act tiles say 105 of them are dry ground -
so `drop_spots.py` reading act tiles instead is still the right call. It was
the evidence that was wrong, not the conclusion. The shipped tool never used
the bad offsets.

### Mount Crenel's Base, walked uphill

The user walked the base from its one entrance - the border up from Trilby
Highlands. The existing `CREN` block walked the same mountain DOWNHILL from
the Cavern of Flames forecourt with the Grip Ring already in hand, which is
a different set of prices; this is the uphill story, and it is the one a run
actually lives, because Trilby is where the ring puts the player. New survey
key `CREN-BASE`; reach.h 240 -> 253 rows.

**The whole base is behind bombs**, and that answers a question this project
has been carrying. A collision flood from the Trilby arrival finds a
52-tile component in a room with 467 open tiles, and not one of the survey's
coordinates is inside it. "52 tiles from the border arrival but 198 from the
survey's own coordinate" (`docs/QUICKSTART_TRAVERSAL_AUDIT.md`) was never two
measurements of the same thing - a flood reads a bomb wall as a wall.

**The bean errand is not priced, and that is deliberate.** The survey's
framing is that a BOTTLE gates everything past the hint-scrub cave, because
the vine has to be watered, and that certain beans want the green miner's
water from `CRENEL_MINISH_PATHS/SPRING_WATER` as well. True of vanilla and of
mapexplore. Not true here: `GameTask_Transition` sets `WATERBEAN_OUT` and
`WATERBEAN_PUT` at boot and (since Oct 2026, see "The Crenel vine was never
grown") Mount Crenel's two "bean sprouted" local flags, so the sprouts lay
their vines at init. This paragraph used to say the sprouts "were measured
sitting in action 4 - their grown state"; action 4 is the seed waiting for
water, and the reading was wrong. Same treatment and same reasoning as the
FESTARI row: the gate is open before the run starts, so charging a route for
it prices something no run can affect. If the pre-grow is ever removed, every
row gains the bottle and the vine row gains the green water with it.

**The Grip Ring alternative is real in the tile data.** The user's note that
the ring skips the whole base checks out: act tile 0x50, a climb surface, in
a seven-tile band at tx 50-56, ty 0-2 - pixels 800-912 across the top of the
Entrance screen, landing exactly where the survey says (`MT_CRENEL/CENTER`
at 856,274).

**Five more cancelled caves, now blessed.** `survey_gate.py` found six of
`MT_CRENEL/ENTRANCE`'s nine doors refused, and the base is where a run
ARRIVES on the mountain, so this was most of the region's ground floor: the
ladder to the spring water, the Helmasaur hallway, the bomb-scrub cave, Bean
Pesto's Minish cave, and the rupee fairy fountain the same exit list turned
up alongside them. Every one is a dead end back to `MT_CRENEL/ENTRANCE`.
All nine of that room's exits are open now.

Not done, recorded rather than guessed: the user wants `MINISH_CAVES/BEAN_PESTO`
filled with tough enemies rather than drawn as a general-purpose ? room. It
is not a content site today, so nothing has to be removed first - it needs
its own placement, the way Melari's Mine has one.

**And then the last three, on the user's say-so.** Trilby's dig cave was the
third "open at the far end, shut at the mouth" of this batch - the fairy
fountain behind it was already a site, so only Trilby's own door into the
cave was broken, and the walked survey has that cave as the ONLY way into a
Trilby pocket holding a tingle event and a Minish house. Blessed per room
rather than per area, because AREA_DIG_CAVES is one 480x960 map shared by
four rooms and blessing the area would bless three the player cannot reach.

The Minish Woods business-scrub tree was the survey's one TRAP: Tree
Interiors is a contained area, so both of its exits were policed and both
failed - the kinstone cave because it was not blessed, the border back to the
woods because walking OUT of a pocket needs the pocket itself blessed.
Nothing could reach it, so nothing was ever stuck, but it was one open door
from being a real trap. The cave behind it went with it.

That does not settle the fusion question on that door. The flood reaches it
with nothing while KINSTONE_27's world event fires at exactly (528,456), and
the survey records FREE as the cheaper of two readings. Blessing is policy;
whatever gates the door in the world is untouched.

`survey_gate.py` now reports NOTHING CANCELLED across 249 policed
transitions in 152 rooms.

### Minish Village and Lake Hylia, walked

The user walked the mapexplore build again and measured Minish Village and
three separate pieces of Lake Hylia. Transcribed into `world_reach.py`; the
reach table goes from 195 destination rows to 240.

**Lake Hylia is four places, not one.** That is the finding that reshaped the
block. The survey walked it from four different entrances and they do not
connect: the Lon Lon shore (the old `LH` start), a wind-crest pocket with no
walkable route in at all, an isolated south-west corner that only touches
Minish Woods and Lon Lon Ranch, and the big ladder pocket where the Lake
Woods cave lets out - which is most of the lake. Four survey keys now, the
same treatment Eastern Hills and Western Wood already get, all mapping to
`QS_REGION_LH`. Every row that used to sit on the Lon Lon shore carrying
`UNSURVEYED` has MOVED to the block that can actually reach it.

**A new token, `OCARINA`.** The wind-crest pocket has no route in: playing
the Ocarina and warping to the crest IS the entrance. It is also the only
new gate in the table the game can genuinely test - `ITEM_OCARINA` is real
inventory, unlike `MINISH` or `MAZE` - so everything in that pocket is
offerable to the chain placer rather than invisible to it.

**The dig caves are the densest room in the survey.** `HYLIA_DIG_CAVES/1`
holds seven golden chests and its own hole out into a Lon Lon Ranch pocket
with a heart piece in it, all behind Roc's Cape plus the Mole Mitts. None of
it was reachable.

**Minish Village is its own map**, fourteen doors and two rooms, walked from
the south entrance. Everything in it is free once you are inside except the
side house, which wants the Flippers; the heart container in
`SIDE_HOUSE_AREA` costs nothing. The story flags the survey notes are
already paid at boot.

**And most of it was cancelled.** `tools/quickstart/survey_gate.py` is the
new standing check: for every room the survey names, it finds the rooms
whose exit lists lead into it and asks the shipped containment functions
from the real door, from both sides. A room is a TRAP only if every one of
its own exits is cancelled. Nine rooms were blessed as a result -

  * Minish Village's path, the village and its side-house area. The village
    is the route to most of Minish Woods, so this was the most load-bearing
    cancelled pocket in the game. `MINISH_VILLAGE/SIDE_HOUSE_AREA` is the
    one that would have trapped a player: its only door leads into a
    CONTAINED area, so walking back out is policed.
  * Lake Hylia's Minish path, its east crack, the Librari cave (whose house
    on the far side was already blessed - the route was open at both ends
    and shut in the middle), both dig caves, and `LAKE_HYLIA/BEANSTALK`,
    which despite the name is not a climb to the clouds: its only three
    doors go into `HYLIA_DIG_CAVES/1`.

The Temple of Droplets stays shut. It is a dungeon, and that is a decision
about what this mode contains rather than an oversight.

**Getting the probe right took two tries, and the first one lied.** Asking
"from this region's survey start, can I reach X" is the wrong question for
anything two doors deep - there is no transition between them at all, and a
cancelled answer to an imaginary door is noise. That version reported
Melari's Mine's side rooms as traps by asking whether they could return to a
Mount Crenel room they have never had a door to. Walking the exit table
instead is what makes the answer mean something.

**Also from this pass.** The Waveblade TREE is no longer a content site -
per the user it is the dojo's atrium and nothing else, so putting an event
in it made two ? rooms out of one place; it stays blessed as a pocket, since
Lake Hylia is policed and it is the room the lake's door opens into.
Knuckle, the fourth Tingle sibling, is back at his Lake Hylia stump
(325,279) - he was excluded on the grounds that the lake was outside the
ring, which stopped being true some time ago. And Lon Lon Ranch's kinstone
pocket at tile (10,3) is now correctly described: mapexplore prices it at
the Cane of Pacci via Veil Falls, and it stays NOT REACHABLE here because
this build compiles the Veil Falls borders out.

Still cancelled, all pre-existing and none from this survey: Trilby's dig
cave, Mount Crenel's ladder to the spring water, and the Minish Woods
business-scrub tree with the kinstone cave behind it.

### Where a run lands, and when a region pays

**Nothing this mode places may sit on a region's landing square.**
`tools/quickstart/drop_spots.py` measured what was waiting at the eighteen
coordinates the Cloud Tops pit drops a run onto: fourteen had one of that
region's own enemy offsets within three tiles, four had one on the EXACT
pixel (South Hyrule Field, North Hyrule Field, Trilby Highlands, Royal
Valley), and eight cost the player health while they stood still after
landing. `QuickStartOnRegionDropSpot` is the rule, checked inside
`QuickStartPositionAllowed` so it governs the quest pots and the
hunt/scavenger/stealth givers drawn off the same table as well as the waves.
It costs 21 of the pool's 616 offsets - 3.4%, never more than three in one
region - and it cannot be undone by a later edit to an offset table, which
moving eighteen coordinates by hand could. After it: 0 of 18 landings have
anything of ours in the square, and none loses health. (One vanilla Wind
Ruins enemy stands about twenty pixels from the below-fortress landing. This
mode neither places nor moves it.)

**Castor Wilds landed in the swamp**, and that one was a coordinate, not a
rule: (984,264) is act tile 0x13. Moved 51px to (968,312), the nearest dry
tile with four dry neighbours.

Finding it needed the right oracle. `gPlayerState.floor_type` looks like the
answer and is not - once the player is standing in swamp it stops tracking,
so teleporting around the room and reading it back said all 1933 open tiles
in Castor Wilds were swamp, and all 72 of its enemy offsets with them, which
would have meant the region had no dry ground at all. Reading the ACT TILE
out of `gActTilePtrs` and mapping it through the ROM's own
`gMapActTileToSurfaceType` says 1039 of those tiles are ordinary ground.
`emu.act_at()` is that read, for anything that needs it next.

**A region no longer pays its clear reward on arrival.** The reward state
machine has three states, and state 1 - "dropped, not yet confirmed
collected" - had an unconditional payout at the bottom of it. On a re-entry
the room load wipes room flag 1, and the item that was on the floor was
wiped with the room, so the "still lying there?" scan misses and the next
thing that happens is a fresh reward at the player's feet before they have
taken a step. State 1 is easy to be left in: the promotion to 2 only happens
if the player is still in the room when the item leaves the floor, so
walking out through a ? room, a cave or a fusion reload first leaves the
region paying again on every arrival for the rest of the run. The single
shared `gSave.reward_drop_x/y` - one pair for eighteen regions - makes the
scan miss more often rather than causing it. The re-drop now requires
`QuickStartRegionWaveCleared()`, the same bar the first payout has always
had; flag 0 is wiped by the room load too, so that is false on arrival by
construction, and the endless wave loop means the reward is never lost.

Two things this batch did NOT find, said plainly. The settled-room guard in
`QuickStartRegionMonitor` still holds: eleven walk-ins across borders and
scroll seams, with a wave up behind the player, paid nothing on arrival on
the current build - and nothing on the pre-fix build either, so that path is
not where the report comes from. And `QuickStartSpawnRegionWave` used to
return TRUE for a deal that placed zero enemies, arming flag 0 on an empty
room; that is a real defect (a phantom clear, plus an inflated wave counter)
and it is fixed by returning the placement count, but it was measured NOT to
happen on arrival in any of the eighteen regions, so it is hardening rather
than the fix. `tools/quickstart/region_arrival.py --armed` is the standing
check that no region reads as a cleared wave while the player is arriving.

One residual, not fixed: `gSave.reward_drop_x/y` is still one pair for all
eighteen regions, so a stale coordinate that happens to have an unrelated
ground item on it can set room flag 1 and promote a region to "collected"
that never paid. Narrow, and no longer able to cause a payout; closing it
properly means recording the owning slot in the save.

### Melari's Mine, live: the mountain's Minish holes were all cancelled

The mine's route was never missing from the data. Every row on it - the
holes, the paths room's south border, the mine's three side-room doors and
their three borders back - was already vanilla. What stopped it was policy.

`tools/quickstart/minish_holes.py`, run over `AREA_MT_CRENEL`, finds six
holes. The Cavern of Flames forecourt has three (two into
`CRENEL_MINISH_PATHS/MELARI`, one straight down into `MELARIS_MINE/MAIN`);
the Entrance screen has three more (`CRENEL_MINISH_PATHS/BEAN`,
`CRENEL_MINISH_PATHS/SPRING_WATER`, `MINISH_CRACKS/MT_CRENEL`). Both
mountain rooms are named region rooms, so
`QuickStartEnforceFieldRegionContainment` polices them, and only
SPRING_WATER was blessed - it is a content site. The other four landed in
rooms nothing had named and were cancelled the frame they fired, which from
the player's side is the "fall in and land nowhere" the ring's own holes
showed before they were blessed. `QuickStartIsPocketInteriorRoom` now names
the mine, the three Crenel Minish path rooms and the Mt Crenel crack. Every
one is a dead end whose exits run back into the mountain or deeper into the
same pocket, so nothing here opens a way out of the run.

Blessing the mine fixes the other direction too, and that one could have
trapped a player: the mine's three side rooms live in
`AREA_MINISH_HOUSE_INTERIORS`, a CONTAINED area, so walking back out of them
is checked - and passes only because "the destination is a pocket interior"
is now true of the mine.

**Verified against the ROM.** `tools/quickstart/melari_gate.py` stages each
transition the way vanilla's door and border code does and runs all three
containment functions: 17 checks, 13 that must pass and 4 controls that must
still be refused. Note what is NOT a control - a side room leaving for
another side room is allowed by construction, because
`QuickStartEnforceContainment`'s last line only cancels when the destination
is outside the contained set. The controls leave the contained area for a
Crenel cave with no site row. A live census in the mine finds 28 enemies and
no NPCs (the wave and the clear both running), and the two bespoke side
rooms roll their content - the east room came up NPC, the south-east a
chest.

**Three warp boxes retired.** `sQuickStartLinks` carried a trigger box for
each of the mine's three side-room doors, sitting on that door's own
coordinates and leading to the same room - a box layered on a door, which
the standing rule forbids. Not cosmetic either: the boxes landed the player
at (0x78,0x64) while the doors land at each room's vanilla arrival, so
whichever won the race decided where the player came out. The doors are
unopposed now and the round trip is vanilla end to end.

**A generator bug came out with it.** `room_owner.py` looked a ring room's
area up in `sQuickStartRegionPool`, which names only ONE room per region, so
four of Mount Crenel's five rooms resolved to nothing and their Minish holes
were never walked - and two of those four are how the mine is entered. Fixed
by resolving the area from the room name; the owner table goes from 136
pocket rooms to 142, and Melari's Mine's south-west room - the last content
site with no owner - is owned by CREN.

**Reach rows for the three side rooms**, at `[[MINISH]]`, the same price as
the mine. `QuickStartReachRoomOk` refuses a room with no row at all, so
without these the south-west room could never host a gated placement no
matter what the player was carrying.

**Castle Garden's south border was already vanilla** and is not in
`docs/QUICKSTART_RETARGETS.md`. Three comments in `game.c` still said it
pointed at the mine, left over from the hub era; they are corrected.

### The 09/28 batch: the last of the pool, and a door that would not let go

**Melari's Mine is back on vanilla too**, which takes RETARGETED to 5 and
empties the category of leftovers entirely - all five that remain are the
missing-Hyrule-Town stitching. That door had been pointed at Castor Darknut
Hall to stop it racing a custom `sQuickStartLinks` box covering the same
spot; both Castor Darknut Hall <-> Melari's Mine link rows were retired from
that table a while ago, so there was nothing left to race. Nothing is
orphaned: Darknut Hall's real way in is `gExitList_CastorCaves_Darknut`
inside Castor Wilds, which the walked survey uses and which is untouched.

**The single-door "? room" pool's retargets are gone.** Twenty-one exit
lists still sent their only door to Castle Garden Main - three dojos, three
tree hollows, ten Minish house interiors, Gina's grave, the Veil Falls
heart-piece cave and the Minish Woods Great Fairy. They are all vanilla
again, which took RETARGETED from 27 to 6 (`docs/QUICKSTART_RETARGETS.md`).
The six left are the four town-bridge borders, Stockwell's shop and Melari's
Mine's custom-link alignment - all deliberate.

Two of those restorations matter beyond tidiness. The Great Fairy's door and
the tree hollow above her are a PAIR, and the user's walked survey reaches
them only through Eastern Hills North's Pacci-cane ledge - so retargeting the
fairy severed the one pocket in Minish Woods with a measured way in. And ten
Minish Village houses all exiting to Castle Garden made a village the survey
routes a large part of Minish Woods THROUGH into somewhere a route cannot
pass.

One restoration is knowingly odd: `MinishHouseInteriors_HyruleTown` exits
into Hyrule Town, which the mode's overworld does not contain. The room is a
Minish hole in that same town, so nothing in a run can reach it to use the
door; left vanilla rather than special-cased.

**The Ezlo-hint door loop.** The user's report: walk out of the Trilby
Highlands tree, "Something sleeps here" plays the instant the field loads,
the door pulls the player back inside because they are still standing on it,
and it repeats forever. Two features that are each fine alone - vanilla
takes a player who lingers on a door, and the element region announces
itself on entry - and the hint's freeze is what closes the loop. The hint is
room-flag gated, so it fires on EVERY entry, including the entry the door
itself causes.

`QuickStartPlayerOnExitTrigger` now suppresses every room-entry hint while
the player stands on one of the room's own exits, and does NOT set the
latch, so the line is postponed rather than lost.
`tools/quickstart/door_hint_loop.py` measures it, and two things about that
probe are worth keeping: `emu.warp()` runs 300 frames of its own, so a
player who arrives at the reward spot and is moved to the door afterwards
has already heard the hint; and the player must be PINNED on the door,
because left alone the engine takes them through it, they come back out
elsewhere, and the hint fires there quite correctly. An earlier version of
the probe did neither and reported a working fix as broken twice.

### The 09/25 integration batch, part two: content, and where it can go

Fourteen new ? rooms, all in the three expansion regions, all in pockets
those regions already owned and simply had no row for. Content sites per
region now read CREN 16, NHF 14, CW 12, LLR 11, **MW 9**, SHF 8, TRIL 8,
**LH 8** - which is the shape the user asked for, against the 4/5/8 the
three started at.

Every spot is proposed by `tools/quickstart/site_candidates.py` rather than
chosen by eye: it boots the ROM, lands the player on the room's REAL arrival
(the `endX, endY` of the transition row that points into it - for a
WARP_TYPE_AREA row that pair is the landing inside the destination, which is
why Eastern Hills North's farm-house door reads (64,72) -> (120,136)),
floods the walkable grid from there, and takes the open tile farthest from
the arrival. Farthest, because landing ON the content spot collects the
reward on the spawn frame. The kind comes from the room's own measured
floor: 50+ open tiles ANY, 25-49 LARGE, under that SMALL.

Two Lake Hylia rooms are deliberately still out - its two Minish cracks are
entered through holes rather than doors, so no transition row points into
them and the proposer has no arrival to stand on.

**Open measurement (closed Oct 2026 - the spawn table covers every component now, see "The shoe merchant's fusions, and Mount Crenel populated"): Mount Crenel's entrance has two different answers.**
Flooded from the Trilby border arrival it is 52 tiles (which is what
`QUICKSTART_MTCRENEL_ROOM_SQUARES` and the region's ten enemy offsets are
built on); flooded from the survey's own coordinate,
`tools/quickstart/crenel_spots.py` reports 198. Both cannot be the
component a player arriving from Trilby stands in. Until that is settled the
enemy grid stays at the conservative reading, because the expensive way to
be wrong here is the one the user already reported once - enemies spawning
behind a wall.

### The 09/25 integration batch: the expansion regions join the rules

"Ring" is retired as a word. The regions are regions: `QS_REGION_*`,
`sQuickStartRegionAdjacency`, `QuickStartRegionOfRoom`,
`QuickStartRegionsWithinTwo`, and `tools/quickstart/ring.py` is now
`region_crossings.py`. Nothing about the graph changed - only what it is
called.

**Twenty-two ? rooms belonged to no region at all.** Minish Woods, Lake
Hylia and the mountain had no rows in `sQuickStartRoomOwners`, and an
unowned room reports region mask 0 - which `QuickStartKeyRegionOk` reads as
a REFUSAL. Every gated key was silently barred from those rooms.
`room_owner.py` now knows the three regions (and two more scroll seams it
could not derive: Grayblade's dojo above its ante room, and the Darknut
arena beside its hall), and the regenerated table covers 80 rooms instead of
64. (Melari's Mine's south-west room was left unowned in this batch and is
owned by CREN as of the mine's reinstatement below.)

**All three can host bosses now**, vetted to parity with Castle Garden by
the new `tools/quickstart/boss_arena.py`: family composes, intro finishes on
the control's own frame (1027), the peel handler runs for the same 1184
frames, the family dies, the player is still in the room. An earlier pass
read all three as "never engaged" and it was the harness: the driver walks
the player in a straight line, and in a region whose arrival component
touches a border that walks out of the room before the intro finishes. The
CONTROL failed the same way, which is the only reason the reading was
caught.

**The kinstone economy reached none of them.** Minish Woods, Lake Hylia and
Mount Crenel had zero fusers between them. Worse, checking the existing
table against the ROM's own `gKinstoneWorldEvents -> gWorldEvents` chain
(`kinstone_audit.py`) showed four of Castor Wilds' five fusions do not fire
in Castor Wilds at all - KINSTONE_40's event is in North Hyrule Field,
KINSTONE_58's in South Hyrule Field, and KINSTONE_44's and KINSTONE_56's in
MINISH WOODS - and 40 and 58 were ALREADY listed against those rooms, so
the table held two rows for one fusion. The duplicates are gone, 44 and 56
moved to the woods where their chests are, and the three regions now hold
eight fusions between them. Mount Crenel also gained the fuser-spot row it
never had.

**Two stack overflows, both found by growing the tables.**
`QuickStartFuserPlacements` sized `counts` and `cands` at a literal 9 - the
spot table's row count on the day it was written, which Minish Woods and
Lake Hylia had already taken to eleven, so every run's placement pass wrote
two bytes past the end of a stack array. `QuickStartSpawnRegionFusers` had
the same shape with `hostRoom[34]`/`hostSpot[34]` against a table that is
now 41 rows, and that one was VISIBLE: the invariant checker reported four
fusers that should have been standing somewhere and were not. Both are now
sized by a stated ceiling with a compile-time assert holding the real table
under it.

### The 09/25 boss batch: the chuchu's dead window, and a second boss

**The chuchu was hittable only in four of its twelve phases.** The user's
report was "green and blue are sometimes resistant, sometimes susceptible",
and the colour turned out to have nothing to do with it - both forms measure
identically. `sub_08027AA4`, the handler that lets a weapon peel the jelly,
is not called from the tick; it is called by hand from the subAction
handlers for 1, 2, 3 and 5 and from nowhere else. Whether a swing counted
depended on which animation the boss happened to be playing.

Measured with `tools/quickstart/chuchu_windows.py`, delivering a contact on
every clear-iframe frame: **subAction 11 - the re-armour after a core hit -
took 52 frames of contacts and advanced the peel counter zero times.** The
tick now calls the peel itself whenever the body's hitType is 0x7D (the
armoured jelly) and the running handler is not one of the four that already
do. After: the same probe records 40 advances in subAction 11, and the whole
fight moves several times faster because no phase is dead any more.

**The Big Octorok is in.** It is the mode's second boss, drawn 50/50 against
the chuchu in the wave loop's boss deal. Getting it there took four separate
findings, all measured with `tools/quickstart/octorok_boss.py`:

1. *Nothing can hurt it.* Not the sword, not an arrow, not anything, in any
   phase. The only thing in `octorokBoss.c` that takes health off the body
   is the Burning sequence, and the only way into Burning is touching the
   FROZEN tail with contact source 7 - the Lantern, and nothing else.
   `COLLISION_ON` is called in exactly one place, and that place runs after
   the boss has already been hurt once. A run without a Lantern would meet a
   wave it could never clear. The family now reads weapon contacts on ANY
   piece and takes a health off the body, which drops it into the shipped
   OnDeath -> Hit chain that advances the phase.
2. *The hit was landing on the wrong entity.* Forged contacts on the body
   advanced the fight perfectly while a real sword did nothing: the body
   carries no hitbox of its own, so a swing touches a leg, the mouth or the
   tail. Reading only the body made a boss a probe could kill and a player
   could not.
3. *The intro is a cutscene that cannot run here.* It hides the player,
   teleports them to a fixed offset above the boss, takes the camera,
   disables the pause menu and then waits on them walking 30 units into an
   arena that does not exist. QUICKSTART skips it: Init goes straight to
   ACTION1.
4. *The phase change was a softlock.* `Hit_SubAction1` only counts its timer
   down once the boss has walked to a HARDCODED screen position - the middle
   of the Temple of Droplets. In an overworld room that spot can be inside a
   wall, so the timer never reached zero, the phase never completed, and the
   player stayed frozen. The timer now runs regardless; the boss still walks
   toward the spot, it just no longer waits to arrive.

Also generalised: every `id == CHUCHU_BOSS` exemption in game.c - the GFX
reserve trimmer, the enemy census, the Trilby pocket clamp, the charm that
speeds enemies up - now asks `QuickStartIsBossId`, so the next boss cannot
inherit half of them.

Measured after: a plain sword standing beside the Big Octorok takes its body
from 3 health to 2 in 300 frames, and the full eight-phase fight runs to the
death sequence with the family gone at frame 1759.

**Still open:** the harness cannot chase an eleven-piece boss around an
overworld room well enough to kill it free-roaming - it lands almost nothing
while the family wanders. That is a driving problem, not a game one (the
same driver kills an ordinary Octorok in 300 frames), but it means the
free-roam kill is unverified and the fight's real-play pacing is unmeasured.

### The 09/25 traversability audit: what the world graph does and does not know

The user asked for the inventory before the graph: every entrance, exit,
seam and room in every overworld region, and a matrix saying, for each
ordered pair, whether anyone has ever measured the walk from one to the
other. `tools/quickstart/traversal_audit.py` generates it from the
repository - `transitions.c` for doors, `gAreaRoomHeaders` for scroll
seams, `world_reach.py` for the walked survey, `overworld_paths.py` for
the port model, `region_walk.py` for the emulator legs - into
`docs/QUICKSTART_TRAVERSAL_AUDIT.md` and `docs/quickstart_traversal.json`.

The headline number: **17 regions, 416 places, 13,886 ordered pairs, and
8,981 of them (65%) with no measurement and no inference at all.** 170
places have never been priced from anywhere.

Four things the audit found that were not visible before it existed.

**`d()` conflated "free" with "no way in".** `world_reach.py`'s row
builder replaced a `None` requirement with `[[]]`, so the four rows written
to say *the survey looked and found no route* - Lon Lon's Veil Falls
pocket, Trilby's Royal Valley pocket, and the two Wind Ruins armos pockets
- were compiled into `reach.h` as FREE. The placer was being told it could
drop a step in a pocket nobody can walk into. Fixed with a sentinel
default, and `gen_reach.req_masks` now emits "never" for `None`.

**Abutment is not a seam.** The first draft read any two room rectangles
that touch as a scroll seam and invented about a dozen crossings, including
a Wind Ruins / Western Wood border. The engine scroll-walks only between
rooms of the SAME area; across areas the only crossing is a
`WARP_TYPE_BORDER` row. The audit now reports cross-area abutment
separately, as *Flush on the map, no crossing* - 38 places where the world
map looks joined and is not, each one a border we could add or a wall a
player will walk into expecting a path.

**A door is priced by the room behind it, but only when it is the only
door.** The survey records what it cost to END UP somewhere, never where
the door was. Where exactly one door leads to a priced room, the room's
price is also the door's; where several do, the survey cannot say which one
it used and the audit leaves those doors unmeasured rather than guessing.
That one rule moved coverage from 79% unmeasured to 65%.

**Where the holes are.** Wind Ruins (93% unmeasured) and Mount Crenel
(77%) are the worst, and both for the same reason: they are several rooms
joined by internal scroll seams that no survey has walked. Hyrule Castle
Garden has never been surveyed at all. Minish Woods and Lake Hylia are
better covered but their coverage is FLOOD-derived, and 27 of their places
are priced only in `unsurveyed` - a token with no run-time test, so the
placer can never satisfy it and never offers those places.

### The 09/21 batch: the three regions are actually reachable now

The 09/17 entry below claims Minish Woods and Lake Hylia were opened. They
were not, and the way that went wrong is the most useful thing in this
entry.

`QuickStartRegionOfRoom` learned both regions and containment stopped
cancelling the crossing - that part was real, and `seam_gate.py` measured
it honestly. What `seam_gate.py` cannot see is whether a crossing EXISTS:
it stages the transition itself, by writing `area_next`, `room_next` and
`transitioningOut`, then runs the containment functions over it. The
borders had been deleted from `src/data/transitions.c` outright, under
`#ifndef QUICKSTART`, each with a comment saying the region was "outside
the ring". So the gate was opened on a door that was not there, the probe
happily confirmed the policy, and the player stayed exactly as stuck.

**Doctrine: a gate probe measures the policy, never the route.** The
question "can the player get there" is only ever answered by walking.
`tools/quickstart/region_walk.py` does that now - eight legs, in and back
out of all three regions.

Restored, and walked: Eastern Hills North and South into Minish Woods, Lon
Lon Ranch into Lake Hylia, Trilby Highlands into Mount Crenel. Veil Falls'
two north borders stay deleted on purpose - that region has no pool row,
no sites and no survey.

A second thing the walk taught, which cost the first run of the probe
three of its four legs: **an overworld border is open only in bands.**
Sweeping Eastern Hills North's east edge in 64px steps, y=40 and y=104
cross, y=168 through y=360 do not, y=424 crosses again. The rest is cliff.
"Held RIGHT and nothing happened" is evidence about terrain, not about the
transition table, and every coordinate in the probe is now a measured
crossing rather than a guess.

**Mount Crenel is a full region now**, not just a set of ? rooms. It was
the odd case: its sites were blessed as pocket destinations, so the
mountain's interiors were reachable in policy while the mountain itself
had no restored way in, no ring membership and no containment once you
were on it. It now has all five of its rooms in the ring (they are joined
by the area's own scroll seams, so naming only the arrival room would have
policed one screen and left the rest open to the Cavern of Flames), and a
pool row: entrance (1000,424), which is where the restored border actually
deposits the player, and reward (872,408), ten tiles along the same
flooded component. Ten spawn points, not the usual sixteen - the arrival
ledge is 52 tiles of the room's 467 open ones, the rest of the mountain
being behind the climb, which is exactly what `reach.h` already prices at
BOMBS plus the GRIP RING.

Added while growing both: a compile-time check that
`QuickStartRegionOfPoolIndex`'s `byPool` array is the same length as
the pool. The index is taken modulo the POOL's size and read out of
`byPool`, so a mismatch reads off the end and a region answers to the
wrong ring - and nothing enforced it until these two had to grow together.

### The 09/17 batch: two regions opened, and the item pools widened

- **Minish Woods and Lake Hylia are in the run.** Both had pool rows,
  reach-table entries and content sites already; the entire seal was one
  missing case in `QuickStartRegionOfRoom`, because containment only
  passes a transition when BOTH ends are region rooms. Measured before and
  after with `tools/quickstart/seam_gate.py`: before, the three ways in
  were cancelled and every way OUT of both regions was allowed (the Minish
  caves, the Great Fairy tree, the Lake Woods cave); after, the ways in are
  open and the ways out are policed. Doctrine: **a region can be fully
  built and still be unreachable** - pool row, reach entry and site table
  all present is not the same as a door the mode will let you walk through.
  Second doctrine, from choosing the controls: the Witch Hut, Librari and
  Mount Crenel's entrance all looked like obvious "should be sealed"
  destinations and all three are correctly ALLOWED, because each is a
  content site and a site's door is blessed wherever it lives.
  Mount Crenel stays out of the ring on the user's instruction (its base is
  unmapped). Worth recording that its ? rooms are already reachable from
  Trilby as pocket sites - what Crenel lacks is a pool row, not a door.
- **Bottled items stopped evaporating.** `GiveItem` case 4 scanned all four
  bottle slots for one holding 0x20 and returned if it found none - and an
  UNOWNED slot holds 0, not 0x20, so a player with one full bottle failed
  the scan and the pickup was destroyed in silence. Now: spend an empty
  bottle, else grant a NEW bottle with the item in it, else (four full)
  overwrite slot 0.
- **Bombs grant the Bomb Bag.** Vanilla's order is bag first, ITEM_BOMBS
  only later as the "switch back from Remote Bombs" option, so a mode that
  draws ITEM_BOMBS from a pool left the player with no bag and spent the
  next bag draw granting what it should have expanded. Measured: bombs then
  three bags walks 10 -> 30 -> 50 -> 99 and caps.
- **Light Arrow and the last three sword arts** joined the draw, behind the
  Bow and the Spin Attack respectively. The risk that needed measuring was
  the pause menu - the Lantern's two ids hang its slot-fill loop and the
  bow's two share a slot - and with both owned the menu runs.
- **The last six unused ids became charms and curses**: Creeping Rot (a
  slow poison held back by rupees and kinstones), Drowned Sight (mosaic),
  Ember Haze (a dimmed screen), Duelist's Edge (+1 sword damage), Rusted
  Blade (-1), and the Whetstone (the sword beam stops requiring full
  health). `tools/quickstart/charm_batch3.py` measures all of it, 26
  checks.

Four things that batch taught, all of them the same shape - the thing that
looked verified was not:

1. **A free-flag scan that only reads macros is not a free-flag scan.** The
   six new charms were first put at 101-106 on the strength of a script
   that parsed every `GF_*` define and found a 20-wide gap. 101-173 is the
   ladder pool's block, allocated by a run-start clear LOOP that no macro
   describes. The symptom was not a crash: giving one charm lit five mask
   bits, and the poison curse drained health in the control run too. They
   now live at 94-99, the spare tail the content-site block gave back when
   it collapsed to one bit per site - and `invariant_check.py` confirms it.
   Anything allocated here must be checked against the clear loops and
   `QuickStartExtSlotFlag`'s four borrowed runs, not just the macros.
2. **Write-only registers read back as garbage.** `REG_MOSAIC` and
   `REG_BLDY` both returned 0x30b8 - the same open-bus value - so a probe
   that "read" them was verifying nothing, twice. Visual effects are
   measured on the frame buffer now.
3. **A screenshot catches what a register read cannot.** The blur worked
   perfectly and made every line of dialogue in the run unreadable, because
   the world and the text share BG0. Dropping BG0 from the mosaic set just
   removed the blur from the world. The fix - blur everything, stand down
   while a message is up - is only findable by looking at the picture.
4. **Mind what a `default: return` is standing in front of.** Creeping
   Rot's antidote was added after the charm switch in
   `QuickStartNoteFoodItem`; that switch ends in `default: return`, and a
   rupee is not a charm, so the antidote was unreachable for every item
   that could have triggered it. It measured as "the curse has no
   antidote".

**Retracted: the "Grimblade dojo health drain" was not a defect.** The
measurement was real - a parked player lost two health units over 600
frames at one spot and fourteen at another - but the cause is that the
dojo is a live ? room and the probe walked into its wave. Forcing the
site DONE and repeating both spots: zero enemies, 16/16 health over the
same window, at both. The four bodies were ROPEs, a legitimate roster row
(`QS_R_CHAFF | QS_R_AMBUSH`), doing exactly what an ambusher should do to
somebody standing still. The fourteen-unit spot is simply the one inside
the spawn cluster.

Doctrine, because this is the second time it has cost a probe: **a content
site room is a COMBAT room until its DONE bit says otherwise.** Parking a
player in one and measuring anything about their health, position or state
measures the wave, not the thing under test. `emu.poison_here` does not
help here - it only stops `here()` being confused by a stale room byte.
`qs_site_set(c, <site>, 1)` is what makes a room quiet, and any probe that
needs a still player belongs in a region room or a site that has been
silenced. (The first time was the pursuer soak, where a BOW_MOBLIN killed
the player at row 8 and the remaining sixteen rows were measured against a
frozen game.)

### The 09/16 playthrough batch (all five shipped)

Five notes from a playthrough of the difficulty-3 build.

- **Survive rooms drew wanderers.** "Stand your ground!" is the one event
  where an enemy declining to engage costs the player nothing, so the wave
  now re-rolls the difficulty pick against `sQuickStartPursuers` and only
  falls back to a flat draw from that list after eight misses. Three kinds
  the user named are deliberately absent, and the reason is measured rather
  than argued - `tools/quickstart/pursuer_soak.py` spawns every row 64px
  from a pinned, invulnerable player in the dojo: FLYING_POT runs its whole
  action chain and deletes itself after ~47 frames, FLYING_SKULL and LAKITU
  sit in action 1 forever and move 3px and 0px in 900 frames. All three
  need a spawner parent. Doctrine: **the roster soak's "alive at 600" is
  not the same question as "dangerous"** - LAKITU passed admission and is
  still inert, and on a clock a harmless enemy is worse than none because
  it holds a slot.
- **Enemies spawning behind walls the player cannot pass** (Goron ? cave in
  LLR, the bombable-wall cave in EH centre). The cause is that **"open"
  includes the VOID**: the tiles outside a room's walls carry collision 0
  exactly like its floor does, so Goron Cave's stairs room measures 67 open
  tiles of which 9 are the actual chamber. Placement is now restricted to
  the player's own connected component, reusing the pot fill's flood.
  Three things were needed to make that work:
  * Seed from the player AND his four neighbours. The arrival tile is very
    often a doorway, which reads as solid - in the Grimblade dojo a
    single-tile seed found nothing, so the rule switched itself off in one
    of the busiest ? rooms there is.
  * Bound the ring walk by the reachable set's own extent
    (`QuickStartReachMaxRing`). Without it the first three passes ground
    through ~6,500 cells each to place nothing. Measured, Goron main, 8
    enemies: **4,548,667 instructions before, 303,984 after** - sixteen
    frames of dead air at the moment a wave drops, down to one.
  * Ignore the set when the ANCHOR is not in it, and open the no-reach
    escape hatch only when reachable ground produced NOTHING. A collision
    flood cannot see a ledge, and it cannot see a diggable wall either -
    Dig Caves' Trilby room keeps its site behind one, and the invariant
    checker caught that as a regression before it shipped.
  `tools/quickstart/spawn_reach.py` is the probe, with the dojo as its
  control: 86 open tiles, 86 reachable, 8 of 8 placements on reachable
  ground, so the two Goron rooms' 290 and 58 unreachable tiles mean
  something.
- **Select with nothing to fuse now names the next step.** Select became
  the Kinstone Fusion button in this build, which is why
  `CanDispEzloMessage` is a stub - it used to be how you asked Ezlo where
  to go. `QuickStartSelectHintMonitor` takes the other half of the press,
  testing for a fuser exactly the way `sub_080782C0` does so the two can
  neither both fire nor both decline. A third hint bank (65 lines,
  generated by macro rather than authored) says region AND kind in one box,
  which neither of the existing banks could.
- **Link's House smithy keeps its furniture.** Clearing it bought no floor
  space at all: the collision lives in the room's tilemap, not on the
  entity, so sweeping the objects took the sprites and left the barriers -
  the "big invisible barriers all over the room" in the report. Doctrine:
  **deleting a furniture entity does not delete what it stands on.**
- **Minibosses re-centring.** Both spawn sites now latch a room flag the
  first time the player comes within 96px and only hold the enemy on its
  content spot before that. **Untested in-game**: the probe written for it
  could not produce an elite spawn on any scanned seed, and a green-but-
  blind fixture is worse than none, so it was deleted rather than shipped.

Open, found while verifying the above and measured identical on the
previous build, so not a regression from it: **North Hyrule Field breaches
the GFX reserve floor at difficulty 12** - 1 free slot against a floor of
2. `invariant_check.py` reports it.

### The 08/21 playtest batch (all fixed, with the doctrine each fix bought)

The user's deaths-up-to-difficulty-4 playtest surfaced eight bugs and four
feature asks; every one shipped in this pass. What each fix taught, kept
here because the lessons outlive the bugs:

- **Enemies dying on room entry with item drops (major) - three compounding
  causes.** (1) The GFX trimmer and spawn budget gated on strictly-FREE
  slots, which a settled room pins at ZERO forever (slots end up referenced
  or UNLOADED, never FREE), so the trimmer deleted one enemy every 64
  frames without ever satisfying its own stop condition. Both now count
  RECLAIMABLE slots (FREE + UNLOADED + STATUS2 - what the loader can
  actually claim). Doctrine: **reclaimable is the budget; strict-free of a
  settled room is always zero and gating on it means gating forever.**
  (2) SLUGGULA left the roster: form 0 is a ceiling-hanger that
  self-replaces with a new entity (reads as death + spawn churn), a raw
  form 1 batch self-deletes. (3) GYORG_CHILD left the roster: a boss
  escort that despawns 27 frames in without a living parent. Doctrine:
  **roster admission now requires surviving raw EXISTENCE, not merely
  spawning** - `tools/quickstart/roster_soak.py` raw-spawns every roster
  row in the quiet dojo and demands 600 frames of life; all 49 surviving
  rows pass.
- **Quest end cleared the wave and paid the region prize.** The
  wave-cleared headcount ran during a quest's population swap and read the
  empty frames around quest start/end as a legitimate clear. Two guards:
  wave-clear returns FALSE while a quest swap is active, and quest end
  latches room flag 10 which the wave loop consumes on the NEXT frame -
  because DeleteEntity effects settle a frame late and a same-frame
  emptiness check races (measured: false clear at f61 after a FAILED at
  f60).
- **Boss-spawn item drop / prizes dropping automatically after many
  waves** - both downstream of the above two: the trimmer bleed could
  empty a room (= credited clear + reward + boss roll in the same
  instant), and the churn kinds' self-deaths rolled kill drops. A 25-clear
  soak on the fixed build (2 boss spawns included) shows zero spurious
  drops. One legitimate coincidence remains by design: a first-clear
  region reward can land on the same clear that rolls a boss.
- **Performance drops** - not reproducible on the fixed build: every ring
  region plus Castle Garden and Lon Lon Ranch holds a locked 60.0 fps
  (average AND worst 30-frame window, 900-frame samples) at difficulties
  0/4/8/12, up to 40 live enemies. The constant delete/respawn churn the
  trimmer bug caused was almost certainly the felt cost. SUPERSEDED: the
  drops persisted and the real cause is segmented kinds blowing the live
  ceiling - see "The large-area slowdowns" section below.
- **Minish door lockout (ranch house west).** The 2-door obstacle sweep
  deleted every OBJECT in the room - including the MINISH_SIZED_ENTRANCE
  that is the room's only way back out (no pot inside to un-shrink with).
  The sweep now exempts MINISH_SIZED_ENTRANCE and MINISH_SIZED_ARCHWAY.
  Doctrine: **a Minish-sized entrance is a DOOR, not furniture; no object
  sweep may take one.**
- **Magical Boomerang downgrade.** Upgrades now shadow their base item out
  of the tier pool (`QuickStartTierEntryUsable`): holding the Magical
  Boomerang removes the plain Boomerang from the draw, holding the Blue
  Sword removes the Red.
- **Eastern Hills model corrected** (overworld_paths.py): the top section
  has BOTH an ENE and an ESE exit; the surveyed matrix is ENE->ESE/N free,
  ENE->W/S bombs, ESE->ENE and N->ENE Cane of Pacci, W->ENE and S->ENE
  bombs + Cane. ENE/ESE/S remain unlinked ports (same standing as Castor
  Wilds SWS).
- **Deku scrub restored** in North Hyrule Field as a shop: the prologue
  cull now replaces BUSINESS_SCRUB_PROLOGUE with a real BUSINESS_SCRUB at
  its spot, carrying one of three new QUICKSTART sales rows (heart 10 /
  10 bombs 30 / 30 arrows 30), re-rolled per room entry, start-revealed
  (no shield duel gates the shop). The hearts offer is custom string 228,
  which chains via the vanilla mechanism (`\x07` jump) into the shared
  "Sure / No, thanks" prompt - **the choice markup in that chained prompt
  is what arms a purchase**; an offer text that never reaches it can never
  sell. The scrub is kind ENEMY, so one predicate
  (`QuickStartEntityIsShopScrub`) exempts it from the wave-cleared scan,
  the alive counter, the trimmer's victim pick, and the scav quest's
  swap/pack-marking. The prologue's orphaned scene prop and its carved-
  open hedge tiles (placeholder glyphs outside the cutscene) are cleaned
  with the same RestorePrevTileEntity repair the scene's own resolution
  uses.
- **Trilby's hidden pool** (behind the dig cave's bombable wall - vanilla's
  Mitts Great Fairy fountain) is content site 59, with TRIL ownership.
  Appended at the site table's END so no existing site's flag-block index
  moves; 2 of the 61-slot ceiling remain.
- **Switch prize puzzle retuned**: per-tile slack 18-difficulty (was 22),
  ~1.3x a straight walk at difficulty 0 and ~1.07x from 3 up - and every
  pull that opens the window drops a pressure pack around the cage
  (beetles + Bobombs, 2+1 at diff 0 to 4+3 at 12), guarded by live-count
  so pull-spam cannot flood but a killed pack re-arms.
- **Vanilla small chests restocked from our economy.** Small chests are
  TILE entities (gSmallChests, loot in the entry's `_2`), invisible to
  every object sweep. `QuickStartRestockSmallChests` (room monitor,
  unconditional) swaps each freshly-registered entry's item for a 60/30/10
  drop draw, marked in the unused `_7` byte; chest visuals/persistence
  stay vanilla, lottery injections are skipped by their reserved flags.
  Surveyed live: Castle Garden ships two, Western Wood South one.

Probe doctrine banked along the way: gate_probe-style switch flips write
the switch entity's frameIndex (+0x1e); BEETLE is enemy id 7 (not 5) and
BOBOMB 0x22 - filter ids from enemy.h, not memory; and a transient
HP->0-for-one-frame on STALFOS is its collapse mechanic, not a death.

### The second playtest batch (all shipped)

- **Tingle siblings at their vanilla stumps.** Three now, not one, each
  at his sibling's own vanilla entity placement: Tingle in SHF
  (0x3b8,0x118), Ankle in LLR (0xb8,0x108), David Jr. in Trilby
  (0xb8,0x78); Knuckle's stump is Lake Hylia, outside the ring. Fusions
  KINSTONE_2A/2B/2C (one red-piece family, as vanilla); each pays a
  heart container at the player's feet. They no longer draw from the
  fuser scatter or consume its slots. NOTE: three heart containers per
  run is richer than the old one - retune the payout if it plays too
  generous.
- **Tingle fusions skip the world-event cutscene.** KinstoneMenu_Type2
  consults game.c's exported QuickStartKinstoneIsTingle and closes the
  menu like a fusion with no event, so a tingle fusion cuts straight to
  the item drop instead of panning to the Goron Cave. Goron unlocks
  stay on the ZELDA fusers (25/26/2F walls + 29 entrance), untouched.
- **Region clear rewards drop at the player's feet**, snapped to open
  ground, with the true landing spot recorded in gSave.reward_drop_x/y
  (carved from filler22) for the exact-coordinate confirm scan. The boss
  spawn and the Earth Element keep the fixed reward spot - setpieces.
- **The Lost Woods maze is per-run random.** Route = pure function of
  gSave.run_seed, five steps from {Up,Right,Left} (Down = the give-up
  border, never drawn); vanilla's fixed alternate route compiled out.
  The sign system tells the truth for free: sign text is bound to tile
  POSITION (Up@0x49, Right@0x14b, Left@0x18c, sign tile type 374), so
  the progress painter stamps the position whose word IS the current
  step. Each pass's Ghini is swept and replaced by one level 4/5 roster
  draw. Walked end to end: wrong step resets, five correct solve, the
  north border delivers to RV-middle at (0x78,0x278).
- **Probe doctrine:** ROOM_HYRULE_FIELD_LON_LON_RANCH is room FIVE, not
  2 - a warp to (3,2) lands in a different Hyrule Field room that
  happily settles and spawns waves, which cost half a day chasing
  'missing fusers'; AREA_ROYAL_VALLEY is 9. Take room ids from
  parse_tables, never from memory. The maze's progress lives in
  gArea's bitfield byte at +0xd (unk_0c_1 = bits 1-3, unk_0c_4 = bits
  4-7), and gRoomVars (QS room flags included) is wiped on EVERY
  scroll-load - which is what makes a room flag a per-pass latch in
  scroll-looping rooms.

- **Item-drop ? rooms "never pay" (user report, PARTLY EXPLAINED).** The
  reward audit (Aug 2026) found and fixed the draw bug behind the related
  "never seen a pastry" report: the pick index was `seed / 10` on a 6-bit
  seed, so it only ever spanned 0..6 and no tier could reach past its
  seventh usable entry. That made all 13 charms, and the late rare
  entries, unreachable for every seed in every room. Now spread across the
  whole list. Whether it also explains "never pay" is untested - the items
  themselves demonstrably spawn AND grant (a 34-item sweep confirmed every
  reward, charm included, spawns as a floor item and is collectable), so
  what remains is the live-play question: walk in through the real door and
  watch the item's entity lifetime, plus one playtest asking whether a
  floor heart piece simply doesn't read as a payout. **The cheap insurance
  has shipped**: every reward this mode places now twinkles
  (`QuickStartSparkleRewards`, vanilla's own `CreateSparkleFx` on a
  staggered cycle, scoped to ENT_PERSIST items so vanilla room pickups stay
  quiet). If the report was ever "I did not notice it", that is answered;
  if it persists, the remaining cause is entity lifetime and the next step
  is the live-play watch.
- ~~Castle Garden runs out of GFX sheets at difficulty 4~~ **FIXED.** It
  arrived with the wave rework (six-kind waves and a 12-sheet budget
  replaced a hard 3-kind cap that used to keep this room comfortable) and
  was confirmed pre-existing by building the previous commit and getting
  the identical failure. Traced before it was fixed: at difficulty 4 the
  free-slot count sat at ZERO for frames 0-58 while the room loaded its
  own furniture alongside the wave, then settled at exactly 2 - which is
  `QUICKSTART_GFX_HARD_FLOOR` itself, i.e. no headroom at all, while
  every other region ran 8 to 31 free. The fix is the per-region sheet
  budget the composition study named: Castle Garden's wave now spends 8
  sheets instead of 12. Free never drops below the floor now, and the
  checker's GFX tier passes all eleven regions.
  Two things worth keeping from the diagnosis: the GFX slot struct is 12
  bytes with a state nibble at +4 (a slot is used when that nibble is not
  0/1/2), and reading it any other way produces numbers that look healthy
  and are wrong - a first pass at stride 8 reported 23 free slots where
  the checker correctly saw 0. And a short sheet budget costs VARIETY,
  not difficulty: density and the caps are untouched, so the same number
  of enemies spawn from fewer sheets.
- **Boss death machinery family-scoping (#125) - the claimed softlock
  DOES NOT REPRODUCE on the current build.** The claim ("a simultaneous
  dual kill softlocks") predates the compaction that ate its analysis, so
  it was re-tested from scratch: two full families spawned side by side,
  every piece weakened to 1 hp, both killed through the real damage
  pipeline within the same quarter-second - all ten pieces tear down,
  nothing lingers, the player stays mobile, and the wave loop resumes
  (it rolled a fresh legitimate boss two rooms later). What that run
  does NOT cover: a dual kill of two ENGAGED bosses, because scripting a
  real kill of even one engaged boss is still unsolved (see the
  boss_region entry). Until that exists, #125 is DOWNGRADED from "hard
  blocker" to "needs a reproducing case": no fix will be written against
  a failure nobody can produce. The audit of the QUICKSTART-side sweeps
  found them already family-safe by construction (they match on id, not
  on a singleton, and the one Helper block is per-family heap).
- ~~Some Minish holes/entrances don't work (#103)~~ **FIXED, root cause
  found** (user, Aug 2026, pointing at the hole on North Hyrule Field's
  east side: "a hole in the ground that Link falls through as mini link...
  the Minish room that is not working").
  **A Minish hole is not a door and has no Transition row**, which is why
  every exit-table sweep this project has run - the #102 Minish sweep
  included - walked past all ten of them. It is room-property data driven
  by `SpecialWarpManager`: the room's entity list carries
  `manager subtype=0x6, paramA=N`, property N is a list of
  `exit_region_raw` boxes, each box names an `exitIndex` into the room's
  own property table where an `exit_raw` gives the destination, and the
  manager fires `DoExitTransition` when a Minish-sized player stands in
  the box. `tools/quickstart/minish_holes.py` walks that chain and prints
  every hole in the ring with where it goes.
  **The holes were never broken - all ten fire.** Seven landed in rooms
  this mode had not blessed, and
  `QuickStartEnforceFieldRegionContainment` cancelled the transition the
  same frame it started. Falling in and landing nowhere is exactly what an
  unblessed destination looks like from the player's side. Castle Garden's
  three holes were already content sites, which is precisely why its holes
  always worked and nobody else's did.
  **Five are now content sites** - NHF east (`MINISH_CRACKS_EAST_HYRULE_CASTLE`,
  the user's), NHF west (`DOJOS_TO_GREATBLADE`), Lon Lon's Minish path and
  its north crack, and Trilby's Knuckle house. Each is a dead-end pocket
  with one border back to the region room its hole is in, so blessing them
  opens no route out of the run; all five are checker-verified "landed,
  spots OK, 1 chest spawn verified". The two beanstalk climbs stay out for
  the same reason the beanstalk fusions do - they leave the ring.
  **Proven, not assumed:** NHF's west hole and Eastern Hills Center's
  beanstalk hole have identical bitfields and fire by the same manager. In
  the same build, the one whose destination is now a site drops the player
  through; the one that is still unblessed is cancelled and leaves them
  standing in the field.
- ~~Trilby Highlands' northwest ladder is a one-way trap~~ **FIXED**
  (user report, Aug 2026). Measured first: Trilby's northwest holds a
  raised pocket at tiles tx 2-12, ty 7-12, and a collision flood puts it
  in a component of its own - 44 tiles against the main room's 334, with
  nothing joining them. Walking every direction from inside kept the
  player inside. The Mole Mitts dig cave's mouth is IN that pocket, and
  vanilla's cave exit landed at (0x88,0x78), back in the pocket - so the
  cave was not a way out, it was the pocket's only furniture. The cave is
  now the descent: its overworld exit lands at (0x98,0x268), a spot
  vanilla itself uses for this region's other cave exit, so it is proven
  walkable and in the main body. Verified: walking out of the cave now
  puts the player at local (152,616), clear of the pocket.
  **The general shape, for the regions still to come:** leave the climb
  alone and make the pocket's cave the way back down. One retargeted
  transition row per region, no new machinery.
- **Trilby's NW enemy offset (120,24) sits in an isolated pocket**; **Lon
  Lon Ranch's top-middle pocket is unfenced** (no walked gating box yet -
  the user paused zone-gating pending their own walk). Both are data
  fixes waiting on the same harness.
- **The reachability harness (#81) is slow and crashes mgba** after
  enough reboots (worked around by process chunking, still slow). It
  gates the two items above; batch the fix with the next budget-harness
  work.
- ~~A Gyorg boss was in the Elite pool~~ **REMOVED** (user, Aug 2026:
  "this enemy is usually larger than the room and it really breaks the
  mechanics"). It was `ENEMY_64` - the enemy enum puts it at 0x64,
  directly after `GYORG_FEMALE_MOUTH`, and its handler calls into
  gyorgMale's, so it is a Gyorg boss part drawn at boss scale. It probed
  as a legal 36hp spawn, which is how it got in; that probe measured
  whether it spawns and dies, not whether it FITS. Its live-cap row went
  with it. The lesson generalizes to the rest of the roster: admission
  needs a size gate as well as a spawn gate.
- **Enemies still outside the roster.** The Aug 2026 expansion probed and
  admitted 16 new kinds, taking the tiers from 41 to 57 of the game's 102
  enemy ids. What is still out, and why: the Vaati/Mazaal/Gleerok/Gyorg
  macros and Octorok Boss (multi-entity set pieces - Octorok Boss probed
  at 10+ entities per placement and is lantern-only), Wall Master (warps
  the player to a dungeon entrance our rooms do not define), the trap and
  furniture kinds, and Flying Skull (health 255 with no death arm found in
  its handler - excluded until someone can show what kills it). Anything
  admitted from here should clear the same two gates: the spawn probe
  (`enemy_spawn_probe.py` pattern) and the killability read.
- **First run on a brand-new save is fixed** (nothing has happened yet to
  vary the seed). Accepted as fine; noted so nobody rediscovers it as a
  bug.
- ~~Croissant charm launches Link through walls when rolling~~ **FIXED**
  (user report, Aug 2026: "when the player rolls the sprite jumps forward
  many frames, sometimes clipping the player through tiles and out of
  frame"). The walk-speed charm bumped `gPlayerEntity.base.speed` in place
  every frame inside UpdatePlayerMovement, trusting that the walk state
  re-derives speed each frame first - but PlayerRollUpdate only re-derives
  on frames 0-3 of its animation cycle and calls UpdatePlayerMovement
  every frame, so during a roll the bump compounded 1.5x per frame,
  overflowed the Q8.8 s16 speed, and the resulting hundreds-of-px steps
  tunneled through collision. Now boost-move-restore: the 1.5x applies
  around the position integration only and the field is restored after,
  so it cannot compound in ANY player state. Verified live: the walk boost
  still measures exactly 1.5x with no residue in the speed field, and
  twelve consecutive integrations at roll speed leave it byte-identical
  (the old code made that 130x and an overflow). Doctrine: **a per-frame
  multiplicative buff must never persist into the field it scales** -
  "some state re-derives this" is an alibi that holds exactly until the
  one state that doesn't.

### The large-area slowdowns: reproduced, diagnosed, and FIXED (Aug 2026)

The user's report: big framerate drops in NHF, SHF and Lon Lon persisted
after the enemy cap was dropped, "indicating that it wasn't the enemy
count OR variety." Reproduced under cycle-accurate timing (the tick-skip
metric reads the game's true hardware frame rate), so it is NOT the
user's emulator. The bisect - one variable at a time, difficulty 12 -
acquitted every suspect but one:

- **QS room monitors, ground-item litter, area size: innocent.** Empty
  NHF holds a locked 60.0. 24 ground items on the floor: 60.0. The same
  24 enemies in NHF and in a tiny cave: 60.0 both. (The earlier battery's
  "litter drags fps" reading was confounded - it ran on top of a
  leftover wave.)
- **Raw headcount below the ceiling: innocent.** 28 keese, 38 keese,
  even 48 keese standing still: 60.0 flat. Twelve of ANY single roster
  kind: 60.0.
- **Total live entities past ~45, plus scrolling/combat: guilty.** The
  real NHF entry wave at difficulty 12 measured 41 live enemies - 59.9
  standing still (borderline), 54.5 avg / 38 worst while fighting, and
  43.5 at 51 / ~31 at 55. The skip cadence at the floor is exactly the
  alternating-frame "halved fps" the user sees.

**Why 41 live enemies exist under a 28 ceiling:** the frame-budget cap
(`QUICKSTART_MAX_LIVE_ENEMIES` 28, set in the previous performance round)
clamps the wave's PLACEMENT count against what is alive at deal time -
but a placement is not an entity. Probed one-by-one, five roster kinds
multiply after the clamp: **MOLDWORM x9, MADDERPILLAR x7 (already
live-capped to 2), MOLDORM x4, ENEMY_50 x4, BOMB_PEAHAT x2, RUPEE_LIKE
x2** - they are segmented chains (or spawn a partner), every segment a
full enemy entity the frame must update, collide and draw. Censused at
NHF entry, difficulty 12: the wave dealt 16 placements (8 red chuchu + 8
moldorm) and the moldorms alone became 32 entities - 40 live, 143% of
the ceiling. Once over, the next deal's headroom is zero so the room
HOVERS above the cap until enough segments die; and each 1-placement
top-up can itself be a x4/x9 draw. That is also why dropping the cap
changed nothing: the cap held perfectly - in placements.

**The fix SHIPPED** (the turn after the diagnosis): every spawner now
charges each placement its measured entity cost against the room's live
budget (`QuickStartKindEntityCost`: moldworm 9, madderpillar 7, acro gang
6, moldorm 4, enemy_50 4, bomb peahat 2, rupee like 2, everything else 1).
The wave dealer swaps an unaffordable kind for a loaded kind that fits -
the same redirect shape the live caps use - and the single-kind placer
divides its count by the kind's cost (floored at one placement so miniboss
and Lost Woods set pieces can never wedge their rooms). Verified on the
same seed that produced the 41-entity NHF entry: the identical
moldorm-heavy draw now lands at exactly 28 entities, and the sword-mash
measurement went from 54.5 avg / 38 worst to 60.0 / 58.0.

Alongside it, the per-region maxEnemies hand caps are RETIRED for a
size-scaled ceiling (`QuickStartRoomEnemyCeiling`: 14 + squares/50, capped
at the hardware 28) - the user's brief: the largest continuous areas carry
the most enemies, the small rooms still read busy. NHF gets the full 28,
SHF/Lon Lon 27, WW North 26, the mid rooms 18-23, and the smallest shelves
15-16 where the old hand caps starved them at 5-9 (measured post-fix:
Ruins entrance 8 entities vs its old cap of 5, WW Center 11 vs 9). Two
constraints still bound small-room fights: the difficulty-sloped GFX spawn
cap (16 placements at difficulty 8+, a sprite-table property) and each
room's verified-spot pool.

**The spot-survey round then grew the eight skimpy pools** (+61 spots:
EHS 9->16, EHC 15->26, EHN 20->34, WW South 14->20, WW Center 11->22,
WW North 24->38, Ruins entrance 4->5, Ruins below 12->17). Method worth
keeping: flood from the region entrance over open ground PLUS tiles the
ROM's own `QuickStartTileIsBush` confirms as the cuttable class (bushes
join components - the player cuts through - but no spot stands on one);
every candidate needs a strictly-open 3x3 and a TRUE from the shipped
`QuickStartTileHasElbowRoom`, called in the running game. The
bush-verified flood reproduces the recorded room surveys (EHS 258 tiles
vs 265 recorded), and the shrub bridge is NOT trusted outside the Hyrule
Field tileset - the Ruins rooms got a strict open-ground flood, which is
why their hauls are small: the Ruins entrance genuinely has 12 elbow-room
tiles, and its floor, not its ceiling, is the limit. Measured after: EHN
and WW Center enter at exactly their ceilings (23 and 16) at 60fps.

The survey also flushed a second budget race the small ceilings made
visible: the Ruins quirk hook deletes its vanilla armos garrison in the
same monitor pass the first wave deals, DeleteEntity corpses keep their
kind byte until next frame's cleanup, and the garrison-counting budget
dealt a 2-enemy wave into what was about to be an empty room.
`QuickStartCountRegionEnemies` now skips corpses by the engine's own
deleted test (prev < 0). Measured after: Ruins-below entry went 2 -> 7
visible entities with 12 of its 16-entity budget charged (an Acro gang
rides coiled as ONE entity until it bursts, and bomb peahats pair) - the
budget is honest even when the room looks sparser than it is. The Ruins
entrance still varies with the archetype roll: a lone-heavy shape deals
one strong body on some seeds, a fuller shape deals its five spots.

Measurement doctrine that made this findable:
`scratchpad/multiplicity.py`'s spawn-ONE-and-count is the admission gate
any future roster row should clear; the old entrance-spot fps probe
passed the broken build because it sampled rooms whose draw happened not
to include a multiplier.

### The Castor Wilds batch (Aug 2026, all shipped)

Five user reports off the first Castor Wilds playthroughs, all fixed in
one pass:

- **The statue passage stayed blocked despite the pre-fused kinstones.**
  The fused bits alone are not the passage: the statue NPC stamps the
  bottom-left tiles (1,58)-(3,59) solid whenever `HIKYOU_00_SEKIZOU` is
  unset (castorWildsStatue.c), and vanilla only sets that flag at the end
  of the rock cutscene the three fusions trigger - which pre-fused bits
  skip. Run start now sets the flag the cutscene would have
  (`SetLocalFlagByBank(GetFlagBankOffset(AREA_CASTOR_WILDS), ...)`).
  Verified: all six passage tiles read open, statues stand in their
  stepped-aside pose, art intact.
- **The Wind Tribe tower's front door rendered as a black box.** The old
  fix stamped `TILE_TYPE_0` over the doorway - the painted-tile trap,
  again (type 0 has no art in that tileset). The block was never ours to
  carve: `sub_StateChange_WindTribeTower_Entrance` stamps SPECIAL_TILE_114
  over the doorway whenever the `WARP_EVENT_END` story flag is unset. Run
  start sets the flag; the room draws itself open. Verified: walked out
  the front door to Cloud Tops in 60 frames, doorway art vanilla.
  Doctrine, third strike and now law: **when a vanilla room hides or
  shows tiles, find the flag its StateChange keys on - never repaint.**
- **Nine unwired doors and holes are ? rooms now.** Castor Wilds' five
  Minish holes (the Bow path with both its holes, three cracks), the
  Scarblade dojo hole, Swiftblade I's grave dojo, the Minish water cave
  off the south-east door, and the Wind Ruins entrance crack. The site
  table was FULL at its 61-site flag ceiling, so these are the first
  EXTENSION sites: site indices 61+ route their 13 bits through free
  window runs (208+, 496+, 617+, 658+) plus the head of bank 11's retired
  wave-counter range (QsCheckSiteFlag/QsSetSiteFlag; capacity 9, all
  inside existing run wipes, flags tier green at 1487 claimed bits).
  Spots surveyed per room with origin correction - DOJOS and MINISH_CAVES
  share multi-room pixel grids, and a flood keyed on room-local arrival
  coordinates reads walls there (the survey now floods from the player's
  settled tile).
- **Castor Wilds has kinstone fusers now** (user: none spawned there at
  all). Five fusions, every payload inside the region: KINSTONE_56/57/58
  are the hole-reveal fusions for the region's own Minish cracks - fusing
  IS how those new ? rooms open - plus KINSTONE_40 (west-edge pocket) and
  KINSTONE_44 (the Scarblade hole, whose world event also pays the Fast
  Spin scroll). All shapes 16-18, pieces the droptable mints. Nine
  scatter spots drawn from the region's verified enemy-offset grid.
  Verified: five fusers stand on scatter spots at region entry.

### The Castor Wilds / Wind Ruins second batch (Aug 2026, shipped)

- **Castor Wilds spawned everything in one corner.** The first survey took
  the north-east dry bank for the whole region: 28 spots in a corner of a
  63x60 room, `roomSquares` 244. Re-flooded whole, the Wilds are 1933 open
  tiles in 33 components - two of them the map: the arrival's northern
  landmass (644 tiles) and the southern one (1078), with nothing joining
  them on foot. The grid is **72 spots** now (the spawner's own index
  ceiling, so nothing is truncated): 46 across the north, 26 across the
  south, `roomSquares` 483. Measured with gear: waves span local y 71-942
  across both islands; without, they stay north.
- **The sludge crossing is boots OR cape.** `QuickStartGatedZone` grew a
  trailing `altItem`, so one zone can name two keys - the south landmass
  is gated on Pegasus Boots or Roc's Cape rather than whichever one the run
  happened to draw. (Trailing field, so every existing row is untouched.)
- **The last two Castor cave doors are ? rooms**: the Darknut hall (the
  user named it) and the south cave, surveyed room-local at 34 and 67
  tiles. Extension capacity went 9 -> 11 sites by widening the bank-11
  routing run and extending that bank's run-start wipe to 173 (174 is the
  seed pin and stays).
- **The Wind Ruins' sub-areas are populated.** Like Eastern Hills and the
  Western Wood, the Ruins are one area cut into six seam-joined rooms, but
  only two are pool regions and the pool is at its 16-row 4-bit ceiling.
  So satellites: a small table of (area, room, offsets, squares) that
  fills a seam neighbour once per visit off the same tiered group spawner,
  with no reward, quest or wave state of its own - the hub roof's shape.
  Beanstalk, Tektites, Ladder-to-Tektites and the Fortress approach all
  deal 2-5 enemies now where they used to be empty.
- **The inn's chests were free loot.** The blanket small-chest restock was
  filling all three, so the player could walk upstairs and open them
  without renting a bed. The restock skips the inn now; the chests are
  sealed at run start through the same local flags `SpecialChest` reads to
  delete itself; and paying deals exactly one - 50 rupees a COMMON, 200 an
  UNCOMMON, 500 a RARE - re-arming on the next purchase since beds repeat.
- **Still open from this batch**: `ROOM_DIG_CAVES_1` and `_2` (the
  suspected dirt-filled caves) read zero open tiles on a cold warp, so
  either they need their entrance's own load path or they are unused
  rooms. They want a walked check from the overworld mouth before being
  wired, exactly like the Trilby dig cave got.

### Hub polish + the Western Wood brush fusions (Aug 2026)

- **The wind-crest sign was in the doorway's line.** The tower door sits at
  Cloud Tops local x 488 and the drop hole is straight south of it, so the
  sign at (488,440) was standing in the path every run took after the item
  draft. Moved to (552,456) - still beside the crest, off the axis, and on
  a tile with full elbow room (the first candidate, (568,456), was open but
  pinched, which the shipped predicate caught).
- **Three vanilla chests removed** (user report): the hub shop's, the two
  behind the spawn room's display case - which also stole the case's own A
  press, since a chest registers as an interactable and won that contest -
  and the forge chest in Link's house. Sealed at run start through the same
  local flags `SpecialChest` reads to delete itself, the mechanism the inn
  chests already use. The bedroom's three lottery chests are ours and stay.
- **The Western Wood brush fusions reveal ground, by design** (research
  answer). Those fusions are `WORLD_EVENT_TYPE_6`, and its handler
  (`sub_08018AB4`, kinstone.c) does exactly one thing: while the fusion is
  UNDONE it stamps a 4x3 patch of brush art over the spot, bottom layer and
  top. Fusing does not add anything - it stops the stamp, so the map's own
  ground shows through and the patch becomes passable. There is no entity
  load, no transition, no dig tile and no chest anywhere in the event data,
  which is why nothing is behind them: in vanilla the payoff is the SHORTCUT
  itself, not a treasure, and nothing needs digging up.
  **What went on them: BOTH, rolled per run** (the user's call). Each of
  the two brush patches pays out once, in one of two moods decided by an
  avalanche hash of (run_seed, kinstone id) - so the two can differ inside
  a run and both differ across runs, with nothing stored:
  - *reward* - a common-or-uncommon draw lying in the clearing.
  - *challenge* - an UNCOMMON draw with a pack of this difficulty's own
    enemies ringed around it (3 + difficulty/4). The prize is placed WITH
    the guards rather than behind them, so there is no clear-detection to
    get wrong and nothing is lost by leaving mid-fight: come back and the
    pack re-deals around a prize still lying there.
  Built on the Tingle payout's exact shape (poll `CheckKinstoneFused`, pay
  once per patch via a bank-11 paid bit, deliver through
  `QuickStartRewardDelivered`), with its own Ezlo line per mood (strings
  237/238). Verified across pinned seeds: reward/reward, challenge/
  challenge and a split run all pay at the right patch coordinates with
  guards only in challenge mode. One honest degradation: the guard pack
  goes through the same entity-cost budget as everything else, so in a room
  already carrying a full difficulty-12 wave the guards may not fit - the
  prize still lands, the clearing is just quiet.

### ? event variety: the roll was fair, the TABLE was not (Aug 2026)

User report: "a noticeable lack of variety in ? events... I think I only
received pot rewards for every room I entered." Measured before changing
anything - forcing every site's roll across pinned seeds and reading the
dealt kind back out of its flags - and the pickers themselves were clean:
the small pool's four kinds came out near-even, the engine's own
`Random() % 4` is well distributed (checked against the real generator,
`gRand = ror(gRand * 3, 13)`), and no kind was starved by the unlock
fallback. The bias was structural:

- **57 of 72 sites were `QUICKSTART_KINDS_SMALL`**, and SMALL's pool is
  the four quiet kinds only. Miniboss, gauntlet, gate puzzle and fairy
  rooms live in the LARGE/ANY pools, which ten sites had between them - so
  a run realistically never met one.
- **Three of the small pool's four kinds are "collect a prize out of a
  container"** (item drop, pot lottery, chest lottery), so even a fair
  roll produced the same texture three visits in four.

Two fixes, both measured:

1. **Reclassified by measured floor space.** Every site room was flooded
   from its own content spot and its tiles with full 3x3 clearance
   counted; the eleven SMALL rooms with 20 or more went to `KINDS_ANY`
   (Swiftblade's dojo alone has 52). Cramped rooms stay SMALL. ANY sites:
   7 -> 18.
2. **FAIRY joined the small pool**, weighted 1/9 against 2/9 for each of
   the four originals - it needs almost no floor and is the one small-room
   kind that is not a prize to pick up. A flat fifth measured at 17% of
   all sites, which is more free healing than the economy wants; 1/9 lands
   it at 11%.

Measured after, same method, 288 site rolls over four seeds: pot 22%, NPC
19%, item drop 16%, chest 15%, fairy 11%, miniboss 10%, gate 4%, waves 4%.
**Container-prize share 70% -> 53%; combat/puzzle/fairy 14% -> 28%; all
eight kinds now appear in every seed.**

### The combat rebalance: rare fairies, no free prizes, gauntlets everywhere (Aug 2026)

The follow-up to the variety pass above, and the user's spec verbatim:
"bias fairy rooms down - these should be considered rare events...
completely eliminate rooms that just drop a prize immediately, except for
the central boomerang room in NHF... increase the amount of combat style
rooms (waves, mini bosses, survive n seconds)... we can add in the 'wave'
and 'survive N seconds' type to the small rooms, but we shouldn't put mini
bosses in those rooms. Don't use Ravens for wave or survive N seconds type
spawns."

Five changes, all in the three kind pickers plus the wave spawner:

1. **`QS_EVENT_ITEM_DROP` is out of every draw.** It survives at exactly
   one site - the Boomerang chamber's central staircase
   (`QUICKSTART_KINDS_RARE`), which is gated behind four kinstone fusions
   and pays a RARE item for them. Earning a free prize is fine; tripping
   over one is not. The unlock fallbacks mattered as much as the draws
   here: all three pickers used to degrade a locked kind to the item drop,
   which would have quietly reinstated it for any save that had not earned
   the lotteries yet. Small now splits its fallback between NPC and the
   gauntlet; ANY and LARGE fall back to the gauntlet.
2. **The gauntlet joins the small pool** at 6/16, which brings the survive
   clock (one combat visit in three, decided per visit) and the
   stripped-kit handicap (one gauntlet in four, extra bit 6) into cramped
   rooms with it - one kind added, three textures gained. The MINIBOSS
   deliberately stays out of SMALL: a set-piece body needs room to circle.
   That inverts what the size gate is for - it used to separate combat
   from quiet content, and now it holds back only the miniboss and the
   gate puzzle, the two kinds that genuinely need floor.
3. **ANY went to half combat** (4/16 waves + 4/16 miniboss) and gave the
   gate puzzle 3/16; those eighteen sites are the only ones with floor for
   a set-piece fight and they were spending a third of their draws on a
   dropped prize or a fairy. LARGE is 13/16 combat.
4. **FAIRY is 1/16 in every pool** (it was 1/9 in small, 1/4 in large),
   measured at 4.5% of all sites - the user's "rare event".
5. **No Ravens in a gauntlet or on a survive clock.** A CROW flies a wide
   erratic circuit and will not commit to the player, so a wave of them is
   dead air against the clock and a stalemate in a cramped room.
   `QuickStartSpawnWave` re-rolls up to four times rather than
   substituting outright, so the wave still gets a difficulty-appropriate
   draw; only a run of rolls that all land on the bird falls back to a
   beetle.

One safety net came with #2: a wave that places nobody reads as instantly
cleared, and three of those in a row hand the reward over for free. That
was theoretical while gauntlets lived in roomy sites; with cramped rooms
rolling them, `QuickStartSpawnWave` now puts one body on the content spot
itself if the ring placer comes back empty.

**Measured after, 201 site rolls over six pinned seeds** (each seed walked
into every site room, kind read back out of its own flags):

| kind | share | | kind | share |
|---|---|---|---|---|
| waves | 26.9% | | pot lottery | 11.9% |
| NPC | 17.9% | | chest lottery | 11.4% |
| miniboss | 16.9% | | gate | 7.5% |
| | | | fairy | 4.5% |
| | | | item drop | 3.0% |

Combat is **43.8%** of all sites, up from 14%. Every one of the six item
drops is the RARE boomerang site - the kind appears nowhere else. No SMALL
site rolled a miniboss in any seed. 11 of the 54 gauntlets (20%) carry the
stripped-kit handicap.

Two side checks, both on the same build. Forcing eight of the tightest
SMALL rooms to `QS_EVENT_WAVES` and watching each for eight seconds: all
eight spawn a four-body wave and hold it, so the cramped-room gauntlet is
a real fight rather than a walkover. And across 92 sampled wave-room
visits at difficulties 0 and 8, a Raven appeared exactly zero times
(average 4.6 bodies per wave).

One fix fell out of the rebalance. The invariant checker's "a 2-door
room's entrance must be open floor" rule started failing on
`ROOM_VEIL_FALLS_CAVES_EXIT`: with the new weights that room drew the pot
lottery on the default seed, and the field reached the arrival tile - a
pot the player has to break before they can leave by the door they came
in. The pot layout anchors on wherever the player is standing when the
room settles, which is not always that doorway, so the arrival tile is now
denied in the reachability set the two fill passes share
(`QuickStartPotRoomKeepClear`). Denying rather than deleting matters: the
counting pass and the spawning pass have to see the same field, or the
winner index lands on a pot that never spawned and the room is
unwinnable.

### Travelling fusions, and fuser sprites that actually move (Aug 2026)

Two things, both from play. "The Zelda sprites always spawn into the exact
same positions and it gets a bit boring", and a new mechanic: "when the
player fuses kinstones with a Zelda sprite, the place it unlocks can be up
to 1 world region away... sprites in EH can unlock things in Lon Lon Ranch,
NHF sprites can unlock things in Trilby Highlands".

**Why the positions never moved.** The old rule was
`slot = (indexInRegion * 4 + a 4-bit run roll + roomIndex * 2) % 9`. Four
and nine are coprime, so no two fusers in a room ever collided - but the
whole expression is one fixed order with a per-run STARTING POINT. North
Hyrule Field's six fusers took the same six spots in the same sequence
every run, rotated. Sixteen rolls, nine rotations, one arrangement.

It is a real permutation now: a seed-derived STEP through the nine spots
(always coprime with nine, so still injective) plus a seed-derived offset.
54 distinct layouts per room instead of 9 rotations of one.

**How a fusion travels.** A fusion's payload is vanilla world-event data
and fires where `gWorldEvents` says it does, so what moves is the SPRITE:
the sprite offering the Trilby fusion may be standing in North Hyrule
Field. Candidate hosts are the fusion's own room plus every fuser room
whose named region is adjacent on the map graph - the same
`sQuickStartRegionAdjacency` the element's hiding place already uses - so a
fusion can still turn up exactly where it always did.

Three rules keep it from breaking a run:

- **Castor Wilds exports only.** Its region is a swamp crossed with the
  Pegasus Boots or Roc's Cape, so a Western Wood fusion hosted there would
  be unreachable until the player finds one. Fusions homed in the Wilds may
  travel out; nothing travels in.
- **Nine per room, the spot count.** A fusion that would be the tenth falls
  back to its home room, then to any room with space. 34 fusions, 81 spots.
- **One ordered pass.** The whole assignment is resolved in a single pass
  over the table with a live count per room, which is what makes the answer
  identical no matter which room the player is standing in when it is
  asked. Anything less than that and a fusion could exist in two rooms, or
  neither.

Measured over three pinned seeds: all 34 fusers standing in every seed, and
the spread moves a long way run to run - North Hyrule Field hosted 8, then
3, then 3; South Hyrule Field 3, 5, 6; Trilby 4, 5, 7; Castor Wilds 4, 2, 2
(never more than the 5 it homes, as designed). Spot indices differ per seed
in every room.

The invariant checker's fuser tier moved with it: a room's population is a
per-run draw now, so "as many occupied spots as fusers homed here" is no
longer the invariant. Every spot room is walked (not just the ones that
home a fuser), every spot is still verified reachable and open, and the
count check is global - all 34 fusions standing somewhere, exactly once.

### The Pacci drop: Castor Wilds and the Wind Ruins need swamp kit (Aug 2026)

User report: taking the Cane of Pacci in the hub's gift round and being
dropped into Castor Wilds and the Wind Ruins, which are islands in a swamp
that needs the Pegasus Boots or Roc's Cape to cross. A player dropped there
with neither can neither explore the region nor leave it.

The check could not live in the draw. The drop region is rolled on frame
one, well before the gift round has happened, so nothing about the player's
kit is known yet. It lives at the FALL instead
(`QuickStartDropRegionIndexUsable`), which is the first moment it is - and
the correction is latched back into the drop bits rather than recomputed,
so "every fall within a run lands in the same place" still holds after the
player finds a pair of boots halfway through.

Measured, forcing the drop to each of the three swamp rows: with no kit all
three redirect (to North Hyrule Field on the test seed), and the control
row is untouched; with the Pegasus Boots written into the inventory, Castor
Wilds and the Ruins Entrance both land where they were drawn.

### ? room spawns keep clear of the door (Aug 2026)

"For certain ? rooms, especially the smaller ones, we need to make sure
that enemies spawn sufficiently away from the door entrance... sometimes
during waves an enemy will spawn under them. The ball-and-chain enemy also
poses a problem... they can hit the player immediately on entrance causing
an auto-death."

The placer's ring search starts at the content spot, which in a cramped
room is where the player is standing when the room settles. Two radii now,
because reach differs: two tiles for everything, four for the
BALL_CHAIN_SOLIDER, whose swing covers the ring around it. The wider one is
enforced only while the placer is still being picky - a third relax pass
drops a long-reach kind back to the ordinary two rather than spawning
nothing, which would hand the room's reward over uncontested. The
empty-wave fallback added last week was rewritten for the same reason: it
used to drop a body on the content spot, which is exactly the ambush this
rule exists to prevent, and now walks out to the first open tile that
clears the player.

Measured in the eight tightest rooms that host a gauntlet: the closest
spawn to the player is 3 tiles in seven of them and 5 in the eighth, with
3-4 bodies landing in each.

### The large-area lag, profiled properly (Aug 2026)

Reported again from two devices - an iPhone 15 running Delta and a 2025
MacBook Air running mGBA - with the same signature both times: entering
North or South Hyrule Field makes the gameplay lag, while **the FPS readout
stays at 60 and the music stays in time**. Earlier rounds moved enemy
counts, enemy variety and the RAM/VRAM caps and none of it helped, which is
what finally made it clear that the question was wrong: the frame rate was
never the problem.

**What that signature actually means.** The LCD refreshes at 60Hz no matter
what the CPU is doing, and the sound driver is fed from the VBlank
interrupt, so both keep perfect time even when the game itself is late.
What can be late is the main loop: it does a frame's work, then waits for
the next VBlank. If the work overruns the frame's 280,896 cycles, the wait
returns a vblank LATER than it should and the game updates once per two
refreshes. An emulator reports 60 FPS throughout; the music never stutters;
the game moves in lurches. That is the report, exactly.

**A profiler, finally.** mgba's Python bindings can single-step, and they
step about 1.4 million instructions a second, which is fast enough to
profile a real frame. `prof2` steps the CPU, samples the PC every 8
instructions, resolves each sample against `nm tmc.elf` (every local static,
not just the linker map's exported symbols - the first pass attributed a
quarter of the file to `GameTask` because the statics after it had no
entries), and brackets frames on `gRoomTransition.frameCount`, which
GameTask bumps once per main-loop pass. Bracketing on the BIOS halt does
not work: every interrupt enters the BIOS, so the halt is not a frame
boundary.

Two things that do NOT work and are worth writing down. Counting samples
inside the BIOS to measure idle time gives nonsense, because mgba collapses
the whole VBlankIntrWait halt into a single step - the first run of this
reported "99% busy" everywhere, including in an empty room. And the
logic-frame-rate check (frameCount increments per 600 video frames) reads
100% in every region room in this harness, standing still or walking, at
difficulty 0 and 12 - so the overrun is not reproducible here, only the
load that causes it.

**What one frame costs.** Instructions per frame, North Hyrule Field:

| | before | after |
|---|---|---|
| standing still | 60,210 | 52,621 |
| walking (average) | 85,896 | 75,175 |
| walking (worst frame) | **140,960** | **90,536** |
| QuickStart* share, walking | 17.3% | 9.5% |
| QuickStart* share, standing | 24.4% | 13.2% |

THUMB code fetched from ROM averages around three cycles an instruction, so
a 141,000-instruction frame is roughly 420,000 cycles against a budget of
280,896. **Those frames could not fit**, and a frame that does not fit is
the lurch. The average frame fit; the peaks did not.

**Where it goes.** Of the frame as it stands: about 40% is the M4A sound
mixer (the `SoundMainRAM` copy in IWRAM at 0x030042e8-0x0300432c - vanilla,
untouched, and confirmed running vanilla's own settings: 8 channels,
frequency index 5, `maxLines` 0), about 10-13% is ours, and the rest is the
engine's own entity, collision and drawing work over the 17-29 enemies a
region wave puts on the field.

**Two suspicions ruled out with measurements.** The GamePak wait states are
already optimal - `REG_WAITCNT` reads 0x4314 at runtime, which is WS0 3/1
with the prefetch buffer ON, so the ROM is not being read slowly. And the
sound engine is configured exactly as vanilla configures it, so nothing we
re-appropriated made the mixer more expensive.

**The fix: a frame-phase scheduler.** `QuickStartRoomMonitor` was calling
about fifty of our monitors on every single frame. Most are not per-frame
work by nature - they are idempotent sweeps that fix up world state, and
several walk the whole 72-entity table to do it. The worst single one,
`QuickStartSpawnRegionFusers`, walked the entity table once per fuser in
the room (six times in North Hyrule Field) every frame, to answer a
question that only changes when a room loads or a fusion completes.

`QuickStartPhase(slot)` is true on one frame in eight, and callers pass
distinct slots so the work spreads across the cycle instead of bunching:

| slot | what runs there |
|---|---|
| 0 | placed-item timer refresh (the timer it writes is 600 frames long) |
| 1 | the nine latched one-shot per-run draws |
| 2 | room-fixture fixups, reward sparkles |
| 3 | chest restock, Boomerang chamber, ranch-house doors |
| 4 | boulder-hole settling |
| 6 | region fusers; the stuck-wave rescue |
| 7 | the Tingle and brush fusion payouts |

Plus the region monitor's alive-count bookkeeping, which was a full entity
sweep and an 8-bit flag read every frame and is 3.3% of a region frame on
its own; nothing reads the stored remainder until the player leaves the
room, and the update is a min-update, so a later sample can only be more
correct.

What is deliberately NOT staggered: anything that has to observe a single
frame to be correct (containment, door redirects, the handicap monitor, the
food effects, the HUD, the region monitor itself, every ? room's own
content dispatch), and the two global safety valves. The GFX reserve was
staggered in the first attempt and the invariant checker caught it
immediately - free slots dipped to zero between enforcements in two
regions - so it went back to every frame, which it can afford: it never
appeared in the profile at all.

**Where the remaining headroom is**, in order of size:

1. **The 40% audio mixer.** Vanilla's, and the biggest single item in the
   frame. `maxLines` is 0 (unlimited); setting it would cap the mixer's
   share at the cost of audio quality under load. Worth an experiment.
2. **Enemy count.** After audio, the engine's per-entity work over 17-29
   enemies is the frame. The room ceiling is 28; every enemy removed is
   real cycles back. This is the lever previous rounds pulled, and it does
   work - it just was not the whole story.
3. **Our remaining ~10%**, now mostly flag reads (`ReadBit` and
   `CheckLocalFlagByBank` together are still ~4% of the frame, and we are
   the dominant caller). Batching them would mean reading whole flag BYTES
   instead of calling a function per bit.

**Two open checker results, both pre-existing.** With the default seed the
GFX-reserve tier reports North Hyrule Field dipping to 1 free slot (the
floor is 2) for a few frames at difficulty 4; seeds 2, 3 and 7 are clean on
that tier. On seed 7 the rooms tier reports the forced chest in
ROOM_CASTOR_CAVES_DARKNUT not appearing - the ROM built from the previous
commit fails that one identically, so it is not from this batch. This check has been
marginal in that room for a while - the ROM shipped before this batch fails
the same check on seed 1 - and the batch changed the RNG stream (one
`Random()` call retired with the fuser scatter roll, and the per-run draws
moved to a phase slot), which moved which seeds land on a three-sheet wave.
It is a dip in RAW free slots; the game's own spawn gate is on RECLAIMABLE
slots, which stayed above its floor, and the fuser change is not the cause
(measured: four fuser sprites in the room, all sharing one sheet). Worth
tightening the wave's own sheet budget by one next time this area is open.

### Can we turn the sound mixer off? Measured (Aug 2026)

Asked directly after the profiling round: the mixer is 40%+ of the frame -
would switching it off hand that back? **No, and the honest number is 26%.**
Every row below is the same room, the same walk, the same profiler, with
one thing changed in m4a's live `SoundInfo`:

| | instr/frame | vs shipped |
|---|---|---|
| as shipped (8 channels, reverb 40) | 68,390 | — |
| reverb off | 65,719 | −3.9% |
| 8 → 6 direct-sound channels | 67,149 | −1.8% |
| 8 → 4 direct-sound channels | 61,005 | **−10.8%** |
| reverb off + 4 channels | 58,056 | **−15.1%** |
| direct sound OFF entirely | 50,464 | **−26.2%** |

The gap between "the profiler says 43% is in the mixer" and "silencing it
gives 26% back" is the DMA and interrupt path, which runs whatever the
channels are doing. Silencing direct sound also means no music and no
sound effects, which is not a shipping option.

Two things that do NOT work: the mixer FREQUENCY field is only read when
m4a initialises, so writing it live changes nothing (measured: 0.0%); and a
song change re-runs m4a's setup and puts vanilla's reverb back (measured:
40 in the hub, 30 in North Hyrule Field on the stock build), so anything we
set has to be re-asserted rather than set once.

**Shipped as a knob, not a change.** `make quickstart-audiolight` builds
with four channels and no reverb; the default build is untouched and
byte-identical with the knob in the tree (verified by md5). On that build,
North Hyrule Field walking goes 66,821 → 58,618 instructions per frame and
the worst frame 148,416 → 92,040. The cost is audible: fewer simultaneous
sounds, so a new effect cuts an older one off sooner, and no reverb tail.
Whether that trade is worth it is a listening decision on real hardware.

### The dojo switch puzzle: two plates in one tile, and no penalty (Aug 2026)

Photographed in play: the two linger plates spawned on top of each other,
and the puzzle read as "press one, nothing happens; press the other, take
the prize."

**Why they stacked.** `QuickStartLeverAtTile` - the "is a fixture already
here" test the spot search runs - only ever matched `LIGHTABLE_SWITCH`.
Pressure plates were invisible to it, so plate two's search happily
returned the tile plate one was standing on. The mirrored anchor was
supposed to throw plate two across the room, but the mirror is CLAMPED back
inboard, and in a room as small as a dojo the clamp puts it straight back
where it started.

Three fixes: the occupancy test sees plates now; plate two is searched with
plate one as a second point to keep its distance from (six tiles, walked
down to three); and a room that cannot hold both a walk apart falls back to
the single-switch gate instead of dealing ONE plate - which was not a hard
puzzle but an unsolvable one, since both bits can never be up. Measured
across five site rooms and two seeds: every plate deal is now 6-8 tiles
apart (average 7.2), and the one room too small for the variant
(ROOM_DOJOS_TO_SCARBLADE) now deals the gate instead.

**And the wrong answer costs something.** Per the user: "something bad
should happen if you press the wrong switch - enemies spawn, you lose a
heart, you lose some rupees." The decoy variant deals three switches as
prize / trap / dud, and the dud used to be *exactly nothing* - the switch's
own click - which is what made a three-way gamble read as "press them until
one works". Now:

- **dud**: a rupee toll, `20 + difficulty * 5`, never more than the player
  is carrying, with its own line so the player knows what just happened;
- **trap**: still rings the player in primed pots, and now calls in the
  beetle-and-Bobomb pack as well. Being ringed in was easy to miss - a
  trap-pot cage is liftable, and players walked out of it without noticing
  they had sprung anything. A pack landing on them cannot be missed.

The linger plates got the same treatment from the other side: with one
plate down and the other still up, the run between them is contested by the
same pack, on the same live-count guard, so stepping on and off cannot
flood the room.

### Round two on frame time: the mixer's sample rate, and two latches (Aug 2026)

Asked what else was on the table after the first pass. Three things were,
and together they take a North Hyrule Field frame from 81,240 instructions
to 42,224 at the far end.

**A finer profiler first.** The sampler now attributes every sample to the
SOURCE OBJECT it came from (linker-map section ranges) as well as the
function, and it separates m4a's IWRAM mixer buffer
(0x0300404c-0x030043cf) from the engine's other IWRAM-resident code. That
turned "45% is in IWRAM somewhere" into "37.75% is the mixer, 3.7% is the
engine's IWRAM code and the interrupt handlers".

**1. Two per-frame sweeps that only needed to run once per room visit.**
Both were ours, and both were near the top of the profile:

- `QuickStartResetOtherWaveRemainders` asked all fifteen regions for an
  8-bit counter, every frame - and every one of those bits is a routed
  flag read. `QuickStartRegionGetAliveCount` + `QuickStartSlotBitCheck` +
  `ReadBit` were ~4.5% of the frame between them, almost all of it this one
  caller. Once per visit is not an approximation: the sweep clears every
  region EXCEPT the one the player is in, and while they are standing in
  it nothing can write another region's counter.
- `QuickStartFuserPlacements` (new last round) walked the whole fuser table
  with a nine-row room lookup per row, every frame, to answer a question
  that only changes when a room loads or a fusion completes - and both of
  those wipe the room flags, so the latch is exactly as fresh as the
  question. Latched only on a COMPLETE pass, so a spawn refused for want of
  a gfx slot retries next frame.

Plus the region quirk hooks (the delete-vanilla-content-on-sight sweeps -
North Hyrule Field's prologue scrub was 1.6% by itself) now run one frame
in four. Nothing races them: the content they remove is placed at room load
and sits there until something deletes it.

Result: **`src/game.o` went from 20.5% of the frame to 6.8%**, and the whole
frame from 81,240 to 64,205 instructions (-21%), worst frame 138,056 to
85,200 (-38%).

**2. The mixer's SAMPLE RATE is a compile-time constant.** `m4aSoundInit`
calls `m4aSoundMode(... SOUND_MODE_FREQ_15768 ...)`, and mixing cost scales
with it directly - m4a mixes rate/60 samples per channel per frame.
Measured, same room and walk, one build each:

| mixer rate | instr/frame | vs vanilla |
|---|---|---|
| 15,768 Hz (vanilla) | 74,792 | — |
| 13,379 Hz | 71,160 | −4.9% |
| 10,512 Hz | 66,101 | −11.6% |
| 7,884 Hz | 61,291 | **−18.1%** |

It stacks with the channel and reverb trims from the previous round,
because they scale different parts of the same loop.

**3. Two audio builds, and the numbers for both.** North Hyrule Field and
South Hyrule Field, walking, against the ROM from before any of this work:

| build | NHF instr/frame | NHF worst | SHF instr/frame |
|---|---|---|---|
| before this work | 81,240 | 138,056 | 65,083 |
| default now | 64,205 (−21%) | 85,200 | 55,054 (−15%) |
| `quickstart-audiolight` | 52,936 (−35%) | 65,800 | 48,528 (−25%) |
| `quickstart-audiomin` | 42,224 (**−48%**) | 51,632 | 44,246 (−32%) |

`audiolight` is 4 channels, no reverb, 13,379Hz; `audiomin` is the same at
7,884Hz. At audiomin the worst North Hyrule Field frame is about 155,000
cycles of a 280,896-cycle budget - roughly half - where before this work the
worst frame did not fit at all. Both are audible trades and neither is the
default.

**A build-system trap worth knowing.** Neither `game.o` nor `m4a.o` depends
on the flags that select a variant, so `make` will happily reuse an object
built with different ones - which is how a "vanilla audio" measurement came
back showing the mixer at half cost (it still had the 7,884Hz `m4a.o` in
the build tree). Every quickstart target now deletes both objects before
building, so the variants cannot cross-contaminate.

**What is left, in order of size.** For a North Hyrule Field frame as it
now stands:

| | share | cuttable? |
|---|---|---|
| m4a mixer (IWRAM) | 40% | only by the audio knobs above - it is vanilla's |
| `src/movement.o` | 6.4% | no - entity movement |
| `src/game.o` | 6.6% | some; the remaining hot spots are flag reads |
| `src/playerUtils.o` | 4.5% | no - the player |
| `src/entity.o` | 3.7% | no - list housekeeping |
| `src/ui.o` | 3.4% | only by dropping HUD elements the player sees |
| engine IWRAM + IRQ | 3.1% | no |
| `GravityUpdate` (asm) | 3.0% | per entity per frame - scales with enemy count |
| m4a ROM half | 2.6% | with the audio knobs |
| enemy AI (`asm/src/enemy.o` + per-enemy) | ~4% | scales with enemy count |

Two honest observations from that table. **Enemy count is still the second
lever after audio** - gravity, movement, collision and AI are all per-entity
per-frame, and the room ceiling is 28. And the NPC script VM (~1.5%) scales
with the number of fuser sprites in a room, which cross-region hosting can
now push to nine; capping that lower would be a small, cheap win if it is
ever wanted.

### Mapping the world: a requirements model for every square (Aug 2026)

The design question behind win-condition chains, in the user's words: "we
need a way of mapping out the vanilla world and all the requirements needed
to reach every square of the game, and we need to do it robustly." What
follows is the plan, the measurement that says it is tractable, and what
already exists.

**Walkthroughs are the wrong source.** A 100% walkthrough describes
vanilla's intended ORDER - get the Flippers, then go to Lake Hylia - which
is one valid route, not the set of constraints. It cannot tell you what is
reachable without an item, it says nothing about the rooms this mode has
re-wired, and it cannot be checked. The ROM has strictly better data: it is
exact, offline, and already half-parsed by the tools here.

**The measurement that makes it tractable.** The scaling worry is "every
square" - tens of thousands of them. But a requirement is a property of the
KIND of square, not the square. Measured this round (`tileclass.py`): the
fifteen region rooms hold about 24,000 tiles and **397 distinct
(collisionData, tileType, actTile) classes** between them, of which 68 are
plain floor and 329 are everything else. That is a 60:1 reduction, and it
gets better, not worse, with more rooms - a new room in a tileset already
surveyed adds almost no new classes. **The measurement burden is a few
hundred things once, not tens of thousands of things ever.**

**Three layers.**

1. **The room graph.** Nodes are rooms, edges are exits. Already built:
   `exit_lists.py` parses every room's exit list out of transitions.c as
   the BUILD sees it, resolving the QUICKSTART #ifdefs so it reports the
   doors that exist in the ROM we ship rather than vanilla's.
2. **Intra-room reachability.** For one room: a flood over the collision
   grid where passability is a function of (tile class, items held) rather
   than a fixed test. Output: which of the room's exits reach which, and at
   what cost. This is the piece that does not exist yet.
3. **The world graph.** Compose the two. A node is (room, entrance); an
   edge is (room, entranceA) -> (room, exitB) carrying layer 2's
   requirement, then (room, exitB) -> (destRoom, arrival) free from layer 1.

**Where requirements come from, in order of trust.**

- **Tile class** (the bulk): the table above, filled once per class.
- **Objects**: locked doors, bombable walls, cracked floors, dig spots.
  These are entities, not tiles, so they come from the room's object list,
  and each object type maps to a requirement.
- **Fusions**: `gKinstoneWorldEvents` -> `gWorldEvents` already gives which
  fusion changes which room at which coordinates - `find_fuser_spots.py`
  reads it today.

**How the class table gets filled: differential measurement, not
judgement.** For each class, one experiment: stand the player next to a
tile of that class holding item set S, walk into it, and see whether they
end up standing on it. Every piece of that already works - granting items
by writing `gSave.inventory` directly was proven this month on the swamp-kit
drop gate, and the flood and warp helpers are the checker's own. The answer
is a property of the class, so one measurement transfers to every tile of
that class in the game.

**The verification loop is the "robustly" part.** The model is trusted only
where the emulator agrees with it. For a sample of (room, entrance, exit,
item set) the harness walks it and confirms; a disagreement means a class
is misclassified, and the tile that disagreed names which one. That is the
same discipline the invariant checker already applies to sites and fusers,
pointed at reachability.

**Then chains are winnable BY CONSTRUCTION, not by checking.** This is the
important design point, and it is what answers "makes sure the player can
win every time". Do not generate a chain and then verify it - generate it
forward, in spheres:

- Sphere 0 is everything reachable with the starting kit.
- The chain's first step is placed somewhere in sphere 0. Its reward joins
  the item set.
- Sphere 1 is everything reachable with that larger set. The second step
  goes there. Repeat.

A chain built this way cannot be unwinnable, because no step was ever
placed anywhere the player could not already stand. This is the standard
randomizer guarantee (assumed fill / sphere logic) and it removes the need
for a solver that can fail.

**Meta-events fall out for free.** "Do fusion X, in region Y, which needs
item Z" is one goal node whose requirement is the AND of the fusion's own
requirement and the region's reachability. The DNF algebra for that already
exists in `overworld_paths.py` - alternative terms, AND multiplies out, OR
unions, and minimize() drops any term another term is a subset of, so a
route's bill stays the shortest sets that actually work.

**A worked example, measured this round.** `ROOM_DIG_CAVES_TRILBY_HIGHLANDS`
is 30x60 and holds SEVEN walkable components. The entrance lands in a
27-tile corridor; the main body is 1,170 tiles (1,036 with full 3x3
clearance). A pure collision flood says the body is unreachable from the
door. It is not - it is behind the MOLE MITTS, and the diggable wall
between them is a tile class the flood does not know about. One room
contains the whole problem and the whole solution.

**Staging.**

1. ~~The class census.~~ Done - 397 classes, `tileclass.py`.
2. The class -> requirement table, by differential measurement. Start with
   the ~30 classes that cover most of the map's area.
3. `reach.py`: the permission flood, per room, per item set, emitting
   exit-to-exit DNFs.
4. The object layer (bombable, locked, dig, fusion-revealed).
5. The world graph and the sphere filler.
6. Port the finished graph into game.c as static data. The game needs the
   answer, not the tooling.

**What the harness can measure today**: the room graph, collision grids,
tile classes, component structure, arbitrary item grants, and whether a
given spot is reachable from a given entrance. **What needs building**: the
class-to-requirement table and the permission flood. Everything in stage 3
onward is composition of things that already work.

### The site block has hit its ceiling (Aug 2026)

Adding the 73rd content site needed thirteen more flag bits and there were
almost none left. An audit (the invariant checker's own macro expansion,
reused as a free-space report) says the QUICKSTART window is **689 of its
704 offsets full**, and the only free runs left anywhere that a run-start
wipe actually clears are window 94-100 (7 bits) and bank-11 133-141 (9).
The 73rd site is built out of exactly those two scraps.

A first attempt widened extension run B into window 509-521 instead, and
the flag tier rejected it within one run - `GF_REGION_ALIVE_BIT` is already
there. Worth recording as a win for the checker: a silent overlap there
would have corrupted region state in a way that would have been very hard
to trace back.

**There is no 74th site.** Before the table grows again the site block wants
a real storage redesign - a packed array in gSave (13 bits x N read and
written as bytes) rather than one engine flag per bit. That would also cut
the flag-read cost the profiler keeps finding, since a byte read replaces
thirteen routed bit reads.

### The first reachability survey, encoded and cross-checked (Aug 2026)

The user walked the mapexplore build and produced a per-region reachability
survey: for each region, one start point, and what it costs to reach every
door, cave mouth, pocket and sub-area from there. It is now
`tools/quickstart/world_reach.py` - **13 regions, 129 destinations** - and
`--check` runs it against the ROM's exit table and against the port model in
`overworld_paths.py`.

**Requirements stopped being only items, and that is the important part.**
Half of what gates this world is world STATE: a fusion that lays a bridge, a
boulder pushed into a hole, a maze solved, four switches thrown. Those are
tokens in the same vocabulary as items now, because the algebra does not
care - "holds the Flippers" and "boulder 1 is in its hole" are both just
facts that must hold. That is what will let the sphere filler treat *do this
fusion* as a placeable chain step rather than a special case.

**What the cross-check found.**

1. **69 of the 129 coordinates are unusable, and it is the overlay's
   fault.** Local coordinates are world position minus
   `gRoomControls.origin`, and for several frames around a transition the
   position is already the new room's while the origin still belongs to the
   old one - which comes out as a large negative or a number in the tens of
   thousands. Every reading taken while walking through a door landed in
   that window. The room NAMES are all good, so no requirement is lost; only
   the pixel coordinates need re-taking. **Fixed**: the overlay now computes
   a `settled` test (local inside the room rect), holds the room-change
   stamp until it passes, and prints `** MID-TRANSITION **` rather than a
   number that means nothing.
2. ~~**A real conflict: the block-pushing skill is priced two ways.** The
   survey says *level-2 sword + spin* for the pushable blocks in Lon Lon
   Ranch and Trilby Highlands, and *level-3 sword + spin* for the Royal
   Valley crypt and the North Hyrule Field graveyard pocket.~~ RESOLVED, and
   neither reading was wrong: vanilla charges one clone per step up in block
   size, and clone count is sword level, so the survey was seeing two block
   sizes rather than two obstacles. The mode moves the whole mechanic onto
   the Power Bracelets - see "The Power Bracelets move every block now".
3. **Royal Valley's lantern gate is stated differently by the two tables.**
   `overworld_paths.GATES` gates the whole region on the Lantern; the survey
   has no region requirement and instead puts the Lantern on the individual
   destinations past the maze. The survey looks more accurate - you can
   stand in Royal Valley's entrance without a Lantern - so the GATES row
   probably wants to become a per-destination cost.
4. Two room names the survey uses are not in transitions.c:
   `ROYAL_VALLEY/CRYPT` and `CASTOR_WILDS_DIG_CAVE/0`. Both are probably
   real places under other names.
5. 27 destinations are not direct exits of their start room - expected, and
   worth keeping: they are the two-doors-deep entries, which is exactly the
   composition the world graph is for.

**The survey is an upper bound, not a proof.** The user's own caveat, worth
repeating because it shapes how the filler must use this: a survey walked
from ONE start point only finds the routes that start there. North Hyrule
Field and Castor Wilds both have several ways into the same pocket, and
dropping the player somewhere else opens routes this table does not know
about. Every requirement here is the cost from that start - never evidence
that no cheaper way exists.

### Content the survey says we should gate (Aug 2026)

Places where the mode currently spawns content without checking whether the
player can be there, or where vanilla has a mechanism worth taking over:

* ~~**Lon Lon Ranch's tornado pocket** (396,253) needs the Minish Cap and
  the Pacci Cane; **the Tingle pocket** (184,298) needs the block push.~~
  SHIPPED - both are zone rows now, measured exactly; see below.
* ~~**Castor Wilds' `MINISH_PATHS/BOW`** is a long water hallway crossed
  with the Flippers or the Gust Jar - only aquatic or flying enemies belong
  in it.~~ SHIPPED - substituted at the placer; see below.
* ~~**`HOUSE_INTERIORS_4/RANCH_HOUSE_WEST`** is reachable as Minish *only
  if the room keeps its vanilla content* - our sweep must not clear it.~~
  SHIPPED - off the obstacle-sweep list; see below.
* **Wind Ruins has two vanilla kill-the-enemies gates** (the two-chest
  pocket below the fortress entrance, and the fortress approach). Both are
  ready-made ? events - the gate mechanism is already there and already
  keyed to clearing a room.
* **Two pockets are unreachable from their own room**: Lon Lon Ranch's
  fusion-chest pocket (only from Veil Falls) and Trilby's north pocket (only
  from Royal Valley). Neither should ever be picked as a content site for a
  run that cannot enter from the far side.

### The survey's gates, enforced (Aug 2026)

Four of the items above are now code, plus the Royal Valley correction the
survey forced.

**Royal Valley is not Lantern-gated as a region.** The route model priced
the whole area at a Lantern because the room is dark, and the pool row said
so in a comment. The walked survey disagrees: you can stand in the entrance
and walk the E->S crossing with no Lantern at all. What the Lantern actually
gates is the Lost Woods maze and everything past it - the graveyard, Dampe's
house, the upper pocket - none of which is a *port*, so none of it belonged
in a port-level gate. `GATES['RV']` is retired (with the reasoning left in
place of the row) and the cost moved to where it is true: the north
component's zone row now asks for the Graveyard Key **and** the Lantern.
The maze-solved fact is not an inventory item and cannot be asked for at
placement time, but the Lantern is the gate *on* the maze, so requiring it
covers the same ground.

**Zone rows can now express an AND.** `QuickStartPositionAllowed` answers on
the first row containing the point, so two overlapping rows cannot mean
"both" - the second is never consulted. The gated-zone struct grew a
trailing `alsoItem`, making the whole requirement
`(requiredItem OR altItem) AND alsoItem`. Lon Lon's Tingle pocket is what
needed it (level-two sword *and* Spin Attack for the block push, at the
time - that row is a single item now that the Power Bracelets own the block
gate); Royal Valley's graveyard still uses it.

**Lon Lon Ranch's two pockets are measured, not estimated.** Flooding the
room's collision: the tornado pocket is a 46-tile component (tx 22-38 /
ty 13-21 = px x 352-623, y 208-351), the Tingle pocket 23 tiles (tx 10-14 /
ty 16-23 = px x 160-239, y 256-383). **Zero** tiles of the 460-tile main
body fall inside either box, so the rectangles are exact rather than
approximate - a rare luxury for a zone row.

One honest limitation on the tornado row: it gates on the Pacci Cane only.
There is no `ITEM_MINISH_*` at all - being Minish is a *state* - and even if
there were, this filter runs when the room's content is placed, with the
player at the door at full size, so a "are you Minish right now" test would
answer about the wrong moment. A run holding the cane with no route to a
portal can still have content placed there. That is a much smaller hole than
the one it closes; if it turns out to matter in play, the fix is
`requiredItem 0` ("never"), not a cleverer test.

**`MINISH_PATHS/BOW` only accepts things that fly.** A walking enemy dealt
into that water hallway is either standing on liquid or stuck on the thin
bank - and for a wave room, a gauntlet that cannot be cleared. The
substitution happens at the *placer*
(`QuickStartSpawnEnemiesOnOpenTiles`), not at the roster draw, so every path
that puts a body in a room goes through it - waves, minibosses, quest packs,
the pot room's own filler - while the roster stays untouched everywhere
else. Already-airborne kinds pass through unchanged; anything else is
re-rolled into KEESE / SMALL_PESTO / PEAHAT / PESTO / GHINI / WISP. CROW is
left out for the same reason waves never draw it, TAKKURI because a thief
over water can carry a stolen shield somewhere unreachable, and LAKITU
because its roster row needs the Pacci Cane.

**`RANCH_HOUSE_WEST` keeps its furniture.** It was on the obstacle-sweep
list, and OBJECT-kind is exactly what its second, Minish-sized entrance is
made of - so clearing the clutter deleted the entrance with it. It comes off
the list; `RANCH_HOUSE_EAST` stays, because its second way in is a separate
minish door rather than furniture in the room. Keeping the objects costs a
little floor space. Clearing them cost a route, and a route is the scarcer
thing.

### The GFX-budget tier measures something the reserve does not promise

Worth writing down, because this batch tripped it and it is not a bug in
this batch.

`QuickStartEnforceGfxReserve` stops trimming when **reclaimable** slots
reach the reserve. The checker's gfx tier counts **strict-free** slots
(state nibble not in 0/1/2) and fails under 2. Those are different
quantities, so the reserve can be perfectly satisfied while the tier reads
zero.

Measured across seeds, both before and after this batch: North Hyrule Field
at difficulty 4 reads 0 free on seed `0x11111111` on **both** ROMs,
identically, and passes on `0x22222222` and `0x33333333`. Lon Lon Ranch
read 0 on the derived default seed after this batch and 4 before it - but
5, 5, 7 before and 12, 11, 13 after on the three pinned seeds, i.e. *better*
on every seed that was checked both ways. Filtering spots changes how many
`Random()` calls the shuffle makes, which shifts the whole downstream
stream; the room lands on a different set of sheets, and sometimes that set
is unluckier.

So: a single-seed gfx failure is a seed report, not a regression. Diagnose
it by running the tier on the same seed against the previous ROM before
believing it. The underlying weakness - the reserve not defending the
metric the tier measures - is real and still open.

**Confirmed again, Sep 2026, by the Minish Woods / Lake Hylia batch**, and
this time the comparison was run rather than reasoned about. Lon Lon Ranch
failed at 0 free on the derived seed after that batch, so the previous ROM
(`e3da734`) was rebuilt and pointed at the same tier on the same seed: it
reads **0 free too, identically**. Not a regression. The rest of the
comparison went the other way - the old ROM had four gfx failures on that
seed and the new one has one, with North Hyrule Field going from 1 free to
5 - and on pinned seed `0x11111111` Lon Lon passes outright while North
Hyrule Field reproduces its own long-standing 1-free reading. Rebuilding
the previous ROM costs two `make` runs and settles the question in one
measurement; do that rather than sweeping more seeds.

### The Power Bracelets move every block now (Aug 2026)

The survey turned up the same "push a block" obstacle priced two different
ways - a level-two sword in Lon Lon and Trilby, a level-three sword in Royal
Valley and the North Hyrule Field graveyard pocket - and the answer turned
out to be that **both readings were right about vanilla**, which is why the
model had to change rather than the map.

**How vanilla actually works.** The block's size comes back from
`sub_0801A570` in the top nibble of the tile position. In
`UpdatePlayerCollision`'s `ACT_TILE_114` case that becomes `tmp2`, which is
simultaneously the `PUSHED_BLOCK` type (2x2 -> 1, 3x3 -> 2, 4x4 -> 3) and the
number of **extra pushers** demanded: one clone per step up in size. The only
way to get clones is the duplication technique - charge the Spin Attack,
stand on a glowing clone tile, split into as many Links as the equipped sword
allows (`SurfaceAction_CloneTile`: Smith's and Green none, Red one, Blue two,
Four Sword three). So a bigger block is literally a bigger sword, and the
survey was reading two block sizes, not two obstacles.

**Why that could not stay.** It priced overworld pockets in whatever sword a
run happened to draw - a fact about its luck, not a choice it made - and it
needs a scroll AND a sword AND a glowing tile within reach of the block,
which not every one of these blocks has.

**What replaces it.** The Power Bracelets are now the whole gate: hold them
and any size of block moves, with no clones at all. One item, the same one at
every block on the map. The change is three lines around the clone count, and
it **skips** the count rather than faking clones - nothing downstream reads
`gPlayerClones` (the `PUSHED_BLOCK` object moves itself and repaints the
tiles under it; the player just plays the push animation), so a spoofed clone
would be a sprite to feed and delete for no gain. Skipping also drops the
read through `gPlayerClones[0]`, which is a NULL dereference any time a
cloneless Link leans on one of these - harmless on hardware, since address
0x6c is BIOS, but not worth keeping.

**Measured, both directions**, on four real blocks (scratchpad
`block_probe.py`, which finds each block as a connected component of act tile
114 and shoves the player against the middle of all four edges):

| room | block | with bracelets | without |
|---|---|---|---|
| `CAVES/LON_LON_RANCH` | 2x2 | moves | does not move |
| `CAVES/TRILBY_HIGHLANDS` | 2x2 | moves | does not move |
| `CAVES/TO_GRAVEYARD` | 3x3 | moves | does not move |
| `ROYAL_VALLEY_GRAVES/HEART_PIECE` | 3x3 | moves | does not move |

The 3x3 rows are the ones that matter: that is the size vanilla charges two
clones for, so the bypass is not just working at the cheapest block. Each one
moves from a single side because the others are walled in - that is the map,
not the mechanic.

**Fallout.** `world_reach.py` and `overworld_paths.py` both retire their
sword/spin tokens for a single `BRACELETS`; the Lon Lon Tingle-pocket zone
row in `game.c` drops its sword+spin AND for one item; the conflict check
that reported the sword2-vs-sword3 disagreement is now a regression guard
that fires if a sword level is ever used as a block price again; and the NHF
WNW cross-check, which used to print every run because the two models were
written in different currencies, now compares them directly and stays quiet
when they agree. `world_reach.py --check` reports **zero** conflicts.

One knock-on worth noting: `beanstalkSubtask.c` joins `VARIANT_OBJS`. It is
the file that owns `UpdatePlayerCollision`, so it now compiles differently
per variant, and the stale-object trap that has bitten this project three
times applies to it like any other.

**And a fourth version of that same trap, caught here.** Every variant target
builds the same file - `tmc.gba` - because GBA.mk's ROM name comes from
`GAME_VERSION` and nothing else. The per-variant names (`tmc-testkit.gba`,
`tmc-d3.gba`, ...) were copies made by hand *after* the build, which means a
round of "build all six" left five of them untouched and shipped whatever was
last copied into them. That happened; the previous batch's five non-default
ROMs were stale. Each target now ends with its own `cp`, so the copy is part
of building rather than something to remember, and `ls -la tmc*.gba` shows six
distinct timestamps and six distinct md5s when the set is genuinely fresh.

### The win is a five-step chain now (Aug 2026)

The Earth Element used to be one condition away: clear a wave, or beat a
boss, or finish the pot quest, in one rolled region. It is five now, and the
fifth is that carrier - so the old machinery is the last link rather than
the whole chain.

**Rolled one at a time, and that is the entire design.** Step n+1 does not
exist until step n is finished. Its roll is made against the loadout the
player is holding at that moment, so it can be placed inside the sphere they
have actually opened. This is the spheres idea run forwards: sphere 0 is what
the starting kit reaches; a step placed inside the current sphere is
reachable by construction; finishing it pays a key item, which grows the
sphere; the next step goes inside the grown one. Nothing has to be proved
winnable afterwards, because at no point was anything placed anywhere the
player could not already stand. Rolling all five up front cannot give that -
it would have to guess which items the run will find, and a wrong guess is a
run that cannot be finished.

**The five kinds**, each of them something the mode was already able to
observe, which is the constraint that shaped the list — a step whose
completion cannot be detected is a dead run:

| kind | the task | how it is seen |
|---|---|---|
| `ITEM` | be holding a particular item | `GetInventoryValue` |
| `EVENT` | finish the ? room event at one content site | `GF_CONTENT_SITE_DONE` |
| `WAVE` | clear waves in one region until its counter hits a target | the per-region wave counter |
| `BOSS` | put a boss down in one region | a watcher modelled on the carrier's |
| `QUEST` | finish the run's side quest | `GF_QUEST_DONE` |

A kinstone-gated ? room is an `EVENT` like any other, not a kind of its own -
which is what was asked for. The gate is respected at ROLL time instead: a
gated site is only offered once its fusion is already done, because a site
whose wall has not been punched open is a place the player cannot stand.

`ITEM` is the guaranteed floor and the reason the chain can never wedge:
"be holding X" needs no reachable room at all, only that the economy can
still hand X over, and the economy runs wherever the player already is.

**Where reachability comes from.** `tools/quickstart/gen_reach.py` compiles
the walked survey into `include/quickstart/reach.h` - 128 destination rows
and a per-region entry price, each a DNF of token bitmasks. The game builds
a "held" mask from the inventory plus the run's fusion count, floods the ring
adjacency from the drop region admitting a neighbour only when its entry
price is paid, and then asks whether the candidate's own row is satisfied.

Two things about that table are deliberate and worth keeping deliberate.
Tokens with no run-time test - being Minish, the maze solved, four switches
thrown, a boulder in its hole - are emitted but **never set** in the held
mask, so any route needing one is permanently invisible to the placer. And
the flood starts from `QuickStartDropRegionIndexUsable`, not the raw rolled
drop: a raw roll can land on Castor Wilds or the Wind Ruins, which a run
without boots or cape cannot be inside at all. Reading the raw bits instead
put four of six probe seeds' first step inside the Wind Ruins - correctly,
for a drop that was never going to happen.

**Telling the player, without telling them everything.** Ezlo names the
REGION and nothing else (`gCustomStrings` 241-250, one per named region) - a
region rather than a room because 842 rooms do not fit in a 256-slot string
table, and because "somewhere in Trilby Highlands" is a hint while a room
name is an instruction. The COMPASS changes both surfaces at once: Ezlo's
line becomes one that says what the task IS (251-255, one per kind), and the
map screen gains a second marker, exact to the room. So a compass holder gets
the what and the where; everyone else gets a region and their own legs.

That fills `gCustomStrings` to 256 of 256. There is no 257th - text.c
indexes it with a u8 - so the next line that needs a slot needs a second
text category (`TEXT_CUSTOM` is 0xfe; 0xff is unused), and there is now a
compile-time guard that says so instead of silently aliasing string 0.

**State** lives in `gSave.chain_*` (save.h), in filler the mode had not
claimed - the flag banks are full. `chain_rolled` counts steps dealt,
`chain_progress` steps finished, `chain_hinted` carries one hint bit per step
plus the current step's own observation latch. All of it is zeroed per run:
a stale `chain_rolled` would make the monitor think step 0 was dealt already
and go hunting a target chosen against last run's loadout, in last run's
ring, from last run's drop point.

**Measured, on the ROM, both directions** (`tools/quickstart/chain_probe.py`,
which recomputes reachability in Python from the same survey and complains if
the game disagrees):

* six seeds, every step the game dealt was independently confirmed reachable
  — **0 problems**;
* two seeds ran all four pre-steps to completion with the rewards landing and
  the next step rolling each time;
* a `BOSS` step advances on the kill and not before (progress 0 → 1 across a
  boss family that was alive for 180 frames first);
* the Earth Element **did not appear** in the element region on 3/3 seeds
  while the pre-steps were unfinished, and appeared once they were forced
  done on the two seeds whose carrier the crude test could satisfy (the
  third's carrier is QUEST, which the test never completes);
* Ezlo's hint fires on 6/6 seeds, and names the right thing: string 243
  (South Hyrule Field) for a boss step in South Hyrule Field, 246 (Trilby)
  for an event in Percy's treehouse - and with the compass held the same
  seeds instead get 254 (boss) and 252 (event).

`gen_reach.py --check` is now part of the invariant checker's static tier, so
editing the survey without regenerating the header fails loudly rather than
leaving the game placing steps by yesterday's map.

**What is not wired.** The `ITEM` step is satisfiable from the normal economy
and nothing bounds how long that takes - the mode hands out key items
constantly, but a specific one is a draw, not a promise. Biasing the reward
draw toward the wanted item while an `ITEM` step is live is the obvious next
move and it is one hook (`QuickStartDrawItem`) away.

### Mt Crenel, and the site block's ceiling coming down (Aug 2026)

Adding the mountain meant removing a wall first: the content-site table was
exactly full at 73, and the comment on it said so - "the next site after this
cannot be added by finding more bits, because there are not any."

**The redesign turned out to be a deletion.** A site stored thirteen bits: a
"randomized" latch, a 3-bit KIND and an 8-bit EXTRA (the kind's parameter),
plus DONE. Twelve of those thirteen were recording a dice roll - rolled once
with `Random()` on first entry and kept so the room would look the same on
the way back. But the run already has a seed that never changes and the site
already has an index, so the same answer can be **computed** from those two
whenever it is asked for. `QuickStartContentSiteRoll` borrows vanilla's whole
RNG state (`gRand`, one word), seeds it from an avalanche of
`(run_seed, site)`, runs the *unchanged* roll, and puts the state back. Six
lines, and every kind picker stayed untouched - the alternative was rewriting
five of them to take an RNG argument.

What is left is DONE, one bit, at raw offset `ORIGIN + site`. The ceiling
moved from **73 sites to 793**, the extension router and its six borrowed
scrap runs are gone, and bank 11 is untangled - the extension's own comment
claimed 121-141 was free while the inn chests had been sitting at 121-123 the
whole time.

**Mt Crenel is 30 surveyed destinations and 11 new ? rooms.** The survey is
in `world_reach.py` as region `CREN`, and it needed a caveat none of the
others did, in the user's own words: *"there are a lot of one-way gates going
from this starting point to this exit; going the other way, the requirements
list might look different."* Every other region was walked from where the
player arrives. Crenel was walked **downhill** from a waypoint inside the
mountain, while a player from Trilby arrives at the bottom and climbs **up**,
so the rows are the cost of the reverse of the player's route and the uphill
price is simply not in the data.

Two consequences, both erring toward offering the placer less:

* the **region** is priced at grip + bombs. Not because the survey says so -
  it says nothing about getting in - but because those are the two most
  expensive things it shows anywhere between the mountain's entrance and the
  rest of it. Pricing the way in at the worst thing on the way out is the
  conservative reading; if the real climb is cheaper the cost is variety, not
  a stranded run.
* the one-way **cane gate** is deliberately NOT priced into the rows below
  it. The lower half has its own way out of the mountain entirely
  (`MT_CRENEL/ENTRANCE`), so a player who drops through without the cane is
  not stranded - they just cannot climb back up. What a run cannot do is
  bounce between the halves.

`QS_REGION_CREN` joins the ring as a spur off Trilby's west border. It is a
ring member but **not** a pool row: nothing drops the player there and no
region wave loop runs in it, so Crenel hosts EVENT steps and nothing else.

**Every spot is measured, not chosen.** `tools/quickstart/crenel_spots.py`
warps in at the survey's own coordinate, floods the collision from where the
player lands, and returns the tile nearest that component's centre of mass
among those with eight-way clearance and at least four tiles between them and
the arrival - four because the spawner's door keep-clear is two, and four for
a ball-and-chain. That measurement is also why **five** rooms the survey
names are not sites: Crenel's pillar cave and dig cave are 5 and 9 tiles of
standing room, and Mt Crenel's Top, Wall Climb and Cavern of Flames approach
are ledge mazes with no 3x3-clear tile in the arrival component at all. An
event with no room to happen in is worse than no event.

**Measured, on the ROM.** With the grip ring and bombs in hand, Mt Crenel
joins the sphere on 8/8 probe seeds and the chain placed **six** steps inside
it across those seeds - every one independently confirmed reachable by
`chain_probe.py`, which recomputes the sphere in Python from the same survey.
Without those two items Crenel never appears, which is the same check run
from the other side.

That verification also caught a drift the moment it was introduced: the
probe's hand-copied region adjacency had never heard of Crenel, so it called
six correct placements unreachable. It now asserts its region set against the
generator's and that the adjacency is symmetric, so a missing region is loud
rather than a wrong verdict.

**A second text bank.** `gCustomStrings` hit its hard 256-entry ceiling with
the win chain's hint banks, and Crenel needs an eleventh region line.
`TEXT_CUSTOM2` (0xff, the last free category) adds a second 256-entry table;
the hint banks moved into it, freeing 241-255 in the first. New strings go in
bank two from now on.

**The test kit carries the Four Sword now**, plus the grip ring, the power
bracelets, the spin attack and the lantern (and keeps its bombs, because
Crenel's entry price is grip AND bombs). The Four Sword was refused for a
long time and for a real reason: holding it makes `sub_080AF284` replace
Castle Garden's ENTIRE exit list with its late-game version, which would take
the mode's own pool doors with it. Both of vanilla's Four-Sword exit swaps are
suppressed under QUICKSTART now, which costs nothing - the layouts they point
at are content this mode never reaches - and that is what makes the top of
the sword ladder safe to hand out.

### Minish Woods and Lake Hylia, and the pool index that ran out of bits (Sep 2026)

The user: *"begin incorporating the Minish Woods and Lake Hylia as part of
our overworld regions included. Please fully convert these rooms and bring
them into the main game mechanics."* Two new pool regions, taking the pool
from fifteen rows to seventeen - and seventeen is where a lot of quiet
arithmetic stopped working.

**Seventeen rows do not fit in four bits.** Five separate fields in `game.c`
store a POOL INDEX: which region hides the Earth Element, which hosts the pot
quest, which hosts the scavenger hunt's giver, which hosts its target, and
which one the hub's pit drops the player into. Every one of them was four
bits wide, which encodes 0-15 and was correct right up to the sixteenth row.
Row 16 (Lake Hylia) would have wrapped every one of them silently to 0 -
Castle Garden - so a run that drew the lake would have found the Element in
the garden and never known why. The four-bit bases stay where they are and
each grew a fifth bit in the 208-212 run (`GF_POOL_HI_*`), read and written
only through `QuickStartReadPoolIdx` / `QuickStartWritePoolIdx` so the two
halves cannot drift apart. A compile-time check now caps the pool at 32 rows.

**Seventeen rows also exposed a live flag collision.** Pool rows past the
twelfth keep their wave/alive/reward state in `QuickStartExtSlotFlag`, which
was laid into three runs of `FLAG_BANK_11` its own comment described as free.
They were not. An audit of every bank-11 allocation found **seventeen**
colliding offsets: Castor Wilds' alive counter shared 60-71 with the
stripped-kit handicap's area/room snapshot, its top alive bits shared 121-122
with the inn's chest-armed flags, and the Wind Ruins' wave counter shared
131-132 with the Western Wood brush payouts. Paying for a bed really did move
a region's enemy count, and taking the handicap really did scribble on Castor
Wilds. The whole block moves into four free runs of the QUICKSTART window
(617-655, 658-689, 496-508, 213-228), all inside the 202-703 run wipe, so an
extension slot resets per run with no clear loop of its own.

**The reason it was invisible is that it was a function.** The invariant
checker's flag tier parses every `#define GF_*` out of `game.c`, expands it
over its declared range and asserts no bit is claimed twice - and
`QuickStartExtSlotFlag` is a function, so it was never in the ledger at all.
The tier now re-derives the function's run table from its own source and
registers it as an ordinary block, under the same collision, bank-bounds and
run-wipe checks as everything else. If the function is rewritten into a shape
the parse cannot follow, that is a FAIL rather than a silent skip.

**Both regions were DERIVED, not walked, and the tables say so.** Every other
region in `world_reach.py` is the user walking the mapexplore build. These two
are the rooms' own vanilla exit lists (exact coordinates, exact room names)
plus a collision flood run from the tile the player really arrives on -
`tools/quickstart/door_reach.py`, new this pass. A flood sees geometry, not
gates: it can prove a door is walkable with nothing at all, but it cannot tell
a wall from a wall with a bomb crack in it. So the rows split. Doors the flood
reaches are recorded FREE, which is a fact about the room. Doors it does not
reach carry a new token, `UNSURVEYED` - untestable at run time exactly like
`MINISH` or `MAZE`, so the chain placer can never satisfy it and those places
are invisible rather than wrongly offered. Replace the blocks when a walked
survey exists; until then the two regions are honest about being thin.

**They are spurs, not a loop.** Both rooms have a border into the other -
Minish Woods' north edge into the lake, the lake's south edge back - and the
first draft of the region adjacency wrote that edge in and called the pair the
overworld's first closed circuit. The flood says otherwise, and the flood
wins: Minish Woods' arrival component is **277 of its 1195 open tiles** and
touches the west edge and nothing else; Lake Hylia's is **165 of 662** and
likewise only the west. Each room's other thirty-odd components are tree
hollows, Minish cracks and, in the lake's case, the far shore. So the walkable
graph is EH <-> MW and LLR <-> LH, two dead ends, and the MW-LH edge stays out
of `sQuickStartRegionAdjacency` because writing it in would tell the chain's
flood a kitless player can walk a circuit they cannot.

**Lake Hylia generalised the swamp gate.** Castor Wilds and the Wind Ruins had
a two-region special case: dropped in without the Pegasus Boots or Roc's Cape,
the player can neither explore nor leave. The lake is the same shape of
problem in a different liquid - 165 tiles of shore around water only the
Flippers cross - so the special case became a small table
(`sQuickStartRegionKitRules`) of ring, item, alternative item. A drop into a
row whose kit the player does not hold is re-drawn, latched, exactly as
before.

Everything else is the ordinary pool-row work, all of it measured in the
running game: 22 and 16 enemy offsets, entrances at the real border arrival
points, rewards flood-verified in the same component, nine fuser spots each
(farthest-point sampled with entrance and reward seeded as taken - the
spacing relaxes to 80px in the woods and 48 on the shore, because a cul-de-sac
shore strip has no room for six-tile spacing), two Ezlo region hint lines
inserted at the `QS_REGION_MW` / `QS_REGION_LH` positions, and **nine new ? rooms**
in the pockets behind the two regions' doors.

Six of the fifteen doors are deliberately absent from the site table. Five
rooms - the business scrub and Great Fairy trees, the Waveblade tree, the
Minish Woods north crack and the Lake Woods cave - have no 3x3-clear tile
anywhere in their arrival component, and the Minish Woods bomb house has
twelve tiles with its only clear spot one tile from the door. An event with no
room to happen in is worse than no event, and one that spawns on the doorstep
is worse still. The nine that remain are there even though most sit behind
gates the game cannot test, for the same reason the Castor Wilds cave rows
are: the content sweep empties every room it enters, and a real vanilla door
that opens onto an emptied room is a bug whether or not the chain ever points
at it.

`chain_probe.py` reports 0 problems across six seeds, one of which (0x44444444)
drops into Minish Woods and completes all four pre-steps from there.

### The Earth Element was promised before the chain was run (Sep 2026)

The user: *"if the player enters the room where the earth element is located
Ezlo says 'The Earth element is here!' and the player can immediately get to
the earth element without having to go through the other quest events,
essentially making them completely optional."*

**The drop was already gated; the PROMISE was not.** Asked directly of the
shipped code in a running ROM - `QuickStartWinCarrierMet` called at chain
progress 0,1,2,3,4,5 - the answer is 0,0,0,0,0,0: the carrier refuses below
four completed steps and does not turn true at four either (it still wants
its own condition). Every way a step could be pre-satisfied is already shut,
and that was checked one at a time rather than assumed: ITEM steps only pick
items the player does NOT hold, EVENT steps skip sites already marked done,
WAVE steps store a TARGET of "this region's count plus one" so waves cleared
before the step was dealt do not count, and QUEST refuses a quest already
finished. The chain cannot cascade.

What leaked was `QuickStartShowRegionFinalHintOnce`, which fired on first
entry to the element region with no chain check at all and announced the
Element by name. That is the whole reported experience: being told the
Element is *here*, in the room it really is in, reads as "go get it", and
everything else on the list reads as optional busywork. The player was told
the truth about the place and a lie about the timing.

Two changes:

* **the hint waits for the chain.** Before the pre-steps are done, an early
  arrival gets a different line - it still names the place, which is fair
  and useful, but promises nothing. That one uses a per-VISIT room flag
  rather than a run-long one on purpose: someone who wanders back through
  mid-chain should be reminded, not left wondering what they missed.
* **the spawner refuses on its own account.** The gate lived only in the
  caller, and the caller asks `WinCarrierMet() || QsCheckRoomFlag(43)` -
  that second clause exists so the Element's despawn timer keeps being
  refreshed after the carrier's condition goes stale, and it is a way past
  the first. Nothing sets flag 43 early today (measured), but one gate in
  front of the run's whole objective is one too few, so
  `QuickStartSpawnWinKeyOnce` now checks the pre-steps itself. It is the
  only place the item is ever created, so it holds regardless of caller or
  flag.

`tools/quickstart/element_gate.py` is the regression test, four legs: the
carrier's answer across the whole progress range; the spawner called
directly at progress 0 **with flag 43 forced set** (0 elements); the spawner
at progress 4 (1 element - a gate that never opens is worse than one that
never closes); and a clean early visit to the element region (no Element in
the room, early line shown).

## 4. Vanilla behaviors not yet addressed

Vanilla machinery that still pokes through the mode, needing a decision
or a sweep.

- **Scripted vanilla populations can still appear outside Eastern
  Hills.** Story/kinstone flags a run sets can conjure vanilla NPCs at
  their scripted spots (the EH farm crew walling the stairs was this;
  those three rooms now sweep per-frame). The same class could surface in
  any other region room - Western Wood and SHF have story spawns too.
  Consider generalizing the EH sweep to every named region (it already
  spares our ZELDA-kind NPCs) rather than waiting for the next report.
- **Vanilla ground pickups survive in named regions.** Lon Lon Ranch still
  ships its NE heart piece and a red rupee from vanilla room data (found
  during the four-fix verification). Free loot outside the mode's reward
  economy - decide: sweep them, or accept them as flavor.
- **Lon Lon Ranch's Minish geography is half-wired.** The ranch house's
  two MINISH_SIZED_ENTRANCE doors lead into rooms that are already
  content sites (a second route in, harmless). But the central "long
  hallway" the player expects after shrinking has NO entrance object in
  the room data - where vanilla puts it is still unfound - and the old
  "check Lon Lon's extra link" note (#49) folds into this same survey.
- ~~Inactive Minish hole, NHF's east edge~~ **FIXED.** The second guess
  was the right one: a destination that was never containment-blessed.
  `MINISH_CRACKS_EAST_HYRULE_CASTLE` is a content site now. See #103.
- **The beanstalk fusions stay excluded** (KINSTONE_2E, KINSTONE_24).
  Their payoff is climbing out of the ring to cloud rooms containment
  cancels; a fusion that grows an unusable ladder reads as a bug. Only
  revisit if cloud rooms ever become content (a new pocket type).
- **The shadowed cellar renders dark** (a checker WARN since the first
  full run). Vanilla's lighting, our content. Decide: exempt it, light
  it, or retire the site (Decision 7).

## 5. Everything else

**Build targets.** `make quickstart` and `make quickstart-testkit` are the
two shipping ROMs. `make quickstart-d3` and `make quickstart-testkit-d3`
are the same two builds with `QUICKSTART_START_DIFFICULTY=3` - every run
starts at difficulty 3 instead of 0, for playtesting the middle of the
curve without having to win up to it. It is a FLOOR, not a pin: the
counter is still the mode's real meta-progression number, so a win moves
it on to 4 and a save that has already climbed past 3 keeps its progress.
Any value works (`make quickstart QUICKSTART_START_DIFFICULTY=7`); at the
default of 0 the knob compiles out entirely - verified by the shipping
ROM's md5 being byte-identical before and after the knob was added.


**Open content decisions** (calls for the user, not engineering):

1. Element theming - which element belongs to which region, and does the
   start region carry one? (Feeds F7's carrier design.)
2. Unlock benchmark values - tune from real playthrough scores.
3. Kinstone specificity - exact-piece vs color-tier matching, and
   pieces-per-region counts. (Feeds the C4 curve probe.)
4. Which Phase D cheap event to prototype first (recommendation:
   survive-N-seconds).
5. Difficulty option semantics - if the player can set difficulty, does
   it still auto-escalate on wins?
6. Boss cadence - after play, does 10% + deferred spawn feel right?
7. The shadowed cellar - exempt, relight, or retire.

**Suggested sequencing** (respects: vision-critical design first,
research that unblocks before the work it unblocks, measurement before
allowlists):

1. **The key-item reachability logic** - pure design work, unblocks F7
   (the vision's biggest gap) and two held puzzle/quest variants.
2. **Trilby's one-way ladder** - a run-ending trap, and the only bug on
   this list that costs the player their whole run rather than degrading.
3. **#125 family-scoping + the F6 measurement pass** - turns the boss
   roster from "one chuchu" into a system; also retires a crash risk.
4. **F1's remaining hide modes + dig-room research** (shared survey),
   then **F1c stakes** piloted on the chase.
5. **F7 itself**, once 1 and 4 give it carriers worth drawing.
6. Structural debts on their own clock: 2-door rewiring (any afternoon),
   the inn (waits on its chest probe), C4 curve (waits on its probe),
   Minish layer (waits on #103).

**Testing doctrine** (unchanged, condensed):

1. Tables are the game; the invariant checker validates the tables -
   run it after every build that touches placement data.
2. Runtime self-correction (snap-to-open-ground, rescue failsafes) stays
   on as the second line, so a bad row degrades instead of breaking.
3. Measured docs are the source of truth for placement; guessed
   coordinates don't go into tables.
4. Humans test feel, machines test truth - emulator probes verify state
   and transitions; seeded playtests judge fairness and fun.
5. The decomp's hard limits keep plans honest: 72 entities game-wide,
   the GFX sheet table is the wall (not RAM), no new .bss/.data in
   game.o, new logic over existing assets is cheap while new
   graphics/maps/AI are expensive - which is why the whole plan leans on
   recombination.
6. **Borrowed vanilla objects are only as portable as their art.** An
   object that paints its visual into the room's TILEMAP works only in
   tilesets that carry those tiles; one that carries an entity SPRITE
   renders anywhere. This has now bitten twice - the invisible painted
   shutter, then the lever that drew as garbage in every overworld ? room
   - so before reusing a vanilla object outside its home rooms, check
   which of the two it is.
7. **A collision flood cannot see a ledge.** It follows fully-open tiles,
   so it finds a room's components correctly and then lies about how they
   connect: the tile you hop from reads as ordinary floor, and the tiles
   you hop over read as solid wall. This produced two wrong "sealed
   pocket" calls in one session - Royal Valley's neck at tx 20 (collision
   0x29) and Trilby's Royal Valley arrival, which the user had to correct.
   `tools/quickstart/component_map.py` is the fix: it floods, then WALKS
   the player off every boundary tile of every component and reports where
   they land. Run on Trilby it found seven links between components,
   including two-way ones between the main body and the 85-tile southern
   component that no survey had recorded. Ledges are one-way by nature, so
   its map is directed.
8. **A probe that finds nothing has proven nothing until a control says
   otherwise.** Aug 2026, twice in one session: a walk probe reported
   twenty-two ring doors "dead" and a memory-forced Minish probe reported
   every Minish hole "dead". Both were the harness. Warping the player in
   and holding a direction is not how the engine sees someone who walked
   to a door, and setting the PL_MINISH bit is not the same as being
   Minish. The first one shipped as twenty-one teleport boxes on doors
   that had been working the whole time, and had to be reverted whole.
   The rule that would have caught it costs one extra run: **before
   reporting that something does not work, point the same probe at a case
   known to work.** If the control fails too, the finding is about the
   probe. A positive result (it fired, it spawned, it landed) still
   stands on its own - only negatives need the control.
9. **Fix the vanilla mechanism; do not replace it.** The user's standing
   call, Aug 2026: "we should ONLY have vanilla door mechanics, no more of
   this teleporting/warping stuff". A position box that fires near a door
   is not a door - it takes the room away from the player instead of
   letting them walk through it, and it cannot play the animation the tile
   was drawn for. When a vanilla door will not fire, the fix is the byte
   that is stopping it (an actTile, a collision value), not a trigger box
   layered on top.

10. **You can ask the ROM directly.** `tools/quickstart/callrom.py` calls a
    function inside the running game and reads r0 - warp into whatever
    state the question is about, hand the CPU an address, get the shipped
    answer. That beats re-implementing a rule in Python and checking the
    re-implementation, which only ever tests the copy. Two details make it
    work: mgba's binding refuses to write r15, so PC is set by having
    `ARMRunFake` execute a `bx r3` (in ARM encoding, not Thumb - after a
    warp the CPU is usually parked in the BIOS IRQ wait), and IME has to be
    cleared or an interrupt carries the CPU off with your LR. Static
    functions are absent from `tmc.map`; their addresses come from
    `arm-none-eabi-nm build/USA/src/game.o` plus the `.text` base. The call
    clobbers the context it hijacks, so it is one question per boot.

11. **A probe that forces state can go stale silently.** Sep 2026: the
    blink-sequence puzzle's first probe reported "the blink does not
    blink", and every part of that was the harness. Three faults, each
    worth knowing on its own:
    * The probe stamped a site's KIND into the flag block, the way
      `plates_check.py` still does. That encoding is GONE - a site is one
      DONE bit now and its kind is computed from `(run_seed, site)`
      (`QuickStartContentSiteRoll`), so poking `gRand` cannot move it.
      Pin the RUN SEED with `boot(rom, seed=...)` and then ask the ROM
      which sites that seed makes gate sites (`callrom` on the roll
      function) - guessing a site's kind is no longer possible.
    * It spawned the player ON the site's content spot, so the caged prize
      was picked up on frame one, `QuickStartSetupContentSite` returned
      TRUE, and the site went DONE before the puzzle ever ran. A ? room
      probe must land somewhere that is NOT the content spot.
    * It read the failure as a bug in the C. Doctrine 8 is what caught it:
      the control run showed the site DONE bit already set, which no
      amount of staring at the puzzle's own code would have explained.
    `plates_check.py`, `roster_soak.py` and `los_check.py` were all still
    using the retired encoding; all three are ported. Two of them turned
    out to have drifted further than that, and both are now labelled in
    their own headers rather than left to mislead:
    * **`plates_check.py`**: the deal leg works again, the WALK legs do
      not. Measured both orders - the FIRST plate the probe visits presses
      and the SECOND never does, whichever it is - so the failure follows
      the order, not the plate, which makes it the harness. It pins the
      player's coordinates every frame instead of walking them, and after
      one long pinned stand the next plate's collision never fires. Same
      family as the textbox trap already recorded there.
    * **`los_check.py`**: both legs now read "not spotted", the control
      included, so by doctrine 8 it says nothing about the mechanism. The
      question it asked is answered by shipped code anyway -
      `stealth_check.py` walks the same LOS pair end to end in a real
      region. Confirmed the drift is not from the site-index port: it
      fails identically with the original line.

12. **Ids come from the build, never from a regex over the header.** A hand
    parse of `include/item.h` returned 52 and 57 for the two overworld
    keys; `build/USA/enum_include/item.inc`, which is what the ROM was
    compiled against, says 55 and 60. A parser that silently drops the rows
    it did not anticipate makes every id after them wrong by however many
    it dropped - and the failure is invisible, because asking a gating
    function about the wrong item still gets a perfectly plausible answer
    back. It made `QuickStartKeyRegionAllowed` look permanently permissive
    when it was in fact answering about items that are not gated at all.
    `parse_tables.ITEMS` reads the generated `.inc`; use it.
