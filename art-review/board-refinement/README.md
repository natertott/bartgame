# The art of Bloom

The most important change is visible at the Peddler’s counter. In the earlier
build the wall, counter and trader were close in value. Bloom’s face and boots
often disappeared against them. In the redraw, two lamps frame a grinning
frog, the counter has a red cloth and the bright flower stands clear of both.
The same test applies throughout the game. At 240×160, can you find Bloom,
read the other character’s gesture and spot the route at a glance?

[Compare five scenes](comparison.png) · [Bloom’s poses](bloom.png) ·
[The cast](folk.png) · [Portraits](portraits.png) · [Complete Drain](drain.png)

## Bloom and the cast

The [character board](../../bartgame/art/ref/board_sheets.jpg) puts most
of Bloom’s personality in a round face framed by five distinct petals.
The previous sprite compressed the head and limbs into a few marks.
The new south-facing pose occupies 20×27 pixels of the existing 32×32 canvas.
Dark red separates overlapping petals, warm light picks out the face and
a narrow buckle divides the green tunic from the boots. The eyes close on
impact. The cloak pose stretches out, and the rear petals tuck back to keep
a northward cut readable.

![Six pairs of indexed source poses at native size and four times larger](bloom.png)

The hero sheet has 133 frames. Climbing and the cloak also have their own
drawings. The feet, grips and contact masks still use the existing anchors.
See [Bloom](../../bartgame/art/reboot_bloom.py) and
[the selected swing](../../bartgame/art/sword_studies.py).

![Eight NPCs assembled from native source art, enlarged six times](folk.png)

The later playable cast keeps its identities. The frog’s raised eyes and
wide jaw sell the coin trick. Gold stitching and the flame make the Wizard’s
hands and face readable inside the hood. The forest’s snail, moth and beetle
use a spiral shell, drooping wings and a dark visor. The three Cream guides
have distinct headwear and tool shapes. Their game logic currently selects
the standing poses. [World sprites](../../bartgame/art/reboot_folk.py)

![The six dialogue busts from 48×48 indexed source drawings, enlarged six times](portraits.png)

The [interface board](../../bartgame/art/ref/board_ui.jpg) gives a speaker
a large, readable face. The six [new busts](../../bartgame/art/dialogue_portraits.py)
repeat the world sprites’ strongest shapes and use up to fifteen opaque colors
each. The default dialogue frame picks up the board’s navy field, gold corners
and pale type. The compact HUD keeps its current layout.

## The Drain

The [sewer board](../../bartgame/art/ref/board_sewer.jpg) makes the shop,
fountain and reading corner recognizable from their light and color. The
earlier hub leaned heavily on one blue-green material palette. Twelve banks
now separate tarnished brass, violet cloth, wet brick, moss, wood and water.
The full hall below is a **source assembly** of the 480×320 room at 2×.
The two ladders, crossing, stalls and paths use the existing layout.

![Whole Drain from native source tiles](drain.png)

The [room artwork](../../bartgame/art/sewer_final.py) distributes 657
placements across the existing floor and overlay. The lamps, running water
and moving highlights use the game’s animation clock. The cabinet, shelf of
books and moon rug give the right-hand side a distinct destination.

## Blighted Forest

The [forest board](../../bartgame/art/ref/board_forest.jpg) separates
bright travel surfaces from deep crowns and reveals bare branches where
the blight spreads. The prior canopy repeated a narrow silhouette. The
new [trees](../../bartgame/art/forest_crowns.py) have broad and narrow
forms in healthy, sick and dead states. Sick crowns open up to reveal
magenta sap. Four lower silhouettes fit beside protected puzzle spaces
where the taller trees lost their tops.

The river has a broken earthen edge, reflections and lily pads. Clusters
of light blades and daisies interrupt the turf. Uneven ochre tracks stay
visible through purple ground. Ferns and leaf litter take the local grass
palette. Gold marks a chest clasp or a shrine against darker wood and
stone. The [terrain](../../bartgame/art/forest_cohesion_terrain.py) and
[interactive props](../../bartgame/art/forest_treasures.py) share those
material choices. Decoration uses coordinate hashes, preserving the
random sequence that builds the rooms.

## Curdled Cream

There is no Cream panel in the four boards. The existing regional design
provides the material and climbing rules. The original boards inform the
lighting. Pale holds sit against slate and plum walls, peach and butter
terraces catch the light, and cold blue falls join the levels. The earlier
wall repeated short horizontal bars. Larger broken planes, shaded landings
and moss that collects at the lip make the height easier to read. The
[cliff drawings](../../bartgame/art/cream_dynamic_art.py) and
[runtime edges](../../bartgame/src/cream_polish.c) distinguish a walkable
shelf from a drop.

## In-game comparisons

These are paired mGBA frames enlarged 2× with nearest-neighbor pixels.
The first four pairs use the same seed, destinations and positions in
both builds. The last comes from the Cream climbing test. Labels are
outside the screen images.

![Matched frames of the counter, Wizard, crossing, blight and wall climb](comparison.png)

## Scope and verification

The baseline is commit `b6ca1120432adecd80692e108bf6153d2fe21006` on
`art-direction-overhaul`. It includes both regions. The older `work` tip
predates Curdled Cream. The redraw uses the default standalone build in
[the game directory](../../bartgame/README.md). Historical download links
refer to their own builds.

* [Before](before.json) and [after](after.json) record ROM and frame
  hashes for 107 paired views on seed `0xB4A7`. The hub and all 32 regional
  room collision grids match. All sampled player states match. The camera
  sweep uses test transitions, and the west and east camera views hide the
  HUD. The tests use mGBA. Physical hardware remains untested.
* [Linked art audit](linked-art.json) passed 4,830 checks, including
  1,554 Drain frames, the six portraits and the selectable interface kits.
  The separate hub replay passed all 15 checks including movement,
  interactions, sprite priority, animation and glow.
* All 493 hero checks, 724 swing checks, 21 route checks through the
  Forest boss and 81 Cream checks through the summit passed. Other probes
  passed 11 guard, 14 lifting and 22 woodland checks. Older test fixtures
  now read the 4×4 room count, current sprite sizes and fractional speed.
  The world checks covered 19,999 progression seeds and 5,000 seeds per
  pacing profile.
* Resident background tiles use 764 of 768 in the Forest, 1,010 of 1,024
  in the Drain and 876 of 896 in Cream before its dynamic reserve. The
  Forest has room for four additional 8×8 tiles. Reuse or replace tiles
  when adding more variation. Repetition remains visible in long stands
  of dead wood. The bestiary, card illustrations, music and title retain
  their earlier designs.

To reproduce the comparison, build both revisions in separate trees.
Run these commands from the updated standalone game directory with its
Python and ARM toolchain active. Set `BASE_GAME` to the earlier built
standalone game directory. The destination directory is temporary.

```sh
make -j6
out=$(mktemp -d)
python3 tools/board_art_review.py "$BASE_GAME" "$out/before"
python3 tools/board_art_review.py . "$out/after"
cp bartgame.gba build/bartgame.map build/gen/assets.h "$out/"
python3 tools/drain_ui_audit.py --native "$out"
make verify-world
```

The separate climb pair is `wall-climb-start.png` from
[the Cream wall test](../../bartgame/tools/cream_runtime_review.py)
with `--wall-mechanics`. That test sets navigation fixtures and uses game
inputs for the climb, rewards and combat.
