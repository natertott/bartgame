"""Select 48×48 dialogue portraits and their matching OBJ palettes together."""
import dialogue_portraits as cast
import forest_concepts as FC
import sewer_concepts as SC
from reboot_ui import FACES as BASE_FACES

W = H = 48
PRODUCTION = {}
if SC.VARIANT == 9 or FC.COHESION_ROUND:
    PRODUCTION['bloom_surprised'] = cast.BLOOM
if SC.VARIANT == 9:
    PRODUCTION.update(peddler=cast.PEDDLER, gatekeeper=cast.WIZARD)
if FC.COHESION_ROUND:
    PRODUCTION.update(hermit=cast.SNAIL, nun=cast.MOTH, gardener=cast.BEETLE)


def _study(image, colors):
    """Convert an earlier concept's indexed image to the face sheet format."""
    assert image.mode == 'P' and image.size == (W, H)
    palette = [(format(k, 'x'), tuple(bytes.fromhex(colors[k][1:]))) for k in range(1, 16)]
    rows = [row.replace('0', '.') for row in FC.rows(image)]
    return palette, rows


def _select(name, palette, rows):
    if name in PRODUCTION:
        palette, rows = PRODUCTION[name]
        indices = str.maketrans({key: format(i, 'x') for i, (key, _) in enumerate(palette, 1)})
        return [(k.translate(indices), c) for k, c in palette], [r.translate(indices) for r in rows]
    if SC.VARIANT and name in ('peddler', 'gatekeeper'):
        import sewer_concepts_npcs as keepers
        style = SC.RECIPE['peddler' if name == 'peddler' else 'wizard']
        colors = keepers.peddler_palette if name == 'peddler' else keepers.wizard_palette
        return _study(keepers.portrait(style, name), colors(style))
    if FC.VARIANT and name in ('hermit', 'nun', 'gardener'):
        folk = FC.folk_painter()
        return _study(folk.portrait(name, FC.ENV_VARIANT), folk.portrait_palette(name, FC.ENV_VARIANT))
    return palette, rows


FACES = [(name, *_select(name, palette, rows)) for name, palette, rows in BASE_FACES]


def apply_sprites(sheets, coverage):
    """Pad for 64×64 hardware sprites without shifting the dialogue anchor."""
    frames = next(s for s in sheets if s['name'] == 'face')['frames']
    assert list(frames) == [name for name, _, _ in FACES]
    for name, palette, rows in FACES:
        assert len(palette) == 15 and len(rows) == H and all(len(row) == W for row in rows)
        frames[name] = [row.replace('.', '0').ljust(64, '0') for row in rows] + ['0' * 64] * 16
    for row in coverage:
        if row['sheet'] == 'face' and row['frame'] in PRODUCTION:
            row['owner'] = cast.__name__
