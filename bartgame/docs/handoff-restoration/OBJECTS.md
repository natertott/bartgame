# Regional mechanisms and retained compatibility layouts

The current regional integration is described in [Regional mechanisms](REGIONAL_MECHANISMS.md). The court descriptions below document the retained compatibility layouts; normal content is placed by the Forest/Cream generator.

Echo Roots now uses two movable statues and three pressure plates. In
Three Vaults and Lever Crypt, sword-operated handles replace the old
inventory locks. The Spatula flips pots and soft soil. Rock Breaker
allows a sword cut to clear weakened stone.

## Earlier regional qualification

C4 source `51880a55e6ecf86728f3a0923e5547e7bdeed5a0` passes 23,487 regional
host checks across both modules, including 15,105 object checks, plus the
277 retained-course object checks. Actual generated regional doors expose
the 12 compact puzzle patterns and all 42 families across seeds.

The final positive-health native bundle passes 167/167 checks across five
groups. It verifies all 42 families' allocation/pixel uploads and representative
real push, pressure, Cape/Minish refusal, copies, reflection, water/weather,
sword/arrow/Pacci and fire contacts. It does not claim native reaction tests
for every family solely from sprite coverage. Each substantive case uses a
fresh seeded core, requires GS_PLAY and HP > 0, and aborts on depleted health.
Loadout/ammunition/skills, standing/navigation, player protection and
decreasing gilt to 0 for isolated cache accounting are explicit fixtures.
Player HP, completion/fusion/claim flags, terrain, enemy state and pixels
are not assigned.

The [main native report](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/regional-handoff-review/validation/mechanisms/report.json)
and the [full scope and ROM/harness identity](REGIONAL_MECHANISMS.md) identify
the proof. Workspace originals are
`/workspace/setup/regional-integration/mechanisms-live-c4/{main,fields,lily,lava,cream}/report.json`.
Earlier depleted-health diagnostic runs are invalidated.

## Historical compatibility courts

The Challenge desk reaches four mechanism courts, independently of the
existing forest, Drain and mystery rooms. They use native32px canvases
with16–28px object silhouettes and their own small streamed-frame pool.
`handoff_events` exclusively dispatches build/enter/pre/update/draw/tool,
collision and completion hooks. Every moving item is a live world object;
source artwork sheets are not evidence of runtime behavior.

The mechanical court offers movable statues, graves, furniture and rocks,
pressure switches, pull/push/hit/heavy levers, and lever, metal, light
and battle doors. R plus a direction moves props at 0.5 pixels per update.
Furniture cannot block the south exit. Two guardians control the battle
door. Bloom and movable objects can press the same pressure plates.

The crossing court offers floating rafts, lava platforms, lily pads,
steam vents, fans, a launch whirlwind and circling bars/fire. Platforms
move and carry supported feet; a root floor hook distinguishes their actual
footprint from the pit/water underneath. Native hazard tiles belong to the
annex pack, avoiding an unloaded global tile's black fallback. Broad ice,
swamp, dust, shallow water and crumbling-floor stations expose their real
surface verbs without modifying old areas.

The hidden court offers an inspectable hidden ladder, a watered beanstalk,
paired warps, delayed trapdoors, a rotating trapdoor, a lever-appearing bridge
and a three-phase weather vane. Weather adds physical wind or native rain;
its draw pass allocates no effects. A physically enclosed Minish pocket has
a 4-pixel gap and a visible portal. Push the statues onto the two outer
plates and stand on the middle one.

The tool court offers a pot that the Spatula flips, a clod to launch
through the existing thrown-object physics, timed torches, eye/light/hit
switches, a jar-shaped Minish portal, soft soil, weakened stone,
spring holes, ice and a water sprout. A32px ice block melts under fire or
mineral water; a frozen flower thaws and offers a single healing use;
a barrel's web burns or vacuums away. A narrow directional light ray hurts
an unprotected player; the Mirror Shield facing the beam reflects it to a
receiver. Downstairs and a visibly distinct destination hole form a pair:
travel validates a dry, unblocked landing before an actual falling arc,
instead of applying damaging-pit behavior to a fake destination.

`art/handoff_objects.py` adds42mechanism families with idle/active native
frames and a tiny8px rain/leaf/ray family. It never reads or changes old
sprite pixels. Each course uses at most24objects and reserves16OBJ tiles
per present object, with frame uploads in the existing VBlank item stream.
The new object records and cold course state live in EWRAM; old fast-memory
buffers are unchanged.

These courses preserve the handoff's interactive categories. They are
original adaptations, not a claim that every vanilla cinematic prop or
object subtype has been recreated one for one. ARM syntax checks and the
integrated mGBA review distinguish code-connected behavior from actions
observed in the emulator.

`python tools/handoff_objects_host.py --out OUT` executes the actual course C
against explicit room/input spies. Its checks cover all four course bounds,
exact 32-update/16px pushing, exit reservation, pressure plates, fire/mineral
versus ordinary water on ice, thawing and suction,180/240update timers, the
actual three-row appearing bridge, reflected-ray receiver contact and inert
hooks after reset. The fixture does not establish rendering quality or GBA
performance; `handoff_objects_native.py` records the real emulator separately.

Final release3 qualification: all95item/object native checks pass; see
[evidence and exact ROM hash](evidence/items-objects/README.md).
