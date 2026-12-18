# BARTGAME art direction: gilt and rot

This is the common art direction for the current build and seven future
areas. The Drain is the hub; the Blighted Forest and the Curdled Cream are the
first two of nine areas. The remaining names and themes are undecided. New art must extend this vocabulary,
not introduce another sprite pack.

The [research](RESEARCH.md), [asset audit](ASSET_AUDIT.md) and
[mockup critique](MOCKUP_CRITIQUE.md) explain the evidence behind these rules.
`art/reboot_core.py` owns the shared inks, perspective and reference shapes.
Metadata in `art/reboot_contracts.json` preserves identifiers and physical
contracts; it contains no source artwork.

## Living direction and decision record

This is the shared, current specification, not a one-time style proposal.
Keep it updated throughout art work. Record each art-direction decision in
the [direction log](ART_DIRECTION_LOG.md), including its reason, user feedback
or reference pages, affected assets, review evidence and remaining tradeoffs.
Keep experimental and adopted choices distinct. Local area studies become
shared rules only when that scope is intentional and recorded.

The [reference register](REFERENCE_REGISTER.md) tracks source availability and
source-specific notes. Incorporate guidance after reading the actual text and
illustrations, and document how it applies at native GBA scale. An inaccessible
reference remains pending; do not imply that it has already informed the art.

## The desired contrast

Excalibur's polished metal and supernatural light exist in the same frame as
mud, damaged bodies, rot and exhaustion. Bataille supplies the tension between
the sacred and the abject, beauty and material excess. Render that tension
through matter and light: a pristine flower beside a black pool, brilliant
brass emerging from greasy masonry, beautiful dew on a diseased branch.

Do not put all beauty in the healthy forest and all ugliness in the blight.
Every area needs both. Corruption changes structure and material—bare limbs,
sagging growths, exposed roots, parasites, slick pools—not just the hue of an
otherwise healthy tree. The forest's progression should preserve occasional
exquisite, luminous things even near the Heart.

Verdigris greens, warm earth and amber/ivory light form the selected base.
Wine, bruised violet and pale fungal flesh belong to corruption. Tarnished
copper, scum green and dark teal belong to the Drain. Gold connects the areas.

Set each region's color and value hierarchy in its own material banks. Warm
ivory terraces, cooler slate and plum rock, and clear blue falls establish
height in the Cream. The Forest separates green grass and ochre footpaths
from the pine-dark undersides and yellow-green tops of the canopy. Cool wet
stone and amber fittings give the Drain its depth. Leave broad play surfaces
quiet enough for the actors, loose items, exits and attack cues to stand out.

## Native construction

- Author at the final pixel size. Screens are 240×160, gameplay cells 16×16
  and hardware subtiles 8×8. Enlarge only for inspection with nearest neighbour.
  No high-resolution generation, filtered reduction or photographic texture.
- Hardware subtiles and collision cells do not limit illustration size. There
  is no fixed 3×3 or 32px repeating-block requirement. Generate the room first,
  measure its connected visual spaces and clearances, then select artwork
  whose native footprint and detail suit those spaces. A small isolated patch
  needs its own compact drawing; a broad forest border can carry a large,
  intricate tree or interwoven grove. Compose unequal forms at several scales
  instead of filling every area with the same crown stamp. Quiet material
  backing and edge joins remain subordinate to that composition.
- Inks start as RGB555 colours. Each 4bpp bank has transparent index zero and
  fifteen painted inks. The engine allows twelve world BG banks per area;
  interface banks remain reserved. OBJ has sixteen banks in total.
- Use valid hardware canvases. A nominal 14×22 body is padded into 32×32 when
  its hands need room; 16×24 is a design box, not a hardware OBJ shape.
- Use a hue-dark one-pixel contour where a sprite must separate from terrain;
  quieter material edges on floors and subordinate architecture. Start with
  two or three deliberate values per small material, rather than filling every
  palette slot. Group highlights into clusters. Avoid decorative pixel noise,
  bevelled clip-art symbols and filtered soft edges. Selective hand-placed
  existing-ink AA on an internal turn is permitted when it reads better at 1×.
- Light comes from the upper left. Lower/right edges and contact shadows are
  darker. Reflective glints are local exceptions, not a second diffuse light.

## Reference-led design sequence and hierarchy

The six uploaded tutorials were read on 2026-10-30. Their page-cited guidance
and deliberate GBA adaptations are recorded as G01–G18 in the
[application matrix](REFERENCE_APPLICATION.md). These principles guide future
art work; they do not imply that every existing game asset has already been
redrawn in this pass.

Start with a native filled silhouette and a few material masses. Identify the
object and its action before adding shadows, surface texture or highlights.
Inspect negative space, proportions and one main identity detail at actual
screen size. For the Drain, frog eyes/jaw and the wizard's flame-tipped staff
carry identity; small outfit marks remain subordinate. A world sprite and its
48×48 portrait use the same identity with different amounts of information.

Then shade volume with broad light-facing and far-side planes, contact shadows
and recessed cavities. Do not build shading from concentric rings parallel to
an outline. Cool shadows and warmer selected highlights should remain clearly
separated after RGB555 quantization. Narrow specular groups distinguish gold
from matte cloth and brick; wet grime has its own sparse attached reflections.
An occasional local reflected-light patch can connect materials without
turning into a second full rim or competing with the main identity detail.

Keep the playable field quieter than important objects. A floor must still
read as gray slimy brick, but every mortar joint, crack and wet patch need not
have equal contrast. Filth accumulates in coherent deposits under plumbing,
in seams and along banks; it is not a repeating grid of small pickup-like
symbols. Reserve local dithering for a material transition where its pattern
and scale help. Neither checkerboard noise nor a blanket anti-dither rule is
the shared direction.

Give puzzle objects an identifiable silhouette and a second state cue at
native size. A depressed plate sits lower and changes its light. An open
shutter reveals a usable threshold. Place reaction effects at the object
and use motion specific to the action, such as a rising flame or a puff of
pulled silk. Keep puzzle clues at a repeatable physical landmark. Use a
material change or displaced part as well as color for completed states.

For moving actors and ordinary drops, check the actual playing view before
judging details in the atlas. Let one substantial light or saturated plane
identify each material against the floor. Keep the expressive marks attached
to the head, body or tool they describe. Check neighboring poses together so
the identity survives movement, direction changes and brief recovery frames.

Refine lines and curves at their final coordinates. Regular pixel runs should
not acquire accidental kinks; intentional broken masonry, organic anatomy and
frayed hems may use irregularity to describe their structure. Selective
palette AA differs from automatic blur: moving external contours must remain
crisp on different backgrounds, with no fractional-alpha fringe. Inspect at
1× throughout, using larger integer zooms only to diagnose placement.

Review silhouettes, grayscale value groups, full pose families and actual
scene motion before declaring the art finished. Preserve old/new comparisons
and record the reason for each directional change. Correct palettes in their
authored banks, never by grading a screenshot and calling it an implemented
improvement. Tall-portrait tracing, optional blur/gradients and unrestricted
color from one tutorial are translated into native clusters and useful palette
choices; they do not override the user's GBA-first constraints.

## Scale and contact

| Category | Normal painted extent | Rule |
| --- | --- | --- |
| Bloom | 20×27 standing south on a 32×32 canvas | Five petals, a cream face, leaf tunic, buckle and separate root boots. Keep the feet at (16, 32). |
| Ordinary humanoid | 14–18×20–24 | Share Bloom's world scale and foot baseline. |
| Small creature | 8–16×8–16 | A few strong masses; readable facing or attack preparation. |
| Armoured enemy/miniboss | 16–24×24–32 | Deliberately larger, with a distinct silhouette and telegraph. |
| Heart/boss | 32–48 pixels across | A commanding mass with a clear vulnerable part; collision must agree. |
| Ordinary world pickup | 8–14 pixels | Never use its menu illustration as the world drop. |
| Important world pickup | Up to 16×16 | Importance comes from silhouette/glint, not a 32-pixel icon. |
| HUD item | About 15–16 within a 16×16 canvas | Its own drawing, not a filtered menu image; world drops keep their smaller category. |
| Menu/reward illustration | 24–28 within 32×32 | More detail, same silhouette, material and light as the world version. |
| Chest | About 20×18–20 closed | Wood, reinforced brass and relic variants share one construction. |
| Plate | 16×16 | Flat, broad footprint with a clear pressed state. |
| Entrance | About 32×40–46 | Opening taller than Bloom, embedded in a material mass. |
| Forest tree | 32×32 broad or 16×32 narrow | Two forms per size, each healthy/sick/dead; actual local floor beneath alpha. |

Feet define actor world positions. All bodies, tools, shadows, carried objects
and projectiles use explicit anchors relative to those feet. Transparent
canvas margins do not define body size or interaction range. A ground shadow
stays on the floor during a jump. A carried pot is the same pot that was on
the floor; it does not become a different barrel.

## Perspective and traversability

For the Cream polish studies, a large wall drawing needs a complete finished
silhouette, not an opaque rectangular substrate erasing the rock beneath it.
Native masks preserve internal rock shadows while exterior pixels reveal the
actual continuous backing. Keep this decoration behind actors. Fit complete
drawings after regional doors, mechanisms and puzzle boards occupy their final
footprints; a successful fit before those stamps is insufficient.
Climbing strips span their real paired columns as one drawing, with two rails
or a single intentional handhold pattern and coherent floor/wall joins.
Drop sills project a shallow visible lip over a darker face without advertising
an extra walkable tile. Shade on the supported destination floor connects back
to the actual cliff foot and under the ledge, retaining path grain. Bright
blue waterfalls may use one, two or three complete cells of width, with their
outer banks only at the outside of the complete sheet. These are local Cream
review directions; other regions keep their established materials and palettes.

Cream's local ledge vocabulary distinguishes a raised, rooted, irregular
blocked rim from a low, broad, worn drop sill with handed endcaps. The open
sill belongs only to a real directed drop. A cliff-toe seam describes height;
a destination-floor shadow describes where an actual incoming drop lands.
Derive the latter from the gameplay arrival calculation, including multiroom
drops, rather than projecting a guessed point below the source. Keep retained
floor grain and a shallow irregular cast shape so it reads as shade, not a
pit, puddle, pickup or target. Do not cover an interaction or change collision
to make a decorative cue fit. These principles extend the existing truthful
material vocabulary; optional Cream6's palette/compositions remain a local
review synthesis. See [the viewed Mount Crenel reference](../curdled-cream/CRENEL_REFERENCE.md).

Use a consistent three-quarter bird's-eye view: visible tops, short near-side
faces and a small contact shadow. Canopy tops receive clustered light; their
hanging sides are darker. A tree crown is an irregular leaf mass, not a flat
medallion. Buildings in future areas inherit the same top/side distinction.

Walkable ground is comparatively quiet and mid-value. Walls/canopy are darker,
raised and connected. Water has a different value, a continuous bank and a
visible near edge. Pits have a genuinely dark cavity and recessed rim. Ledges
show a consistent vertical face. Do not use an identical dark line for a pit,
walkable path edge and raised wall.

Path and bank corners use shared transition tiles, with a few grass or mud
clusters breaking the grid. Large water features form coherent ponds/rivers;
bridges join usable banks. Terrain texture must not imply a false step, hole
or item. Entrances need an unobstructed approach and enough framing space to
be visible below the HUD.

Room detail follows a landform and an activity. Establish the required route
and standing approaches, compose the clearing/brook/pond/root hollow/terrace,
then place paths and crossings, contextual objects and finally small texture.
Water needs a coherent body: edge-fed brooks have continuous flow, closed ponds
have irregular banks, and intentional single-cell puddles need their own
shallow treatment. Bridges join two dry usable landings and carry a route.
Debris collects under roots, beside banks, below ledges or near a specific
feature. Empty playable space is useful; do not evenly distribute decoration
just because free cells are available. Shared RGB555 grass/soil shadow roles
and transparent exterior contacts bind neighboring materials together.

Reserve an interaction's standing space as part of its footprint. A chest or
entrance is not usable merely because its own cell is reachable; its required
front must remain clear after other props are placed. Derive placement reach
from an actual room entry, and verify required quest fixtures after dressing.
When space is scarce, use a small connected clearing that preserves existing
targets and item gates rather than silently omitting a required fixture.

## Interaction vocabulary

The forest remains a forest at every corruption level: recognizable tree
anatomy, leaves, bark, grass and earth carry its identity. Healthy ground keeps
green grass and brown dirt. Grey discolored/dead grass is an accepted part of
the progression. Deep forest must feel sick, filthy and vibrant, while its
canopy remains recognizably leafy. The latest review scraps the previous
blighted canopy artwork, including the eight leafy-crown studies, as a major
regression. Those images are historical rejected studies, not a basis for new
canopies. Build
clear clustered crowns and broad lateral branches first, then show disease
through attached veins, patches, changed leaves or other growth. Explore
different tree anatomies and space-dependent compositions, with infection
integrated into each structure. Large available regions warrant larger native
drawings and finer branch/bark/leaf relationships; do not enlarge a small tile
or merely recolor the same repeating design.

The approved forest kit is now the production tree direction: repeated
32×32 (two-by-two 16px tiles) and 16×32 (one-by-two tiles), two forms per size,
each healthy, sick and dead. These dimensions supersede the earlier larger
standalone-tree and adaptive-canopy proposals. State changes structure as well
as hue: full crowns, damaged partial crowns, then bare broken forks. The twelve
tree silhouettes retain their exact footprints and anchors. Production leaf
planes vary in color across exposed branches and retain the attached wounds.
Small contact shadows and transparent exterior pixels reveal actual local
forest floor. Earlier dense fan texture and large canopy prefabs are retired.

Compose tree rows from the generated forest footprint. Upper crowns and lower
bases use separate transparent world layers so adjacent rows overlap without
rectangular erasure. Forest barrier cells retain visible tree bases and their
existing collision; free-standing trees preserve their original shallow root
masks. Never make the full32px picture a collider or silently open the maze's
item-gate flanks. Dense dead rows and partially transparent base footprints
still require visual review: collision preservation alone cannot establish
readable boundaries. Whole-room review images are registered native mGBA camera
mosaics, explicitly distinct from a single240×160 framebuffer.

The latest direct reference is the user's Pokémon Emerald tree crop. The
ten exposed-branch studies are rejected as the working direction: their sparse
foliage and flat purple-black backing fail the forest read. Build tree identity
from dense, raised leaf crowns with overlapping directional clusters, a lit
upper dome, a darker hanging skirt and a short supporting trunk. Dark pixels
belong to leaf undersides, attached disease and local contact shadows. Crown
notches and trunk gaps reveal the actual local grass/soil; a rectangular dark
substrate is not a substitute for convincing forest density. Disease should
remain inside recognizable leafy volume, with surviving green sprays and
attached violet light. Native leaf motifs may repeat as material texture while
larger compositions use unequal crowns suited to their generated space.

Keep living green leaves visible at every depth. In the deep canopy, aim for
roughly eighty percent disease and twenty percent surviving greenery across
the mass; this is a composition guide, not a quota in every small tile. Broad
horizontal boughs and leaf shelves establish shape and height. Avoid long
repeated vertical strokes that turn trees into curtains, fences or glyphs.
This horizontal emphasis is the user's art direction for these canopies.
Walkable fields stay subordinate and legible; attached purple light does not
replace every material with a uniformly purple floor. These rules supersede
the earlier deep-canopy preference for almost entirely black wood.
Maintain a limited, versatile family of crowns and details; structural decay
and luminous infection must remain related to the healthy construction.
Within that family, choose composition size from actual space. Connected
forest masses, thin arms, corners and isolated remnants need different
solutions. Place visible trunks and roots coherently near their physical
footprints, and use multiple walkable-facing portions of a long component
rather than hiding one detailed tree far off-screen. Retain grey dead grass,
readable interactions and a recognizable living remnant across the forest;
do not force equal green patches into every prefab to meet a pixel quota.

Forest water is clearer than sewage while retaining continuous banks, coherent
flow and a distinct near edge. Bridges visibly join accessible banks; pits
retain a recessed dark void rather than borrowing a wall or water texture.
Portable objects keep the same material and silhouette on the ground, carried
and thrown. Forest gates and interactions inherit the Drain's clear openings,
locks, fractures, fibres, contact shadows and directional lighting. Five new
forest environment treatments are comparison studies, not an adopted style.
Bloom, the selected bestiary, equipment, interfaces and glitter remain the
context against which those treatments are judged. Additional studies may
explore much wider character forms while preserving readable roles, native
scale, one clear signature and matching separately authored portraits.

Depth belongs to both drawing and room structure. Ground planes, raised faces,
contact shadows and foreground overhangs must agree with physical passage.
Canopy fringes can project onto neighboring walkable grass and partly cover
Bloom's upper body; keep feet, paths and interactions readable. Canopy vegetation
must never completely conceal a visible Bloom frame. Preserve a recognizable
part of his current silhouette during walking, rolling, jumping and item use,
including where neighboring overhangs meet. Rounded outer
corners, inner corners, ends and isolated cells require explicit adjacency
art or placement rules. Transparent foreground edges must composite over the
actual ground instead of carrying a mismatched rectangular substrate.
Underpasses require genuinely walkable clearance. A raised root arch can
provide overhead occlusion without promising a walkable upper deck; a bridge
that supports both routes needs explicit elevation and collision routing.
Show implemented depth behavior in real gameplay, not solely source mockups.

Cleared thorns, bombable stone, silk and key gates reveal the same correct
underlying grass/earth. A key barrier should have one unmistakable large
keyhole rather than repeated tiny decorative marks. Pressure switches may be
simple broad raised/depressed faces, without ornate stamps or UI checkmarks.
Relic/shrine markers may grow vertically above their established footprint;
larger logs need a matching physical footprint and placement clearance.

Carry these meanings unchanged into every future area:

- Bombable barriers: broad broken stone with a distinctive branching fracture
  and freshly exposed pale edges. Heavy lift-only boulders remain whole and
  broad; they do not reuse that fracture pattern.
- Burnable silk/brush: connected pale fibres or dry material, contrasting with
  living foliage. Candle censers have a readable bowl and separate flame.
- Cape crossings: a dark, continuous opening whose far bank can be judged.
- Keys: one clear keyhole/lock; repeated decorative metal is not another lock.
- Plates: an inactive raised face becomes a visibly depressed, lit face.
- Treasure: readable lid, latch and bands. Value tiers change construction and
  material while keeping a familiar chest silhouette. Spent states stay clear.
- Healing: a distinct basin, votive or standing medallion, with a visible
  spent/available distinction where the mechanic is one-use.

Clues may misdirect the route, as the maze intends, but material meaning must
remain trustworthy. An optional dirt trail can lead to a detour; an ordinary
floor texture must not masquerade as a bombable wall. Loot beyond a barrier
must not cover the barrier itself.

Treat ambiguous scenery as a failed silhouette before adding detail. A pipe
outlet needs a visible connection, a dark mouth, a lower lip and liquid leaving
that mouth. Falling liquid needs downward motion, a changing sheet or separated
streaks and a landing splash; a static branching contour can read as roots.
An exit arrow uses a filled arrowhead and shaft separated from both the ladder
rungs and surrounding trim. Grime belongs in attached deposits and must not
hide a crate lid, grate bars, a sign or another object's identifying structure.
These readability refinements come from the user's Drain reviews. Final Drain
profile 9 adopts the requested taller ladder, consistent arches, distinct side
walls and left-facing plumbing synthesis. Future areas reuse the semantic
readability rules while choosing their own local architecture.

## Lighting and discovery

Place lanterns and other fixed light fixtures beside pathways, bridges, water
crossings or identifiable room features. A fixture standing in grass should
illuminate a specific feature rather than occupy an arbitrary empty patch.

Use three levels of discovery: a dirt path can lead to content; a sequence of
lanterns can lead across grass without a dirt path; and more concealed content
can have neither path nor lanterns. Events, items and NPCs may sit away from
the road. Lantern trails give players a second visual language to learn and
follow toward a relic, healing cistern, NPC, entrance, treasure chest or other
meaningful destination. They need not indicate the main progression route.

Choose the destination and intended approach before placing its trail of
lights. Successive lanterns should make that route readable while preserving
crossings, interaction fronts and item gates. Keep these deliberate fixtures
distinct from ambient glitter, which remains atmospheric surface light.

## Glitter has a grammar and a quieter cadence

The 2026-11-04 feedback halves ambient glitter's visible density and blink
frequency. Retain at most twelve of the previous twenty-four eligible viewport
sites, preserving their surface attachment and stable spatial selection.
Normal retained points are lit for64 frames of a128-frame cycle. An odd
unpaired source point contributes32 lit frames per128, so even a sparse room
receives exactly half its former time-averaged visible glitter. This replaces
the earlier roughly twenty-site target. Decorative HUD and minimap gold
shimmers advance every16 frames instead of8. The functional current-room
blink and button feedback keep their existing responsiveness.

Use wet stone, dew, metal, rot, pools and canopy as glint sources. Stronger
four-point ivory/gold flares belong to valuable or sacred objects; combat
telegraphs and fixed discovery lanterns are distinct systems. The density
request does not halve animation rates, projectile visibility or action cues.

Most ambient glints are one to three pixels and attached to surfaces, with
occasional five-to-seven-pixel specular peaks. Loot/sacred glints use a
deliberate cross, attached to a distinct object rather than wandering freely. Enemy projectiles have a
directional body and travel, rather than impersonating stationary treasure
stars. Damage/attack flashes are brief and tightly attached to their action.
Glitter belongs on filthy surfaces too: wetness can be beautiful and repellent.

Never illuminate every point at the same instant or cover paths in independent
random sparkle actors. Budget and stagger the effect; inspect the complete
animation at native size. Brightness hierarchy must survive grayscale viewing.

## Opening sequence

The king wears the Wizard portrait’s purples with crystal highlights from
the moths. Keep the Grail, drain surround and striped seed on the same
gold ramp. The seed carries a small pool of reflected light down the
brickwork. Let the spores, ash and larvae move independently of the camera.
For both reveals, keep the Wizard’s hood and staff flame separate from
nearby candles. Bloom grows into the same five-petalled sprite the player
controls. Preserve the hard pixel edges during camera moves.

## Motion

Use economical anticipation, action and recovery. Small sprites need clear
changes in silhouette, not decorative fragments. Walks alternate planted feet;
rolls remain one connected body. Jumps progress through takeoff, flight and
landing with the shadow fixed to the ground. Drowning uses the area's actual
water rather than an opaque blue disk. Death has a distinct settling motion.

Idle breathing keeps the ground contact planted while the head and upper
body move together by a small amount. Secondary cloth and flame motion may
lag. Preserve the signature shape, grip and negative-space gaps in all frames;
do not move the entire sprite up and down to substitute for breathing. The
second Drain study adds a native frog-body breathing pose to coordinate its
existing head bob without changing the original action-frame identifiers.

A sword's blade, leading arc and damage interval share direction, frame and
anchor data. Show actual reach without an opaque fan covering Bloom. The
north-facing shield is ahead of him; its visible rim must not read as a shield
on his back. Held tools are small objects gripped by the hand, never full menu
icons. Check every facing, interruptions, terrain occlusion and release frames
in the emulator before expanding an animation family.

Bloom's selected sword gesture is **Step-and-cut**, with eight coordinated
whole-body/weapon poses per facing: four preparation updates, seven live
updates and seven recovery updates. The roots, hips, shoulders and flower
all contribute to the motion. The apparent step is weight transfer, without
a world-position lunge. Keep this body/blade/contact relationship when adding
future equipment; see [the sword study notes](../SWORD_STUDIES.md).

## Character expression at play size

Use the [current cast and play views](../../../art-review/board-refinement/README.md)
when extending the character set. Bloom’s open face takes the light at rest.
Keep the cheek, eye spacing and outer petal tips legible when turning. Change
the eyes, mouth and body weight together for effort or pain. Pull in the
rear petals on an overhead cut so the leading edge remains visible. Fit the
drawing to the existing contact mask and preserve the sole position.

Give each speaker one large identifying shape and one contrasting accent.
Carry both from the walking sprite into the 48×48 bust. The Peddler’s wide
jaw and bright coin, and the Wizard’s violet hood and little flame, are local
examples. Reserve near-white glints for eyes, wet highlights and metal.
Compare adjacent animation frames on the actual ground at 240×160.

## Interface

Keep the successful menu, shop and dialogue hierarchy. Redraw their materials,
font, markers and portraits in this vocabulary. Text has high value contrast
and deliberate one-pixel strokes; ornament does not compete with labels.
Use restrained, worn brass frames rather than ornate borders on every object.
Passive regions use a quiet continuous seam. Reserve a pale rim, an inner
brass line and a distinct solid field for the focused choice. Use a second
cue such as a filled title row, a shop pointer or an underlined tab when the
surrounding information is dense. Short action labels should identify the
actual button and its effect. Apply these roles across all selectable menu
styles while keeping their frame shapes and color choices independent.

The user's selected information hierarchy supersedes the original 24-pixel
HUD: show equipped items, hearts, gilt and a minimap, plus the current ammunition
count when blightseeds or the bow are equipped. Use small separated pods with
minimal local backplates and dark contours, leaving the top-center world
visible. The 2026-11-04 HUD refinement permits a 20-pixel painted height only
for the three equipped-item pods; hearts and gilt retain their compact top
band. Keep the center open. Give each equipped item a clearly readable A/B/L
button medallion and short illumination on physical press, including a held
button. Frame these local pods with upper-left gold bevels, dark separation
and sparse moving ivory-gold highlights. Never flash the item silhouette or
change the meaning of its ammunition count to create feedback.
Keep the minimap in a separate bottom corner: a native 20-pixel room grid
inside a 24-pixel gold frame, padded into a hardware-valid 32-pixel OBJ.
Blink the current room between two distinct visible states; do not blink the
entire map away or reveal unexplored events. A border glint must leave the
room cells legible. These are shared HUD rules, separate from the selectable
menu/dialogue skins.
Do not show a key count, unrelated ammunition or context-action prompt.
Non-ammunition equipment uses an icon without an ammunition label.
Author small icons at their final size rather than clipping large illustrations.
Verify ten hearts, half/empty hearts, all three equipment slots, zero and maximum
gilt, conditional ammunition updates, minimap exploration/current-room tracking,
immediate damage/equipment updates, and contrast on bright and dark areas.
Fill a visible quarter of a heart when Bloom has a few remaining HP. Keep the
near-empty state clearly distinct from the empty state.

Five optional interface studies explore thin relic linework, stained vellum,
black glass, wine-colored reliquary materials and salvaged ledger construction.
Their exact ornament, palette and frames remain exploratory; the compact
information hierarchy applies to every version. Structure and palette are separate
recipes: the user prefers folio, brocade and ledger construction, especially wine
and green, with ivory-wire colors also requested for comparison. Future areas may
select their own palette without changing layout, control meanings, health colors
or map/interaction semantics. No automatic regional palette switch is adopted yet. Keep ornament at panel ends,
corners and selection markers, with clear text fields and consistent controls.
The title is authored directly at 240×160 with a limited shared palette.

Optional menu-layout studies follow the same visual vocabulary but may change
information hierarchy. Retain separate tool/key focus and inspected map cell
across pages; show actual assignment, relevant counts and concise use before
lore in short cards. Keep north up and distinguish player, inspection, known
geometry and discovered markers. A tool's verb may supplement its identity;
do not invent a matching obstacle or required route. Prototype geometry,
palette and layout remain independent choices until selected. Evaluate native
readability and ordinary button response together; polished stills alone do
not establish an effective menu.

The 2026-10-31 selection adopts Winebound Folio's compact HUD, Loadout
Workbench's item/key organization, and Pocket Ledger's schematic map. The
home-screen Options offer Winebound Folio, Mossbound Fieldbook and Ivory
Reliquary frame construction, with their three palettes chosen independently.
Menu/dialogue preferences share that choice; the gameplay HUD keeps its
selected Winebound identity. Preferences belong to the player, independently
of a run's save. This supersedes the earlier unselected status for these
specific elements; other layout/skin studies remain historical alternatives.

Maps use a consistent semantic icon vocabulary. A region cell summarizes its
known event types in separate slots; a chamber chart marks actual generated
positions. Distinct pictograms, letter cues, outlines and a legend carry the
meaning together. Selected room, current player, healing and boss markers must
remain distinguishable. Never pile unrelated events at the room center or
invent a feature's coordinates. Map/Astrolabe/discovery permissions still apply.

Card rarity keeps its green, cyan, indigo and gold sequence. The illustrated
card and its thumbnail carry one to four matching seals. Use a readable
label for rarity wherever cards can be inspected. Put the held copy count in
the same place while browsing, and keep the action prompt visible after
refusals. The Trophy Case displays native card art and tracks discoveries
independently of copies held in the current expedition.

Enemy concepts start from behavior rather than an inherited monster name.
Give ground pursuit, flight, projectile release, elastic hops and heavy
windup/strike/recovery different silhouettes and mass rhythms. Every alternative
must preserve collision scale and support all its real poses. Bright attached
eyes, material edges and purposeful negative space separate enemies from
scenery; projectile travel must remain distinguishable from ambient glitter
and loot. Anticipation and recovery describe actual engine timings. A visible
weak spot or armored face must not promise an immunity or damage multiplier
that does not exist. Ten alternatives per family are selection studies, not
sixty new gameplay types or automatically adopted final characters.

The chosen production bestiary is Coin Toad (ground pursuit), Quill Moth
(airborne hunter), Trumpet Bellflower (directional shooter), Pear Bladder
(compress-and-hop) and Moth Confessor (heavy melee). Their full selected pose
sets and matching weapon/seed are adopted. The endpoint boss remains a Heart:
a purplish organic heart broken through the middle, with two recognizable
lobes, a tapering point and a jagged central split visible in every phase.
Do not replace its identity with a mouth, face or ceremonial object. Pulse,
charge, release, spawning, lunging, hurt and collapse must preserve that split.
Other enemy proposals remain historical alternatives.

The optional 2026-11-04 enemy lab studies the original Zelda Fan Game handoff's
curated71 enemy/form entries. Gilt Leech (Rope), Root Maw (red Leever) and
Reliquary Snout (Helmasaur) are working native16×16 mechanic prototypes, not
selected production replacements. A committed charge, announced burrowing
cycle and visibly directional armor must each communicate actual vulnerability
and timing without depending on ambient glitter. Their provisional art uses
existing material banks and one hardware sprite each. Source behavior and
new tuning must be separately identified in the
[proposal report](../enemy-prototypes/PROPOSALS.md); unavailable original tools
must never create an unwinnable mandatory encounter. The ordinary build keeps
the selected roster. Lab run saving is disabled to protect real progression.

## Area adaptation sheet

For each of the seven future areas, fill in these fields before making tiles:

1. Primary solid, floor, liquid and organic materials.
2. One glorious material/light and one filthy material, shown together.
3. Local decay structure and its progression toward the area's endpoint.
4. A small palette extension or bank substitution; shared ink roles stay fixed.
5. Landmark, enemy silhouette and environmental motion specific to that area.
6. Examples of every universal interaction vocabulary in the local material.
7. One native room, one action clip, one high-clutter fight and one menu view.

Do not increase Bloom's size or change the keyhole/web/fracture meanings to make
a new area feel different. Change its material, ecology, architecture and light.

## Production gates

Research and native mockups precede production. Critique at 1×, 2× and in
grayscale; verify palette banks and legal canvases. Then pack the real assets,
measure the whole game's BG/OBJ budgets, and render actual runs. Source mockups
are labelled as such and never substituted for emulator evidence.

The asset coverage report must name every old visual family, its new authoring
module or explicit retirement, and every scale/anchor change. Blank frames and
simple punctuation need honest exceptions, not arbitrary pixels to defeat a
hash comparison. Review the full action suite, pickups, foreground/background,
entrances, all room styles, NPCs, boss, title, HUD, bag, map, dialogue, shop,
death and victory. A pretty forest screenshot alone is not completion.

## Sewer memory cabinet and expanded encounters — 2026-11-05

The user now adopts Gilt Leech, Root Maw and Reliquary Snout into the normal
forest roster, alongside the five existing families and broken purple Heart.
This supersedes their lab-only status above. Preserve their native16px
silhouettes and visible attack/vulnerability phases. Normal rooms stream each
body's actual source frame into four OBJ tiles; presentation must never
silently turn into Bloom pixels when a sheet allocation fails. Spawn armored
creatures where the player can flank them; temporary burrowing must not leave
a required clear-room enemy unreachable forever. The optional lab remains a
review tool, not the production starting state or granted inventory.

The Drain gains one retro game cabinet as a furnishing, retaining its room
layout and all prior material paintings. Wine-dark wood, worn brass, a teal
CRT, joystick/buttons and a grounding shadow connect the machine to the same
filth-and-gilt vocabulary. Its native32×64 canvas contains a roughly27×44
painting; only nine screen pixels animate, slowly. Keep its physical collider
at the feet rather than the tall picture. Place it against the north-bank
architecture with a clear front approach, away from the ladder and bridge.

The cabinet opens a persistent discovery journal. Items and enemies have
separate tabs, readable native previews and concise factual notes. Unknown
entries reveal no name, image or combat statistics. Existing menu frame and
palette choices apply. Full notes must fit without clipping, and leaving must
restore room maps, palette and borrowed preview tiles. The index is read-only:
opening an entry does not grant its item, spawn its enemy or unlock a fact.
Discoveries survive new runs and deaths in their own versioned profile record;
run saves and appearance settings remain independent.

The November 24 Trophy Case builds on that cabinet. Its in-world marquee
reads CASE. Four tabs share a dedicated oxidized and brass frame with a wine
focus plate, a glass-front exhibit and an ivory text field. Milestones name
their objectives, and sealed discoveries use a shared lock. Run options live
behind Start in the case. The added merchant stalls, cot, and separate trophy
cup have been retired from the Drain. [Trophy Case design and controls](../TROPHY_CASE.md)

### Additive mountain area and handoff restoration

The Curdled Cream uses warm ivory curds, ochre strata, mold greens and darker
cliff recesses. Glowing violet remains the danger/corruption ink. Increasing
corruption changes the seams and growths while preserving the readable pale
walking surface. Horizontal strata describe height; a recessed pair of
handholds identifies climbable faces. Ordinary cliff faces cannot be climbed.
Terrace lips, handholds, cave mouths and committed drop notches must agree
with the directed route graph. Render an intervening cliff during a long
drop rather than treating several screens as an unexplained teleport.

All added art begins on native indexed canvases. Metatiles remain16×16;
ordinary pickups16×16; small enemies16×16; larger enemies32×32; the mountain
boss32×64. A32×48 doorway composition occupies a valid32×64 hardware canvas
with16 transparent rows above it. New sheets/metatiles append after the
previous identifiers. Existing art, palettes, title, HUD and character
animations are protected; restoration supplies new pictures only for new
content. Additive equipment uses the existing three button pods and their
press feedback, including ammunition for remote bombs and light arrows.

The user's annotated Mount Crenel image is a traversal reference: blue
routes combine reversible climbs and lateral terraces; red arrows commit to
lower landings, sometimes skipping several rooms. New terrain is original
art rather than traced or imported reference pixels.

New mechanism rocks may use exact2px collision masks: diagonals, half tiles
and a three-eighths width. Transparent native pixels and collision must agree,
including asymmetric overlay quarters. Existing areas retain their original
8px grid and unchanged collision layout. Minish feet test their complete4×4
footprint, including entering and leaving a small gap.

Four Sword copies reuse Bloom's unchanged body, sword pixels, action clock
and translated contact box. Raised enemy platforms resolve support before
player physics and sword queries. Their rendered pose closes when the
platform/core stops being available. The mountain entry has visible return
stairs with a downward arrow and a reserved approach.

The approved HUD keeps its existing size. A second row supports twenty hearts;
additional health growth beyond that receives an exactHP readout below the
purse within the same20px band. Up to ten hearts retain the selected original
picture. Internal item helpers stay out of the visible discovery catalogue
while their stable saved identifiers remain reserved.

### Regional deployment and the second Drain ladder

The Cream entrance in the Drain now uses a second copy of the Forest wall
ladder, including its native arrow and stone surround. This is an explicit
user choice replacing the earlier Cream arch. Copy the complete composition;
its pictured rungs, interaction strip and reserved return point must agree.
Do not move the selected market, wizard, cabinet, bridge or storage to fit it.

Restored events belong to the two generated regions. Reuse the resident cave,
hollow and thicket thresholds when their complete footprint fits. A constrained
side pocket may use the small native hatch with the same visible open/closed
state as its actual access. Map markers refer to the doorway's real tile.
Crossings and puzzle boards require a reserved, playable footprint before any
art is stamped; decorative mold or flowers may be cleared inside that pocket,
but existing landmarks, interactions, mandatory gates and arrival routes are
protected. No map icon or planned feature can substitute for visible geometry.

The original handoff added a small physical cot and trophy using new frames,
and a bedside reward chest using the existing brass chest frame. Those frames
remain in the historical art pack.
Field mechanisms stream individual native frames rather than an entire study
atlas. Existing unpainted mobility slots may become resident in the Forest;
the old visible terrain mappings and all their referenced pixels stay intact.

### Unselected Cream depth studies

The five `BART_CREAM=1..5` environment directions are exploratory local studies,
not a new shared default. They use deeper shelf undersides and coherent cliff
planes, quiet floors, regular high-contrast climbing grips and clearly separated
interactive silhouettes. `BART_CREAM=0` retains production art. Keep visual
selection consistent with the actual room composer: complementary halves form
one illustration, and the rendered rim must carry height when it replaces a
cliff-top tile. [The study notes](../curdled-cream/ART_STUDIES.md) distinguish
source assemblies, registered native camera mosaics and ordinary live footage.

### Selected Weathered Curdstone and physical room heights

The latest Cream direction selects polish study **#4 Weathered Curdstone**,
the carved **Stone Steps / Carved Ascent / Alternating Pins** family and
waterfall **#2 Whitewater Ribbons**. Profile `BART_CREAM=12` combines those
local choices with room-local physical terraces. Earlier profiles and all
other regions retain their own recorded styles; this is not a new shared
palette or permission to redraw Bloom, enemies or the HUD.

Broad horizontal rock beds must continue through their backing repeats.
Do not break them with a bright room-high side strip, dark panel matte or
opaque climbing shaft. Keep complete Weathered master silhouettes, short
material returns and quiet continuous backing. Carved climbs reveal that
backing outside their actual treads, recessed grooves, pegs and endpoint
joins; recess shadows remain deliberately opaque. Regular climbing marks
belong only to real climbable cells. Blue falls keep four authored motion
phases and whole one-, two- or three-cell sheets with banks at the outside.

Room variety must come from physical support and elevation, not only a new
wall painting. The profile12 composer has eight seeded archetypes, with
additional terraces and climbs occupying measured usable space. Baseline
ground is level0; raised local surfaces can reach levels1–6. The two existing
macro progression components still own their floors, gates and inter-room
connections. Local terraces may not bridge a required gate, erase an arrival,
or strand a fixture. A neighboring room's paired lateral boundary remains a
real shared route. Takeoff lips and landing shade continue to describe actual
drop endpoints, while blocked rims remain structurally different.

Cream pause-map review now has ten native graphical arrangements. Each uses
the actual active room or the same deterministic pure topology preview for a
known noncurrent room. Preserve the existing visited/Map knowledge policy,
separate player and cursor, completed-content state and actual feature
coordinates. Map drawing and cycling must not generate a different run or
mutate terrain, routes, progress or the player. Sections, exploded shelves and
height envelopes are explanatory diagrams: separated layers and projected
surfaces never create a gameplay connection. See
[Weathered heights and map contracts](CREAM_WEATHERED_HEIGHTS.md) for the ten
review layouts, controls, limitations and the final qualified gallery.

Map height keys describe occupied floor levels, never the macro-climb sentinel.
Use actual endpoint interpolation to draw shafts. Cache loaded-room height
summaries and reuse the paused selected-room snapshot when cycling styles;
changing a diagram must not repeatedly regenerate the entire known region.
Parchment labels retain a native dark outline for contrast.

### Selected Cream pause map

Use **Contour Folio (#1)** for the Cream pause map, with **Exploded Shelves
(#4)** event presentation: red healing hearts, green folk, purple broken boss
heart, pale caves and gold chests, quests, caches and climbs. Keep its shared
native 9px glyphs, up to two events per overview card and extra-content pips.
The overview grid, inset plan, full room contour zoom and height scale stay
from #1; the zoom legend includes climb, drop and cave. Unknown rooms remain
hidden and all markers retain actual room coordinates.

This selection is the normal profile12 map. Normal builds now enable12.
L no longer cycles review styles; Select returns through the standard menu.
Keep the original ten-design gallery as historical review evidence.

### Pause inventory and borrowed graphics

The first pause inventory reads the complete owned catalogue, including new
tools, passives and gold fusion halves. Keep the selected Workbench layout
and paginate its seven slots; newly received equipment is selected on first
open. Native legacy 16px icons remain centered in the 32px slots. Exact core
32px artwork and gameplay inventories stay unchanged.

A full-screen map that borrows BG0 character memory must restore the resident
blank, heart/HUD and frame-kit pixels before reopening another page or play.
Invalidating only the dynamic HUD cache is insufficient. Menu icon borrowing
also restores the exact actor/HUD character bank and object palettes. Complete
a page's pending uploads before changing ownership of shared graphics memory.
