# BARTGAME downloads

## Field Guide Edition

[Download the complete edition](field-guide-edition/bartgame-field-guide-edition.zip) · [Playable ROM](field-guide-edition/bartgame-field-guide.gba) · [Illustrated instruction booklet](field-guide-edition/bartgame-instruction-booklet.pdf) · [Cover, trailer, screenshots and test results](field-guide-edition/README.md)

## The Drain Trophy Case

[Download the playable GBA ROM](https://raw.githubusercontent.com/natertott/bartgame/cream-art-studies/downloads/trophy-case-936db7c9/bartgame-trophy-case.gba).
This standalone build comes from `936db7c9`. It simplifies the Drain and adds
a native Trophy Case for milestones, items, creatures and Trading Cards. Face
the north-bank cabinet and press A. [Native screenshots and case controls](../art-review/trophy-case/README.md)

The ROM passed the Trophy Case, legacy save, Trading Cards, Cream, combat and
item checks in mGBA 0.10.5.

SHA-256 `e7dcc0fa3571a4703cfb10e36f09032fae1c4cad42586100ffcc6f59e824a9fc`

## Bloom combat and controls

[Download the playable GBA ROM](https://raw.githubusercontent.com/natertott/bartgame/cream-art-studies/downloads/combat-ab82d2a5/bartgame-combat.gba).
This standalone build comes from `ab82d2a5`. The sword follows the visible
blade in all four facings, and enemy contacts account for body shape and
elevation. Bloom's guard speed, roll timing, and sword technique inputs follow
the Minish Cap handoff. [Combat and controls study](../bartgame/docs/COMBAT_MECHANICS.md)

mGBA 0.10.5 passed 62 focused combat and movement checks, 724 sword art and
contact checks, 105 Cream checks across two seeds, 65 Trading Cards checks,
and 19 item checks. The combat probes use declared position and loadout
fixtures and measure the effects of real button input.
The older presentation probe reports the same eight planted-bomb and lift
timing mismatches on this build and the prior Trading Cards ROM.

SHA-256 `8ebe1707d9a3153a7d79a76bbaa38416354a1480385f3b1df094b97a54931358`

## Trading Cards and Curdled Cream wall climbing

[Download the playable GBA ROM](https://raw.githubusercontent.com/natertott/bartgame/cream-art-studies/downloads/trading-cards-0a51e2ea/bartgame-trading-cards.gba).
This standalone build comes from `0a51e2ea` and passed 65 Trading Card checks
and 75 Curdled Cream regression checks in mGBA 0.10.5.

SHA-256 `53f58dbff612c4e1a49c9391e7deb915962aac238cdf4a25268158e4776a3773`

## Five Cream polish builds

[Gallery, 15 ladder options and individual ROMs](../cream-polish-review/README.md)
· [Download all five ZIP](https://raw.githubusercontent.com/natertott/bartgame/cream-art-studies/downloads/cream-polish-687e6c0e/all-five.zip)
· [Builds and hashes](cream-polish-687e6c0e/README.md).

Optional profiles7–11 add masked rock detail, projecting ledges, connected
shadows, paired ladders and blue falls of varying width.

## Fractured Rind — optional Cream refinement

[Playable review ROM, ZIP, checksums and actual mGBA gallery](../cream-depth-review/README.md).
Study5's palette, unequal native rock spans, clear drop ledges and destination
shadows derived from actual traversal. Build with `BART_CREAM=6`.

## Five optional Cream art directions

- [Download all five playable studies](https://raw.githubusercontent.com/natertott/bartgame/cream-art-studies/downloads/cream-art-studies-4966dab4/five-cream-art-studies.zip)
- [Matched mGBA gallery, live climbs and individual ROMs](../cream-art-review/README.md)
- [Hashes and native evidence](cream-art-studies-4966dab4/README.md)

New Cream terrain and interactables; the production default remains unchanged.

## Regional handoff integration — current release

- [Download ROM](https://raw.githubusercontent.com/natertott/bartgame/handoff-restoration-curdled-cream/downloads/regional-handoff-51880a55/bartgame-51880a55.gba)
- [ZIP and checksums](regional-handoff-51880a55/README.md)
- [Actual mGBA gallery, controls and qualification](../regional-handoff-review/README.md)

Events, rotating regional quests, fusions, mechanisms, waves and an additional
four-seal ending now play in Forest/Cream. Cream uses a second Forest-style
wall ladder. Existing art, original boss wins, music and old saves remain.

## Curdled Cream entrance repair — historical build

- [Download repaired ROM](https://raw.githubusercontent.com/natertott/bartgame/handoff-restoration-curdled-cream/downloads/curdled-cream-door-2bc08eca/bartgame-2bc08eca.gba)
- [ZIP and checksums](curdled-cream-door-2bc08eca/README.md)
- [Real-input door verification and Annex provenance correction](../curdled-cream-review/door-fix/README.md)

Fixes walking into the Cream/Annex arches and pressing A inside them.

## Curdled Cream and handoff restoration — preceding build

- [ROM](https://raw.githubusercontent.com/natertott/bartgame/handoff-restoration-curdled-cream/downloads/curdled-cream-0b9344d7/bartgame-0b9344d7.gba)
- [ZIP](https://raw.githubusercontent.com/natertott/bartgame/handoff-restoration-curdled-cream/downloads/curdled-cream-0b9344d7/bartgame-0b9344d7.zip)
- [Actual mGBA gallery, controls and qualification](../curdled-cream-review/README.md)
- [Checksums and frozen evidence](curdled-cream-0b9344d7/README.md)

Adds the directed5×5 climbing region, impact-thrown bombs and the restored
handoff systems. Existing sprite artwork and the original soundtrack remain.

## Optimized game engine

Measured room/crowd bottlenecks are removed while preserving the existing art,
enemy AI, effects and mechanics. The review includes real mGBA frame traces,
recordings, CPU diagnosis, native comparisons and the tested limits.

- [Full diagnosis, performance charts and recordings](../performance-review/README.md)
- [Download ROM](https://raw.githubusercontent.com/natertott/bartgame/performance-optimization/downloads/performance-c09e290/performance-c09e290.gba)
- [Download ZIP](https://raw.githubusercontent.com/natertott/bartgame/performance-optimization/downloads/performance-c09e290/performance-c09e290.zip)
- [Build identity and checksums](performance-c09e290/README.md)

Source `c09e2909`. All 75 sampled natural rooms and all 30 sustained enemy
fixtures run at full sampled cadence. The preceding art/UI release below
remains available for comparison.

## Gleaming HUD and native item refresh

Larger item silhouettes and A/B/L medallions, press illumination, restrained
gold shimmer and a larger minimap with a blinking current room. The refined
forest remains selected.

- [Actual mGBA views, animation and complete native item catalog](../art-review/hud-gilt/README.md)
- [Download the ROM](https://raw.githubusercontent.com/natertott/bartgame/hud-gilt-polish/downloads/hud-gilt-4747b67/hud-gilt-4747b67.gba)
- [Download the ZIP](https://raw.githubusercontent.com/natertott/bartgame/hud-gilt-polish/downloads/hud-gilt-4747b67/hud-gilt-4747b67.zip)
- [Build and checksums](hud-gilt-4747b67/README.md)

Game/art source4747b678; normal `BART_HUD=1`. `BART_HUD=0` preserves
the previous compact HUD/items when reproducing earlier forest profiles.

## Refined forest rooms and details

The normal build now uses profile32: coherent brooks and ponds, useful
crossings, worn trail networks and contextual woodland details. The approved
twelve healthy/sick/dead trees retain their original native drawings.

- [Eight real rooms, matched before/after, native details and videos](../art-review/forest-room-cohesion/README.md)
- [Download the ROM](https://raw.githubusercontent.com/natertott/bartgame/forest-room-cohesion/downloads/forest-room-cohesion-4024902/forest-room-cohesion-4024902.gba)
- [Download the ZIP](https://raw.githubusercontent.com/natertott/bartgame/forest-room-cohesion/downloads/forest-room-cohesion-4024902/forest-room-cohesion-4024902.zip)
- [Build and checksums](forest-room-cohesion-4024902/README.md)

Game/art source `4024902`. Historical profiles0–31 remain byte-identical.
The earlier tree-only build below is retained for comparison.


## Selected repeated forest trees

The approved healthy, sick and dead 32×32/16×32 trees are integrated into the
normal procedural forest. That earlier release selects profile31. These are playable
builds, with real mGBA complete-room camera mosaics and native HUD views.

- [View the actual rooms and movement clips](../art-review/forest-trees-integrated/README.md)
- [Download the ROM](https://raw.githubusercontent.com/natertott/bartgame/forest-trees-integrated/downloads/forest-trees-integrated-fd7465d/forest-trees-integrated-fd7465d.gba)
- [Download the ZIP](https://raw.githubusercontent.com/natertott/bartgame/forest-trees-integrated/downloads/forest-trees-integrated-fd7465d/forest-trees-integrated-fd7465d.zip)
- [Build and checksums](forest-trees-integrated-fd7465d/README.md)

Game/art source `fd7465d`. Historical profiles0–30 remain byte-identical.
All prior unselected forest proposals below are historical comparisons.

## Eight leafy canopy alternatives

Veinbound Oak, Patchblight Beech, Spore Drift, Bracketwood, Violet Leaf Mosaic,
Black Sap Bough, Silkbound Crown and Canker Bloom retain grey dead grass and
living greenery while exploring eight infection treatments over recognizable
tree crowns. Horizontal branches partly cover Bloom while his current native
silhouette remains visible.

- [Compare all eight in actual mGBA and native sprite sheets](https://github.com/natertott/bartgame/blob/forest-canopy-v3/art-review/forest-canopy-v3/README.md)
- [Download all eight playable ROMs](https://raw.githubusercontent.com/natertott/bartgame/forest-canopy-v3/downloads/forest-canopy-v3-e923557/forest-canopy-v3-e923557.zip)
- [Individual ROMs and checksums](forest-canopy-v3-e923557/README.md)

Game/art source `e923557`. These remain optional `BART_FOREST=11..18`
comparisons, using previous profile6 as fixed non-canopy context. Ordinary
forest0 and all historical profiles0–10 remain byte-identical. Actual generated
rooms, explicit diagnostics and source diagrams are separately labelled.

## Second forest pass: infection and layered depth

Five new options add blackened wood and bright purple blight, foreground leaves
that Bloom can walk beneath, real lower root passages, rounded terrain joins,
ten wooden chest forms and fifteen forest folk with matching portraits.

- [Compare actual mGBA footage and every native asset](https://github.com/natertott/bartgame/blob/forest-concepts-v2/art-review/forest-concepts-v2/README.md)
- [Download all five playable ROMs](https://raw.githubusercontent.com/natertott/bartgame/forest-concepts-v2/downloads/forest-concepts-v2-e5e3fcb/forest-concepts-v2-e5e3fcb.zip)
- [Individual ROMs and checksums](forest-concepts-v2-e5e3fcb/README.md)

Game/art source `e5e3fcb`. These remain unselected studies, built with
`BART_FOREST=6..10`; the ordinary build remains forest0. The root arch supports
a genuine lower passage, without an accessible upper deck. Generation repairs
reserve interaction approaches and keep required quest fixtures usable.

## Five forest environment alternatives

Fern & Oak, Silver Willow, Copper Beech, Velvet Cedar and Pale Orchard keep
readable green grass and brown dirt through increasing structural blight.
Each complete set includes terrain/transitions, water, trees, props, gates,
chests, entrances, interiors, forest folk and matching portraits.

- [Compare all five in actual mGBA and native asset sheets](https://github.com/natertott/bartgame/blob/forest-concepts/art-review/forest-concepts/README.md)
- [Download all five playable ROMs](https://raw.githubusercontent.com/natertott/bartgame/forest-concepts/downloads/forest-concepts-73df5c1/forest-concepts-73df5c1.zip)
- [Individual ROMs and checksums](forest-concepts-73df5c1/README.md)

Game/art source `73df5c1`. These are unselected `BART_FOREST=1..5` studies;
normal builds retain production forest0 and the selected bestiary below.
There are 2,760 native catalog frames and 503 actual mGBA cases, with 3,337
runtime checks. The independent main audit passes 75,315 checks. Source
catalogs and actual game footage are clearly separated.

## Selected enemies and broken purple Heart

The selected Coin Toad, Quill Moth, Trumpet Bellflower, Pear Bladder and Moth
Confessor are now production defaults. The boss is a new purple Heart split
down the middle through all thirteen poses.

- [Download the ROM](https://raw.githubusercontent.com/natertott/bartgame/selected-enemies-heart/downloads/selected-enemies-770b542/selected-enemies-770b542.gba)
- [Download the ZIP](https://raw.githubusercontent.com/natertott/bartgame/selected-enemies-heart/downloads/selected-enemies-770b542/selected-enemies-770b542.zip)
- [Actual mGBA images, animations and complete source artwork](https://github.com/natertott/bartgame/blob/selected-enemies-heart/art-review/selected-enemies-heart/README.md)
- [Release and checksums](selected-enemies-770b542/README.md)

Game/art source `770b542`; ordinary `make -j4` selects `BART_ENEMY=11`.
Thirteen actual cases pass 88 runtime checks; 12,919 independent checks pass.
Earlier branch-specific releases and comparison studies remain below.

## Selected interfaces and sixty animated enemy studies

Home-screen Options combines Winebound Folio, Mossbound Fieldbook or Ivory
Reliquary frames with three independent color palettes. The gameplay HUD uses
Winebound; inventory uses Workbench; the regional graph and chamber zoom show
clear, separate event badges at actual feature positions.

- [Actual UI/maps, sixty enemy concepts and complete animation comparisons](https://github.com/natertott/bartgame/blob/appearance-enemy-studies/art-review/appearance-enemy-studies/README.md)
- [Download the selected-interface game](https://raw.githubusercontent.com/natertott/bartgame/appearance-enemy-studies/downloads/appearance-enemy-5eedc6d/00-selected-ui-existing-enemies.gba)
- [Download that game and all ten enemy-study ROMs](https://raw.githubusercontent.com/natertott/bartgame/appearance-enemy-studies/downloads/appearance-enemy-5eedc6d/selected-ui-and-ten-enemy-studies.zip)
- [Individual options and checksums](appearance-enemy-5eedc6d/README.md)

Game/art source `5eedc6d`. The interface choices are adopted; enemy forms
remain ten alternatives per current behavior for feedback. There are 640 native
frame instances and actual AI recordings for all ten sets. Prior releases below
retain their branch-specific behavior and evidence.

## New: five interface remixes and ten menu layouts

Five new skins combine the preferred folio/brocade/ledger structures with
wine, green and ivory palettes. Ten independently selectable menu layouts
explore loadout comparison, tool-use labels, focus cards, a wheel, ribbon,
route maps and simultaneous overview/chamber inspection.

- [Actual mGBA images, videos, critique and research](https://github.com/natertott/bartgame/blob/ui-menu-exploration/art-review/ui-menu-exploration/README.md)
- [Download the baseline and all fifteen studies](https://raw.githubusercontent.com/natertott/bartgame/ui-menu-exploration/downloads/ui-menu-studies-d113d39/baseline-and-fifteen-studies.zip)
- [Individual ROMs and checksums](ui-menu-studies-d113d39/README.md)

Frozen game/art source `d113d39`. All 312 actual presentations, 1,166 runtime
checks and 7,523 independent preservation/encoding checks pass. These are
optional playable studies; normal builds retain the final Drain and UI0/MENU0.
The minimap and equipped-item ammunition remain on the compact gameplay HUD.

## Final Drain and five interface options

The final sewer combines the selected components, with corrected arches, a
taller ladder, distinct side walls, a larger leaking pipe and a left-edge
profile outlet. Five new UI skins share a compact top HUD, bottom-right
minimap and ammunition counts only for equipped blightseeds/bow.

- [Final room and all five interfaces, actual mGBA gallery](https://github.com/natertott/bartgame/blob/drain-final-ui-studies/art-review/drain-final-ui/README.md)
- [Download the final neutral-interface ROM](https://raw.githubusercontent.com/natertott/bartgame/drain-final-ui-studies/downloads/drain-final-ui-87abc1b/00-final-drain-quiet-brass.gba)
- [Download the final room and all five UI options](https://raw.githubusercontent.com/natertott/bartgame/drain-final-ui-studies/downloads/drain-final-ui-87abc1b/final-drain-and-five-ui-studies.zip)
- [Checksums](drain-final-ui-87abc1b/SHA256SUMS.txt)

Source `87abc1b`. All 234 fresh actual presentations and 60,403 combined
verification checks pass. The final room is the new build default; UI1–5
remain options for selection. Earlier branch-specific releases are below.

## New studies: feedback-led Drain variations

Five new floor, wall, fixture and character treatments respond to the second
pass's feedback. Frog variations retain the preferred #1 identity; wizards
start from #5. Water has descending streaks and impact foam, the ladder has
a visible filled up-arrow below the HUD, and outlet/storage shapes are clearer.

- [Five new options, all asset atlases and fresh mGBA recordings](https://github.com/natertott/bartgame/blob/sewer-concepts-v3/art-review/sewer-concepts-v3/README.md)
- [Download all eight playable study ROMs](https://raw.githubusercontent.com/natertott/bartgame/sewer-concepts-v3/downloads/sewer-concepts-v3-22b0af6/all-eight-sewer-concepts.zip)
- [Source and checksums](sewer-concepts-v3-22b0af6/README.txt)

Game/art source: `22b0af6`. These remain selection studies; the released
Step-and-cut game below stays unchanged.

## Updated studies: reference-led Drain redesign

All five Drain styles and three mixed rooms have been redesigned using the
six uploaded pixel-art articles. New silhouettes, material planes, quieter
ground, flowing water and coordinated frog breathing follow the page-cited
shared art rules. The room, Bloom, glitter and shared game UI remain intact.

- [Full refreshed gallery, before/after boards and 80 real mGBA recordings](https://github.com/natertott/bartgame/blob/sewer-concepts-v2/art-review/sewer-concepts-v2/README.md)
- [Download all eight playable study ROMs](https://raw.githubusercontent.com/natertott/bartgame/sewer-concepts-v2/downloads/sewer-concepts-v2-476d1ed/all-eight-sewer-concepts.zip)
- [Source and checksums](sewer-concepts-v2-476d1ed/README.txt)
- [Shared art bible](../bartgame/docs/art-reboot/ART_BIBLE.md) · [Direction log](../bartgame/docs/art-reboot/ART_DIRECTION_LOG.md) · [Reference application](../bartgame/docs/art-reboot/REFERENCE_APPLICATION.md)

Frozen game/art source: `476d1ed`. All 21,971 checks pass. These are updated
selection studies; the normal released game remains the Step-and-cut build below.

## Optional: five Drain art concepts and three mixed rooms

The `sewer-concepts` branch offers native sewer art choices for feedback:
gray slimy brick, gold outfalls, moving sewage, clearer rails/bridge/ladder,
five cartoon frog Peddlers and five hooded purple flame-staff wizards.
The room layout, Bloom and glitter stay intact. Normal builds still use the
released room; these studies do not replace the stable release below.

- [Review every asset choice, full rooms and actual mGBA recordings](https://github.com/natertott/bartgame/blob/sewer-concepts/art-review/sewer-concepts/README.md)
- [Download all eight playable ROMs](https://raw.githubusercontent.com/natertott/bartgame/sewer-concepts/downloads/sewer-concepts-486c1c3/all-eight-sewer-concepts.zip)
- [ROM names, source and checksums](sewer-concepts-486c1c3/README.txt)
- [SHA256 checksums](sewer-concepts-486c1c3/SHA256SUMS.txt)

Game/art source: [`486c1c3`](https://github.com/natertott/bartgame/commit/486c1c3b8c05f33003ce3bf43ab240ecd8414120).
All 21,637 audit/runtime checks and 80 actual-run cases pass.

## Latest: selected Step-and-cut sword swing

Bloom now uses the selected whole-body Step-and-cut: eight coordinated body
and blade poses per facing, matching visible reach and damage bounds, and a
predictable four-update preparation, seven-update cut and seven-update recovery.
The full game includes all previous native art, areas and gameplay. Existing
saves remain compatible. Normal builds select this swing automatically.

- [Download the GBA ROM](https://raw.githubusercontent.com/natertott/bartgame/art-reboot/downloads/step-and-cut-7c46553/bartgame-step-and-cut-7c46553.gba)
- [Download the ZIP](https://raw.githubusercontent.com/natertott/bartgame/art-reboot/downloads/step-and-cut-7c46553/bartgame-step-and-cut-7c46553.zip)
- [Actual mGBA previews and verification](../art-review/step-and-cut/README.md)
- [SHA256 checksums](step-and-cut-7c46553/SHA256SUMS.txt)

Built with ordinary `make -j4` from source [`7c46553`](https://github.com/natertott/bartgame/commit/7c46553ff80bf558daa66f02c2b6d4d9f468e888)
on `art-reboot`. All 1,359 checks and 20 fresh capture cases pass. The ROM is
byte-identical to the approved Step-and-cut prototype.

ROM SHA256: `547674bfd44f79cd5614f3188bad86f8ed8a4a9ea9cee060e1236ca0c832c97a`

## Sword-swing comparison prototypes

[Review all five actual mGBA variations](../art-review/sword-studies/README.md) ·
[Download all five playable ROMs](sword-studies-89978ba/all-five-sword-studies.zip).
Step-and-cut (variation 3) is now the production default. The other four
remain archived comparison options.

## Previous: complete native art reboot

Every active visual family shares one native-resolution art direction: compact
Bloom, tile-sized drops, coherent world materials, cleaner actions, legible
interactions, abundant surface glitter, native title/portraits and a 24px HUD.
The 5×5 forest, trials, item pockets, quests and saves remain supported.

- [Download the GBA ROM](https://github.com/natertott/bartgame/raw/refs/heads/art-reboot/downloads/art-reboot-202c75e/bartgame-art-reboot-202c75e.gba)
- [Download the ZIP](https://github.com/natertott/bartgame/raw/refs/heads/art-reboot/downloads/art-reboot-202c75e/bartgame-art-reboot-202c75e.zip)
- [SHA256 checksums](art-reboot-202c75e/SHA256SUMS.txt)
- [Actual mGBA gallery, recordings, research and art bible](../art-review/reboot/README.md)

Built from source [`202c75e`](https://github.com/natertott/bartgame/commit/202c75e8ffbfa6079d011a2848f5d9f6305ca9dc) on `art-reboot`.
Open the `.gba` in mGBA. The ZIP contains the same ROM, controls and checksum.
This is the first complete shared native direction; some mixed blight edges
remain angular and further terrain polish is documented in the critique.

ROM SHA256:

```text
41dc680068c094416e92152d4c22637c10d6a055d2bee63ce7700c419490e92d
```

## Previous: readable interactive scenery

Larger wooden, brass and relic chests, full-tile switches, tall cave/hollow/
thicket entrances, clear pits and barriers, larger censers/pots, and explicit
healing shrine markers now stand out against the forest and blight. Intact
barriers stay in front of hidden hoards. A pre-existing unreachable-censer
placement bug is fixed. Existing rewards, progression and saves are retained.

- [Download the final GBA ROM](https://github.com/natertott/bartgame/raw/refs/heads/forest-art/downloads/interactive-scenery-3d3f8aa/bartgame-interactive-scenery-3d3f8aa.gba)
- [Download the ZIP](https://github.com/natertott/bartgame/raw/refs/heads/forest-art/downloads/interactive-scenery-3d3f8aa/bartgame-interactive-scenery-3d3f8aa.zip)
- [SHA256 checksums](interactive-scenery-3d3f8aa/SHA256SUMS.txt)
- [40 actual mGBA cases, comparisons and video](../forest-review/interactive-scenery/README.md)

Open the `.gba` in mGBA. Built from game source commit
[`3d3f8aa`](https://github.com/natertott/bartgame/commit/3d3f8aa970a163959655463dc52efd75c15597e1).
All 625 sampled generated rooms pass traversal checks, and all 549 interaction
checks pass. Previous forest, blight, Bloom, item and title updates are included.

ROM SHA256:

```text
bbd08678b1e10fb110e562a6374b0242cb8e73affbdd747f033fd0ce99619eee
```

## Previous: complete Bloom animation polish

Bloom now has direction-correct equipment depth, cleaner sword and item
motions, continuous lifting/throwing, guard walking, phased jumps with ground
shadows, and polished roll, hurt, drowning and death poses. Airborne damage
and wall bounces now recover to a proper landing. All previous forest, item
and title updates are included.

- [Download the final GBA ROM](https://github.com/natertott/bartgame/raw/refs/heads/forest-art/downloads/bloom-suite-c518ba9/bartgame-bloom-suite-c518ba9.gba)
- [Download the ZIP](https://github.com/natertott/bartgame/raw/refs/heads/forest-art/downloads/bloom-suite-c518ba9/bartgame-bloom-suite-c518ba9.zip)
- [SHA256 checksums](bloom-suite-c518ba9/SHA256SUMS.txt)
- [99 actual mGBA before/after recordings and video reel](../forest-review/bloom-suite/README.md)

Open the `.gba` in mGBA. Built from game source commit
[`c518ba9`](https://github.com/natertott/bartgame/commit/c518ba9fbdc4efdee5b43330dcbd5105c329eaa6).
The 97 ordinary action clips retain their gameplay traces; two recovery
clips demonstrate intentional hovering fixes. Save data remains compatible.

ROM SHA256:

```text
d5f9eda0647c0b197011656cd9fd758f2438df6c4e7e212dd100d31fc3f130ac
```

## Previous: regular forest material polish

The regular forest now uses clustered cool-green foliage, clearer oak,
birch and fir sprites, warm roots, quiet ground, mossy banks and subtle
water reflections. Shared woodland materials connect it to the updated
blighted forest. All previous item, title and Bloom updates are included.

- [Download the updated GBA ROM](https://github.com/natertott/bartgame/raw/refs/heads/forest-art/downloads/healthy-reference-fe25dc1/bartgame-healthy-reference-fe25dc1.gba)
- [Download the updated ZIP](https://github.com/natertott/bartgame/raw/refs/heads/forest-art/downloads/healthy-reference-fe25dc1/bartgame-healthy-reference-fe25dc1.zip)
- [SHA256 checksums](healthy-reference-fe25dc1/SHA256SUMS.txt)
- [Actual mGBA comparisons, screenshots and animation](../forest-review/healthy-reference/README.md)

Open the `.gba` in mGBA. Built from source commit
[`fe25dc1`](https://github.com/natertott/bartgame/commit/fe25dc1f38dd2d6894f53c3130785235d2b4db70).
All 75 sampled room layouts and spawn records match the previous build;
progression, surface and rendering checks pass.

ROM SHA256:

```text
d346f72866060e452f8751efc51dc0b074d8cb240ceba159784b97939da78f59
```

## Previous: Blighted Forest atlas artwork

The forest now uses blue-violet canopy, luminous mossy ruins, quieter purple
earth, softer decay edges, twisted trees, crystals, pools and mist inspired
by the supplied atlas. This build retains the previous item, title and
Bloom animation updates.

- [Download the updated GBA ROM](https://github.com/natertott/bartgame/raw/refs/heads/forest-art/downloads/blight-reference-cdb99b8/bartgame-blight-reference-cdb99b8.gba)
- [Download the updated ZIP](https://github.com/natertott/bartgame/raw/refs/heads/forest-art/downloads/blight-reference-cdb99b8/bartgame-blight-reference-cdb99b8.zip)
- [SHA256 checksums](blight-reference-cdb99b8/SHA256SUMS.txt)
- [Actual mGBA screenshots, comparisons and animation](../forest-review/blight-reference/README.md)

Open the `.gba` in mGBA. Built from source commit
[`cdb99b8`](https://github.com/natertott/bartgame/commit/cdb99b8ff213cd4328083b750acb9513237704b1).
All 75 sampled generated rooms preserve their collision and spawn records;
all three required rewards and the Heart remain completable.

ROM SHA256:

```text
d3b9049cdcc48f43aa6415838d28fa8f2efc15cdeb6341b2660dbe244b95bd76
```

## Previous: supplied item and shield artwork

This build includes the supplied item and shield designs, richer inventory
palettes, matching held-item art, the imported title and Bloom animation polish.

- [Download the updated GBA ROM](https://github.com/natertott/bartgame/raw/refs/heads/forest-art/downloads/items-reference-ac29db7/bartgame-items-reference-ac29db7.gba)
- [Download the updated ZIP](https://github.com/natertott/bartgame/raw/refs/heads/forest-art/downloads/items-reference-ac29db7/bartgame-items-reference-ac29db7.zip)
- [SHA256 checksums](items-reference-ac29db7/SHA256SUMS.txt)
- [Actual mGBA item comparisons](../forest-review/items-reference/README.md)

Open the `.gba` in mGBA. Built from source commit
[`ac29db7`](https://github.com/natertott/bartgame/commit/ac29db7) on `forest-art`.
All 2,920 rendering, palette, gameplay and title checks passed.
The wooden shield starts owned. Green-and-gold upgrade art is supported;
the upgrade has not been assigned to a new loot reward.

ROM SHA256:

```text
22655879ab59d8c93a80e7dfcbaecec98465bb5f723086233c25516e0efd3d45
```

## Previous: imported title artwork

The opening screen now imports the supplied screenshot at 240×160, using
2,070 colours in the GBA's direct-colour display.

- [Download the updated GBA ROM](https://github.com/natertott/bartgame/raw/refs/heads/forest-art/downloads/title-reference-66422bc/bartgame-title-reference-66422bc.gba)
- [Download the updated ZIP](https://github.com/natertott/bartgame/raw/refs/heads/forest-art/downloads/title-reference-66422bc/bartgame-title-reference-66422bc.zip)
- [SHA256 checksums](title-reference-66422bc/SHA256SUMS.txt)
- [Actual mGBA title comparison](../forest-review/title-reference/README.md)

Open the `.gba` in mGBA. The ZIP contains the same ROM and a short README.
Built from source commit [`66422bc`](https://github.com/natertott/bartgame/commit/66422bc)
on `forest-art`. The real ROM passed 79/79 title checks, 21/21 menu checks,
and 274/274 Bloom animation checks.

ROM SHA256:

```text
629b27d29cbffbfee63a8b70c450cdbd95a28da5bae78a43aa4401d081d7a211
```

## Previous: Bloom animation polish

The final Bloom animation build is ready to play in mGBA.

- [Download the GBA ROM](https://github.com/natertott/bartgame/raw/refs/heads/forest-art/downloads/bloom-polish-f42e91e/bartgame-bloom-polish-f42e91e.gba)
- [Download the ZIP](https://github.com/natertott/bartgame/raw/refs/heads/forest-art/downloads/bloom-polish-f42e91e/bartgame-bloom-polish-f42e91e.zip)
- [SHA256 checksums](bloom-polish-f42e91e/SHA256SUMS.txt)

Open the `.gba` in mGBA. The ZIP contains the same ROM and a short README.

Built from source commit [`f42e91e`](https://github.com/natertott/bartgame/commit/f42e91e60c026416d78d7bd9ce86e9f8c9aad673)
on `forest-art`. This is the tested ROM used by the
[actual mGBA animation gallery](../forest-review/bloom-animation/README.md).
All 1,812 animation, gameplay and sprite-memory checks passed.

ROM SHA256:

```text
b8d76c00875361f14c308fcf591f12903870c063ddd749780d29dca5142ef7d5
```
