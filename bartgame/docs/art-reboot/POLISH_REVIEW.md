# Field Guide Edition polish review

## Review scope

The first pass examined the original-art build at `bc066759`. The user then
identified missing gameplay. The integration merge brings in the November 30
Field Guide Edition at `8e253e6e`. The clean production build matched the
published ROM byte for byte before polish. It includes two generated regions,
the three victory routes, the Trophy Case, sixteen cards and eighty-four
creature types. Its asset build reported 128 sprite sheets and 3,479 frames.

The review uses 240×160 emulator frames for presentation, controls and
occlusion, and indexed sprite sheets at native size and integer zoom for
pixel inspection. The older build supplies the selected art direction and
before evidence where relevant. The Field Guide build supplies the current
gameplay, asset contracts, layout and save format.

## Findings and first plan

| Area | What works | What needs work |
| --- | --- | --- |
| Bloom | Coral petals and an ivory face identify the hero quickly in the original-art pass. Field Guide's feet, grips, and timed blade agree with the controls. | Older baked attacks clip the blade at the canvas edge. Those poses are superseded by Field Guide's separate blade. The current roll ends abruptly in the standing pose. Bring the coral, ivory and teal identity into the current frames and draw a grounded recovery. |
| Enemies and items | The Heart's split and the bestiary's locomotion give the expanded roster useful silhouettes. The newer knight uses one blade pose for contact and rendering. | The Confessor loses its face and cape planes against purple ground. Some small projectiles and late impact frames read as glitter. Of 122 expanded item IDs, 60 have distinct pixel frames. Lit and unlit lamps, arrow bundles, coin denominations and book rewards need distinct details at 1×. |
| Forest and interiors | Field Guide's separate underlay and transparent props correct the green squares that were visible around chests and boulders in the earlier blight. Quiet ground and readable roads already guide the eye. | Verify the joins in generated rooms, especially shorelines, infected roots, event approaches and exposed cliff edges. Preserve the approved tree shapes and the separation between decorative highlights and discovery cues. |
| Curdled Cream | The chosen carved holds, separated terraces, water and route map communicate a mountain with real height. The Bracelet makes wall climbing a distinct action. | Deep wall marks and floor grains can compete with the route. Give the safe tops, climbable faces and true drop sills separate values and attached detail. Review the dynamic wall and waterfall compositor as well as the static tiles. |
| Drain | The hub's distinct stalls and two ladders give the player useful landmarks. The current build keeps the physical Trophy Case and Peddler trade in the intended places. | The old aqueduct pass made a walkable grate read as a pit and the water repeated in bright bands. Verify those cues in the active hub. Refine water clusters, gate and cabinet contrast where the current art needs it. Preserve navigation and occlusion. |
| HUD and menus | Field Guide's compact pods leave play visible. The Pack and Atlas already explain their inputs and give the focused item a stable detail area. The latest shop handles full ammunition correctly. | At 1–3 HP the HUD can show all hearts empty. Similar red map markers for the hero and the Heart are hard to distinguish. Check long labels, ammunition counts, focus and hint readability through each active appearance combination. |
| Cards and Trophy Case | The case keeps a separate exhibit view and persistent records. Cards have dedicated thumbnails, full illustrations, four rarities and trader portraits. | The cabinet's small inactive labels and selected trim have similar values. Packed footer text is hard to skim. A refused offer replaces trade controls. Strengthen both value and shape cues for focus and rarity, keep commands on screen, and differentiate owned copies from permanent discoveries. |
| Maintenance | The new engine deliberately retains earlier save migrations and named art studies. | `make clean` deletes tracked host verification sources and `roomdump.py` ignores its documented cell argument. Check for active callers before removing obsolete paths. Keep archived examples attributed to their own build. |

The first plan was to clean up clipped art and rework room contacts, then
improve focus and verify the old gameplay route. The newer baseline resolves
some of those defects and adds several player-facing contracts. The revised
plan puts damage and traversal cues, collection usability, and verification of
the expanded game ahead of replacing already functional, tested presentation.

## GBA comparison and revised direction

- **The Minish Cap.** Nintendo's screens and manual show equipped items
  adjacent to their buttons, a context-dependent action label, and a different
  prompt for selecting a region and returning from its enlarged view. Separate
  bright character and foreground shapes from broad material compositions.
  In BARTGAME this means keeping stable Pack controls, reviewing the actual
  contact between body and tool, and putting environmental detail around the
  routes it describes. [Nintendo screenshots](https://www.nintendo.co.jp/event/e3/gbasoft/legendofzelda/index.html) · [Instruction booklet, pp. 10–15](https://www.videogamemanual.com/gba/Legend%20of%20Zelda%2C%20The%20-%20The%20Minish%20Cap%20%28USA%29.pdf#page=14)
- **Metroid Fusion.** Its game-screen and map diagrams separate live resources,
  explored space, special markers and current position. The navigation screen
  adds instructions in the context where they are useful. Preserve that
  separation of jobs in BARTGAME's small HUD and atlas. Give the player marker
  a different shape from the boss, distinguish visible climbing holds from
  decorative stone, and keep the immediate action readable during feedback.
  [Nintendo instruction booklet, pp. 13–17](https://www.nintendo.com/eu/media/downloads/games_8/emanuals/game_boy_advance_8/Manual_GameBoyAdvance_MetroidFusion_EN_DE_FR_ES_IT.pdf#page=8)
- **Advance Wars.** Its selection and terrain information screens put unit
  identity, state and terrain consequences in stable places while the map
  communicates terrain and viable actions. In BARTGAME use a persistent row
  pointer and filled focus field, a consistent location for current quantity
  or completion, and a short footer describing the action. Let the detailed
  view carry longer lore. [Nintendo game overview](https://www.nintendo.com/en-gb/Games/Game-Boy-Advance/Advance-Wars-866532.html) · [GBA terrain information capture](https://www.mobygames.com/game/4990/advance-wars/screenshots/gameboy-advance/537919/) · [GBA unit information capture](https://www.mobygames.com/game/4990/advance-wars/screenshots/gameboy-advance/537920/)

## Implementation plan

1. Keep Field Guide's collision, seeds, enemies, save migrations, map knowledge
   rules and input assignments as the acceptance baseline. Preserve native
   sprite sizes, separate equipment and bodies, paired cliff geometry, and
   the chosen Cream and Forest profile contracts.
2. Carry the approved original-art colors and authored pixel clusters into
   the current Bloom, regional materials and title. Refine poses, surfaces,
   water and attachments where native captures expose a problem. Keep ambient
   glitter at its existing cadence and focus strong highlights on action.
3. Give the bestiary and expanded equipment recognizable variation at field
   size. Refine material planes and purposefully draw distinct item states,
   price tiers and contents. Keep all existing behavior and indices.
4. Use strong, stable focus across the HUD, dialogue, Pack, Atlas, cards and
   cabinet. Represent nonzero HP, separate semantic map signs, keep trade
   instructions visible during refusal, and provide a second native cue for
   card rarity. Preserve discoveries and trade outcomes across save and return.
5. Repair confirmed maintenance problems and retire only paths verified to
   have no active callers. Rebuild, recheck the relevant behavior and asset
   contracts, then capture all sprite sheets and a wide set of real play,
   interface, equipment, regional and ending states from the delivered ROM.

## Changes adopted

| Area | Close review and resolution |
| --- | --- |
| Title and Bloom | The aqueduct returns at native resolution with a fixed, opaque choice panel over the scenery. The selected option has an ivory field and pointer. Bloom's light face and coral petals stay visible against both Cream limestone and Forest turf. Leaf highlights follow the body and grips. Roll recovery hands off through a grounded pose. The held blade and shield stay on their separately timed runtime sprites. |
| Bestiary | Reused idle silhouettes made the Octorok windup difficult to call in all directions. The four Octorok families now crouch and flare before a shot. The Reliquary Snout's charged plate and the Confessor's lighter face and offset cape mark their respective preparations. Blade contact and telegraph timing stay synchronized. |
| Small art | The card portrait's detached Bloom accent is now connected to the flower. The isolated flecks around the sinking-ripple effect move between frames and are deliberate. Six ambient glitter frames match the baseline. The 183 revised enemy, item, effect and map frames contain no single isolated opaque pixels in an eight-neighbor scan. The 122 expanded inventory frames now contain 115 distinct designs, including separate lit lamps, denominations and ammunition bundles. Empty slots and equivalent empty bottles can share art. |
| Forest and caves | Blight scratches use quieter, connected clusters. Bright edges follow shore, root and ledge forms. The live mystery tile route now uses its own floor and wall treatment. Stone cave, hollow and thicket floors share a readable value range while the architecture and feet remain distinct. Generated layouts, palette bank counts and entrance positions follow the Field Guide. |
| Curdled Cream | The walking surface has a pale upper bevel. Broad slate layers and bright handholds clarify which faces offer grip. The dark lower eave of a real drop remains distinct from the safe top. Short connected streaks give the one-, two- and three-tile waterfalls a common texture. Trials, required climbs, descent routes and the summit use the same layouts. |
| Drain | A walkable grate now has continuous crossbars. Bridge abutments meet the floor. Copper lips anchor the falls and ripples spread in small, offset clusters. Bright lettering distinguishes the physical Trophy Case from adjacent brass fittings. The Wizard's flame and portraits retain their established roles. |
| HUD and interface | Quarter-heart fills prevent a living Bloom from showing an empty last heart. The composed fills use the existing HUD tiles and leave the Trophy Case text allocation available. The Atlas gives the ivory player arrow and mauve split-heart icon different shapes. Long equipment labels and action hints fit the Pack panel. The seed shop communicates the bag prerequisite and shows the carried amount and capacity when available. |
| Cards and Trophy Case | Each of the 16 cards carries one to four bottom-edge seals alongside its frame color. Traders keep browse, offer and back instructions visible through refusals. A matching offer has a bright outline and a one-copy explanation. The Trophy Case uses a stronger selection field and a mechanical pointer, short two-line instructions and a full 48-pixel card image. `Copies` sits within the plaque's drawable area and records stay visible after all copies have been traded. |
| Maintenance | Five verification sources now live under `tools/host`, where a clean build preserves them. `roomdump.py` honors the requested cell and draws the active BG tilemaps. A broken and unreferenced folk preview wrapper was removed with its historical revision recorded. The Bloom test reads the deployed seed's current actor type and distinguishes lift updates from adjacent repeated video frames. |

The production static tile counts are 715/768 Forest, 714/1024 Drain,
859/1024 Cream, and 253/1024 mystery. Existing profile and resident HUD tile
limits still apply. The chosen render paths and the stills were tested on mGBA
0.10.5 at 240×160. The gallery includes both ordinary play and test views of
particular combat states, loot rolls, seeded rooms or long inventory lists.
Capture records identify those fixtures.

## Verification

The playable cartridge was built from `e2c687c9` and reproduced in a clean
checkout with the same toolchain. Both builds produced SHA-256
`7bf9c21ecfdee18360a83c1d7b23bf0f2f63ed6b6dfd98672c67cf9714acc010`.

| Check | Result |
| --- | --- |
| Field Guide regression matrix and Grail route | 599 of 600 assertions passed across combat, the three victories, early and late save states, regional objectives, cargo, courier runs, upgrades, shops and the Cream Atlas. All 579 comparable matrix outcomes match the published Field Guide. |
| The Curdled Cream | 75 of 75 assertions on entry, grounded and wall combat, knockoff, walking and climbing, trials, controlled descents, the summit battle and a fresh run after victory. All eight room archetypes and three waterfall widths were loaded. |
| Trophy Case and trading | The physical cabinet and expedition save passed 65 of 65. Trading and discovery passed 66 of 66. A separate Rind Collector card trade, bridge crossing, reward and revisit passed 13 of 13. |
| Bloom | 473 of 473 on both the published Field Guide and polished ROMs with the corrected assertions. Checks cover facings, held and deployed equipment, wall lifts and animation timing. |
| Menus and map | All nine appearance combinations exercised in mGBA. The original and gilt HUD builds show increasing fill at 0, 2, 4, 6 and 8 HP. At 240×160 the longest Pack heading and its complete action fit the panel. Title pixels match the uploaded Mode 3 frame. |
| Layout and tools | 50 generated Forest rooms across two seeds and 195 interior-arrival checks across 32 cases. `make verify-world` passed 19,999 world seeds and 5,000 per pacing profile. `make clean` preserves the relocated host sources. The room inspector selected the requested cell and its composed background matched a 38,400-pixel emulator frame. |

The sole matrix failure is an older fixture that expects the red-fusion
site at its previous generated location in seed `0xb4a7`. The same fixture
fails against the published Field Guide ROM. The separate live Rind route
checks the current traded-card bridge and collection flow. Verification
used mGBA and the host generators. Hardware display and timing remain
unverified.
