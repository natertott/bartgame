# Field art comparisons

Both boards use mGBA captures at seed `0xB4A7`. The comparison ROMs are review snapshots. Each column pairs a named scene with its earlier version above it.

## Sprites

Bloom's joined petal planes read in a side swing and hold together during a roll. Quill Moth's body separates from its bright wings, and the stronger pink lobes define the Blight Heart around its transparent split. All four pairs use 45×48 pixel crops from live 240×160 frames, enlarged at 3× with nearest-neighbor scaling. [Sprite comparison](sprite-comparison.png)

| Scene | Before frame | After frame |
| --- | --- | --- |
| Bloom's east swing | `baseline-poses/bloom-sword-right.png` | `dev/poses/bloom-sword-right.png` |
| Bloom's roll | `baseline-poses/bloom-roll.png` | `dev/poses/bloom-roll.png` |
| Quill Moth flight | `enemies/live-before/flyer-behavior/frame-279.png` | `enemies/live-after/flyer-behavior/frame-140.png` |
| Blight Heart pulse | `enemies/live-before/boss-ring.png` | `enemies/live-after/boss-ring.png` |

Before ROM SHA-256 `e7dcc0fa3571a4703cfb10e36f09032fae1c4cad42586100ffcc6f59e824a9fc`. After ROM SHA-256 `9f609b26c31c91bfbe82f68749e93a3f782d992ed16d6123bd0051dc152caa49`. Bloom was positioned on a practice floor and moved with controller inputs. Enemy captures used generated encounters with logged player position, health and inventory fixtures. The animation states ran in the emulator. The Forest generation changed between those builds, so the background may differ.

## Regions

The Drain shows cooler masonry with damp stone around the grate. The same Forest clearing shows warmer earth against a deeper green canopy. Cream's ivory ledges and blue-slate face make the ascent distinct. Each panel is a complete native 240×160 frame at 1×. [Region comparison](region-comparison.png)

| Scene | Before frame | After frame |
| --- | --- | --- |
| The Drain grate | `dev/forest/drain_control.png` | `regions/forest/drain_control.png` |
| The Blighted Forest cave clearing | `dev/forest/forest_09_stage2.png` | `regions/forest/forest_09_stage2.png` |
| The Curdled Cream ascent | `world-playfeel/cream-critical/wall-climb-start.png` | `regions/cream/wall-climb-start.png` |

Before ROM SHA-256 for the Drain and Forest `9f609b26c31c91bfbe82f68749e93a3f782d992ed16d6123bd0051dc152caa49`. Before ROM SHA-256 for Cream `db5f50af9b9a419f280e1da93505e42dde948bd231f28739b6882ee336d11bcb`. The three after frames use ROM SHA-256 `823098a9edbb716ccb72893ad75a0b4b4ea859c96c5b7e3bc89d79fb567d095c`. Forest room 9 has the same geometry hash in both captures. The Cream ascent comes from a targeted Grip Bracelet test with logged room entry and player placement.
