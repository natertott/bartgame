# Shared art-direction decision log

The [art bible](ART_BIBLE.md) is the current common specification. This log
records changes and their status; the [reference register](REFERENCE_REGISTER.md)
records which source material has actually been read. Keep all three aligned.

## How to record each art pass

Add an entry when an art-direction decision changes, including during iterative
work. Update its status and evidence as the pass proceeds. Individual pixel
edits need not become separate entries when they implement the same decision.

Each entry records:

- **Status:** requested, exploratory, adopted, superseded or blocked.
- **Scope:** shared game vocabulary or a named local area/asset family.
- **Evidence:** user feedback or a source filename/URL and page numbers.
- **Decision and reason:** the concrete rule or visual change.
- **Implementation:** affected painter, engine and documentation paths.
- **Review:** source comparisons, real-run captures, ROM/source version and
  relevant verification; state tradeoffs or unresolved issues explicitly.

## Established baseline, recorded 2026-10-30

**Status:** adopted shared foundation. This backfills decisions established
before this log; it is not a new redesign or a claim of reading new sources.

The art bible's native GBA construction, compact world scale, explicit anchors,
coherent materials, upper-left diffuse light, interaction vocabulary, and
surface-attached glitter remain the shared baseline. The intended contrast is
filth beside glorious light and gold, informed by the user's Bataille and
*Excalibur* direction. The Drain is the hub; the forest is the first of nine
planned regions. Local palettes must extend this common vocabulary.

Evidence: the user's art-reboot request, the existing
[research](RESEARCH.md), [critique](MOCKUP_CRITIQUE.md) and
[native art review](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/reboot/README.md).

Implementation: `art/reboot_core.py`, native terrain/actor/item/UI painters,
and the art bible. The original reboot review identifies its own ROM; later
releases must retain their separate provenance.

## Selected Bloom sword gesture, recorded 2026-10-30

**Status:** adopted character-motion choice.

The user chose Step-and-cut from the five sword studies. Whole-body weight
transfer, blade pose and damage region share an eight-pose clock, with four
preparation, seven live and seven recovery updates. The apparent step does not
move Bloom's world position. This is the baseline to preserve during sewer work.

Implementation/source: `7c46553ff80bf558daa66f02c2b6d4d9f468e888`,
`art/sword_studies.py`, `src/player.c` and [sword notes](../SWORD_STUDIES.md).
Review: [selected swing](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/step-and-cut/README.md).

## Drain identity and first five concepts, recorded 2026-10-30

**Status:** requested identities; exploratory visual treatments.

The user requires gray slimy masonry, flowing sewage, filth and debris,
conspicuous gold sewer fittings, a clear forest ladder, rails, a usable bridge,
a cartoon frog Billious Peddler with simple speech, and a hooded purple wizard
with a flame-tipped staff. The existing room layout, Bloom and glitter remain
fixed. These requested identities apply to every revised Drain concept.

Crown of Sludge, Crooked Brassworks, Moonlit Cistern, Rotten Reliquary and Royal
Drains are five unselected studies, with three mixed recipes. Their particular
brick bonds, silhouettes and palettes are proposals, not adopted shared rules.
The new decorative handrail separates foreground art from reused floor tiles
without changing the physical room or glitter surfaces.

Implementation/source: `486c1c3b8c05f33003ce3bf43ab240ecd8414120`,
`art/sewer_concepts*.py` and [Drain notes](../SEWER_CONCEPTS.md).
Review: [first concepts](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/sewer-concepts/README.md),
published in `ffc5d86739bc45d5cbb1ce2c8e87d3a1e9c92008`.

## Reference-led second Drain pass — 2026-10-30

**Status:** completed redesigned studies; shared principles adopted; five local
Drain treatments remain available for user selection.

The user requests that all six supplied pixel-art articles guide future art,
that shared art-direction changes remain continuously documented, and that
all five Drain concepts and their complete deliverables be redesigned.

The documentation practice is recorded in the art bible, this log and the
repository's `AGENTS.md`. Initial website requests returned 403 and PDFs were
not exposed. The user then supplied all six files. Their complete text and
available illustrations have now been read; the [reference register](REFERENCE_REGISTER.md)
records exact filenames, page counts, hashes and image-availability limits.

**Adopted shared refinement:** G01–G18 in the
[application matrix](REFERENCE_APPLICATION.md): silhouette/form before detail,
role-appropriate scale and negative space, few material values, hue-shifting
ramps, directional volume, selective outlines/AA, coherent texture and value
hierarchy, material-specific highlights, planted idle motion and native review.
The matrix distinguishes explicit source guidance from our GBA interpretation
and records conflicting/optional advice rather than blindly applying it.

**Local implementation in progress:** reauthor all five Drain terrain and NPC
sets, preserving layout, Bloom and glitter. Floors become quieter masses;
architecture, metal and robes use light-facing and shadow planes instead of
pillow bands; filth is accumulated material rather than repeated symbols.
Frog and wizard silhouettes and full pose families are redrawn. The existing
fourteen frog action IDs stay stable; an appended concept-only `breathe` pose
coordinates upper-body movement with the existing head bob while feet remain
planted (R2 p. 7). Live streamed OBJ allocation stays unchanged.

Implementation: `art/sewer_concepts_terrain.py`, `art/sewer_concepts_npcs.py`,
`art/sprites.py`, `src/npc.c` and the scope/gallery tools. The original study
in `ffc5d86` remains the before reference. New source comparisons will include
silhouettes, grayscale values and rest/breathe joins as well as the complete
tile/NPC atlas. Final source/build hashes, actual mGBA coverage and observed
tradeoffs will be appended after the redesigned sources are frozen.

**Native sketch review:** the first new floor highlight pass created a
zigzag rhythm, so it was reduced. A later very sparse mortar pass risked
reading as plain concrete instead of brick, and overly continuous sewage
bands risked reading as a solid pillar or striped surface. The next refinement
keeps recognizable masonry masses, pouring-water breaks and impact shapes
without restoring all-over grid/noise. G01/G12 mean clear material hierarchy,
not simplification that removes the object's identity.

**Source freeze after native review:** the five reauthored terrain sets and
all five character/portrait families have been reviewed in their fixed room
context. Terrain source hash is
`6afdc6421cf3c611e05de3a18ead7b2fe07ab7b42cd5df27c255dc82361f5ae7`;
NPC source hash is
`7a1c388d75fa7ae77bc8c1a66f76c323fb8c31e81f6fea772c7a24c0ae7bb8bb`.
[Terrain decisions](references/DRAIN_V2_TERRAIN.md) and
[character decisions](references/DRAIN_V2_CHARACTERS.md) preserve page citations,
rejected sketches and native review notes. The native legal-art checks cover
3,680 terrain-frame options, five handrails, 150 world NPC frames and ten
portraits. These counts establish source coverage, not subjective quality or
proof of runtime presentation; packed-ROM and actual mGBA checks follow.

Remaining visual tradeoffs to judge in motion: Crooked and Royal floor bonds
are more patterned than Moonlit's flags; Reliquary is deliberately darker and
grubbier. Tiny world expressions remain simpler than their portraits. No
meaningless pixels are added to force all blank/seam pieces to differ.

**Packed and actual-run review:** game/art source
`476d1ede7162e20212707ede84d586a770f940f1` was frozen into nine builds: unchanged
default zero, five complete sets and three mixes. The independent decoder
passes 20,827/20,827 checks, including every packed native frame, exact original
IDs, the single appended breathing pose, fixed foot rows, and unchanged room,
Bloom/Step-and-cut, glitter, forest/interior, unrelated sprites, UI/font/title
and protected palette data. The audit's generic descriptor expectation was
corrected precisely for the approved extra source body frame; its hardware
canvas, per-frame streamed allocation and palette remain unchanged.

All 80 fresh mGBA cases pass 1,144/1,144 runtime checks. Each market clip has
75 unique uploaded rest samples with head/body offset `(8,6)` and 39 breathing
samples at `(8,7)`, with no phase mismatch. Every idle sample runs one update
per VBlank. Peak recorded OAM is 42/128; Drain BG use is 547–587/1024 subtiles
and one area palette. These measurements are sample coverage, not a promise
of worst-case performance. The default ROM remains byte-identical to the
approved Step-and-cut release (`547674bf…832c97a`).

The [second-pass gallery](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/sewer-concepts-v2/README.md)
regenerates all asset options and eight source rooms, adds before/after,
silhouette/value and rest/breathe diagnostics, and includes fresh exact native
PNGs, normal-speed GIFs, full-rate videos and playable builds. Runtime clips
activate 11/15 frog body poses and 4/5 head poses; authored atlas coverage and
packed-source checks cover the entire family without claiming every pose was
activated by the idle fixture. All four flame frames are observed.

The remaining local tradeoffs are recorded for feedback: Crooked and
Reliquary have denser texture; Moonlit has quieter fields; small expressions
cannot carry portrait-level information. The shared G01–G18 rules stay in the
art bible while the user chooses a complete Drain treatment or mixed parts.

## Feedback-led third Drain pass — 2026-10-30

**Status:** exploratory revision in progress; no production room selected.

**Evidence:** the user likes the second-pass frog #1 and wizard #5, and then
explicitly asks for continued variation of both. All five new actor studies
therefore start from those preferred identities; they are not five identical
copies and the old options are retained as comparison evidence.

The user rejects every floor and wall (wall #4 is closest), all ladders
(ladder #1 closest; all arrows unclear), all water (falls resemble roots),
and all markets (#1/#2 closest). Preferred cues: cistern arches #1/#4; wizard
corner atmosphere #1/#2/#5 plus #4 decay; bridge #4; rails #1/#2 with #4 damage;
storage #1/#2 without the ambiguous blob; grate #4; banks #1/#2/#4. The small
gold outfall's purpose is unclear. These are starting points, not wholesale
approvals of any existing treatment.

**Decision:** five new coherent gray-brick floor constructions and damaged
wall treatments, with attached localized grime, readable pouring liquid, a
filled high-contrast up-arrow separate from ladder rungs, explicit pipe mouth
and discharge, clearly wooden storage lids, and newly constructed market and
wizard corners. Preserve the room layout, Bloom, sword timing, glitter and
unrelated art. Add the silhouette/flow/readability lessons to the shared art
bible; keep exact architecture and character choices local and exploratory.

**Implementation:** `art/sewer_concepts.py`, `art/sewer_concepts_terrain.py`,
new `art/sewer_v3_fixtures.py`, `art/sewer_concepts_npcs.py`, the Makefile
dependency list and review/publication tools. Existing article guidance G01–G18
remains applicable; no new source is claimed as read. The second-pass source
gallery remains immutable before evidence. Native source review, all ID/frame
atlases, five complete rooms, three mixed rooms, fresh mGBA recordings and
playable study ROMs will be linked after source freeze.

**Native freeze:** after source critique, all five floors have new bonds:
running bond, reclaimed unequal courses, long setts, chipped flags and
herringbone. The fifth remains deliberately denser, a comparison tradeoff.
Walls use damaged fourth-study masonry as their shared starting vocabulary.
The first sheet-water sketch still looked like a solid pillar, so the final
pass adds broken fringe, descending light packets, detached spray, impact
foam and pool arcs. An actual prior-ROM camera inspection found that the old
ladder arrow was beneath the fixed 24-pixel HUD. The new filled sign sits at
world `(160..174,32..46)` beside the original climb lane. Storage slime is
moved off its identifying wooden top to the foot of the stack.

Native drawing validation covers 3,680 terrain frame alternatives and five
rails. NPC source validation passes 273 checks for all 150 world frames and
ten separately drawn portraits. Option 1 intentionally retains the fifteen
preferred first frog's body poses; its new head changes the assembled actor.
The other 135 world-frame geometries change. Five distinct assembled frogs
and five pointed-purple wizard families remain available. This is honest
coverage, not a requirement to perturb every retained pixel.

Frozen terrain: `4cf8f2a0d0eeb0b64c808906c858c48cbd4ffc42600347c8a51f265e0058f86b`;
fixtures: `c148ceb7ca479cd76f0b82fdf1d6c02b930bb0be76c0982dee1ce71489a65c8a`;
NPCs: `3ac84ca8f1024bfbbbb391f3c817d06d73609e82d17239aa05981e0633b130bb`.
Full engine packing and real mGBA review follow this freeze, including a new
dedicated cistern viewpoint to inspect the complaint directly.

**First ROM pilot exposed an assembly failure:** the packed images matched
their source exactly, but reused floor IDs discarded most of the small outlet
fixture. Full-room visual review caught this; technical checks alone did not.
The outlet now has its mouth on the unique bank cells230/231 and falling
liquid/foam in unique animated cell241. The two reused north-wall pipe panels
058/059 now preserve pipe material, since all occurrences are in the same
horizontal pipe. The long pipe no longer breaks into disconnected fragments.
This changes no IDs, placements, collision, palettes, actors or engine behavior.
The initial `e354268` pilot is retained locally as superseded evidence.

After review of actual-map source crops, final source hashes are terrain
`913e22af37f33949d248675b8f3987daf17d989e0c7c8c04e32c76845ae8f561`,
fixtures `1f7d4289575f8a4a933ac6fef1b37a5510308a1ed31c4815629cd9a0c5d8ea12`,
with NPCs unchanged from the preceding native freeze. All final ROMs, atlases
and mGBA recordings are rebuilt from this corrected source rather than reused
from the pilot. Runtime review separately checks the actual outlet's animated
VRAM allocation, not merely another part of the stream changing.

**Final packed and actual-run review:** corrected game/art source `22b0af6`
produces nine frozen builds: unchanged default zero, five full studies and
three mixes. The independent decoder/provenance audit passes 20,845/20,845
checks. All 88 fresh real mGBA cases pass 1,280/1,280 checks, for 22,125 combined.
The new cistern and outlet checks track their own exact ROM/VRAM allocations;
another animated stream tile cannot satisfy them. Actual native images confirm
the visible outlet mouth, continuous wall pipe and below-HUD arrow.

Final Drain BG use across variants 1–8 is 601,598,603,606,587,600,588,606 of 1024,
one bank each; forest 693/interior 114 remain unchanged. Sampled peak OAM 42/128;
every idle sample has one game update per VBlank. All 88 source GIF palettes
are exact (largest individual color union 66). These are sampled measurements,
not worst-case or subjective-quality guarantees. The default ROM remains
byte-identical to the released Step-and-cut (`547674bf…832c97a`).

Independent reviewers examined all 12 assembled fixture families, native room
contexts, all five character silhouettes/values, and actual water/NPC
chronology. Runtime activated 11/15 frog bodies, 4/5 heads, 5/6 wizard poses and
all four flame poses; the packed-source audit covers all authored poses. The
[third-pass gallery](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/sewer-concepts-v3/README.md) publishes
185 source-gallery files, every tile/frame option, all 88 actual cases, fresh
before/after comparisons and eight playable builds.

Remaining artistic tradeoffs are explicit: #5's herringbone is denser, #4
leans more filthy, floor joints depend on display brightness, and tiny world
expressions stay simpler than portraits. No whole Drain treatment is selected
for production. The user's preferred actor identities guide variation rather
than freezing the same two drawings across all rooms.

## Final Drain synthesis and five interface studies — 2026-10-30

**Status:** requested final Drain artwork; five exploratory interface treatments;
adopted compact HUD information hierarchy. Work in progress.

**Evidence:** the user's review prefers v3 floors/debris #1/#5, top walls #1/#3,
market #1/#3, wizard corner #2, bridge/rail #2/#5, storage #2/#3 and lower rail
#4; floor drains are all acceptable. Cistern #2 is preferred, but both arches
have illogical shading. The ladder/arch should be larger and taller, with the
arrow above. The wall pipe is unclear and should be larger with visible damage
and drips. The small outlet must project from the left edge in profile, pouring
into the river. Side walls need their own perspective, not repeated rear-wall
faces. These instructions supersede the previous unselected whole-room status.

**Decision:** synthesize one final room, preserving its physical arrangement,
Bloom, combat, forest and glitter while correcting perspective, flow and upper-left
lighting. Keep the familiar broad-eyed frog and pointed purple wizard identities.
Art identifiers may be cloned per placement where sharing prevents distinct side
walls or erases a fixture; compare resolved physical metadata, not merely ID bytes.
The previous v3 studies remain immutable comparison evidence.

**Interface request:** five genuinely distinct native styles, ranging beyond the
current brass vocabulary while retaining filth beside glitter. Gameplay HUD shows
only equipped items, hearts and gilt, with minimal backing and a clear top-center
world view. The old 24-pixel full-width HUD/minimap/resource layout is superseded.
Menus retain useful information and familiar controls. UI0 provides a neutral
compact baseline; UI1–5 are optional style studies rather than a selected skin.

**Implementation:** new final Drain painter/contracts and profile9, minimal HUD
runtime, native `ui_studies.py` skin families, six frozen ROMs, independent packed
audit and fresh real mGBA interface/world captures. Source assemblies and actual
framebuffers will be labelled separately. Existing six-PDF guidance remains the
reference basis; no new external source is claimed as read. Final scope, source
hashes, qualitative review and checks will be appended during the pass.

**Native source review and integration:** the final room now combines a broad
brick field with a value-matched repaired herringbone patch, preferred market
and wizard-corner forms, repaired timber, rounded brass rail and worn lower
rail. Enlarged arches have one continuous front material, a connected upper-left
bevel and a narrow right return. The taller ladder carries a filled up-arrow
above its rungs at world y14–24. The larger severed wall pipe has a dark cut
opening and leak; the side-profile outlet enters from the left and discharges
rightward into the river. Side walls use narrow capped inward-facing returns.

The original picture IDs are retained; 657 per-placement pictures are appended
so side-wall perspective and fixtures no longer inherit unrelated repeated
wall/floor images. All 657 resolved cell types, collision, prop and glitter
flags remain exact. Save formats and existing picture identifiers stay stable.
The first resident allocation exceeded capacity; exact whole-animation sharing
(same every-frame pixels, orientation, palette and timing) reduces it to
822/1024 BG subtiles, 69 resident animation allocations and one Drain bank.
This final-profile-only optimization does not simplify or skip authored motion.

The six UI profiles pass 666 native palette/canvas checks. Five study kits have
distinct frame/tab/marker geometry: Ivory Wire, Moulded Vellum, Black Glass,
Wine Reliquary and Salvage Ledger. Font metrics remain unchanged. Seventeen
10-pixel equipment pictograms are separately authored within valid 16-pixel
canvases; hearts have transparent surrounds. No large icon is cropped down.

The HUD places hearts at x2–81, gilt at x84–115, and equipped item pods on the
right. Empty slots and x120–175 remain transparent. All paint fits in 12 rows;
pilot hardware coverage ends at y9. It retains dirty-cache updates and removes
minimap/ammo/key/R-prompt data from the gameplay HUD. Relevant menu information
and input flow remain intact. The unchanged glitter emitter can now show glints
in the newly exposed top band because its HUD exclusion follows the new height.

Source and emulator pilots confirm the direction: the final-room independent
decoder passes 9,842 checks, and HUD runtime passes 23 checks including hidden
resource invariance, immediate visible updates, menu restoration and one-frame
hurt/OAM replacement at normal and maximum health. These are pilots, not the
final six-build evidence. Final freezes and full-screen review follow.

**User follow-up before freeze:** keep the minimap in the HUD, and show current
ammunition when the equipped item consumes blightseeds or arrows. This supersedes
the earlier no-minimap/no-ammo proposal and its corresponding pilot assertions.
Keep the top band compact: 30-pixel equipment anchors allow a small native
conditional count beside the icon, while non-ammo items use smaller local
backplates. Move the native 16-pixel explored/current-room minimap to a bottom
corner, outside the northern view. Keys and unrelated ammunition stay hidden.
Validation must check visible ammo changes only for the corresponding equipped
item, as well as actual maze exploration/current-room updates. The initial HUD
pilot remains useful history but is not final evidence for these new requirements.

**HUD source freeze after that follow-up:** the top remains at most 12 painted
rows. Equipment anchors are x148/178/208, with a 20-pixel local pod for normal
items and a 22/26/30-pixel pod for one/two/three ammunition digits. The actual
count is shown even at zero; only the corresponding equipped consumable reads
that count. x116–147 stays transparent. The original 16-pixel visited/fog/current
minimap now sits at (222,142) in its existing four reserved OBJ tiles. It updates
on navigation, not through a per-frame redraw. Floating title/continue/new-game
and victory prompts use an invariant pale ink with dark contours so the light
vellum theme's dark body ink cannot disappear into the title bitmap.
The five skin drawings and font metrics remain unchanged by this layout update.

**Full-screen pilot review found contrast defects:** frozen `443e7aa` passes its
byte, physical and functional checks, but actual native screens expose an old
dark-on-gold assumption: selected tab text is too dark on the new dark tabs.
All new skins now use their semantic high-contrast ink for the active tab;
legacy UI0 retains dark type on its gold field. Unbacked item-count figures use
invariant pale ink with a dark contour. The vellum victory body's dark semantic
ink was also passed through a floating-title outline helper, smudging letters;
backed victory prose now uses plain centered body type. Floating title prompts
retain pale ink and a dark outline. Other backed shop/dialogue/reward fields
were reviewed and already have the appropriate semantic inks.

The `443e7aa` technical success is recorded as superseded pilot evidence, not
proof of visual quality. All six ROMs and actual recordings are regenerated
after these narrow UI-runtime fixes. Native art/palettes remain frozen.
A death-and-return GIF crosses palette fades/areas and exceeds GIF's 256 colors;
publish its exact native PNGs and full-rate MP4 instead of presenting a
quantized GIF as faithful framebuffer colors.

**Final corrected review complete:** game/art source `87abc1b` is frozen in six
ROMs: the final Drain with neutral UI0, plus the five optional skins. The
independent decoder/provenance/regression audit passes 59,509/59,509 checks,
including 414 mGBA runtime checks. All 36 normal-enemy damage samples replace
sword OAM one video frame after hurt. Exact minimap states, conditional ammo,
hidden keys, cache updates and menu restoration pass across all six builds.
All 52 code inputs match the frozen git commit and every art input hash is
recorded. The UI cursor is explicitly a permitted styled interface asset and
is decoded against its source; it is not exempted as an unchecked world sprite.

The separate visual-capture suite passes 894/894 checks in 234 fresh real mGBA
cases (39 per profile). All 27 five-way screen families were visually examined,
including menus/key items/maps/zoom, shop choices/purchases/unaffordable state,
two dialogue pages, rewards, title choices, death/return and actual Heart
victory. An additional 15 native selected-tab contexts confirm readability.
Maximum sampled OAM is 40/128; ordinary idle updates match VBlanks. The Drain
uses 822/1024 BG subtiles in one bank; forest 693 and interior 114 stay exact.
These are sample evidence and preservation checks, not aesthetic scores or
worst-case guarantees.

The [final room/interface gallery](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/drain-final-ui/README.md)
publishes the full native room, 14 fixture crops, every placement/frame atlas,
five material/geometry UI directions, and original native framebuffers. All
quantized death/return GIFs are omitted; exact PNGs and full-rate lossy MP4
viewing copies remain. Earlier pilots are kept separately, never relabelled
as final. Source assemblies and mGBA captures are explicitly distinguished.

**Adoption:** normal builds now use final Drain profile 9 and the neutral
compact UI0, with minimap and relevant ammunition retained. The five skins
remain proposals for user choice. The original room art and three prior study
branches remain available as historical evidence. Remaining tradeoffs: the
herringbone repair patch is denser, Wine is intentionally most ornate, Vellum
most bright, and tiny HUD icons simpler than inventory illustrations.

## Five interface remixes and ten menu layouts — 2026-10-30

**Status:** exploratory prototypes; production UI0 and the final Drain remain
the baseline. The user likes design structures #2/#4/#5 and primarily palettes
#4/#5, then explicitly requests new structures using palettes #1/#4/#5. We
follow that explicit palette set, keeping light-vellum coloring out of the new
studies. Structure and palette become independent recipes for future regions;
automatic area changes are not introduced before a palette policy is selected.

**Five new styles:** Winebound Folio (revised folio, wine), Mossbound Fieldbook
(folio/ledger, green), Ivory Reliquary (restrained brocade, ivory-wire palette),
Burgundy Archivist (reinforced brocade/ledger, wine), Verdigris Devotional
(repaired folio/embroidered ledger, green). All new drawings remain native
4bpp/RGB555. Old UI0–5 exported artwork and the seventeen compact equipment
glyphs must remain exact. The HUD retains hearts, gilt, equipment, corner
minimap and ammo only for equipped blightseeds/bow.

**Ten independent menu layouts:** loadout workbench, pocket ledger, fieldbook,
tactical atlas, toolwheel, twin atlas, expedition dashboard, focus cards,
barrier/tool index and quick ribbon. Each explores a gameplay or usability
priority rather than merely rearranging decoration. Compare them using one
common new skin; compare the five skins using the original menu layout. All
item/key/map/zoom views remain real interactive prototypes with actual inventory,
known-map gates and current/generated room data. No new loot or mechanics are
implied by a presentation change. R changes pages; Start closes; A/B/L assign
on the item page; map A zooms and B returns.

**Research:** [GBA menu evidence](references/GBA_MENU_RESEARCH.md) studies pinned
public implementations of Pokémon Emerald/FireRed, The Minish Cap, Fire Emblem
The Sacred Stones and Metroid Fusion: category focus memory, explicit neighbor
navigation, anchored help, separate map knowledge layers, zoom continuity and
visible equipment assignment. It distinguishes source facts from our proposals.
Review-site requests were blocked; no rating or reviewer endorsement is invented.
No Nintendo artwork/code or commercial ROM is imported into production assets.

**Implementation:** new style recipes6–10 and independent menu profiles1–10,
with preserved defaults. Declarative native geometry and a study-only renderer
restore the playfield charblocks on close. Native/source and actual mGBA review
will cover selection, all assignments, focus persistence, empty/partial inventory,
map/zoom and fog, pause-state invariance and restoration. Source hashes, review
findings, choices/tradeoffs and final evidence are recorded as the work proceeds.

**Native and interactive preflight:** all new UI6–10 structures and HUD pods
are authored at native size; the 0–5 exported art remains exact (738 independent
checks) and seventeen compact equipment glyphs stay unchanged. Structure/palette
recipes explicitly use former2/4/5 forms with former1/4/5 colors.

The ten layouts now run in the real engine. A common native 600-tile pause
canvas permits distinct compositions without consuming the original font pool.
It saves/restores world characters and HUD sprite allocation; defaultMENU0
retains the original path. Early pixel-by-pixel redraws missed short button taps;
cached tile-word/mask/glyph rendering and an ordered pause-only input queue
correct that. Actual input remains two-frame taps. Header/page/overview caching
keeps typical tool focus and cached map motion near two video frames. First
all-25 terrain chart generation takes about52–54 frames; schematic graph/route
views avoid that generation. These are measured prototype tradeoffs, not a claim
that every menu/map opens instantly. Prototype buffers fit native EWRAM; default
production does not allocate the study renderer.

All ten pilot flows pass 550/550 checks over150 actual presentations: reachable
items, all A/B/L assignments through the canonical unique-item rule, persistent
item/key/map focus, empty inventory, no unknown terrain disclosure, unchanged
world/room/RNG during pause and legal static/live-animated VRAM/palettes after
close. A new Winebound skin pilot passes98 checks over28 presentations. These
are preflight results; final committed sixteen builds and fresh captures follow.

Native review corrected generic key labels, clipped compact descriptions, last
ammo digits, narrow legends, ambiguous Gate/Chest and Door/Relic glyphs, and
unlabelled dual-map panes. Gate is G, Relic R, and the eight-entry key is fitted
without inventing map knowledge. Twin Atlas labels Region/Chamber. Quick Ribbon
leaves room for its caption. Short wide cards show selected consumable quantity
on the same title line, preserving concise action help. Compact fieldbook/grid
icons intentionally trade illustration detail for open space; Workbench, Wheel
and Ribbon offer larger native illustrations for comparison.

**Final immutable evidence:** game/art source `d113d398692e9b98903e5d5a944ea3cadc2d6282`
is frozen in sixteen ROMs: UI0/MENU0 baseline, five skins UI6–10/MENU0, and
ten layouts UI6/MENU1–10. All 312 actual mGBA presentations pass 1,166/1,166
runtime checks. The independent source/ROM decoder passes7,523/7,523 checks,
including exact protected world/sprite/animation data and historical UI0–5.
All 22 selected baseline framebuffers additionally match the previous final
Drain output pixel for pixel. These are behavioral/preservation evidence,
not aesthetic scores or human playtest results.

The final native review verified short-card seed/arrow counts, distinct
Gate/Relic markers, Twin Region/Chamber labels, complete eight-marker legends,
Quick Ribbon caption clearance, counted-key wording, empty pages and fog.
All ten layouts accept ordinary two-frame inputs, retain item/key/map focus,
apply the canonical unique-item assignment rule, and restore room/HUD memory
after close. The default ROM is restored byte-identical to this freeze's v0;
its baseline screenshot behavior remains exact to the previous release.

[The new gallery](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/ui-menu-exploration/README.md) separates
five visual skins on the existing layout from ten arrangements in one common
skin. It includes actual item/key/map/chamber views, native PNGs, full-rate
cut-labelled control clips, individual playable ROMs and the sixteen-ROM ZIP.
Source geometry proofs are labelled separately. Five over-256-color
death/return GIFs are omitted; exact PNGs and lossy MP4 viewing copies remain.
Gallery assembly independently verifies 275 native crops/enlargements.

**Selection status and limits:** all fifteen options remain exploratory;
normal UI0/MENU0 is unchanged. The source-backed research yields usable design
patterns, not reviewer ratings or imported Nintendo assets. Workbench emphasizes
loadout, Twin Atlas navigation, Focus Cards learning and Quick Ribbon simple
sequential reassignment. Compact 3/7 glyphs, wheel direction learning, long-row
travel and cold terrain-map cost are explicit comparison tradeoffs. No automatic
regional palette policy is adopted. Future work should combine user-selected
geometry/palette/layout and then profile that chosen production path.

## Selected appearance, event maps and enemy alternatives — 2026-10-31

**User selection:** HUD1 Winebound Folio; item layout1 Loadout Workbench;
map layout2 Pocket Ledger. Add Options to the home screen, available with or
without an existing run. Menu/dialogue frame style may be Winebound Folio,
Mossbound Fieldbook or Ivory Reliquary, and the three palettes cycle separately.
Keep preferences independently of run saves. The selected HUD stays Winebound.
These elements are adopted; no enemy alternative is selected yet.

**Map correction:** overview rectangles summarize all permitted known event
types without overlapping them. Chamber charts use the generator's exact
feature positions, with a distinct player/selection/Heart/shrine vocabulary.
Readable outlined pictograms and letter cues replace ambiguous tiny glyphs.
Completed-state and Map/Astrolabe/fog rules remain truthful. A paused full-room
metadata preview snapshots/restores live room, spots, saved marks and local
RNG while suppressing rendering, avoiding invented centered coordinates.

**Enemy scope:** six existing AI families, ten full alternatives each: grounded
pursuit, airborne hunter, cardinal projectile shooter, elastic hopper, heavy
directional attacker and phase boss. Names are mechanic identifiers for review,
not constraints on subject matter. Concepts may be weird animals, animated
objects, ceremonial debris or abject organisms. Silhouette, motion and attack
readability precede texture, using the existing native banks and foot anchors.
All old frame IDs remain, with added presentation-only inhale, windup, strike,
recovery, hurt and boss-phase poses where useful. Movement, damage, collision,
AI timers, drops and actual vulnerabilities do not change between concepts.
Ordinary death still uses the shared puff rather than a fictional body state.

**Sources:** current user feedback and the already-read six PDF tutorials
(G01–G18 in REFERENCE_APPLICATION), plus the pinned GBA menu research from the
previous pass. No new inaccessible article is claimed as read. Existing
Drain/world/Bloom/glitter are retained. Source pose boards and complete frame
atlases are labelled separately from actual mGBA AI/controls recordings.
Final frozen builds, captures, review findings and delivery evidence follow.

**Native review refinements:** the first solid/background composites exposed
weak separation in the foliage-colored small enemies. All 30 such concepts
were compared on four actual captured material backgrounds (120 before/after
source composites). The study-only enemy bank uses brighter jade/wood planes
and ivory attached highlights, retaining the original dark contour. Physical
OBJ bank 10 is reserved for these three enemy bodies; all world material items
select explicit other frame palettes, and the paused icon cache restores the
entire live palette on return. The protected cloak/carried-bush bank remains
unchanged. A seed shaped too much like a glitter cross becomes an asymmetric
bronze pod. Ten genuine back views also correct the grounded pursuer's old
south-facing artwork when travelling north, without changing its gait clock.

The boss's expanded thirteen-pose set streams one32-tile frame instead of
keeping 416 tiles resident. Skipping its unused temporary knight sheet keeps
the conservative all-enemy/prop/menu allocation under the 876-tile playfield
limit. Draw-only presentation restores the Actor's original AI-frame field;
hurt selection works during the existing knockback pause. None of these
presentation refinements changes damage or actual vulnerability windows.
The Options page previews all nine frame/color combinations, persists its
own CRC-checked SRAM record, and styles the continuation/picker marks without
recoloring the fixed Winebound HUD or minimap.

**Final core evidence:** source `5eedc6dae94d8c1ea21c55b8668435bcf0be884d`
is frozen in eleven ROMs: selected interfaces/current enemies (default 0), and
enemy alternatives 1–10. All nine frame/palette combinations pass 280 appearance
checks over 56 actual mGBA views; legacy save migration/roundtrip/corruption
passes 6. The hybrid Workbench/map suite passes 223 checks over 36 views, including
all 25 generated rooms, a genuine shrine, live moving Heart, cold unvisited
Astrolabe preview, Map-only/fog/completion, assignment/focus and full pause/
restore invariants. Map symbols are outlined 7px designs with a nine-entry key;
the healing Shrine and boss Heart are explicitly different labels.

The eleven enemy builds pass 900 checks over 132 natural-AI encounters, including
hurt/death, boss phases, natural cave combat and post-menu weapon/palette
restoration. All thirteen boss poses occur in every positive profile. The
independent ROM/source audit passes 11,632 checks, including 108 exact positive
gameplay-flow comparisons. Protected world/Bloom/items/font/glitter and original
IDs remain exact. The baseline's four boss sample timelines differ by an
initial update/global-frame phase from the expanded streamed presentation;
their unchanged source AI is distinguished from that clip-alignment limit.

The final source gallery contains 640 native frame instances: 610 body poses,
20 weapon and 10 seed companions. Six exact-palette source GIFs show every
body pose at 150ms for inspection, with companions in complete native atlases;
they do not pretend to reproduce actual attack timing. Real mGBA clips have
their own truthful event/input traces. Source and actual captures are separate
in [the new gallery](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/appearance-enemy-studies/README.md).

Linked maximum EWRAM is 212,184/262,144 bytes; the conservative union of all
enemy/prop/menu allocations is 816/876 OBJ tiles. The normal build is restored
byte-identical to frozen v0 and every profile's `make -q` is current. Native
marker/maps, nine appearance combinations and sixty concept silhouettes were
visually inspected. Several rounded boss maw forms rely on appendages and
phase behavior for identity. Enemy proposals are still unselected; the user's
interface choices and Options behavior are adopted.

**Final visibility follow-up:** the longer healthy pursuer encounter correctly
draws bridge rails over the lower body, making it less useful for comparing
leg motion. It remains a depth-context recording. Ten additional natural
spawn encounters (seed 6/cell 9, open blighted floor) each show 96 actual updates
with the complete body footprint on unobstructed floor. All 960 footprints,
60 checks and 9 matching comparison flows pass. No enemy state/position/pose
or terrain is assigned. The combined publication contains 234 actual cases and
1,469 runtime/save checks; the original 132 enemy reports remain unchanged.
The main gallery links this clear-floor view for grounded gait comparison,
while source GIFs retain complete facing/pose coverage. No ROM/art input
changed for this camera/context refinement.

## Selected enemies and the broken Heart — 2026-10-30 (Pacific)

**User adoption:** Coin Toad9, Quill Moth9, Trumpet Bellflower5, Pear Bladder9
and Moth Confessor6 are selected from their respective behavior families.
The shooter keeps its matching seed5; the heavy attacker keeps weapon6.
The boss must remain a purplish heart broken down the middle, rather than one
of the ten experimental object/maw forms. These choices are now production
defaults, preserving historical profiles0–10 for comparison.

**Implementation:** profile11 dispatches each selected family to its complete
existing native artwork; only the Heart receives a new painter. Its13 poses
keep the established32×64 canvas, foot anchor and collision scale. A jagged
middle fracture, two lobes and a tapered point carry its identity through
pulse, charge, release, spawning, lunge, hurt and death. Purple material planes
use the existing blight bank, preserving the selected bellflower's colors.
No combat/AI/physics, world, UI preference, save or Bloom changes are required.

**Basis and evidence:** the current user choice supersedes the prior unselected
status for these five enemies and the boss direction. Existing native/PDF
rules and source notes still apply; no new external article or source image is
claimed. Native source critique and actual mGBA recordings will be published
with a frozen default ROM, exact selected-frame comparisons and the complete
Heart phase review. Source galleries remain separate from actual gameplay.

**Final evidence:** ordinary `make -j4` at game/art source `770b542` produces
SHA256 `9330a44a4e27d99606a757134aa41a62adb122a74315c400e1ad3427048c8661`.
All thirteen actual mGBA cases pass 88 runtime checks, including the Heart's
ring, fan/spawning, lunge, hurt and defeat. The independent audit passes
12,919 checks, including all 51 selected non-boss native frame instances,
all thirteen new Heart poses and actual visible sprite pixels for every pose.
Protected world/Bloom/items/UI/font/glitter, palettes and every `src/*` file
are exact to the prior release. All thirteen sampled gameplay trajectories
match its prior positive-profile behavior. Source catalogs use fixed review
holds; separate actual footage establishes gameplay timing. Historical
profiles0–10 remain unchanged, with an explicit profile1 rebuild byte-identical
to its frozen release. OBJ remains816/876 and EWRAM212,184/262,144.

[Selected-enemy gallery](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/selected-enemies-heart/README.md)
and [playable release](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/downloads/selected-enemies-770b542/README.md)
record the final adoption. The purple Heart is recognizable in the actual
blighted-room captures; the continuous central fracture remains visible in
all thirteen live poses. No new external research is claimed for this choice.

## Forest-first environment studies — 2026-10-31

**User direction:** prepare five complete forest art alternatives for review.
Every depth must communicate forest before corruption. Preserve readable green
grass and brown earth; show blight through foliage structure, dead limbs,
parasitic vines, flowers and restrained accents. Keep floor detail subordinate,
use a limited versatile tree/prop vocabulary, and distinguish walkable space,
permanent solids and temporary interactions by shape, value and contact shadow.
Water, bridges, recessed holes and openings inherit the successful Drain's
semantic clarity, with clearer forest water. Keys, bombs, candle and cape must
continue to mean the same things.

**Exploration:** Fern & Oak, Silver Willow, Copper Beech, Velvet Cedar and Pale
Orchard are five different native constructions, each spanning healthy, mixed
and deep forest, ground transitions, water, tree groups, props, gates, chests,
entrances and the three mystery-interior styles. `BART_FOREST=1..5` will select
the alternatives explicitly; ordinary builds retain production profile0 until
the user chooses. Environment OBJ props are shared portable/chest/entry drawings
in those study ROMs. Bloom, chosen enemies, gear/pickups, UI, Drain architecture
and keepers, physics, generator layout and existing glitter remain protected.
BG-only object palette aliases preserve exact ground/carry colors without
recoloring the cloak or selected enemies.

**Evidence plan:** inventory every retained environment identifier and pose;
apply the six already-read PDFs/G01–G18; inspect fresh primary game sources for
terrain and interaction readability. Record actual URLs and observations in
FOREST_READABILITY_RESEARCH. Review native source sheets, coherent group
assemblies and value/silhouette diagnostics before packing. Capture the same
generated rooms and interactions in real mGBA for all five, preserving source
and actual evidence separately. Art preferences remain unselected; physical
contracts and production-profile bytes will be checked against the prior
selected-enemy release. Final counts, critique and release links follow after
the frozen build/capture audit.

**Pre-publication correction:** independent source/ROM checks found that the
unchanged `sparkle_white` tile pixels inherited a restyled stone BG ramp. The
study integration now routes those pixels to the existing BG-only original
stone alias, preserving their exact visible white highlight and animation
clock. OBJ glitter remains unchanged. All six builds and matched capture
provenance are regenerated after this correction; the earlier source draft is
not relabelled as final evidence.

**Final forest evidence:** game/art source `73df5c1` is frozen in six builds:
control 0 and optional profiles 1–5. The control and restored ordinary build
remain byte-identical to production, SHA256
`9330a44a4e27d99606a757134aa41a62adb122a74315c400e1ad3427048c8661`.
Every `src/*` file and all sixteen OBJ banks are unchanged. Bloom, selected
enemies/Heart, equipment/pickups, interface layout/font/title, final Drain
architecture/keepers and existing glitter retain their art. The studies cover
463 BG identifiers (523 owned phases plus five protected sparkle phases),
24 environment OBJ/portrait instances and local BG ramps. IDs, collision,
prop/glitter flags and animation clocks remain stable. Forest use is 590–609
of 1,024 subtiles with ten of twelve banks; interiors use 109 tiles/six banks;
the final Drain remains at 822 tiles/one bank.

The source catalogs contain 2,760 frame instances, 552 per option, with eighteen
atlases each, eight five-way family sheets, fifteen exact source GIFs and
19,750 passing export/atlas/hash checks. Source state pairs and 180ms inspection
holds do not represent engine timing. Six unused root-extension cells are
explicitly retired to grassy footing; allocated soil/root/pit phases remain
visually quiet. Initial shingle-like crowns, wire-like willow leaves and
repeated water stripes were refined into connected foliage, thicker root
collars and shorter ripple groups before freezing.

The main mGBA suite passes 3,307 checks across 498 cases, 83 per build, including
all 25 room viewports, natural mystery styles, NPC dialogue and real item
interactions. The independent source/ROM/runtime audit passes 75,315 checks.
A focused follow-up adds five natural Coin Toad encounters/30 checks, with exact
prior AI trajectories and visible contact on unobstructed green ground. The
combined publication contains 503 cases, 3,337 runtime checks and 65 full-rate
clips. Native PNGs are exact; MP4s are lossy viewing copies, GIFs require exact
colors, and raw recording archives stay local. Every report discloses fixtures
and distinguishes source artwork from actual captures.

One observation matters to comparison limits: smaller BG payloads can finish
a chasm transition one VBlank earlier. With movement held across that boundary,
the old fixture ended two pixels farther along in some studies. The final
shared input releases movement before play resumes; initial/final positions,
geometry, RNG, progress and ordered mechanic states then match. Original
transition ticks remain disclosed. No engine, physics, generator or art change
was made to force timing equality. Earlier held-direction recordings remain
archived as superseded fixtures.

**Critique and status:** Willow and Cedar have the strongest canopy silhouette
changes; Oak, Beech and Orchard share a closer broadleaf family. Ground stays
quiet and readable, though open rooms can feel spare. Repeated canopy bands
still expose some grid rhythm; wood/brass chest tiers are subtler than relic
chests; unlit censers and leafy thicket frames remain next-pass targets. The
green Coin Toad is less prominent than Bloom, but its contour, eyes and movement
remain readable. These are tradeoffs for the user's selection. None of the
five directions is adopted. The [actual/source review](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/forest-concepts/README.md)
and [five-ROM release](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/downloads/forest-concepts-73df5c1/README.md)
record every alternative. Research notes separate primary evidence from
original adaptations; no reference-game pixels are imported.

## Forest second pass: black sap, purple fever and layered depth — 2026-10-31

**Direct user feedback:** the first five deep forests are far too restrained.
The second pass needs blackened dead wood, sick sparse grass, filth and vivid
glowing purple blight veins. Healthy grass remains a useful anchor. Keep the
favored healthy canopy1/3 and trees1/5 as references; cave walls1/4 and hollow/
thicket walls1/3 guide construction. Vibrant thorns2/3 gain purple infection;
bomb stone starts from4. Redesign all dead/sick trees, blighted canopy/walls,
tall grass and ledges. Five webs must differ in construction. Locks require an
obvious keyhole; all four cleared barrier kinds return the correct normal
floor. Explore much wider wooden-chest forms and simpler physical switches.
Relic/shrine markers should stand taller, and logs can occupy multiple cells.

**New character scope:** fifteen original forest folk concepts, five per
existing Hermit/Nun/Gardener role, with matching native portraits. Follow the
sewer's silhouette, single-hook, material-plane and native-scale rules rather
than merely recoloring hooded humans. Selected enemies, Bloom, equipment,
Drain keepers/layout, interfaces and established glitter remain protected.

**Engine/art intersection:** add adjacency-aware visual aliases for isolated
water/canopy, ends and joins; preserve semantic room/collision data wherever
only the rendering changes. Use genuine foreground canopy fringes over
walkable grass, with partial player occlusion and visible feet. A raised root
arch demonstrates a real walkable underpass; it does not claim an accessible
upper bridge deck. Investigate height through consistent ledge lips, vertical
faces and shadows, and safe multi-cell log placement. Keep larger marker
billboards and one clear lock synchronized with their interaction state.

**Exploration and evidence plan:** profiles6–10 map to five new local options,
Black Sap Oak, Violet Strangler, Witchfire Weep, Amethyst Canker and Royal
Bruise. Profiles0–5 remain historical choices; the normal build stays0.
Native authored BG palette phases make attached purple veins actually pulse
in game, while shared OBJ/UI/glitter inks stay stable. Source sheets show all
states and adjacency assemblies. Real mGBA captures will show generated rooms,
isolated cases, under/overhang movement, taller landmarks, both wooden-chest
forms and actual barrier clearing. Clearly label diagnostic room fixtures and
distinguish them from natural generated placements. Test reachability and
physical footprints where generation changes; update the implementation notes
and remaining topology gaps as part of this ongoing process.

**Integration corrections before final evidence:** isolated water originally
carried healthy-green corner pixels even after its outline was rounded. Its
exterior now uses transparent ink and the renderer supplies the actual BG2
substrate below BG1 water; healthy grass, sick turf and dirt are checked
separately. Canopy uses the same real layer separation. A keyhole priority fix
keeps the single lock above its bars. Root spans require a complete walkable
north/under/south lane rather than merely two empty cells beneath the image.

Actual movement also exposed an overly deep north fringe: the rolled body
could vanish, and standing recovery feet were obscured by long flank leaves.
The final contour keeps a twelve-pixel shallow center (columns2–13, at most
two pixels deep) with longer outer tips. This changes foliage clearance,
not Bloom's sprite or physical position. Readability is verified at the real
collision limit rather than choosing a camera that conceals the problem.
Hardware telemetry records the displayed camera for precise pixel/occlusion
comparisons. Source diagrams identify BG2 floor, BG1 foreground and BG0 UI.

**Generator and sorting regression fixes:** the larger frozen host corpus
found later corridor/feature repairs overwriting one half of some log pairs.
A final v2-only pass removes orphan halves to local floor instead of rebuilding
obstacles across repaired routes. The targeted seeds and a6,000-room preflight
now pass; the final frozen corpus is rerun separately. A natural roll-wall
impact also has a brief airborne NORMAL recoil, distinct from rolling and
grounded walking. At low foliage only, body and held parts share a narrow
post-environment priority override during that lift; shadows retain ground
sorting. Ordinary rolls, walking, full crowns and root-arch roofs retain real
occlusion. A code review caught and fixed a second generic body-priority pass
overwriting the held-part decision. These are explicit coarse layer-sorting
and prefab-integrity rules, not changes to damage, physics or jump timing.

**Approach repairs found during final generation review:** paired old0/new6
inspection identified twelve sparse findings across ten seeds in both builds.
Four chest fronts were genuinely blocked; three entrance fronts could be
occupied by another chest; one mouth return/spawn could attach to a detached
component. Two gardener rooms contained only two/zero censers despite their
four-censer dialogue. A south-only NPC check was stronger than talk physics,
but its missing quest furniture was still a real task defect. Ordinary ledge
drops and already-owned tools did not explain the blocked chest fronts.

The new profiles now reserve existing landmarks and their interaction lanes.
Rare furniture fallbacks find an existing fronted site or open a small dry
recess attached to reached floor, using an already-solid center so placing the
object cannot cut its new connection. Mouth fallback routing connects directly
to the actual entry component while protecting its frame. Required-censer
shortages receive bounded connected space before retrying. All repairs happen
before optional item pockets; existing barriers, perimeter gates, water/cliffs,
meaningful overlays and earlier targets stay protected. A reconstruction
review also corrected the first water threshold's bridge axis. All ten named
stage traces pass; frozen corpus and emulator results are recorded separately.
Old profiles0–5 keep their previous bytes and behavior. The general rule that
an interaction owns its standing space is now explicit in the shared bible.

**Final second-pass evidence:** source `e5e3fcb21fe1bcc50c965943164146a2dc1e3c46`
is frozen in profiles 0,1,5 and 6–10. Production 0 and the two historical controls
remain byte-identical to their prior ROMs. Restored normal 0 still has SHA256
`9330a44a4e27d99606a757134aa41a62adb122a74315c400e1ad3427048c8661`.
The five new directions remain unselected. Renderer/generator changes are
conditional; Bloom/Step-and-cut, selected bestiary/Heart, equipment/pickups,
Drain architecture/keepers, interface layout/font/title and existing glitter
keep their art. Study environment objects and forest portraits are explicitly
redrawn, including shared chests/entrances/portable forms outside the forest.

The complete source catalogs contain 5,320 native frame instances and twenty
albums per option, including all 47 adjacency cases, four macroquadrants,
ten wooden chest constructions/states and fifteen named folk with native 48px
portraits. Independent export verification passes 47,515/47,515 checks.
All 10,950 PNG/GIF bytes match the held artwork checkpoint; C-only placement
repairs have fresh source provenance rather than relabelled old captures.
Palette/state inspection GIFs and fixed-foot source diagrams remain distinct
from engine timing, natural movement and physical passage.

Final actual evidence has 568 recorded contexts: 485 new-style contexts
(455 generated and 30 explicit diagnostic rooms) plus 83 production-control
contexts. Runtime checks pass 7,733/7,733, with 85 full-rate clips and 85 exact
sampled-palette GIFs. Each new style also earns the three trial rewards,
uses actual gates and enters the Heart through a 17/17 progression proof.
Navigation, health and attack-position fixtures are disclosed; enemy HP,
quest flags and rewards are not assigned. Those extra progression snapshots
are separate from the art-context count. All four new-style comparisons match
the reference new style's physical layouts, RNG, progress and mechanic states.

Independent native/static checks pass 121,211/121,211; combined native/runtime
audit passes 139,478/139,478. The one final frozen host corpus covers 20,000
seeds, 500,000 rooms and 60,000 tuned world graphs with zero failures, including
256,812 complete log pairs, 11,884 underpasses, 263,746 item pockets and
3,182,406 required approaches. Earlier failed or partial runs are archived
locally and excluded from final publication.

Forest graphics use 851–855/1,024 subtiles, ten/twelve world banks and 73
animation allocations. Interiors use 107 subtiles/six banks; the Drain remains
822 subtiles/one bank. The conservative OBJ union is 848/876, including four landmark slots.
Frozen linked memory is 216,284/262,144 EWRAM bytes and 21,900/32,256 IWRAM
bytes before the declared stack reservation. The connector scratch belongs to
IWRAM, correcting an earlier EWRAM label. Sampled runtime OAM peaks at 25/128;
this is recorded-case resource evidence, not a universal frame-time guarantee.

**Final critique and next work:** foreground leaves and the raised root arch
show real overlap during movement. The root span supports a lower route only;
a usable upper deck still needs explicit elevation/collision routing. Long
healthy crown bands repeat, and deep purple strokes/loops can read as a glowing
fence or rune pattern instead of branching wood. Rounded adjacency solves hard
corners but not broad composition. Future work should group larger forest
masses and vary their rhythm after selection. Sparse sick soil can look bare;
some unusual chests rely on their latch, and the friendly Moth Sister shares a
wing family with the enemy Confessor. These limits remain visible in the
[actual/source gallery](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/forest-concepts-v2/README.md),
alongside [all five ROMs](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/downloads/forest-concepts-v2-e5e3fcb/README.md).

## Lantern placement and hidden routes — 2026-10-31 (Pacific)

**Direct user direction, adopted design rule:** lanterns and other light
fixtures belong near pathways, water crossings or identifiable room features.
Do not scatter fixtures into empty grass without a lighting purpose. Content
can sit away from the dirt path; a chain of lanterns across grass can guide
players to a relic, healing cistern, NPC, entrance, chest or other feature.
Players should learn to notice and follow that second kind of trail. Preserve
more concealed discoveries with neither a dirt path nor lantern guidance.

**Scope and application:** the shared art bible now records three discovery
treatments: path-led, lantern-led without a road, and fully unmarked. The
forest topology notes carry the generation follow-up: choose a destination
and usable approach first, then place readable successive lights beside it.
Keep crossings, interaction fronts and item gates clear. Ambient surface
glitter retains its existing atmospheric role.

**Status and review:** this is a documentation-only change. Existing
`V_LANTERN` dressing and random canopy-light placement in `src/roomgen.c`
do not yet enforce the new rule; generator implementation and real-run
placement review remain pending. The frozen ROMs and captures are unchanged.
Reviewed against existing interaction-clearance, foreground-depth and
misleading-path rules; no new external reference is claimed. The future
placement pass should retain a mix of guided and unmarked discoveries so
lanterns help exploration without revealing every secret.

## Canopy recognition, living remnants and lateral boughs — 2026-11-01

**Direct user feedback:** grey discolored/dead grass is working and should
remain. Both healthy and blighted canopies are unrecognizable; black infected
blobs and repeated long vertical marks fail to communicate trees. Retain
greenery at every depth, with roughly an eighty/twenty disease/green split in
the deep canopy. Start from recognizable crowns and explore a wide range of
attached veins, patches, changed leaves, dithered spore light and other
infection treatments. Broad horizontal branches may overhang Bloom, but
canopy must never conceal him completely.

**Adopted requirements and exploratory scope:** the shared bible now records
grey-ground retention, clear crown/branch anatomy, visible living leaf groups
and continuous partial player visibility. Eight new canopy-only directions
are exploratory profiles11–18: Veinbound Oak, Patchblight Beech, Spore Drift,
Bracketwood, Violet Leaf Mosaic, Black Sap Bough, Silkbound Crown and Canker
Bloom. Other environment art uses second-pass Black Sap Oak as fixed context;
the existing forest alternatives and production default remain available.
The lantern placement note remains a separate pending generator change.

**Implementation/evidence plan:** author at native GBA sizes and RGB555 limits,
with a separate canopy infection bank so accepted soil and unrelated materials
retain their colors. Draw horizontal leafy volumes before infection. Compare
healthy/deep crowns, isolated cells, strips, concave joins and real overhang
movement. Preserve semantic collision, maze generation, Bloom artwork/action
timing, selected enemies, items, interfaces and glitter. A conditional renderer
safety layer may retain part of Bloom's current native silhouette while his
upper body remains behind branches. Its actual behavior and costs must be
verified in mGBA; source composites alone do not establish visibility. Existing
PDF guidance supports deliberate clusters and controlled lines; horizontal
tree emphasis is recorded as current user direction.

**Final canopy evidence:** game/art source `e923557aa74b01626f3e599f7c4b50366e096507`
is frozen in all nineteen profiles 0–18. Every previous profile 0–10 rebuilds
byte-identically. Production 0 remains SHA256
`9330a44a4e27d99606a757134aa41a62adb122a74315c400e1ad3427048c8661`.
All eight new styles keep accepted grey ground and other environment art at
previous profile 6. The generator, item rules, Bloom artwork/physics/action
timing, selected bestiary, equipment, UI, Drain and existing glitter remain
unchanged. The lantern-placement note remains pending.

Actual-room review rejected two intermediate constructions: flattened leaf
plates, then small closed crown quarters that still looked like masonry in
connected walls. Final art uses one larger 32px crown and short bark forks on
exposed lower edges, with dense underbrush backing rather than false walkable
holes. All 1,504 infected adjacency cases retain green leaves. Complete deep
source macros measure 20.61–20.80% declared living-green ink; this is a mass
composition measure, not a biological claim or per-tile quota.

The foreground safeguard copies a lower portion of the current native Bloom
frame only where canopy would cover it. It preserves directional tool order
and uses a dedicated upload packet without shrinking the normal queue. An
early runtime pose-analysis prototype caused missed gameplay updates; final
immutable metadata for 133 native body frames removes that work. A tiny
shrinking pose is protected in full without inventing new pixels. An attached
back-worn cape can cover body pixels naturally; the actual character proof
accepts only its exact native phase, palette, anchor and OAM composition.
Source-body visibility against canopy is checked separately.

Final mGBA evidence passes 3,477/3,477 checks across 198 contexts: 176 new-style
contexts (128 generated, 48 explicit diagnostics) and 22 previous-profile 6
controls. There are 63 full-rate clips and 63 exact sampled-color GIFs. Across
16,272 video observations, new styles have no fully canopy-hidden displayed
characters; measured minimum is 30 exact colored pixels/8 connected. Native
body-versus-canopy minimum is 37 colored/14 connected. The previous study has
46 fully hidden observations. Same-input positions, states, geometry, RNG and
recorded game/IRQ cadence match. One inherited menu redraw frame without hero
OAM is explicitly disclosed in every profile; it is not foliage occlusion.

Independent combined native/source/runtime verification passes 186,010/186,010.
The focused source catalog contains 3,952 frame instances (704 canonical,
3,248 canopy/fringe aliases), all 47 corner cases, four parities and eight exact
palette inspection GIFs. Actual comparison boards contain 360 literal native
panels. Source assemblies and inspection timing stay separate from naturally
generated mGBA contexts and deliberately inserted renderer diagnostics.

Forest BG usage is 814–824/1,024 subtiles and 11/12 world banks. The conservative
OBJ union is 864/876; the safeguard adds 16 tiles and at most one drawn OBJ.
Frozen linked memory is 216,820 EWRAM bytes and 21,928 IWRAM bytes. These are
resource measurements and recorded-case cadence checks, not a universal
performance or all-seed gameplay guarantee.

**Critique and selection status:** Veinbound Oak, Spore Drift and Canker Bloom
show the clearest distinct infection approaches at native scale. Patchblight,
Violet Leaf Mosaic and Black Sap Bough are quieter and closer; silk can read
as pale strapping. Tree cues are stronger on exposed edges and standalone
trees than inside dense connected masses, where 32px repetition remains.
Isolated fragments read as pieces of canopy rather than mature trees. The
[eight-way review](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/forest-canopy-v3/README.md) and
[playable alternatives](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/downloads/forest-canopy-v3-e923557/README.md)
retain these tradeoffs. No whole canopy treatment is selected by this pass.

## Rejected canopy studies and map-first composition reset — 2026-11-01

**Direct user decision:** the previous blighted canopy is a major regression
and must be scrapped. The user withdraws the repeating 3×3-block advice.
Uniformly sized repeated crowns are the wrong basis for large forest regions.
Generate the room, assess the available space, and choose native artwork that
suits it: small isolated growth, medium tree groups, or large intricate canopy
compositions along broad borders. Art detail and variety must scale with the
space. Ten genuinely different designs are requested.

**Adopted process and rejected art:** the fixed 32px canopy approach and its
eight treatments are historical rejected studies. Their technical passing
checks did not establish visual success. New work retains accepted grey grass,
legible floors/interactions and partial player visibility, while replacing
the tree/canopy artwork entirely. Hardware 8×8 subtiles remain storage units;
they do not impose a fixed illustration size or repeated3×3 motif.

**Exploration:** new optional profiles 19–28 investigate Ancient Oak Vault,
Crooked Willow, Buttress Beech, Woven Bower, Fungal Cathedral, Fallen Crown,
Lightning Cleft Oak, Pale Birch Congregation, Black Cedar Cathedral and Sorrow
Arch Elm. The visual planner measures actual components and clearance after
logical generation, then fits unequal 16/32/48/64/96px compositions near visible
inner boundaries. Nine separately authored native roles include a 96×64 focal
tree and 96×32 broad border; smaller roles are different drawings, not resized
copies. Existing standalone-tree physical footprints receive new native art.

**Evidence gate:** inspect a large tree within a real generated broad border
and inspect compact/narrow cases before approving all ten directions. A good
isolated source drawing cannot excuse a tiled or empty played view. Ensure
dense quiet backing, correct contact and readable walkable edges; preserve
feature clearances, existing maze/item logic, Bloom action timing, palettes
for unrelated assets and glitter. Measure resident GBA tile/bank budgets and
actual movement/cadence. Source assemblies, geometric fit diagrams and real
mGBA frames must retain separate labels. No final visual design is adopted by
this request; the lantern-generation note remains a separate pending change.

**Representative actual-room gate:** fresh natural profile 19 and 24 captures
show connected standing oak and fallen-log anatomy at native 240×160, with
small remnants and narrow arms using different-sized drawings. The first
contact pass still formed bright repeated underbrush waves and rectangular
panels; the second removes those waves, uses shallow unequal margins, and
corrects connector ground backing. A separate backed 64×16 limb serves thin
solid strips; its transparent counterpart remains the walkable projection.
Both five-geometry pilots pass 113 runtime checks. These pilots establish the
pipeline's direction, not final-source provenance or approval of all ten.

All ten source atlases preflight at 867–942/1,024 forest subtiles and 11/12
world banks. The representative visual review finds no blocker to freezing
the ten alternatives. Long edges and some tiny remnants still reveal the
semantic rectangular footprint; native semantic fit does not provide an
arbitrary pixel contour clip. Full frozen captures and independent review
follow. No candidate becomes the production default in this study.

**Compatibility and loading refinement:** adding an empty translation unit
changed GNU ld's ARM/Thumb division-veneer order in older builds despite
unchanged behavior. Profiles 0–18 now omit that file completely and all
nineteen prior ROMs compare byte-for-byte. The production default remains 0.

Direct mGBA timing exposed a separate one-time composition cost. Exact row
bitmasks replace repeated full-room prefix tables; cached floor-exposure masks
and a small IWRAM candidate-search path preserve placement order and score.
All five sampled complete BG1/BG2 maps, visual arrays, masks and native
placements remain byte-identical. The measured seed 6 / cell 4 transition
improves from 108 to 47 video/VBlank frames, about 1.81 to 0.79 seconds at
GBA timing. Prior profile 6 takes 28 frames, about 0.47 seconds. The remaining
19-frame / 0.32-second overhead is an explicit local tradeoff, not a claim of
identical entry performance or a worst-case bound.

Different loading durations also let unrelated enemies consume different
global random draws before recording fixtures clear them. The review tool
now declares one common action-RNG starting value after complete natural
generation, enemy clearing and standing settle. It records assignment/readback
and unchanged room/world/progress hashes, then retains strict initial/final
RNG and gameplay comparisons throughout ordinary inputs. This fixture does
not claim equal pre-capture AI histories. Failed pilot reports remain separate
from the fresh final recordings. No game/art RNG call is added by the planner.

**Completed ten-direction review:** game/art source
`c6dc060043aa6d0d5e2eb43d4d09e97ddf77450a` is frozen in profiles 0–28.
All nineteen historical 0–18 ROMs are byte-identical. The new source catalog
contains 140 native maps/tree groups, twenty recorded-plan source figures and
ten exact palette-inspection GIFs. Native, plan, layer-reconstruction and real
framebuffer evidence are explicitly distinct.

Fresh mGBA recordings pass 1,961/1,961 capture checks across 79 contexts and
3,248 frame observations: 71 new-style cases plus eight profile 6 controls.
There are 22 full-rate clips and 22 exact-palette GIFs; the ten-style gallery
contains twenty of each and eighty literal native panels. Recorded ordinary
movement has no missed update intervals. The minimum new displayed character
measure is 36 colored pixels / 14 connected; this finite sample is not a
universal silhouette guarantee. Existing lower-body protection remains.

The independent audit records 12,823/12,824 assertions, retaining one strict
absolute menu-cadence failure: the measured new menu handoff returns at tick
50 instead of 47, about 50ms later. Both retain the same three handoff intervals
without an update, and all recorded PLAY intervals advance once per IRQ. This
is an accepted, disclosed redraw-latency tradeoff for the exploratory builds,
alongside the entry-time difference above. The raw failed assertion remains
published; it is not converted into a passing check. All other native/scope,
palette, fit, actual visibility, physical, RNG and media assertions pass.

Final static use is 234,772 EWRAM bytes and 23,220 IWRAM bytes. Forest residency
is 867–942/1,024 subtiles and 11/12 world banks. These resource and finite-case
measurements do not establish every-seed performance.

**Visual judgment:** standing oak, buttress, fallen wood and split oak give
the clearest tree anatomy. Pale birch adds a distinct stand; fungi are busier,
cedar is sparse and can suggest parasol tiers, and the bowed elm can resemble
an angular arch. The ten share a material vocabulary rather than ten unrelated
rendering styles. Long contacts and some tiny fragments still reveal the
semantic rectangular footprint; the finite resident kit recurs across rooms.
No design is selected as production art.

The [ten-direction source/actual review](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/forest-canopy-adaptive/README.md),
[explicit independent critique](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/forest-canopy-adaptive/validation/INDEPENDENT_REVIEW.md)
and [playable builds](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/downloads/forest-canopy-adaptive-c6dc060/README.md)
retain these caveats and exact source/build/file provenance.

## Emerald reference and foliage-first correction — 2026-11-01

**Direct feedback:** the ten adaptive trees still look bad and disconnected
from the background, with a featureless purple-black field behind them. The
user supplies an inline Pokémon Emerald tree crop as the new canopy reference.
This rejects the sparse branch-and-panel construction as the working art;
passing technical checks did not make that construction successful.

**Adopted design correction:** dense rounded leaf volume carries the tree
silhouette, supported by overlapping fan clusters, directional crown shading,
a hanging underskirt, short trunk and local ground shadow. Deep infection
changes material within that volume; surviving green and attached violet
wounds remain. Actual local floor must show through exterior alpha.

**Implementation in progress:** one focused original native study, profile
29, uses `art/forest_canopy_emerald.py` and its terrain wrapper. It retains
room-first fitting of differently sized art. Profile 29 clears transparent
BG1 prefab entries and removes the forced interior `MT_BLIGHT_WALL` BG2 fill;
unclaimed canopy cells receive dense leaf joins rather than a flat dark field.
Previous profiles 0–28 remain historical controls. Bloom, accepted grey ground,
non-canopy art, maze/collision/progression and glitter retain their contracts.

**Reference interpretation:** the provided crop is the direct visual source.
No additional website or inaccessible reference is claimed. This pass starts
with one coherent set for healthy through deep conditions; it does not create
ten more loosely related experiments before verifying the core tree read.
The first source sketch had a regular six-cap layout and fish-scale leaf rows;
source critique requires unequal overlapping crowns and quieter broken leaf
planes. The actual-room gate must check dense foliage and real ground contact,
not merely alpha coverage or source thumbnail attractiveness.

**Representative actual-room gate completed:** profile 29 now shows dense
rounded leaf crowns over real local grass and sick grass. The first real
render still cropped broad crowns at their canvas bounds; complete unequal
leaf skirts replace those rectangular cutoffs. A second engine correction
removes the old no-underlay `MT_PATH` fallback beneath canopy: valid stored
floor and real adjacent floor remain, otherwise stage-appropriate grass is
chosen with a stateless hash. Physical floor/collision data are untouched.

Five second-pass natural geometries pass 146 pilot checks; walking, rolling,
recoil, cape and menu probes pass 107 more. Hardware inspection checks every
prefab entry including transparent subtiles, and independently verifies every
canopy cell's actual native BG2 floor and its stored/neighbor/fallback rule.
Full floor evidence is retained once per case; repeated observations keep
counts and hashes. These pilots guide the freeze and are not final provenance.

The flat purple-black field and invented brown interior patches are removed.
Some short bands/joins retain the grid, the healthy fan texture is busy, and
the deepest gray/olive leaf masses can suggest mossy stone at a glance. The
focused study is suitable for a final native/runtime review with those caveats;
it is not a declaration that the user has selected the final game art.

**Final focused review:** source
`ead9bb68ca1cec93c8969dd813deda94c919af07` is frozen in all thirty profiles.
Every historical profile 0–28 rebuilds byte-identically. The new forest uses
986/1,024 BG subtiles and 11/12 world banks. The source catalog contains
fourteen native pieces: nine composition roles, a solid strip and four authored
tree groups, with healthy/deep pixels and exact source palette inspection.

Fresh matched profile 19/29 recordings pass 420/420 checks across sixteen
contexts and 800 actual frame observations, with four full-rate videos and
four exact-color GIFs. Independent verification passes 2,090/2,090, including
the actual stored/neighbor/grass-fallback rule and every BG1 entry, even blank
subtiles. Source material statistics alone are not used to claim the backing
is gone; native BG2 quarters, raw per-cell snapshots and real frames establish it.

Recorded new-character visibility has a minimum of 37 colored pixels and a
14-pixel connected component, with no missed ordinary gameplay updates. These
are finite cases. The measured entry is 45 video/IRQ frames versus 47 in the
prior adaptive control (about 0.75 versus 0.79 seconds). Menu world handoff is
one frame earlier, tick 49 versus 50; inherited opening and body-return gaps
remain disclosed. No universal performance claim follows.

The [focused actual/source gallery](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/forest-canopy-emerald/README.md)
and [playable review ROM](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/downloads/forest-canopy-emerald-ead9bb6/README.md)
show the corrected leafy volume and real grass contacts. The busy fan pattern,
some repeated/grid-aligned joins, and deep gray/olive foliage's occasional
mossy-stone reading remain visible. This is one coherent reference-led review
set; no final production canopy is selected.

## Compact repeated trees and the supplied field guide — 2026-11-01

**Direct request:** use `GBA_Sprite_Art_Guide.pdf` to begin the next forest
redesign with repeated trees and a few varieties. Make healthy, sick and dead
versions, blend them into the forest floor, iterate existing palettes, and
forget the canopy for now. The requested two-by-two and one-by-two sizes are
interpreted as 16px gameplay tiles: 32×32 and 16×32 pixels, as stated to the user.

**Guide application:** all fourteen pages were read, with teaching/game
figures inspected. Pages 5/12 support silhouette and a few connected masses
before texture; 6/10 support local contact, real-background checks and clean
alpha; 7 supports structural state cues beyond hue; 8 distinguishes visible
art, canvas and collision; 9 calls for tested depth/ground-contact sorting;
11 calls for an explicit native/palette/origin contract. The guide distinguishes
hardware facts from its proposed design ranges and selected-frame readings.
No underlying book or external linked tutorial is claimed as newly read.

**Exploration:** two varieties per footprint, each healthy/sick/dead, form a
twelve-piece native kit in `art/forest_tree_study.py`. One shared RGB555 bank
extends familiar greens, olive sickness, wood and localized violet infection.
Healthy full crowns become missing/drooping crowns with exposed wood, then
clearly bare broken forks. New large leaf lobes replace the first egg-like
prototype, keeping the earlier noisy fan pattern out of this study.

**Scope and evidence:** regular forest/canopy assets and procedural generation
stay unchanged. A compact separate review atlas and deliberately planted
in-ROM grove provide real mGBA context and ordinary Bloom movement without
silently fitting new small art to old larger colliders. These diagnostic
layouts are not presented as natural generated forest. The source kit and
actual scene evidence will be published separately after the native gate.

**Representative native/actual gate:** all twelve source pieces now have
readable compact tree forms and distinct healthy, damaged and bare silhouettes.
The native mGBA catalog shows their actual 32×32/16×32 scale beside Bloom.
The first scene test incorrectly initialized sprites after installing the
review atlas; an existing reset cleared the tree maps. That empty failed pilot
was rejected. Initialization now precedes installation, and the corrected
qualified eight-case pilot passes 104 checks across grass, path and sick grass,
with two ordinary walk-around clips. Raw BG maps, palette/atlas data, shallow
root footprints and current body/guard OAM bytes make the proof independently
inspectable. Ground-contact sorting uses the art's y=30 anchor.

The kit uses one shared sixteen-entry RGB555 bank. Its separate compact atlas
is 129 subtiles including the three actual floor materials; it replaces the
world atlas only during the explicit diagnostic scene. Normal forest/canopy
art, existing tree colliders and procedural placement remain unchanged. Final
review publication will provide the art pack and labelled grove captures; it
will not imply that normal game boot automatically enters this test scene.

**Final tree-only review:** source
`c269b67b9f0652902a5295906f4d0c4d07e2710c` is frozen in profiles 0–30.
Every historical 0–29 ROM compares byte-for-byte; normal forest/canopy, old
tree colliders and procedural placement remain unchanged. The source catalog
contains the twelve requested native state pieces, same-tree three-floor
previews, silhouettes/grayscale and a shared-bank palette iteration.

Fresh actual mGBA fixtures pass 104/104 capture checks across eight contexts
and 352 scanout observations. Six native catalogs/repeated groves show grass,
path and sick-ground contact; two ordinary walk-around clips test behind/front
ordering and the shallow diagnostic root footprint. Minimum visible Bloom is
43 exact colored pixels / 12 connected, with no missed ordinary update
intervals. Independent verification passes 599/599 for packed/source art,
normal-world protection, root/map/palette/body/guard proof and literal frames.
These are finite diagnostic layouts, not natural procedural forest rooms.

The [tree review](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/forest-tree-study/README.md) and
[art pack](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/downloads/forest-trees-c269b67/README.md) provide the
original 32×32/16×32 indexed PNGs, RGBA previews, raw 4bpp tiles, shared
32-byte RGB555 palette and explicit import/anchor contract. This is not a
player-ready ROM release; the retained test scene is opened by the developer
harness. GIFs use fixed inspection holds, while MP4s preserve full-rate GBA
playback. Dead narrow forms remain deliberately slender; dense future scene
composition needs another review. No canopy redesign or production placement
is adopted by this tree-only pass.


## 2026-11-01 — Adopt approved compact trees in procedural forest

**User selection:** “These are great. Go ahead and implement them and make
renders of the entire room using these.” The twelve drawings in
`art/forest_tree_study.py` are adopted without pixel or palette changes.
Profile31 becomes the normal forest build; profiles0–30 remain historical.
This supersedes the preceding tree-study-only production restriction.

**Implementation:** replace the retired large canopy and old authored tree
pictures with deterministic repeated broad32×32/narrow16×32 forms. Healthy,
sick and dead proportions follow room depth without consuming placement RNG.
BG2 keeps actual local grass/soil, BG1 carries upper crowns and BG3 carries
lower bases. Native transparency permits overlapping rows without black
backing or erasing another tree. Reserve screens12–15 for BG3 and cap the
forest atlas at768subtiles. Preserve maze barriers, optional item alcoves,
feature approaches and existing shallow free-standing root masks.

**Review plan:** actual mGBA complete-room camera mosaics for healthy, mixed
and deeply blighted natural rooms, untouched HUD-on views and ordinary input
walks. Camera/clock/HUD viewing fixtures and any enemy isolation are disclosed.
Mosaics register literal native frames; they are not single GBA framebuffers.
Packed/source fidelity, physical geometry, layering/menu restoration and
unrelated-art protection must be checked before publication. Remaining visual
risk is the apparent width of transparent dead-tree bases versus solid maze
cells; inspect real rooms rather than declaring this solved numerically.


**Production qualification:** game/art source
`fd7465d87f3dfcec33152254d49b3df629debf26` is frozen as profile31, now also the
ordinary `make` result. ROM SHA256:
`977f38406e3f5cf12e7108e3840356d305d364bd665bc0d9ef578ec8f5937e78`.
All32 profiles build; historical0–30 compare byte-for-byte. Forest residency
is646/768 BG subtiles and11/12 world palette banks. All twelve approved
paintings, anchors, colors and source-alpha rows survive packing exactly.

Fresh actual mGBA evidence passes140/140 checks across three naturally
produced rooms: healthy(stage0), mixed(stage2) and deep(stage3). Their full-room
images are labelled nine-view native camera mosaics;27 raw240×160 views,
HUD-on arrivals/facings and three ordinary-input clips remain separate.
All504 walk frames retain native body/guard proof. Minimum visible Bloom is
90/94/95 colored pixels. Missed logic intervals are1/1/0, within the pinned
historical profile29 control; this is not a frame-perfect performance claim.

The first movement pilot exposed an overly broad tree depth decision that
pushed Bloom behind unrelated grass. Sorting now tests exact authored alpha
with compact32-bit row masks; the visibility guard also handles actual lower
world-plane occlusion. This preserves native body/action pixels and avoids
sustained slowdowns from per-pixel sorting. Same-room tree plans stay cached
across bush cutting and menu redraws.

Independent audit passes1915/1915:512 seeds×25 rooms,86,699 required
approaches,7,258 item pockets,108,800 inventory/boundary checks,6,807,405
base-ownership checks, opened-state/real-feet tests, deterministic rebuilds,
preview/cache preservation and literal capture proof. Drain, mystery rooms,
36 OBJ sheets,1532 non-tree forest metatiles and19 UI/palette payloads retain
the preceding review build's resolved art. Actual mGBA runtime checks pass
78/78, including all three required trials and bomb/candle/cape gates.
Publication checks pass209/209.

The [integrated review](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/forest-trees-integrated/README.md)
and [playable ROM/ZIP](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/downloads/forest-trees-integrated-fd7465d/README.md)
are the new production handoff. Remaining local limits: upper crowns can be
clipped at protected fixture clearances(11/9/6 cells in these rooms), and bare
trunks reveal grass within conservative impassable forest base bands. These
finite captures do not establish universal gameplay or aesthetic quality.


## 2026-11-03 — Forest room composition and detail refinement

**User direction:** retain the general direction of the approved repeated
healthy/sick/dead trees, but refine the procedural rooms and all forest art
families together. Water, crossings, debris, material transitions and the
whole room must feel deliberately composed. This is a refinement of the
selected forest, not a new five-way visual style selection.

**Baseline review:** the three published profile31 mGBA room mosaics show
short rectangular pools/stream stubs, bridges without a larger watershed,
right-angle dirt loops, evenly isolated bones/rocks/grass, detached ledge
fragments and flat material boundaries. The tree identities and actual floor
under their alpha remain the approved foundation. Branch
`forest-room-cohesion` starts from publication `d269f6e6`; historical images
remain unchanged.

**Work in progress:** profile32 keeps the twelve tree source paintings and
shared bank exact. Plan a room's landform before secondary decoration: a dry
glade, edge-fed brook, irregular pond, damp root hollow or coherent terrace.
Required routes and feature approaches remain reserved. Bridge runs connect
dry usable landings; sources/outlets disappear into the room's wooded edge
without opening maze cutsets. Decorative groups follow roots, banks, rocks,
ruins or landmarks rather than filling arbitrary free cells. Lanterns light
a route, crossing, feature or intentional clue chain. Quiet walking space
stays readable through increasing sickness; gray grass and attached violet
infection carry decay without washing every surface purple.

**Art coverage:** native grass/soil/path joins, water/banks/crossings/ledges,
vegetation, debris, rock/log/ruin materials and interactive terrain receive a
coordinated review. Existing clear shared chests, entries, equipment, Bloom
and selected enemies may remain where they already fit; retained art is
listed explicitly rather than forced into arbitrary redraws. Per-area packing
protects Drain/mystery pictures where a metatile ID is shared. Native pixels,
source assemblies and real emulator renders are kept distinct.

**Acceptance:** show matched healthy/mixed/deep rooms and additional water or
landmark motifs in real mGBA. Check full-room composition at1×, unchanged
approved tree import, actual banks/bridge endpoints, reachability/item gates,
deterministic room rebuilds, menu/cache restoration, visual scope and ordinary
Bloom movement. Current changes are unqualified until those checks and native
room review pass. No new external research source is claimed.


**First native-room critique:** real32 pilots replace isolated water boxes
with connected brook/pond bodies and reduce scattered pickup-like debris.
The first healthy scene still had redundant parallel crossings, mixed woods
retained empty rectangular dirt loops, and the deep brook read as a straight
channel with a closed end. Independent bridge checks also found decorative
deck stubs and final landing obstructions despite unchanged required-route
reachability. These were treated as defects, not accepted on the strength of
passing gameplay checks.

**Refinement in progress:** reserve actual door lanes before fitting water,
merge nearby crossings, add a restrained asymmetric S-bend/bulge and show
sources/outlets continuing below the solid wooded border. The new
`forest_paths.c` builds a visible wear network between selected functional
anchors using a heap search; it discards unused dirt cycles and repairs their
prop underlays. It changes only ordinary zero-collision floor pictures and
keeps hidden lanes and the required walkable room intact. Six decoration
families use local healthy/sick palette aliases, avoiding green squares on
gray ground. Sparse fine occupancy breaks up the initial grid of repeated
floor tufts. Full-room renders and bridge/route tests will be repeated.


**Expanded revisit correction, 2026-11-04:** the128-seed corpus found three
rare spent-relic cases that the first32 seeds missed. Paths stayed fixed,
but removing the relic sparkle early changed floor eligibility for monster
spots or sickness, shifting later lantern placement. The generator now keeps
the permanent dais occupied through every placement pass and removes the
spent visual marker immediately before rendering. The fresh128-seed host
run passes all checks, including128 collected-relic rebuilds, and actual
mGBA progression/menu/cache checks pass80/80. This changes no approved tree
pixels, item rewards, enemy health or world-graph/save contract. Final source
and native evidence are regenerated after this correction.


**Final qualification, 2026-11-04:** game/art source
`4024902d56c759ca124b2517c73f77e5234be66d`, selected profile32, is frozen.
ROM SHA256: `5fcf4cba1c6ab3a5af4575a5a05a49d9813457a02b4f5d16a7e3abc05e41566e`.
All33 profiles build and historical0–31 remain byte-for-byte identical.
Ordinary `make` emits the exact reviewed ROM. Native residency is656/768 BG
subtiles and10/12 world banks; the approved tree paintings/palette stay exact.

Fresh real mGBA before/after evidence covers the same eight seeded cells:
healthy/mixed/deep, closed pond, damp hollow, dry glade, Heart terrain and a
second intermediate-blight brook. After capture passes338/338 checks; before
passes336/336. Their144 raw native camera views remain available beside the
registered full-room mosaics, HUD/arrival images, three new walks and four
new water clips. All504 walking frames have paired native body/guard proof;
minimum colored/connected Bloom is79/14,95/24,90/14. Missed logic intervals
are2/1/0 versus1/1/0 in the old rooms; different geometry/routes prevent a
broad performance comparison and no frame-perfect claim is made.

Independent frozen-source/host audit passes1223/1223, native capture audit
567/567, actual mGBA integration80/80 and publication QA694/694. The128-seed
host corpus covers3,200 rooms,800 opened states,25,543 required approaches,
2,619 item pockets,32,000 item/boundary combinations,1,600 real-feet cases,
805 bridge runs/1,610 valid landings and6,059 anchored lanterns. All8,256
trail refinements change no physical metadata;128 relic-collection rebuilds
preserve paths/lamps. Actual trials, bombs, candle, cape and Heart entry pass.

The [room/detail review](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/forest-room-cohesion/README.md)
includes the actual photos and separate79-asset native source catalog
(69 effective refinements), plus full native group assemblies. The
[playable ROM/ZIP](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/downloads/forest-room-cohesion-4024902/README.md)
is the production handoff. Shared actors/items/menus and other regions remain
protected. Old random ledge columns/large disconnected floor prefabs are
retired from32 generation. Remaining minor limits: native16px orthogonality
in some pond/path contours, restrained deep-floor detail and repeated tree
texture. The eight visually reviewed rooms are finite examples, not a claim
that every generated room was viewed or aesthetically perfected.

## Gleaming HUD and coherent item identities — 2026-11-04

**Status: adopted brief; implementation and native review in progress.** The
user requests larger equipped-item pictograms and button labels, an
approximately25% larger minimap, gold shimmering borders, current-room
blinking, and physical A/B/L press illumination. This supersedes the previous
12px limit only at the three equipped pods. Hearts/gilt stay compact and the
center remains open. Menu/dialogue skin selection is preserved.

**Direction:** independently author16px HUD and32px menu/item families with
consistent identity, strong hue-dark silhouettes and grouped upper-left
metal highlights. World drops retain their8–14px scale rather than inheriting
the larger HUD drawing. Refresh item silhouettes without altering Bloom's
held-action animation, sword hitbox/timing, enemy art or region paintings.
Gold frames use dark isolation, a warm bevel and restrained traveling glints;
button feedback and the current-room pulse keep distinct meanings.

**Basis:** the direct user brief, the previously read six tutorial PDFs
(G01–G18), and the pinned GBA-menu source observations in
[the research notes](references/GBA_MENU_RESEARCH.md). Stable reading locations,
adjacent assignment badges, relevant counts, truthful exploration and native
scale are adaptations already recorded there. No new source access or copied
commercial pixels is claimed.

**Implementation plan:** BART_HUD1 becomes normal; BART_HUD0 retains the
previous selected interface and item paintings for comparisons. Keep the
existing item IDs/material banks, map state and save contract. Validate actual
mGBA HUDs against Drain, healthy/deep forest and dark interiors, exercise the
physical controls, counter bounds, pause/map/dialogue restoration, and record
raw native views plus clearly labelled integer inspection images. Final
evidence and remaining tradeoffs will be appended after review.

**First native critique:** the native Drain/forest/interior screens show clear
16px items, readable5×7 button labels and separated gold instruments. A source
review filled the cape's mantle, broadened the blade/bow/glove, clarified the
leaf-shield charge and connected the menu lantern's handle. Only four item
presentation/drop families change; shared physical animation/effect sheets,
material banks and region art remain exact. The freshHUD0 comparison reproduces
the earlier650,168-byte ROM exactly.

**Motion rejection before qualification:** the first dynamic HUD repainted too
much on each gold-glint tick. Paired actual mGBA samples showed44 missed
updates in180 idle frames and36 in144 walking frames, versus zero in the
matching baseline samples. The attractive stills did not qualify that build.
Static instrument pixels are being cached and dynamic updates reduced before
repeating the paired samples. This pilot is private and will not be released.

**Optimized native qualification before source freeze:** static instrument
pixels now have a small cached base. Gold glints restore only two top
scanlines; button badges, heart cells and counters update independently. The
minimap retains packed4bpp pixels and patches only its top rim and current
3×3 face during animation. Full rebuilds occur for changed room/exploration
state or instrument capacity/equipment, rather than every glint.

The optimized pilot passes290/290 actual mGBA checks. Its paired180-frame idle
and144-frame walking samples have zero missed logic updates, matching the
baseline. An additional paired real-action measurement passes29/29 for each
build:192 game updates per192 video frames in Drain, forest, blight and cave
with sword, shield and cape inputs. These are representative controlled
samples, not a worst-case frame-rate guarantee.

The native review covers all equipment/material variants, zero/byte-maximum
ammunition, five-digit gilt, ten hearts with half/empty states, ordinary fog,
current-room-only blinking, button-press isolation and release afterglow,
menu/map/zoom restoration, named/unnamed dialogue and frog-market returns.
The larger map pauses during dialogue; mystery interiors now mark their
actual parent forest room. Final frozen-source captures and independent
packed/source/budget checks will be linked in the publication.

**Remaining tradeoffs:** the map's room field receives20px of space while its
dedicated frame makes the complete instrument24px rather than the former16px.
The slightly wider corner instrument was retained for readable3×3 room faces
and separated gold trim. Equipment pods reach20px only at the upper right.
Ground drops stay at most14px; existing item material banks deliberately keep
blightseed highlights wine/magenta. Menu/dialogue skins and their bindings
remain independently selectable.

**Final frozen-source qualification:** source
`4747b6788f18fe32da7d3304f34ce94c22468d5b` builds the652,024-byte production
ROM, SHA256 `1bd913bc5bf1ad81e9c1dcc7e07ebc38eac855d390a5bb613257f8fbfe128e59`.
The independent audit passes1,090/1,090, binding267 current/committed build
inputs to the frozen ROM. All65 registered item frames (62 effective redraws)
are native and correctly packed. The remaining32 sprite sheets,246 protected
scalar payloads, title/font/menu materials and all three region tilesets,
palettes and animation payloads retain their source paintings. The fresh
HUD0 build is byte-identical to the prior forest-room-cohesion ROM; ordinary
make emits the exact new HUD1 build.

A fresh actual mGBA capture from that committed ROM passes290/290; its retained
baseline passes210/210. Real idle/walking and paired four-background action
samples show no extra missed updates. EWRAM use is253,152/262,144 bytes; the
minimap remains within OBJ tiles1008–1023. The [HUD gallery](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/hud-gilt/README.md)
contains raw native frames, exact animation samples, button feedback and
separate source catalogs. The [playable build](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/downloads/hud-gilt-4747b67/README.md)
is the production handoff. Review fixtures and the finite scope of the
performance samples remain explicit in the reports.

## Performance without visual or gameplay reductions — 2026-11-04

**Status: diagnosed; exact-work optimizations under qualification.** The user
reports substantial slowdowns with live enemies. The performance survey keeps
natural rosters and active AI; explicit larger synthetic swarms are separate.
The delivered HUD build is retained as the baseline. Several ordinary dark
forest rooms run at90 updates per180 video frames even with6–8 enemies.

Development-only timer2/3 measurements identify repeated full-room censer
counts, repeated glitter material/actor selection, software divisions in
animation scheduling and terrain-depth/visibility work. The work replaces
repeated calculations with invalidated caches, packed equivalent pixel
queries, exact offscreen render rejection and fast-memory hot code. It does
not lower enemy populations, AI frequency, glitter, animation rate, artwork
quality or collision precision. The native image rules and materials remain
unchanged. Button numerals are drawn through identical packed masks.

Every changed algorithm receives differential tests, followed by production
mGBA workloads, native render comparisons, item/gate/quest/save/HUD checks and
a separate instrumented cycle diagnosis. The initial optimized build restores
all75 sampled natural rooms to full sampled cadence; additional crowd spikes
remain under investigation before final qualification. These are measured
samples, not an unlimited-enemy or universal frame-rate guarantee. Detailed
records and the final tested limits will accompany the playable release.

**Functional candidate qualification:** all75 sampled natural forest rooms
run at full sampled cadence. All30 additional no-offense throughput fixtures
also reach180 updates per180 video frames, retaining4–24 actual enemies.
Matched dark-room warmup verifies the former half-speed case remains full
speed after120 settling frames. The broader146-context run retains a few
isolated entry/equipment/combat-boundary repeats, explicitly reported rather
than suppressed. Cold menus also avoid1,200 divisions per redraw.

All24 matched native forest views and45 menu/preference views are pixel-
identical to baseline. The full gameplay/source qualification passes900/900
checks before freezing. Original art, enemy behavior, collision/attacks,
item use, quests, saves, maze generation and frame meanings remain intact;
only explicitly invalidated caches and equivalent rendering work change.
The [technical notes](../performance/README.md) and
[measured review](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/performance-review/README.md) contain methods and
limits. Final committed-source evidence is regenerated before delivery.

**Final production qualification:** committed source `c09e2909` builds the
655,332-byte uninstrumented ROM, SHA256
`59f1e54cbbbac7e8f31b4e0c4623db72fe1f2a2190c7ceee5cc6fd559c6be898`.
Fresh actual mGBA runs restore all75 sampled natural rooms and all30 sustained
4–24-enemy fixtures to full sampled cadence, without removing enemies.
The146-context corpus improves24,033/25,920 to25,907/25,920 updates; its13
remaining boundary/combat observations are preserved in the report.

Independent qualification passes900/900. All24 native forest comparisons
and45 menu/style/color comparisons remain pixel-identical. Every authored
art file, palette and packed native asset remains exact. The
[measured diagnosis and playable build](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/performance-review/README.md)
include plots, original frame traces and real recordings. This pass changes
engine efficiency; it adopts no new art style or visual reference.

## Quieter glitter and source-led enemy lab — 2026-11-04

**Adopted brief:** halve the visible ambient glitter and its blink frequency.
Preserve surface anchors, drawings, material colors and the performance caches.
Select alternating sites from the former24-site candidate window, retaining
at most12. The complete pulse cycle grows64→128 frames. When that window has
an odd number of eligible sites, its unpaired retained point uses a quarter
duty cycle, keeping the time-averaged reduction exactly50% even in a room with
one eligible sparkle. Decorative HUD/minimap trim advances8→16 frames; the
current-room marker, button feedback, combat flashes and lanterns retain their
functional timings. Native and actual-C density checks accompany this change.

**Experimental, not selected:** start new combat work from the original
Zelda Fan Game handoff. Its curated list contains71 enemy/form picks, rather
than treating213 raw extracted forms as independent spawnable enemies.
The first native16×16 experiments are Gilt Leech (Rope's straight charge),
Root Maw (red Leever's announced burrow cycle) and Reliquary Snout
(Helmasaur's directional armor). Existing palette banks and a single hardware
sprite per body preserve the shared art vocabulary and constrained budget.

The [source audit](../enemy-prototypes/SOURCE_AUDIT.md) distinguishes health,
collision-matrix rows, missing original tools and multipart dependencies.
The [proposal report](../enemy-prototypes/PROPOSALS.md) records exact prototype
timings, accepted damage, required implementation hooks and thirteen additional
families for review. Native art and attacks remain provisional. The default
build keeps the five selected appearances and broken purple Heart; an optional
`BART_ENEMY_LAB=1` build supplies the experiments without modifying ordinary
procgen or run saves. Actual emulator validation and final downloadable builds
are recorded with the review after qualification.

**Final qualification:** source `ef63b92e` produces the655,444-byte normal ROM
(SHA256 `cc57a1f790740ebcd6fc487e126cb970c41f79bc780e4f6bdd9530fc0d7e0d46`)
and the670,452-byte optional lab ROM
(SHA256 `ecc4c5effe2b1e872e9520387585ab0687ed8f3b634011b2a0076d226967d653`).
Fresh actual mGBA glitter checks pass187/187, paired density/cadence27/27,
and enemy mechanics110/110. The host density test passes656 cases, including
192 odd-count views. Decoded assets and lab save isolation pass300/300.
The byte-identical normal candidate retains HUD290/290, forest80/80, save6/6
and30 sustained enemy-load samples at5,400/5,400 updates. All existing native
terrain, sprite payloads and palettes stay exact in both builds.
The [gallery and playable handoff](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/enemy-prototype-review/README.md)
separates original pose studies, real gameplay capture, disclosed fixtures
and unimplemented later proposals. New enemy art remains provisional.

## Original music, production enemies and memory cabinet — 2026-11-05

**Authority:** the user asks for a normal ROM with the three newest enemies,
the original music on `forest-art`, and a retro sewer cabinet cataloging items
and enemies the player has encountered. Their approval promotes the three
mechanic studies; it does not replace the selected old bestiary or Heart.

**Adopted local art:** a32×64 hardware canvas carries a27×44 wine-wood/brass
arcade cabinet with a teal CRT, joystick, buttons, PLAY marquee and contact
shadow. Its two poses differ in nine screen pixels. Existing FX inks supply
all colors. It stands on the original north bank at tile24,6; only the authored
object list and its foot collision change. No floor, wall, bridge, ladder,
market, wizard, Bloom, existing item or glitter painting is redrawn.
[Cabinet construction](../arcade-journal/CABINET_ART.md) distinguishes native
source inspection from the upcoming actual mGBA captures.

**Adopted interaction:** the cabinet's journal has24 item entries and9 enemy
entries, discovered by visible world bodies, visible shop stock or acquisition.
Unknown entries show??? without names, previews or stats. L/R selects tabs,
D-pad browses, A opens notes, B goes back/leaves and Start leaves. The existing
menu/dialogue frame and independent palette settings apply. A separate
checksummed dual-slot profile preserves discoveries across runs without
changing v1/v2 run serialization or the appearance record. The
[UI contract](../arcade-journal/UI.md) and [data contract](../arcade-journal/DATA.md)
record exact scope and restore rules.

**Integration:** production enemies retain their source poses and actual
combat timing. New16px bodies stream four tiles per actor into recycled slots,
with bounded VBlank transfers. Snout admission leaves a flanking cross; Maw
gets a finite safe-warning fallback for mandatory encounters. These explicit
production adaptations are recorded in
[the enemy integration note](../enemy-prototypes/PRODUCTION.md).

**Music source:** the fetched remote `forest-art` tip is
`cad41afcc9041b0a346fe052aba54f2caa19043a`, later than the stale local branch.
Its original native recordings provide Undertow Circuit, Verdant Afterimage,
Heart of Chrome, Dawn Overture and Aurora Unbound for the current scenes.
The [music note](../arcade-journal/MUSIC.md) and audio manifest bind original
source hashes and conversion; score-source availability is stated explicitly.
This is original game music, not a new visual reference or composition.

**Qualification in progress:** initial actual mGBA views show the cabinet,
working index/full notes, concealed unknowns and restored sewer. A25-room
pilot includes all three new enemies with exact streamed native frames and
full sampled cadence. Final source, ROM, music loops, gameplay/profile checks
and capture provenance are recorded after the remaining integration hooks
are frozen.

**Pre-freeze corrections:** native playback exposed pre-existing zero-period
menu/text/item tones that held indefinitely. Only held tones now stop at their
declared effect timeout; naturally decaying effects keep their tails. Actual
source/loop waveform and real sword-to-Grail tests qualify music separately
from visual evidence. A code review also found that movement overwrote the
Maw fallback anchor kept in velocity fields. Its anchor now uses four dedicated
actor bytes; native second-cycle motion, real sword recoil and fallback tests
confirm it survives. An exact rational route stepper removes repeated software
divisions while preserving91,184,129 sampled coordinates across1,050,625
differential vectors. No AI schedule, sampling path or source pose is reduced.

**Final production qualification:** committed game source
`1527dd84c92f47bf5f498cbff35cdd179cad48af` clean-builds the9,538,580-byte
normal ROM, SHA256
`341b7926b9a5f79ad35a789adf4b5c321fd3b5b149e94d648b50025740c6be98`.
Fresh actual mGBA qualification passes157 journal/gameplay/profile checks,
662 UI checks across33 entries and9 appearance combinations,75 production
combat/memory checks and69 original-audio checks including all five full
loops. The original36 sprite sheets, three terrain packs, authored room
paintings, title/font/UI payloads and the approved three new sprite strips
remain exact (296 asset checks); only the cabinet painting is added.

All75 sampled natural forest rooms retain13,500/13,500 updates. Thirty
sustained4–24-enemy baseline workloads retain5,400/5,400. The broader natural
survey retains three one-frame Drain startup observations, and a separate
24-Maw synchronized emergence retains one boundary repeat (299/300); neither
is hidden by claiming a universal frame-rate guarantee. Strict mixed-nine-
family, second-burrow anchor, required-trial and streaming reuse tests pass.
Peak mixed world allocation is608 tiles below the876-tile reserved HUD
boundary. EWRAM retains7,536 free bytes and the linker preserves its4KB
minimum system-stack guard.

## 2026-11-11 — additive restoration and The Curdled Cream

The user requested the original-game handoff's missing vocabulary alongside
the current game, plus a second procedurally generated area. The preservation
rule supersedes earlier redesign requests: existing sprites are protected.
The original Forest's three trials, Heart ending, original music and compact
glitter settings remain the baseline. The explicit exception replaces the
player's timed planted bomb with a charged throw and impact explosion.

New native terrain and actors share the existing silhouette, contrast and
material rules. Cream walking ground stays warm and quiet; horizontal cliff
bands communicate height; handholds, drop lips and caves match directed
travel. Purple contamination is concentrated in seams and enemies rather
than washing out the walking surface. Door arrows and signs distinguish the
mountain ascent from the restoration annex in the Drain. Added equipment,
status effects and enemies receive new indexed sheets; existing sheets are
not repainted. The expanded discovery index keeps unknown content hidden.

Implementation and verification records live in
[the restoration audit](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/docs/handoff-restoration/AUDIT.md),
[the new-area graph notes](../curdled-cream/GRAPH.md), and the accompanying
item/enemy/event notes. Record final emulator evidence and preservation
checks there before marking this integration complete.

The [actual game review and downloads](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/arcade-journal-review/README.md)
separate earned discoveries from full-catalogue profile fixtures and source
cabinet inspection. Every native image/raw WAV, state trace, source input
hash, exact test tool and frozen build bundle is retained in the evidence
archive. The original art/glitter direction and current menu choices remain
in force; the three enemy additions, local cabinet and journal are adopted.

## 2026-11-11 — Additive traversal-court material cues

The handoff restoration adds17 native16px terrain stamps and10 native32px
cart/parachute frames in `art/handoff_mobility.py`. Existing art and palettes
remain protected. Brass paired rails and round stops identify the cart route;
wide horizontal cliff bands and a high-contrast downward arrow identify the
parachute launch. The ivory silk canopy has a clear hanging silhouette.
Slatted bridge gaps reveal the lower corridor, while real elevation/collision
and end ramps distinguish travel above and below. Red fusion physically
repairs an optional bridge instead of displaying a reward-only message.

This applies the current art bible's native-size, upper-left light, deliberate
clusters and interaction hierarchy. The source atlas was inspected separately
from host state tests; neither is represented as a native emulator capture.
See [mobility notes](../handoff-restoration/MOBILITY.md) for controls,
1,511 actual-C logic checks and remaining ROM-review obligations.

## 2026-11-11 — Additive handoff bestiary and registered peak support

The user's feature-restoration request protects every approved existing
painting. The added curated roster therefore receives separate original
native16×16/32×32 sheets rather than replacing Coin Toad, Quill Moth, Trumpet
Bellflower, Pear Bladder, Moth Confessor, the three newer forest creatures or
the broken Heart. Existing RGB555 blight and gold banks provide the inks;
no earlier palette is recolored. Hinged jaws, jointed hop legs, propellers,
weapon preparation and directional armor carry mechanics before ornament.
Removed coats and frozen boss phases have their own complete pose strips.

The summit creature's separate32×64 art registers its plated head, mouth,
back core and folded support surface with actual contact. Raised support is
resolved before gravity and sword geometry; AI cannot lift Bloom after a hit
box was captured. Grounded foot motion, a full18-frame sword swing and a
jump from/onto the exposed back share that physical plane. This extends the
existing foot-anchor/blade-contact rule, without changing Bloom's paintings.
[Enemy notes](../handoff-restoration/ENEMIES.md) distinguish source atlases,
123,899 native-asset checks, host-state tests and actual mGBA captures. Source
studies are never presented as emulator footage. Integration4 native enemy
checks, high-load samples and fast-input Satchel checks are recorded there;
the later jump-takeoff adjustment awaits its next frozen native review.

## 2026-11-11 — Native integration corrections

Native room review replaced rectangular brown approach paths with scuffed
curd on the same pale substrate. The entry has a downward return arch and a
reserved landing. The Four Sword copies share the selected step-and-cut
body/blade phase. Exact collision/art checks cover the new two-pixel shapes.
The peak's exposed back is a real raised support surface resolved before
weapon collision; its closed pose removes the apparent open core afterward.

The Satchel and atlas preserve the selected kit. Native review corrected
graphics-bank restoration and queued brief input during redraw. The cabinet
displays139 playable item entries and84 enemy entries;146 raw saved item IDs
remain stable, including hidden helpers. Twenty hearts and an exactHP
overflow panel fit the existing20px HUD height. New Light Arrows reuse the
original cardinal arrow paintings without replacing any old pixels.

**Published qualification:** source `0b9344d781e65e304d245bd9ae4aecdbc7056837`,
ROM SHA256 `b348cf4d628aee1abb9b71d8885a9f04094332c5252490ff2dd8f8e7cd0bf1b8`,
passes 267 native enemy/physics/render checks and 27 Satchel/atlas checks.
All 2,540 new handoff painter frames decode exactly from the released ROM.
Seventy-two native mounted sword frames retain stable z=16/zvel=0 and matching
blade contact. An actual Cape jump launches from 16.5, peaks at 33.5 and lands
onto 16; walking off returns to ordinary ground. This resolves the earlier
pending jump-start entry. Six new-roster workload samples retain 3,600/3,600
updates, including complete multipart chains in all three tested backgrounds;
peak observed world OBJ 744/876 and OAM 58/128. Unedited native frames, exact
source/frame traces and disclosed fixtures remain distinct from source atlases
in the [enemy qualification notes](../handoff-restoration/ENEMIES.md).

## Drain arch activation, recorded 2026-11-11

**Status:** adopted local interaction correction after the user's report that
the Curdled Cream door did not work. Door pixels and the Drain layout remain
unchanged. The drawn arch ends at world y110, but the earlier A-only trigger
was centered twenty pixels below it. Walking into the picture left the trigger.
Both new arches now share their picture's anchor, accept A throughout the
visible arch and approach, and enter on a northward walk across the sill. Return
positions remain below the sill, preventing immediate re-entry. Optional lock
messages are latched until the upward input is released.

The previous endpoint-positioning test missed this normal walking behavior.
`tools/sewer_entrance_review.py` now walks from the real Drain spawn using
D-pad, A and shield inputs; it does not assign position, state or camera.
The new ROM also passes the earned Cream route and original boundary controls.
See [the door repair and native evidence](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/curdled-cream-review/door-fix/README.md).

## 2026-11-11 — Regional handoff deployment and Cream wall ladder

**Status:** adopted user-directed integration. The user requests moving the
Challenge Annex's features into the real Forest and Cream, and replacing the
Cream Drain door with another ladder matching the Forest ladder. The invented
Annex selection hub is removed from normal access; its internal scene IDs
remain for saved-data compatibility and generated interiors.

The complete selected Forest ladder composition is copied onto the Drain wall
at x312. Its original arrow, palette and lighting are preserved. Market,
wizard, cabinet, storage and bridge are not relocated. A physical cot and
trophy append two Cream-folk atlas frames; the bedside reward chest reuses
the existing brass chest picture, retaining every earlier
frame and sheet identifier. New field entrances use the existing regional
thresholds, with a compact hatch for constrained pockets. Maps display their
actual placed coordinates. Mobility stamps reuse the new handoff art in
previously unpainted resident Forest slots; old visible mappings are protected.

Placement and rendering are qualified separately. Native testing caught
decorative floor overlays rejecting crossing stamps despite a valid planned
rectangle; this is treated as an integration defect, not as successful content
coverage. Native room/doorway/service captures, footprint sweeps, art-prefix
comparison and complete real-input quest/chain evidence are recorded in the
[regional integration notes](../regional-integration/ACCEPTANCE.md), with
exact build identities and disclosed navigation fixtures. Historical arch
captures above remain evidence of their own older builds.

## 2026-11-12 — Traversal arrival safety

**Status:** adopted local geometry correction from native testing. The new
regional minecart chamber keeps a dry southern bank below the railway, so its
standard arrival, respawn and return never sit over water. The rail still
crosses visible water; the existing tile paintings are unchanged. Review must
include a normal loadout without Flippers, positive player health and the
actual return walk. An all-equipment fixture had masked the earlier unsafe
arrival, so it cannot qualify this boundary. The independent regional arrival
survey and the corrected controller review retain their separate scopes in
the final regional qualification.

## 2026-11-12 — Five Cream material and depth studies

**Status:** exploratory, not adopted. The user finds the Cream flat, boring
and lacking detail, and requests five brand-new art directions with readable
climbing walls, ledges and interactables. `BART_CREAM=0` retains the production
art. Five optional complete indexed environment packs explore Curdstone Karst,
Brine Basilica, Moldglass Crags, Gilt Quarry and Black Rind Terraces.

The studies spend detail on shelf volume, undercuts, material-specific planes,
recesses and useful contact points. Floors stay quieter. Every style distinguishes
regular bright climbing grips from irregular permanent cliff structure, blocked
rims from open drop notches, and temporary barriers from the surrounding mass.
All three corruption stages retain legible ground while purple light exposes
rot in the walls. No new shared palette or enemy/Bloom style is selected.

Source families are `art/cream_style_*.py`, dispatched by `cream_studies.py`.
The Cream-only return portal adapts each native cave in the existing iron OBJ
bank, retaining steps/down arrow. Other sprite frames and regions are protected.
Source inspection caught that paired32px masters would be broken by the old
sparse-variant room selector; study builds pair those halves without changing
their identical physical collision. The solid upper rim supplies its own depth
because that is the tile the live generator actually draws over cliff tops.

See [scope and critique](../curdled-cream/ART_STUDIES.md). Native palette/budget,
non-Cream preservation, matched whole-room captures and live climb review are
required before presenting the five as implemented alternatives. Source sheets
remain explicitly labelled as source art; registered camera mosaics remain
separate from ordinary live240×160 frames.

**Final native review:** source4966dab4, all five study ROMs use10 area palette
banks and375–408 background subtiles. The independent audit passes5983 checks;
the matched capture suite passes366 across the control and five studies.
Three real climbs per style preserve route/timing/positive health. Default0
is exactly the published production ROM. Native review corrected misleading
ward keyholes, transparent floor-plate corners, unlit lamp states and Rind floor
wallpaper. Remaining visible repetition/busy deep Moldglass detail is recorded
as a critique, not hidden by a fidelity statistic. See the
[final gallery](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/cream-art-review/README.md) for the five unselected
options and explicit source/registered-renderer/live-footage distinctions.

## 2026-11-12 — Fractured Rind synthesis and truthful drop shade

**Status:** review synthesis6, default0 and studies1–5 retained. The user
selects study2's contrast/arch concept, study3/5's wall texture, and especially
study5's colors, while rejecting small repetitive vein/wall stamps. Preserve
Rind's exact eight RGB555 banks and quiet floor; draw unequal native64×32,
96×32,64×48 and32×32 rock compositions with wide strata, dark recesses,
branching fractures and structural chips. Corruption widens existing damage
and illuminates attached fissures rather than washing the floor purple.
One scarce closed blind arch contrasts with actual dark, usable cave mouths.

The runtime measures eligible solid cliff patches after routes/features exist
and fits whole compositions. It preserves all physical terrain contracts.
Raised irregular rims differ from low open directed-drop sills and endcaps.
Cliff-foot shading is separate from dry-floor landing shade, whose anchor
comes from the actual incoming edge's gameplay arrival calculation.

New viewed reference: the pinned public Minish Cap tracker map composite
documented in [CRENEL_REFERENCE.md](../curdled-cream/CRENEL_REFERENCE.md).
Observed plane/rim hierarchy guides original drawings; imported Nintendo
pixels are not game assets. Per-drop destination shade is the user's requested
enhancement, not a feature claimed from the still image. Native source atlases,
registered frozen room mosaics and ordinary advancing gameplay must retain
separate labels and exact build provenance in the final review.

Native room review found that largest-first placement repeated the same96px
rib, and that simply leaving larger gaps exposed16px filler wallpaper.
The final composition uses seeded staggered anchors, varied master choices,
self-adjacency exclusion and a native128×48 low-contrast rock backing with
long unequal strata. Quiet space remains composed material. The original
small centered filler polygons are removed only in synthesis6. Boundary
refresh visits actual rim/base profiles and drop footprints, avoiding full
room scans; no new work is added to the active frame loop.

**Final review:** source9747a925, Cream861/1024 BG subtiles and10/12 banks;
5221 independent native/geometry checks pass, including3200 closed/open room
builds over64 seeds. Matched ordinary climbing and local/one-row/four-row
drops confirm positive health and truthful destination shade. The one-row
sample adds6 room-loading VBlanks while retaining its46 simulation ticks;
climb timing is unchanged. Default0 reproduces production exactly. The
[gallery](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/cream-depth-review/README.md) preserves actual live clips,
registered room surveys, source drawings and finite-evidence limits. This
remains a review synthesis, not a new global palette or production selection.

## 2026-11-12 — Five Cream polish layers, ladders and blue falls

**Status:** five optional refinements7–11, not a new default. The user asks
for cleaner wall detail, complete silhouettes, more ledge-like projecting drop
edges, shadows connected to the wall, many better integrated ladder options,
and brighter blue waterfalls of one to three tiles in width. Five refinements
explore Pearlstone Folds, Faulted Chalk, Ribbed Karst, Weathered Curdstone and
Velvet Travertine, retaining the selected Rind floor/cliff banks. Fifteen native
ladder concepts supply an explicit comparison sheet; five selected examples
appear in the five playable studies. Four-frame blue water sheets share their
complete exact animations where identical, preserving their native pixels.

Source inspection identified opaque panel rectangles erasing the backing,
features placed after wall composition, and two copies of a16px ladder drawing
producing four rails. The new renderer composes genuine native silhouette
masks with the real backing on BG ground in reserved character slots, leaving
actors' existing draw order intact. Complete panel admission checks its actual
room footprint and the finite character budget. Final composition follows all
regional furniture/mechanisms. Native32px ladders use different paired halves
with floor-colored foot joins. Actual source-drop solid faces gain a projecting
underside, while destination-floor shade continues from the physical wall to
the true arrival. Water occupies measured unused solid cliff; it never paints
over a climb, door, route or event or changes dry-floor physics.

The existing viewed Mount Crenel note and tutorial application rules guide this
pass; no new commercial screenshot research or imported game pixels are claimed.
Native source sheets, independent ROM/geometry checks, frozen renderer surveys
and ordinary live movement/water clips must retain separate labels and pinned
provenance. Earlier0–6 profiles and all non-Cream artwork are protected. Final
budgets, visual corrections and evidence belong in the polish review gallery.

**Final evidence:** game/art source687e6c0e; five builds use852/879/866/894/892
static BG characters and10 world palette banks, reserving128 characters for
whole native silhouette composition.32,796 native/geometry checks pass over
16,000 closed/open room builds. All five styles have three ordinary climbs,
short drops, exact native BG-ground mask unions and visibly animated blue
falls at all three widths. An earned four-room drop and real menu restoration
checks retain their separate scopes. Opening water views now wait for natural
camera settling, and every sampled clip frame proves on-screen water rather
than merely inspecting an offscreen VRAM animation. Shader edges receive a
small native transition; decorative mold no longer breaks floor shade, and
stepped ledge endcaps remain stable on refresh. Load-time composition uses
atomic budget admission and packed native rows; active frame timing and
physical contracts stay unchanged. Default0 and previous6 reproduce exactly.

## 2026-11-12 — Weathered Curdstone, varied physical terraces and ten maps

**Status:** selected local Cream materials implemented in profile12; the ten
map arrangements are working review alternatives, with no winning map design
selected. Final source `f4b917f7` and ROM `a2e98b9551213c53…` are qualified
below and in the new gallery. Earlier profiles retain their own evidence.

The user prefers polish **#4 Weathered Curdstone**, carved **Stone Steps,
Carved Ascent and Alternating Pins**, and waterfall **#2**. They reject long
vertical strips interrupting the horizontal rock, repeated two-story room
layouts and the text-based mountain map. The new profile keeps the selected
Weathered master silhouettes and Rind material banks, authors exact joined
horizontal backing endpoints and replaces long bright returns with short
stone planes. Carved designs6/7/8 now paint their meaningful treads, grooves,
pegs and joins through native masks, allowing continuous backing outside the
carving instead of an opaque shaft rectangle. Whitewater Ribbons retains four
native blue animation phases and complete one-, two- and three-cell widths.

`cream_topology.c` composes eight seeded local archetypes: Open Shelf, Folded
Stair, Broken Mesa, Switchback, High Grotto, Narrow Spurs, Double Ridge and
Peak Arena. Added platforms have real supported floors, height transitions,
climbing cells and optional directed local drops, rather than decorative
steps. Baseline0 and raised heights1–6 remain distinct from the routing
sentinel7. Local additions stay inside their original macrocomponent; paired
lateral routes, required item gates, incoming landings, content approaches
and the summit fighting space remain protected contracts. Content and spawn
coordinates follow their final actual platforms. The final finite audit
establishes these properties over 3,200 closed/open builds across 64 seeds.

Ten 240×160 graphical pause maps test contours, isometric relief, a real
section, exploded floors, route diagrams, room cards, engineering plans,
stained glass, focus/context and a plan/height profile. L cycles forward,
Select backward, A opens the selected room, B returns from zoom, R opens
items and Start closes. They share actual or pure-preview topology, real
markers and the current visited/Map fog policy; viewing is read-only. A slice
does not show every off-slice event, and separated layers or an envelope do
not promise a connected path. Those limits belong beside the designs rather
than being hidden by an attractive diagram.

Affected sources are `art/cream_dynamic_art.py`, the profile12 asset dispatch,
`cream_topology.*`, Cream traversal/room composition and `cream_map_*` with
the existing menu restoration hooks. The detailed
[implementation and review note](CREAM_WEATHERED_HEIGHTS.md) records scope,
controls, ten names, risks and final qualification. Existing read
tutorial applications, pinned menu observations and the viewed Mount Crenel
note remain the study sources; no fresh external research or imported game
pixels are claimed. Synthetic native source previews, registered whole-room
surveys and ordinary mGBA menu/traversal captures must retain separate labels.

**Final qualification:** [Weathered Heights gallery](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/cream-heights-review/README.md),
source `f4b917f7964941d488c4d20fce073f3f58b950bc`, ROM
`a2e98b9551213c5335e826c59642fea5c03a4998746a811d5a9d464a96e24f86`.
All 7,193 source/native checks and 3,200 generated-room builds pass, including
12,672 macro-route and 4,502 local-drop checks. Eight registered room surveys,
20 actual pause screens, live climbing, local/two/four-screen drops, all three
blue waterfall widths and a full earned three-gift/boss run pass. Map snapshots,
fog and a real-input Forest→Cream-atlas→Forest cache round trip preserve play.

Native review corrected asymmetric closed-target arrival overlaps, moved chests
occupying optional drop landings, shared BG3 setup ordering, phantom shaft
levels in height legends and pale parchment text. Actual room height summaries
are cached while loading; style/zoom changes reuse one immutable paused plan.
Charted redraws fell from 77–93 to 9–29 hardware frames, initial 17. A finite
25-room timing sample per build retained 1.000 gameplay updates per hardware
frame; room-load p95 increased from 50 to 57 frames. First Map-item reveals
of uncached unvisited rooms remain outside that redraw timing sample.

The bank holds 861 static native characters, 163 available blend characters and
ten palettes; carved climbs precede optional panels, which leave 16 slots for
later structural joins. Old production0 and Weathered10 rebuild byte for byte.
The normal workspace ROM is restored to0; the downloadable review ROM enables12.

## 2026-11-12 — Selected Contour Folio with Exploded Shelves icons

**User selection:** pause map #1 layout with #4 icons. The original concepts
share the same native icon glyphs; the visible difference is #1's single gold
event versus #4's colored event groups. The selected implementation reuses
#4's exact marker painter in #1's unchanged 28×19 overview cards. It supports
two markers and extra-content pips, retains #1's inset/height zoom and adds
the complete climb/drop/cave legend.

The standard profile12 map is fixed to the selected presentation. Review
style cycling is removed from its controls. The title identifies The Curdled
Cream. Normal builds now default to12; explicit historical profiles remain
available. No terrain, generation, collision, item or combat behavior changes.
[Actual mGBA overview and zoom](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/cream-selected-map-review/README.md)
qualify source `48a39a9a` / ROM `98d1dce7…f9842e`. All 191 focused native
checks pass, including 33 rendered icon stamps exactly matching the historical
#4 screenshot, all seven overview event kinds, two-event cards, overflow pips,
fog, normal controls and the real-input Forest cache round trip. Redraws take
9–17 hardware frames in this sample. Explicit profiles0 and10 reproduce their
old ROM hashes; normal profile12 reproduces the selected frozen ROM.

## 2026-11-12 — Pause inventory refresh and persistent graphics repair

The user reports new items missing until touring the pause pages, followed by
persistent visual debris. Native reproduction uses actual opening-draft
awards: Mole Mitts, Heart Container and Peril Beam. The old primary screen
only lists seven hard-coded tools; the later Satchel scans the full catalogue.
The Cream atlas also overwrites resident BG0 HUD/frame tiles and restores only
the dynamic cache, leaving its native pixels damaged after return.

The primary Workbench now reads the owned catalogue, uses seven-slot pages
and focuses newly received items. Core icons remain unchanged; existing 16px
legacy art is centered in the slots. Gold fusion halves and counter-only
Kinstones use their actual saved state. Independent high-bit ownership masks
and queued Select presses are corrected.

Shared graphics are now restored as complete resources: BG0 resident tiles,
actor/HUD object pixels and palettes. Paused 32px icons borrow a backed-up bank
instead of allocating from a full combat sprite heap. Satchel upload batches
start with a drained queue and use the exact source item palette. The primary
background backs up only the 600 characters it overwrites, freeing room for the
complete object restore. No game item effects or sprite artwork are redesigned.

The full item report distinguishes 139 visible arcade entries from unique
possessions: 129 have acquisition/state paths; 10 visible legacy entries have no
current award route. Seven hidden helpers and Fleet's separate effect bit are
documented in [the catalogue](../items/PLAYER_ITEM_CATALOG.md). Native
before/after evidence and final build identity accompany the repair gallery.

Completed verification: source `9080b7e1`, ROM `9b3c24cf…a5f5f`, passes all
30 focused native mGBA checks and 40 actual-C host inventory checks. The native
test naturally awards three items, verifies first-pause visibility and A/B/L
equipment, surveys 25 Cream rooms and checks exact shared-graphics restoration
through Cream, Drain and Forest. Larger inventory pagination uses disclosed
host fixtures. Generated artwork is byte-for-byte unchanged. See the
[repair gallery](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/pause-repair-review/README.md) for real before/after
frames, limits, provenance and the fixed ROM.

## 2026-11-24 — Grip Bracelet rock faces

**Adopted locally for Weathered Heights (profile12).** The user's climbing
request adds a rock surface with a distinct traversal verb beside the
mountain's existing ladders, caves, drops and multi-tier rooms. Climbable walls
show exposed curdstone shelves on continuous darker beds. Staggered upper-left
lips and short undercuts place the holds in the stone face and keep Bloom
readable against it. A coherent crest and shaded toe make the traversable band
read as one face. The existing Cream material banks carry the region's three
elevations.

`art/cream_wall_faces.py` paints three indexed 64×16 bands cut into 36 fully
solid metatiles across the three palettes. The region compositor retains their
rock pixels and shades supported floor at the cliff foot. Native source review
checked the continuous joins and hold contrast at 1× and nearest-neighbour 3×.
Shared subtiles keep the cost to 28 additional static characters, leaving
135 dynamic characters for the room compositor. The middle band repeats on
particularly tall faces.

Native 240×160 mGBA captures at seed `0xB4A7` show Bloom against the exposed
holds, the crest and shaded toe, and the nearby supported shelves. The runtime
review passed all 75 checks, including the required ascent on the summit route
and the summit victory. Its optional wall probe temporarily masked Bracelet
ownership and positioned an existing enemy, then restored its snapshot. Real
input drove the wall movement, sword attack and fall recovery. A second run at
seed `1432` passed all 30 checks through a four-room descent. Both runs used
`tools/cream_runtime_review.py` with ROM SHA-256
`acdd10427411f9394d682d60c24ca3318bddcc34d2f1473d8e383b0ef275f06c`.

## 2026-11-24 — Trading card illustrations and portraits

**Adopted for the card collection and trader interface.** The user's trading
request establishes a field card with a consistent silhouette and four rarity
colors. A green, cyan-blue, indigo-blue, or gold rim identifies the rarity.
The 8×8 glyph shares its card outline and pale mark across all four variants.
The album images repeat the rim color on clipped paper corners. Nearby
traders show an animated thought cloud with that same card glyph.

The trade screen pairs a 48×64 Bloom portrait on the left with a 48×64 trader
portrait on the right. Both face the wanted card and selectable offer in the
center. The binder presents the collection and opens larger card art on
inspection. The panels use native tile maps with the selected game UI skin.
The four trader portraits carry their world identities through the Peddler's
eyes and apron, the Moss Archivist's ledger, the Brook Locksmith's key, and
the Rind Collector's curdstone specimen.

The original BARTGAME art in `reboot_actors.py`, `sewer_concepts_npcs.py`,
`hud_gilt_items.py`, `forest_trees_terrain.py`, `enemy_studies_small.py`,
`enemy_studies_heavy.py`, `enemy_heart.py`, `cream_actors.py`, and
`handoff_items.py` supplied the subjects' silhouette and material cues.
`art/trading_card_assets.py` and
`art/trading_card_portraits.py` author the new images in indexed RGB555 banks.
Sixteen 48×48 vignettes and their 24×24 native thumbnails share per-subject
banks. The smaller paths are rasterized at their final size. The field bubble
uses the existing FX bank, while the card glyph uses the portrait slot when
no dialogue needs that slot. `tools/build_assets.py` packs the illustrations
and portraits as 4bpp tiles alongside the existing art.

The source review checked every full illustration, thumbnail, portrait, and
ground rarity at native size. The small card needs its saturated rim to carry
the rarity against field terrain. The 1× atlas was a source assembly.

Actual mGBA frames show the Peddler's animated thought bubble, all four trades,
and one illustrated inspection at each rarity. The trade frames show both
portraits facing toward the offer. `tools/trading_cards_native.py` passed
65 checks on seed `0xB4A7` using disclosed navigation and roll fixtures.
The reviewed ROM SHA-256 is
`53f58dbff612c4e1a49c9391e7deb915962aac238cdf4a25268158e4776a3773`.

## 2026-11-24 — Step-and-cut contact and timing

**Adopted for ordinary sword swings.** The combat request calls for Bloom's
visible reach to agree with the damage in each facing. The selected
Step-and-cut drawings retain their roots, grip and sweep. `art/sword_studies.py`
retimes the existing poses to 15 updates. `tools/build_assets.py` derives
the contact rows from the steel and short sweep, with a one-pixel margin.
Enemy body volumes exclude wing and equipment extremes. The Confessor's
attack traces the blade past the hilt.

The original handoff and the Minish Cap, Oracle and Link's Awakening routines
establish the shared body, weapon and contact clock. The native GBA probe
matches the authored weapon pixels to hardware sprites and observed damage
for each facing. The margin gives grazing strikes a pixel of tolerance while
keeping the corners beyond the sweep safe. [Reference sources and native probe methods](../COMBAT_MECHANICS.md)

## 2026-11-24 — Drain trophy cabinet

**Adopted for the Drain trophy case.** The user's trophy case overhaul calls
for a readable collection view and closer inspection that belong to the hub.
The browser sets five label rows beside a glazed exhibit with an object on a
brass shelf. Inspection keeps a narrow exhibit on the left and gives the
description the wider right panel. Both views keep category tabs above the
content and controls below. Selected tabs and rows use wine-colored insets
and restrained brass glints against the oxidized teal cabinet.

`art/trophy_case_art.py` adapts the native brass, teal and wine materials of
`art/reboot_core.py` and `art/reboot_ui.py` to this cabinet. The hardware
backdrops retain open label surfaces and put glass reflections at the edges
of the exhibit. Hidden records show an unlit brass lock on the same shelf.
The panels, locks and selection overlays occupy 167 shared 8×8 GBA tiles in
one RGB555 bank. `tools/build_assets.py` packs their native maps. A source
assembly checked the full composition, a 32-pixel exhibit and sample text
at 240×160. `art/arcade_cabinet.py` changes the in-world marquee to CASE in
both original frames. A pixel comparison confines the edit to that 15×5 mark.

Actual mGBA frames show the new marquee, sealed and earned milestones, found
items, creature notes and a traded card with zero copies held. The native
case probe passed 59 interaction and persistence checks. The release source
and ROM digest appear with the [native gallery](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/trophy-case/README.md).

## 2026-11-30 — Clear menu focus

The user's readability feedback centers on finding the highlighted option at
handheld size. The title now places its selected command on a full brass row
with a dark pointer. The selectable menu themes share quiet passive panels
and filled selection frames with a pale rim, while their corners and color
recipes remain independent. The Pack labels the active tab, and its tool
assignments and the HUD's matching A/B/L badges use stronger lettering.
Shop and regional rows add a stationary pointer. The Trophy Case has a pale
tab underline and a short selection bar alongside the active list row.
The Pack sets the selected sprite on a brass plinth in a verdigris display
with its name, use, and any held count. Options shows the Peddler's portrait
and dialogue bubble so the frame and ink change have an immediate example.
Opening gifts show three lines for the selected item's description and set
the button legend in a full-height footer.

`art/ui_studies.py` authors the interface at native 8×8 tile scale. One new
shared focus-fill tile serves the title settings, Pack, Satchel, shop, card
collection and regional panels within the existing palette allocation. The
native title bitmap, world view and dialogue portraits continue to provide
the setting. The task uses direct user feedback and the existing interface
vocabulary as its sources.

Native 240×160 frames from mGBA 0.10.5 covered title command focus, each of
the three frame and ink choices, Pack equipment and Key Items, the Satchel,
card collection, merchant focus, and the A/B/L HUD badges during input.
The interaction check used gamepad input to equip a tool, open and leave
the collection and Satchel, and move the merchant selection before leaving
the shop. The review ROM had SHA-256
`5cd7ea9a62a1c0142936b00bc54e9ae1bf4cc1edb8fa1e92304cb30fcb86509d`.

## 2026-11-30 — Field sprite readability

**Adopted in the release build.** The user reported stray-looking pixels,
hard-to-read animation and foreground colors that blended into the rooms.
Bloom keeps the red flower, root feet and leaf hands. Larger joined petal
planes, a brighter face and stronger leaf colors establish his direction in
idle and movement. The crest stays consistent in the selected Step-and-cut
poses and on the Cream wall. A connected curled silhouette replaces the
speckled roll. His grips, feet, sword origins and active timings retain
their anchors. The north-facing contact mask follows the updated outline
where one steel pixel passes behind the flower.

`art/reboot_bloom.py` owns the head and RGB555 OBJ bank. `reboot_actors.py`,
`sword_studies.py` and `cream_actors.py` share it. `hud_gilt_items.py` gives
the compact Blightseed, lamp, cloak, gilt, bow and arrow supplies stronger
material planes. The arrow bundles share a physical binding. The existing
large equipment illustrations and ground glitter keep their separate roles.

Production enemy profile12 uses native poses by `art/enemy_studies_clear.py`
and a stronger dedicated small-enemy bank. Coin Toad, Quill Moth, Pear
Bladder, Trumpet Bellflower, Moth Confessor and the Broken Heart keep their
recognizable forms and attack anchors. Broader color planes identify the
leaping body, open mouth, folded wings and the Heart's purple lobes. The
Heart's split stays transparent and the Confessor's hand stays on the blade.
Profiles0–11 retain their earlier enemy drawings. The two Drain keepers
already read through their bright eyes, cowl and staff on the native field
and keep those selected designs.

Source checks covered 101 base Bloom frames, all 32 selected sword-body
frames, four climb frames and ten compact tool and pickup frames, with a
connected foreground in each. The enemy audit checked 64 frame IDs and the
unchanged movement and weapon contracts. The actual mGBA comparison used
seed `0xB4A7` and captured the Drain, 25 Forest rooms and three generated
mystery styles on both builds. The Forest layouts reflect each build's
world generation. A separate position fixture captured 14 Bloom frames on
each build, including idle, walking and sword across all four directions.
Real keys drove those movements and the roll, and all six redesigned enemy
families were seen in the emulator. The compared ROM hashes were
`e7dcc0fa3571a4703cfb10e36f09032fae1c4cad42586100ffcc6f59e824a9fc` and
`9f609b26c31c91bfbe82f68749e93a3f782d992ed16d6123bd0051dc152caa49`.
The integrated combat review with the revised enemy pacing fixture passed
71 checks on ROM SHA-256
`fbf49b8996afc49f4cbc62865944eea2468a4fce03b592c68f05ca1dc22043a0`.

## 2026-11-30 — Regional entrance wayfinding

The entrance routes can extend beyond the camera while nearby terrain appears
to offer a different direction. For 150 active field updates after arrival,
small arrows show the approaches to open Forest paths and unclaimed trial
mouths, or Cream shelf paths, climbs, drops and caves. A mark follows the
camera edge toward an offscreen approach. The Cream marks refresh when
Bloom reaches another terrace. Dialogue and menus pause the cue window.

`src/game.c` reuses the native eight-pixel arrow glyphs in the resident
`SHEET_UIMARKS` sprite sheet and its existing HUD palette.
The ordinary mGBA walk from the Drain showed two Forest exits and the west
Cream approach in seed `0xB4A7`. After the cue window expired, the original
unmarked view returned. The brief marks reveal entrances without tracing
the route between rooms.

## 2026-11-30 — Regional field palettes

The release gives each region a distinct material palette at native
resolution. Cream's ivory ledges and warm walking surfaces sit above
blue-slate and plum cliff faces. The water stays blue. Forest paths use
warm earth against deeper grass and clearer leaf planes. The bent oak and
the low birch have different leaf planes while keeping their established
silhouettes. Ground cover gathers in small connected patches and along
path edges. The Drain uses cool wet masonry, dark teal water and
tarnished brass. Short reflected planes gather beneath the north pipe and
the central grate.

The palettes and selected accents are authored in `art/cream_dynamic_art.py`,
`art/forest_cohesion_terrain.py` and `art/sewer_final.py`. The asset builder
selects them for Cream12, Forest32 and Drain9. A generated asset comparison
found identical collision and metatile behavior tables, prop and glitter
tables and all twelve Forest tree opacity masks. The selected tilesets use
889 Cream, 713 Forest and 840 Drain tiles within their existing budgets.

The mGBA review at seed `0xB4A7` inspected the Drain, 25 Forest rooms, all three
mystery room styles, the Cream entry and cliff ascent, and the summit. The
Cream progression review completed 75 checks, including the Grip Bracelet
ascent, cave trials and summit battle, on candidate ROM SHA-256
`823098a9edbb716ccb72893ad75a0b4b4ea859c96c5b7e3bc89d79fb567d095c`.

## 2026-11-30 — Printed Field Guide Edition

The square cover gives Bloom the petal head, disc face, leaf mantle, sword and bark shield seen in the game. Its original illustrated landscape joins the Drain arch, the mountain and the buried Heart around one sightline to the Grail. The new print illustration was made with ImageGen for the cover and booklet. The GBA plays its native pixel art.

The pocket-sized booklet sets ink-colored type on warm paper with teal plates and brass rules. Its equipment register, creature register and card plates read graphics and names from the linked retail ROM. Play instructions use mGBA screenshots of the same build. The separate gameplay trailer captures the running emulator with its sound.

## 2026-12-02 — Drain field readability

The Field Guide hub keeps its wet blue masonry and the selected layout. The
new grate crossbars read as an iron cover that Bloom can walk across. Stone
landings connect the bridge deck to the floor. The twin falls emerge from
copper lips, with short moving bands in each stream and a quieter basin
surface. The channel uses six staggered ripple variations within the
original clock. The ladders keep their arrows and gain a pale threshold.
Lighter copper and ivory separate fittings from the wet stone. The
physical cabinet's brighter CASE plate and book display identify it from
the approach. The Peddler and Wizard portrait silhouettes already read at
native size and each forms one connected shape.

`art/sewer_final.py` and `art/arcade_cabinet.py` make the changes at native
size using the existing field and OBJ banks. The room, overlay and object
lists and the generated type, collision, prop and glitter tables match the
Field Guide baseline byte for byte. The Drain now uses 714 of 1,024 subtiles
with 34 packed animation sequences. The art-only mGBA candidate passed all
65 `tools/trophy_case_native.py --expedition-save` assertions and was walked
from the spawn across the grate and bridge to both ladders and the cabinet.
The candidate combined Field Guide source `8e253e6e` with these two painter
changes and produced ROM SHA-256
`ea20f9be39dbebfa094337e7ec1f0b1515c2a401452f19d88c4555d6091f0629`.

## 2026-12-02 — Field Guide polish

The art branch now includes the complete November 30 Field Guide release.
The original aqueduct title and Bloom's copper, ivory and teal design were
adapted to the current cartridge. Revisions emphasize short, connected
pixel clusters, a form or value change before an enemy commits to an
attack, and distinct materials at walk, grip and drop boundaries. The
regional approach incorporates the quieter current forest, wood and
cliff architecture. Existing layout and collision tables were the
acceptance baseline.

Quarter hearts share allocated HUD tiles. The Pack provides two readable
action lines even for expanded gear. The Atlas distinguishes player and
boss by shape as well as color. The Trophy Case's physical signage,
cabinet, exhibit and filter remain part of the Drain. Cards combine their
rarity ink with one to four seals. Refusal leaves the current offer and
controls visible. The [polish review](POLISH_REVIEW.md) covers the findings,
GBA references, and implementation and verification details.

Production ROM source `e2c687c9` and SHA-256
`7bf9c21ecfdee18360a83c1d7b23bf0f2f63ed6b6dfd98672c67cf9714acc010`.
The art branch also keeps this review and test documentation. The capture
archive records individual PNG hashes and includes native screenshots
alongside a separate decode of all 3,479 packed sprite frames.

## 2026-12-02 — Curdled Cream trial chambers

The Cream ascent now uses three chambers with tasks and repeatable clues
suited to their rewards. The original pixel art in `art/cream_trial_art.py`
uses the existing stone palette. Engraved shapes identify pressure plates,
lit stone records progress, and the iron shutter marks the chest approach.
Lamps flicker while an encounter is active and hold gold after a clear.
The arena uses existing cave masonry so the sigils, encounters and exits
carry the strongest contrast. Four Seals varies its order by seed. The plates,
encounter positions and exits are fixed so each doorway has a reliable approach.

| Chamber | Solution | Chest |
| --- | --- | --- |
| Four Seals | Read the four lower floor emblems left to right. Step on their matches in that order. A wrong plate clears the lights and restarts the sequence. | Blightseeds |
| Three Wicks | Defeat all foes in each of three waves. The shutter opens when all three wicks hold gold. | Grail Lamp |
| The Turned Guard | Draw the guard's cut, step aside, and strike its back during recovery. The columns leave space to circle. | Petal Cloak and Pacci Cane |

The south stairs work before and after a clear. The tool is awarded at the
chest. An unclaimed chest persists after leaving, and gear already in the
Pack remains usable. The `cream_runtime_review.py` route verified all three
solutions and chest rewards, both halves of the closed shutter with actual
Cape jumps, the open south exit, and the final Pacci summit victory. The
integrated candidate with ROM SHA-256 beginning `6bbbd9b05a06` passed 72
checks in the default mGBA route. Four different seeds reached the summit
with all four authored sigil orders represented. The Cape test grants its
item bit in an isolated snapshot and restores the original inventory before
the route continues.

## 2026-12-02 — Puzzle device feedback

Raised pressure plates sink into their base under weight. A short click
and a flash mark the moment they engage. The target, arrow eye, light
receiver and censer each have a distinct silhouette. Open gates reveal
the floor through the frame, with the metal shutter visible overhead.
The Lantern and Fire Rod leave a brief stationary flame at the fixture.
The Gust Jar clears silk with a puff. Keyed gates release with dust and a
clunk across the opening.

`art/handoff_objects.py` updates 16 regional device frames.
`art/forest_cohesion_props.py` updates six metatile frames in Forest
profile 32. The source comparison used the shipped RGB555 banks and
verified palette assignments, frame order and liftable carry pairs.
Live mGBA checks on the isolated `3d93a4e5` feedback build verified the
press and release transitions, continued weight, fire and gust cues, and
single-use Big Key release. The source assembly and live screenshots
are separate in the puzzle-feedback review captures. The isolated ROM
SHA-256 is `40c1fcb4a9cb3ccd9f8fb96ed4f5136a8a0f73e3f9c9c7b2bde77464c9cd4c4c`.

The integrated 4×4 candidate passed 17 controller checks at ordinary
generated entrances on seeds `0xb4a7` and `0xa117`. A real statue push
held the plate and kept the gate open after Bloom walked away. Its close
and open states were captured in the room at 240×160. A separate native
check also captured the Gust Jar clearing a generated Forest web tile.
The integration
ROM SHA-256 is `6bbbd9b05a0629d69584a15e44615fcf4e06c484c1f4889b126e94c60c934e79`.


## 2026-12-02 — Compact Cream atlas

The request for a smaller Curdled Cream reduces its generated overworld to
four rows and four columns. The production atlas uses the larger room slots
and existing colored event glyphs. The matching native HUD map centers its
four-by-four grid. The engraved room markers and local terrain previews still
use each generated chamber and its existing native pixel art.

On integrated ROM `6bbbd9b0`, 72 mGBA atlas checks covered every cursor
position, edge stops, overview and zoom, and restoration of the live room.
Eight displayed room archetypes matched native BG2 composition. Real input
also crossed a three-row drop through cells 1, 5, 9 and 13. The
[graph and save notes](../curdled-cream/GRAPH.md) record the compact generator,
compatibility choices and separate native and host evidence.

## 2026-12-02 — Mystery-room clues and response

The user reported empty chambers, unclear tool requirements and text
advancing before it could be read. The adopted Forest mystery treatment
puts an ivory paper lectern at the room's entry, a bronze aisle on
walkable floor, a marked pot or latched chest where needed, and a small
row of lit progress jewels. The compact medium and large rooms keep
clear approaches on both sides of the objective. Use warm metal at
interactions and hold ordinary furniture to the room's stone, root or
leaf palette.

`art/mystery_puzzles.py` supplies the original indexed signs, exit,
reward marking and jewel frames. `myst.c` drives the state changes and
generic regional chambers reuse the same lectern and sealed jar. The
dialogue panel has a fixed action label and requires separate input
edges for reveal and advance. [Puzzle revision](../PUZZLE_REVISION.md)
records the active task families, access rules and save behavior.

## Returning to the four original boards

**Implemented in the default build.** The user found the playable art
less expressive, vivid and tidy than the original images. The
[reference register](REFERENCE_REGISTER.md#original-bartgame-boards-revisited-for-the-production-redraw)
records the panels consulted. The [illustrated review](../../../art-review/board-refinement/README.md)
includes source sheets, matched mGBA views, test results and build hashes.

* **Shared change.** Bloom’s larger five-petal head, facial acting and
  planted root boots replace the earlier 14×22 standing treatment.
  The new 20×27 idle fits the existing 32×32 canvas. The attack contact
  masks, movement, and sole anchor stay fixed. Eight world NPCs and six
  conversation portraits share stronger silhouette cues. The current frog
  and hooded Wizard retain their identities. The default dialogue kit uses
  a blue-black field and gilt corners.
* **Local choices.** The Drain uses twelve material banks for its original
  657 placements. The Forest uses clustered leaves, uneven shores and a
  split-limb silhouette for damage. Four low tree drawings fit beneath
  protected spaces. Cream uses cool cliff faces, warm shelves, broken
  moss edges and bright falls. These are regional treatments.
* **Iteration and limits.** Runtime review caught the occluded north cut,
  clipped crowns and green squares beneath blighted ferns. Redrawn poses,
  short trees and local floor palettes address them. The Forest has four
  free background characters in the current allocation. Preserve that
  budget when extending the set. Cream’s guides still use idle poses at
  runtime. The bestiary and trading-card illustrations retain their
  previous designs.

## The king’s last toast

The requested opening joins the king’s death to Bloom’s arrival. The
[board redraw](../../../art-review/board-refinement/README.md) anchors
both ends of the sequence. The palace borrows the Drain’s brass and masonry.
The Wizard steps out behind the chair, then reappears across the actual
Drain bridge. The Grail’s glint returns on the seed as the black ash clears.

The [opening artwork](../../art/opening.py) uses a separate set of facial
poses and hands for the king. Magnified native frames made the first larvae
hard to distinguish from spores, so the final pass joins their segments
and darkens the mouths. The striped hull gets a gold rim to stay visible
against the bars. The final zoom holds long enough for Bloom to turn.

The [mGBA playback check](../../tools/opening_probe.py) compares each
unfaded image to its source at GBA color depth and checks the fade and
button sequence. Rendering at build time costs about 10 MB of ROM and
leaves both bitmap pages available for reuse by the title and gameplay.
