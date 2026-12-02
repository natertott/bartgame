"""Original indexed sprite artwork in the engine's sheet and frame order."""

import pack
import refresh_enemies
import refresh_folk
import refresh_hero
import refresh_items
import sw_folk
import ui_kit


SHEETS = []

# The engine counts across the directional clips. The pack's hero strip
# is laid out for artwork editing and has a different order.
HERO_ORDER = '''
    idle_s walk_s1 walk_s2 idle_n walk_n1 walk_n2 idle_e walk_e1 walk_e2
    atk_s atk_n atk_e atk_s1 atk_n1 atk_e1 atk_s3 atk_n3 atk_e3
    roll_1 roll_2 roll_3 roll_4 roll_5 roll_6 roll_7 hurt_s hurt_n hurt_e
    jump_s jump_n jump_e itemget
    carry_s carry_s1 carry_s2 carry_n carry_n1 carry_n2 carry_e carry_e1 carry_e2
    drown_1 drown_2 drown_3 fall_1 fall_2 fall_3 guard_s guard_n guard_e
'''.split()


def add_sheet(name, pal, w, h, frames, order=None):
    order = list(frames if order is None else order)
    assert set(frames) == set(order), (name, sorted(set(frames) ^ set(order)))
    ordered = {frame: frames[frame] for frame in order}
    for frame, rows in ordered.items():
        assert len(rows) == h and all(len(row) == w for row in rows), (name, frame)
    SHEETS.append({'name': name, 'pal': pal, 'w': w, 'h': h, 'frames': ordered})


refresh_frames = {
    'hero': refresh_hero.FRAMES,
    **refresh_items.FRAMES,
    **refresh_enemies.FRAMES,
    **refresh_folk.FRAMES,
}
for name in ('hero', 'sword', 'shield', 'items', 'beetle', 'bat', 'slime', 'spitter',
             'knight', 'ksword', 'fx', 'proj', 'npc', 'boss', 'lift', 'arrow', 'mouth',
             'marks', 'dots', 'cursor', 'pick32', 'icon32'):
    layout = pack.META['sheets'][name]
    order = HERO_ORDER if name == 'hero' else layout['frames']
    add_sheet(name, layout['group'], layout['w'], layout['h'], refresh_frames[name], order)

add_sheet('uimarks', 'uikit', 8, 8, {k: ui_kit.obj_rows(v) for k, v in ui_kit.OBJ_MARKS.items()})


def face_frame(pal, rows):
    """Pack a 48x48 portrait into the runtime's 64x64 sprite."""
    idx = {key: format(i + 1, 'x') for i, (key, _) in enumerate(pal)}
    assert len(rows) == 48 and all(len(row) == 48 for row in rows)
    return [''.join('.' if ch == '.' else idx[ch] for ch in row) + '.' * 16
            for row in rows] + ['.' * 64] * 16


add_sheet('face', 'portrait', 64, 64,
          {name: face_frame(pal, rows) for name, pal, rows in refresh_folk.FACES},
          ('bloom_surprised', 'peddler', 'gatekeeper', 'hermit', 'nun', 'gardener'))

for name, pal, w, h, frames in sw_folk.SHEETS:
    add_sheet(name, pal, w, h, refresh_frames[name], frames)
