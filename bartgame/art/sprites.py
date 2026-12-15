"""Every current sprite family is authored by the native reboot painters.

The contract file supplies identifiers and ordering, never reference pixels.
Missing families or frames are errors rather than old-art fallbacks.
"""
import json
import os
from pathlib import Path
import reboot_actors
import reboot_items
import reboot_ui
import sewer_concepts as SC

CONTRACTS=json.loads((Path(__file__).with_name('reboot_contracts.json')).read_text())
VALID_SHAPES={(8,8),(16,16),(32,32),(64,64),(16,8),(32,8),(32,16),(64,32),
              (8,16),(8,32),(16,32),(32,64)}
SHEETS=[]
COVERAGE=[]
owned={}
for module in (reboot_actors,reboot_items,reboot_ui):
    provided=module.build_sheets(CONTRACTS)
    assert isinstance(provided,dict),module.__name__
    for name,sheet in provided.items():
        assert name not in owned,('two sprite owners',name)
        owned[name]=(module.__name__,sheet)

def take(name,order=None):
    owner,sheet=owned.pop(name)
    assert sheet['name']==name
    assert (sheet['w'],sheet['h']) in VALID_SHAPES,(name,sheet['w'],sheet['h'])
    if order is not None:
        assert set(sheet['frames'])==set(order),(name,set(sheet['frames'])^set(order))
        sheet['frames']={frame:sheet['frames'][frame] for frame in order}
    for frame,rows in sheet['frames'].items():
        assert len(rows)==sheet['h'] and all(len(row)==sheet['w'] for row in rows),(name,frame)
        assert set(''.join(rows))<=set('.0123456789abcdef'),(name,frame)
        COVERAGE.append({'sheet':name,'frame':frame,'owner':owner,'canvas':[sheet['w'],sheet['h']]})
    SHEETS.append(sheet)

for contract in CONTRACTS['sheets']:
    assert contract['name'] in owned,('unpainted family',contract['name'])
    take(contract['name'],contract['frames'])
for name in ('huditems','glitter'):
    assert name in owned,('missing new family',name)
    take(name)
assert not owned,('unregistered new families',sorted(owned))

# Enemy alternatives retain all physical IDs and append presentation poses.
# Profile11 is the selected production set; zero retains pre-selection art.
import enemy_studies as ENEMY_STUDIES
ENEMY_VARIANT = ENEMY_STUDIES.VARIANT
ENEMY_STUDIES.apply(SHEETS, COVERAGE)

# Optional environment props share their ground/carry identity, while enemy,
# Bloom, equipment and UI source frames retain their selected artwork.
import forest_concepts as FOREST_CONCEPTS
FOREST_CONCEPTS.apply_sprites(SHEETS, COVERAGE)
FOREST_LANDMARK_SHEET = None
if FOREST_CONCEPTS.VARIANT >= 6:
    F2P, _ = FOREST_CONCEPTS.painters()
    local_variant = FOREST_CONCEPTS.ENV_VARIANT
    chest = next(sheet for sheet in SHEETS if sheet['name'] == 'interactivechest')
    for frame in ('wooden_b_closed', 'wooden_b_open'):
        image, bank = F2P.paint_frame('interactivechest', frame, local_variant)
        assert image.mode == 'P' and image.size == (32, 32), frame
        chest['frames'][frame] = FOREST_CONCEPTS.rows(image)
        chest['frame_pal'][frame] = bank
        COVERAGE.append({'sheet': 'interactivechest', 'frame': frame,
                         'owner': F2P.__name__, 'canvas': [32,32],
                         'forest_concept': FOREST_CONCEPTS.VARIANT})
    frames, banks = {}, {}
    for frame in ('relic', 'shrine_available', 'shrine_spent', 'keylock'):
        image, bank = F2P.landmark(frame, local_variant)
        assert image.mode == 'P' and image.size == (16,32), frame
        frames[frame] = FOREST_CONCEPTS.rows(image); banks[frame] = bank
        COVERAGE.append({'sheet': 'forestlandmark', 'frame': frame,
                         'owner': F2P.__name__, 'canvas': [16,32],
                         'forest_concept': FOREST_CONCEPTS.VARIANT})
    FOREST_LANDMARK_SHEET = {'name':'forestlandmark','w':16,'h':32,'pal':banks['relic'],
                            'frames':frames,'frame_pal':banks}

# HUD0 preserves the historical ten-pixel drawings; HUD1 uses the separately
# authored native15–16px paintings installed by reboot_items above.
import ui_studies as UI_STUDIES
HUD_VARIANT=int(os.environ.get('BART_HUD','1'))
assert HUD_VARIANT in (0,1), ('BART_HUD must be0..1',HUD_VARIANT)
for sheet in SHEETS:
    if sheet['name'] == 'huditems' and not HUD_VARIANT:
        for frame in sheet['frames']:
            image = UI_STUDIES.hud_icon(frame)
            assert image.mode == 'P' and image.size == (16, 16), frame
            assert set(image.getdata()) <= set(range(16)), frame
            sheet['frames'][frame] = [
                ''.join(format(image.getpixel((x, y)), 'x') for x in range(16))
                for y in range(16)]
for row in COVERAGE:
    if row['sheet'] == 'huditems':
        row['owner'] = 'hud_gilt_items' if HUD_VARIANT else 'ui_studies'
        row['hud_variant'] = HUD_VARIANT
        row['ui_study'] = UI_STUDIES.VARIANT

if HUD_VARIANT:
    for row in COVERAGE:
        if row['sheet'] in ('items','pick32','icon32','huditems'):
            row['owner']='hud_gilt_items'
            row['hud_variant']=HUD_VARIANT

# Drain studies and the production keepers share streamed canvases and frame IDs.
if SC.VARIANT:
    import sewer_concepts_npcs as SCN
    def concept_rows(image):
        assert image.mode=='P' and set(image.getdata())<=set(range(16))
        return [''.join(format(image.getpixel((x,y)),'x') for x in range(image.width))
                for y in range(image.height)]
    if SC.VARIANT == 9:
        import reboot_folk as keepers
        painters = {'peddler_head': keepers.peddler_head, 'peddler_body': keepers.peddler_body,
                    'gatekeeper': keepers.wizard, 'wisp': keepers.flame}
    else:
        from functools import partial
        keepers = SCN
        painters = {'peddler_head': partial(SCN.peddler_head, SC.RECIPE['peddler']),
                    'peddler_body': partial(SCN.peddler_body, SC.RECIPE['peddler']),
                    'gatekeeper': partial(SCN.wizard, SC.RECIPE['wizard']),
                    'wisp': partial(SCN.flame, SC.RECIPE['wizard'])}
    for sheet in SHEETS:
        if sheet['name'] in painters:
            painter = painters[sheet['name']]
            for name in sheet['frames']:
                image=painter(name)
                assert image.size==(sheet['w'],sheet['h']),(sheet['name'],name,image.size)
                sheet['frames'][name]=concept_rows(image)
            if sheet['name']=='peddler_body':
                # A second resting pose compresses the upper body with the
                # existing head bob while keeping all original act IDs intact.
                name='breathe'
                assert name not in sheet['frames'] and len(sheet['frames'])==14
                image=painter(name)
                assert image.size==(32,32),(sheet['name'],name,image.size)
                sheet['frames'][name]=concept_rows(image)
                if 'frame_pal' in sheet:
                    sheet['frame_pal'][name]=sheet['frame_pal']['rest']
                COVERAGE.append({'sheet':'peddler_body','frame':name,
                                 'owner':'sewer_concepts_npcs','canvas':[32,32],
                                 'sewer_concept':SC.VARIANT})
    for row in COVERAGE:
        if row['sheet'] in painters or row['sheet']=='face' and row['frame'] in ('peddler','gatekeeper'):
            row['owner'] = keepers.__name__ if row['sheet'] in painters else SCN.__name__
            row['sewer_concept']=SC.VARIANT

# Match the final dialogue frames to the selected speaker palettes.
import faces
faces.apply_sprites(SHEETS, COVERAGE)

# Step-and-cut is the approved production swing. Explicit BART_SWING values
# retain the comparison profiles and the pre-selection legacy path (0).
SWING_VARIANT=int(os.environ.get('BART_SWING','3'))
assert 0<=SWING_VARIANT<=5,('BART_SWING must be 0..5',SWING_VARIANT)
SWING_PROFILE=None
SWING_GEOMETRY=None
if SWING_VARIANT:
    import sword_studies
    SWING_PROFILE=sword_studies.profile(SWING_VARIANT)
    SWING_GEOMETRY=sword_studies.geometry(SWING_VARIANT)
    for sheet_name,painter,palette in (('hero',sword_studies.body_frame,'hero'),
                                       ('bloomfx',sword_studies.fx_frame,'iron')):
        sheet=next(s for s in SHEETS if s['name']==sheet_name)
        for face in ('n','e','s','w'):
            for phase in range(8):
                frame='study_%s%d'%(face,phase)
                assert frame not in sheet['frames']
                image=painter(SWING_VARIANT,face,phase)
                assert image.size==(32,32),(sheet_name,frame,image.size)
                sheet['frames'][frame]=sword_studies.ink_rows(image)
                if 'frame_pal' in sheet:
                    sheet['frame_pal'][frame]=palette
                COVERAGE.append({'sheet':sheet_name,'frame':frame,'owner':'sword_studies',
                                 'canvas':[32,32],'study':SWING_VARIANT})

# The fixed BG map reuses its north-bank floor IDs elsewhere. A tiny shared
# decorative OBJ strip supplies a continuous handrail without changing that
# layout or painting bars onto unrelated floor cells.
if SC.VARIANT:
    import sewer_concepts_terrain as SCT
    if SC.VARIANT == 9:
        import sewer_final as SF
        image = SF.rail_sprite() if hasattr(SF, 'rail_sprite') else SCT.rail_sprite(2)
    else:
        image=SCT.rail_sprite(SC.RECIPE['metal'])
    assert image.mode=='P' and image.size==(16,8),('sewerrail',image.mode,image.size)
    SHEETS.append({'name':'sewerrail','w':16,'h':8,'pal':'fx',
                   'frames':{'rail':concept_rows(image)}})
    COVERAGE.append({'sheet':'sewerrail','frame':'rail','owner':'sewer_concepts_terrain',
                     'canvas':[16,8],'sewer_concept':SC.VARIANT})

# Append after the historical final Drain strip so every previous sheet ID stays stable.
if FOREST_LANDMARK_SHEET is not None:
    SHEETS.append(FOREST_LANDMARK_SHEET)

# Approved mechanic additions append without renumbering older sheets.
import enemy_prototypes
for sheet in enemy_prototypes.build_sheets():
    SHEETS.append(sheet)
    for frame in sheet['frames']:
        COVERAGE.append({'sheet': sheet['name'], 'frame': frame,
                         'owner': 'enemy_prototypes', 'canvas': [16, 16],
                         'production': True})

from arcade_cabinet import build_sheet as arcade_sheet
SHEETS.append(arcade_sheet())
for frame in SHEETS[-1]['frames']:
    COVERAGE.append({'sheet': 'arcade', 'frame': frame, 'owner': 'arcade_cabinet',
                     'canvas': [32, 64], 'production': True})

import cream_actors
import handoff_items
import handoff_enemies
import handoff_events
import handoff_mobility
import handoff_objects
import trading_card_assets
for owner,module in (('cream_actors',cream_actors),('handoff_items',handoff_items),
                     ('handoff_enemies',handoff_enemies),('handoff_events',handoff_events),
                     ('handoff_mobility',handoff_mobility),('handoff_objects',handoff_objects),
                     ('trading_card_assets',trading_card_assets)):
    for sheet in module.build_sheets():
        SHEETS.append(sheet)
        for frame in sheet['frames']:
            COVERAGE.append({'sheet':sheet['name'],'frame':frame,'owner':owner,
                             'canvas':[sheet['w'],sheet['h']],'production':True})
