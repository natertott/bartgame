"""Native reboot metatiles: one painter, stable gameplay contracts."""
import json
from pathlib import Path
import reboot_terrain
import sewer_concepts as SC
import forest_concepts as FC

CONTRACTS=json.loads((Path(__file__).with_name('reboot_contracts.json')).read_text())
TYPES=CONTRACTS['types']
SOLID_TYPES={'SOLID','THORN','CRACK','WEB','DOOR','TORCH','TORCH_LIT','CHEST','CHEST_OPEN',
             'LIFT1','LIFT2','LEDGE_N','LEDGE_E','LEDGE_S','LEDGE_W'}

def default_coll(kind):
    return 15 if kind in SOLID_TYPES else 0

METATILES=reboot_terrain.build()
FOREST_OWNERS = {}
if FC.VARIANT:
    for mt in METATILES:
        count = len(mt['frames']) if 'frames' in mt else 1
        painted = [FC.tile(mt['name'], phase) for phase in range(count)]
        if painted[0] is None:
            assert all(frame is None for frame in painted)
            # Preserve the existing white sparkle RGB as well as its pixels.
            # Terrain stone is restyled; this BG-only bank retains its inks.
            if mt['name'] == 'sparkle_white':
                mt['pal'] = 'forest_obj_stone'
            continue
        assert all(frame is not None for frame in painted), mt['name']
        assert len({frame[1] for frame in painted}) == 1, mt['name']
        frames = []
        for image, bank, owner in painted:
            assert image.size == (16, 16), mt['name']
            frames.append(FC.rows(image))
        mt['pal'] = painted[0][1]
        mt.pop('qpals', None)
        if 'frames' in mt:
            mt['frames'] = frames
        else:
            mt['art'] = frames[0]
        FOREST_OWNERS[mt['name']] = painted[0][2]
if SC.VARIANT and SC.VARIANT != 9:
    import sewer_concepts_terrain as SCT
    for mt in METATILES:
        if not mt['name'].startswith(('sw_', 'swh_')):
            continue
        count=len(mt['frames']) if 'frames' in mt else 1
        frames=[]
        for phase in range(count):
            image=SCT.paint(mt['name'],phase,SC.RECIPE)
            assert image.mode=='P' and image.size==(16,16),(mt['name'],image.mode,image.size)
            assert set(image.getdata())<=set(range(16)),mt['name']
            frames.append(reboot_terrain.rows(image))
        if 'frames' in mt:mt['frames']=frames
        else:mt['art']=frames[0]
        mt['pal']='drain'
import mystery_puzzles
CHAMBER_PROPS = mystery_puzzles.repaint(METATILES)
assert len(METATILES)==len(CONTRACTS['tiles'])
COVERAGE=[]
for expected,painted in zip(CONTRACTS['tiles'],METATILES):
    assert painted['name']==expected['name'],(expected['name'],painted['name'])
    for field in ('type','coll','prop'):
        actual=painted.get(field,default_coll(painted['type']) if field=='coll' else 0)
        assert actual==expected[field],(painted['name'],field,actual,expected[field])
    frames=painted.get('frames') or [painted['art']]
    assert len(frames)==expected['frames'],painted['name']
    owner='sewer_concepts_terrain' if SC.VARIANT and SC.VARIANT != 9 and painted['name'].startswith(('sw_','swh_')) else 'reboot_terrain'
    owner=FOREST_OWNERS.get(painted['name'], owner)
    if painted['name'] in CHAMBER_PROPS:
        owner='mystery_puzzles'
    COVERAGE.append({'name':painted['name'],'owner':owner,'frames':len(frames),
                     'material':painted['pal'],'glitter':bool(painted.get('glitter'))})

# Final room pictures have placement-specific identities. Their physical
# metadata remains the source cell's metadata, and original IDs stay stable.
if SC.VARIANT == 9:
    import sewer_final as SF
    import sewer_final_contracts as SFC
    original = {mt['name']: mt for mt in METATILES}
    for clone in SFC.CLONES:
        mt = dict(original[clone['source']])
        mt['name'] = clone['name']
        mt['qpals'] = SF.quarter_palettes(clone['name'])
        mt['pal'] = mt['qpals'][0]
        mt.pop('art', None)
        mt.pop('frames', None)
        count, speed = SF.frame_spec(clone['layer'], clone['x'], clone['y'])
        assert 1 <= count <= 255 and 1 <= speed <= 255, (clone['name'], count, speed)
        frames = []
        for phase in range(count):
            image = SF.paint(clone['name'], phase)
            assert image.mode == 'P' and image.size == (16, 16), clone['name']
            assert set(image.getdata()) <= set(range(16)), clone['name']
            frames.append(reboot_terrain.rows(image))
        if count > 1:
            mt['frames'] = frames
            mt['anim_speed'] = speed
        else:
            mt['art'] = frames[0]
        for field in ('type', 'coll', 'prop'):
            actual = mt.get(field, default_coll(mt['type']) if field == 'coll' else 0)
            assert actual == clone[field], (clone['name'], field, actual, clone[field])
        METATILES.append(mt)
        COVERAGE.append({'name': mt['name'], 'owner': 'sewer_final', 'frames': count,
                         'material': mt['pal'], 'qpals': mt['qpals'], 'glitter': bool(mt.get('glitter')),
                         'source': clone['source'], 'placement': [clone['layer'], clone['x'], clone['y']]})

FOREST_V2_TOPOLOGY = None
if FC.VARIANT >= 6:
    import forest_concepts_v2_topology as F2T
    FOREST_V2_TOPOLOGY = F2T.append(METATILES, COVERAGE, FC.LOCAL_VARIANT)

FOREST_COHESION_TOPOLOGY = None
if FC.COHESION_ROUND:
    import forest_cohesion_topology as FCT
    FOREST_COHESION_TOPOLOGY = FCT.append(METATILES, COVERAGE)
    FOREST_V2_TOPOLOGY['specs'].extend(FOREST_COHESION_TOPOLOGY['specs'])

# Additive areas keep every previous semantic and metatile identifier stable.
import cream_terrain
TYPES = list(TYPES) + ['CLIMB']
METATILES.extend(cream_terrain.METATILES)
import handoff_items
METATILES.extend(handoff_items.SURFACE_METATILES)
import handoff_mobility
METATILES.extend(handoff_mobility.METATILES)
import handoff_shapes
METATILES.extend(handoff_shapes.METATILES)
METATILES.extend(handoff_mobility.FIELD_METATILES)
if cream_terrain.VARIANT >= 6:
    import cream_depth_assets
    METATILES.extend(cream_depth_assets.METATILES)
if cream_terrain.VARIANT >= 7:
    import cream_polish_assets
    METATILES.extend(cream_polish_assets.METATILES)
if cream_terrain.VARIANT == 12:
    import cream_wall_faces
    TYPES.append('CREAM_WALL')
    METATILES.extend(cream_wall_faces.METATILES)

import cream_trial_art
METATILES.extend(cream_trial_art.METATILES)
for mt in cream_trial_art.METATILES:
    COVERAGE.append({'name': mt['name'], 'owner': 'cream_trial_art',
                     'frames': len(mt.get('frames') or [mt['art']]),
                     'material': mt['pal'], 'glitter': False})

METATILES.extend(mystery_puzzles.METATILES)
for mt in mystery_puzzles.METATILES:
    COVERAGE.append({'name': mt['name'], 'owner': 'mystery_puzzles',
                     'frames': len(mt.get('frames') or [mt['art']]),
                     'material': mt['pal'], 'glitter': False})

# Render-only chamber art follows all logical IDs.
import reboot_chambers
reboot_chambers.append(METATILES, COVERAGE)
