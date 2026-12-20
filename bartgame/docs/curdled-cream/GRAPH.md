# The Curdled Cream: a directed terrace puzzle

The Curdled Cream generates 16 rooms on a 4 × 4 map. Each room has a lower
terrace and an upper terrace separated by a cliff. The 32 graph nodes identify
those physical components, and the room builder paints their actual routes.
The Forest generates its own map and uses separate progress state.

## Traversal vocabulary

- WALK joins equal terraces in horizontally adjacent cells.
- CLIMB ascends a local climbable face, or joins an upper terrace to the
  lower terrace in the cell directly above. A missing edge means a genuinely
  unscalable wall, not an invisible transition trigger.
- DROP reverses a local/one-row ascent as a one-way jump. A LONG_DROP edge
  instead joins an upper terrace to a lower terrace two or three complete
  map rows below, in the same column. Its landing component is
  explicit. These are not ordinary bidirectional maze corridors.
- CAVE pairs join separated cell/components. The required cave replaces a
  broken surface route; the old surface segments become content branches.
  A second cave pair, available after all capabilities, makes a long descent
  revisitable. Each component has at most one cave mouth.

North is up. Entry is on a seeded bottom-row lower terrace. The boss always
occupies a seeded top-row upper terrace, with a dedicated broad arena in the
room builder. All four top-row peak columns occur. Geometry and content
placement own the physical fighting floor and approach clearances.

## Mission and construction

1. Build a seeded tree over the 32-component cliff grid using only local,
   lateral and adjacent-row connections.
2. Cut an entry-to-peak connection and reconnect its sides with a real
   multi-row downward jump. Its return cave initially requires all tools.
3. Graft a nonlocal cave onto the directed mission route, cutting the old
   surface route so the cave is meaningful. It cannot bypass the long jump.
4. Three route cuts divide the graph into four capability stages. The long
   descent is one cut and occurs before the last capability, preventing its
   late cave from bypassing the first required jump. Every edge crossing a
   stage boundary receives the corresponding capability requirements.
5. Put each mission reward inside its own earlier reachable stage. Prefer a
   short branch/detour rather than an on-route handout. All dead ends receive
   a chest, cache, healing, NPC, mission or boss purpose beyond an empty floor.
6. Check the actual directed graph/capability state space. Retry at most 36
   candidate constructions; after that copy a solved ROM certificate and run
   the same validator. There is no unbounded fallback generation loop.

The capability bits are Blightseeds, Grail Lamp and Petal Cloak **plus Spatula**. The runtime maps
actual ownership to these bits; a Forest cape alone does not satisfy the last
proof. A player already carrying a tool may use it normally. Mission sites
still carry their content and grant missing capabilities. `cream_collect_tokens`
is the solver's abstraction of *completing* a reachable task, not permission to
award a prize merely because the player entered its room. The game should call
`cream_reward_bit(node)` only when that site's actual objective is completed.

## Solver guarantee

The 256 possible states are `(terrace node, capability mask)`. Forward search
starts from each of the eight possible inherited inventories, collecting a
mission's reward when its prior capability requirements are satisfied.
Reverse search from the peak with all capabilities marks winning states.
Every reachable state must also be winning: an allowed one-way descent or cave
cannot strand the player away from a required missing capability. With full
capabilities, all 32 physical components must be reachable.

`cream_solution()` returns a shortest legal capability-acquiring witness. Its
node list includes revisits, so required distance includes real detours and
backtracking. It returns the required output length; callers must supply that
many bytes before using the output. The generator admits at least 18 crossings. In the 100,000-seed sweep, routes took 18–38 crossings
and visited 9–14 distinct rooms.

This proves the graph, not a separate picture of the graph. The room builder
must flood its actual collision tiles from each landing to its promised
ports, cave fronts, climb stripes and mission sites, with the matching tools.
Enemy spawns counted by a room-clear objective must remain on the player's
current terrace component. A graph test alone cannot establish these physical
contracts or substitute for real mGBA traversal.

## Storage and API

`CreamWorld` is 896 bytes in EWRAM. It holds 32 degrees, at most six four-byte
edges per component, stage/content arrays, 16 corruption values and compact
route metrics. It consumes no global gameplay RNG and stores no complete tile
maps. Corruption is0 fresh,1 sick,2 deep; entry is0 and the peak is2.
Room images regenerate from the area seed; persistent visited/claimed/cleared
flags belong to the game's save extension, rather than this generated graph.

`cream_generate(seed)` and `cream_generate_certified(seed)` return validation
success. `cream_edge(node,index)` exposes the exact target, verb, capability
mask and LONG_DROP/LATE_SHORTCUT/MISSION_GATE flags. `cream_node`, `cream_cell`
and `cream_terrace` convert addresses without inventing room-center landings.
The maximum generation attempt count is 36; the certificate is ROM data in
`cream_world_fallback.inc` and is independently exercised by the host tests.

## Save continuity

Current checkpoints store the compact-map format in base version 3 and
extension version 5. The extension keeps the published field offsets and
reserved array lengths. Local visits, open edges, used fixtures and room
coordinates from the old 5 × 5 maps are tied to that layout. Continuing a
legacy checkpoint starts from the Drain and generates the compact maps from
the original seed. Inventory, earned trial rewards, trading cards, trades and
trophy progress remain available. The upcoming regional objective is dealt
against the regenerated locations.

## Measured host and native evidence

`tools/cream_graph_review.py` ran the actual C generator across 100,000 seeds
and independently solved the first 1,000 graphs for every inherited inventory.
All four peak columns occurred. There were 96,730 two-row descents, 3,270
three-row descents and 1,401 certified fallbacks. All cases passed the state
solver. The certificate also passed at six explicit seeds.

The profile-0 collision adapter in `tools/cream_room_batch_review.py` ran
32,000 actual C rooms across 2,000 seeds and checked 126,000 route triggers
and landings. The production build was exercised separately in mGBA. Its
atlas cursor reached every room, stopped at all four edges and preserved the
live room across zoom and return. Seed 74 performed its three-row fall through
cells 1, 5, 9 and 13 after earning the first two Cream trial rewards. Native
checkpoint review earned a trading card in the 5 × 5 ROM and cold-continued
that save twice in the compact build, including a fresh compact checkpoint.

```sh
python3 tools/cream_graph_review.py \
  --out /path/to/cream-graph-review --seeds 100000 --independent 1000
```

## Independent generator equivalence

`tools/cream_world_twin.py` independently generates the same graph in Python.
It uses explicit unsigned 32-bit xorshift and mixing arithmetic, preserves
candidate/rejection and reservoir order, and serializes the record manually.
Expected generation never calls C or reads/parses its output or source. Its
capability validator independently enumerates canonical states and reverse
edges instead of reproducing C's incoming-node/mask-inversion algorithm.

The comparison passed 1,000 generated seeds and six explicit certified
fallbacks, covering all 896 bytes of each C record for 901,376 bytes total.
Nineteen generated cases used the checked fallback. The Python model rebuilds
the certificate from shape seed `0xadffadb9` and content seed 0 before applying
the requested run seed. This qualifies the sampled graph and save-independent
struct layout. Native gameplay uses separate input and rendering checks.

```sh
python3 tools/cream_world_twin.py \
  --out /path/to/cream-python-twin --seeds 1000
```
