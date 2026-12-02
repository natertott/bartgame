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
