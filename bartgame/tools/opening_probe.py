"""Play the full opening and skip it with real button edges in mGBA.

Run after make. Compare each unfaded exposure to the source art at RGB555
precision, including both VRAM pages and all scene changes.
"""
from pathlib import Path
import sys

import probe as P

sys.path.insert(0, str(Path(P.ROOT) / 'art'))
import opening

DISPLAY = 0x04000000
OAM = 0x07000000
BADGE_INTERIOR = (208, 143, 232, 153)


def mode(c):
    return P.r16(c, DISPLAY) & 7


def screen(c):
    return c.bg_video.to_pil().convert('RGB')


def boot():
    c = P.boot(frames=0, start=False)
    for _ in range(60):
        c.run_frame()
        if mode(c) == 4:
            return c
    raise AssertionError('Opening did not start')


def check_title(c):
    assert mode(c) == 3 and P.r8(c, P.sym('gGame')) == 0
    assert P.r16(c, P.sym('gOriginalMusicBgm')) == 4
    assert P.r32(c, P.sym('gOriginalMusicSamples')) > 0
    assert screen(c).getbbox() == (0, 0, 240, 160)
    return screen(c).tobytes()


def full_playback():
    c = boot()
    duration = opening.SECONDS * 60
    hold = 60 // opening.FPS
    rgb555 = [v & 248 for v in range(256)] * 3
    peak = 255
    for tick in range(duration):
        assert P.r16(c, OAM) & 0x200, f'Unprompted Skip at {tick}'
        if tick < duration - 60:
            assert mode(c) == 4
            if tick % hold == 0:
                expected = opening.frame(tick / 60).point(rgb555)
                assert screen(c).point(rgb555) == expected, f'Art mismatch at {tick}'
        else:
            level = max(hi for lo, hi in screen(c).getextrema())
            assert level <= peak, f'Flash during fade at {tick}'
            peak = level
        c.run_frame()
    assert peak == 0 and screen(c).getbbox() is None
    P.run(c, 35)
    title = check_title(c)
    print('PASS full opening, source art, fade and title music')
    return title


def skip(title):
    c = boot()
    P.hold(c, ['START', 'B'], 12)
    assert mode(c) == 4 and P.r16(c, OAM) & 0x200
    P.hold(c, 'A', 3)
    assert not (P.r16(c, OAM) & 0x200)
    # The inside of the badge is opaque, including the A and Skip glyphs.
    badge = screen(c).crop(BADGE_INTERIOR)
    assert len(badge.getcolors()) >= 4
    P.hold(c, 'A', 180)
    P.run(c, 500)
    assert mode(c) == 4 and screen(c).crop(BADGE_INTERIOR) == badge
    P.press(c, 'A', 1, 50)
    assert mode(c) == 4 and not (P.r16(c, OAM) & 0x200)
    P.hold(c, 'A', 90)
    assert check_title(c) == title, 'Third press leaked through to the menu'
    print('PASS prompt, held input, delayed taps and third press')

    # Three consecutive one-frame taps, with just one frame of release.
    for phase in range(60 // opening.FPS):
        c = boot()
        P.run(c, 6 + phase)
        for _ in range(3):
            assert mode(c) == 4
            P.press(c, 'A', 1, 1)
        P.run(c, 35)
        assert check_title(c) == title
    print('PASS rapid presses on every phase of a page flip')


if __name__ == '__main__':
    skip(full_playback())
    game = P.boot()
    assert P.r8(game, P.sym('gGame')) == 1
    assert P.r16(game, P.sym('gOriginalMusicBgm')) == 1
    print('PASS new game reaches the Drain')
