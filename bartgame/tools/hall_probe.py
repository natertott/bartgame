"""The Drain's hall, played in the ROM.

  WALK     from the spawn the hero walks, on his own feet, to the drain
           hole's mouth, to the Peddler's counter and to the Gatekeeper
  SHOP     facing the Peddler over his counter, A opens his wares
  FRONT    in front of the counter the hero is drawn over it (OAM
           priority 1); out on the floor, under the overlay (2)
  TALK     facing the Gatekeeper, A opens her words
  EXIT     up the drain hole: the wood
  RETURN   back down it: the hero stands in the hole's mouth, on floor
  SAFE     no ground the hero can reach lets him fall
  ALIVE    the keepers idle: the Peddler's head and body frames stream
           in turn, the Gatekeeper breathes, her wisp burns and her
           orb's glow pulses in her palette
  BEHIND   a step behind the Gatekeeper she is drawn over the hero; in
           front of her, he over her

    python3 tools/hall_probe.py
"""
import os
import sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import probe as P  # noqa: E402
import critical_path as CP  # noqa: E402
import lift_probe as LP  # noqa: E402
import bloom_probe as B  # noqa: E402

S = os.environ.get('SNAPDIR', '/tmp')
res = []


def check(name, ok, detail=''):
    res.append(bool(ok))
    print('%s %-44s %s' % ('PASS' if ok else 'FAIL', name, detail))


def solid_grid(c):
    R = P.sym('gRoom')
    w, h = P.r8(c, R), P.r8(c, R + 1)
    base = R + 2 + 2048 + 2048
    return w, h, [[P.r8(c, base + y * 64 + x) for x in range(64)] for y in range(64)]


def free(sol, w, h, x, y):
    """the hero's feet box at (x, y) clear of solid ground (actor.c HB_HERO_FEET)"""
    x0, y0, x1, y1 = x - 6, y - 12, x + 5, y - 1
    if x0 < 0 or y0 < 0 or x1 >= w * 16 or y1 >= h * 16:
        return False
    return all(not sol[yy][xx] for yy in range(y0 >> 3, (y1 >> 3) + 1) for xx in range(x0 >> 3, (x1 >> 3) + 1))


def path(c, start, goal, step=2):
    """a walk from start to within a step of goal over free feet boxes"""
    w, h, sol = solid_grid(c)
    sx, sy = start
    gx, gy = goal
    q = deque([(sx, sy)])
    prev = {(sx, sy): None}
    while q:
        x, y = q.popleft()
        if abs(x - gx) <= step and abs(y - gy) <= step:
            out = [(x, y)]
            while prev[out[-1]] is not None:
                out.append(prev[out[-1]])
            return out[::-1]
        for dx, dy in ((step, 0), (-step, 0), (0, step), (0, -step)):
            n = (x + dx, y + dy)
            if n not in prev and free(sol, w, h, n[0], n[1]):
                prev[n] = (x, y)
                q.append(n)
    return None


def corners(pts):
    """the points where a walk turns"""
    out = [pts[0]]
    for a, b, cc in zip(pts, pts[1:], pts[2:]):
        if (b[0] - a[0], b[1] - a[1]) != (cc[0] - b[0], cc[1] - b[1]):
            out.append(b)
    out.append(pts[-1])
    return out


def walk(c, pts, frames=900):
    """steer the hero along a walk, one axis at a time, by the D-pad"""
    way = corners(pts)[1:]
    for (wx, wy) in way:
        for _ in range(frames):
            x, y = P.player_pos(c)
            if abs(x - wx) <= 1 and abs(y - wy) <= 1:
                break
            if abs(x - wx) > 1:
                P.hold(c, 'RIGHT' if wx > x else 'LEFT', 1)
            else:
                P.hold(c, 'DOWN' if wy > y else 'UP', 1)
        else:
            return False
    c.set_keys()
    P.run(c, 4)
    return True


def hero_prio(c):
    hero = B.hero_oam(c)
    return hero['priority'] if hero else -1


def keeper_part(entries, sheet):
    """Match a keeper layer by its live sheet's palette and hardware canvas."""
    return next((e for e in entries if all(e[k] == sheet[k] for k in ('pal', 'shape', 'size'))), None)


def alive(c, body, detail, frames, glow_at=None, every=6):
    """Identify both layers in hardware OAM and match their full OBJ VRAM
    frames against the ROM. This handles streamed poses and resident wisps."""
    layers = []
    body_frames, detail_frames, glows = set(), set(), set()
    for sheet, seen in ((body, body_frames), (detail, detail_frames)):
        size = sheet['frame_tiles'] * 32
        count = sheet['tiles'] // sheet['frame_tiles']
        poses = {B.bytes_at(c, sheet['source'] + i * size, size): i for i in range(count)}
        layers.append((sheet, size, poses, seen))
    for _ in range(frames // every):
        P.run(c, every)
        entries = B.oam(c)
        for sheet, size, poses, seen in layers:
            part = keeper_part(entries, sheet)
            if part:
                pixels = B.bytes_at(c, 0x06010000 + part['tile'] * 32, size)
                if pixels in poses:
                    seen.add(poses[pixels])
        if glow_at is not None:
            glows.add(P.r32(c, glow_at))  # both emissive colours
    return body_frames, detail_frames, glows


def main():
    c = P.boot(seed=0xB4A7)
    P.run(c, 40)
    CP.dismiss(c)
    spawn = P.player_pos(c)
    ex, ey = P.hall_exit(c)
    mouth = (ex * 16 + 8, (ey + 1) * 16 + 12)
    peddler = (4 * 16 + 8, 7 * 16 + 6)
    gatekeeper = (21 * 16 + 8, 7 * 16 + 4)
    w, h, sol = solid_grid(c)
    for name, goal in (('the drain hole', mouth), ("the Peddler's counter", peddler), ('the Gatekeeper', gatekeeper)):
        CP.teleport(c, *spawn)
        p = path(c, spawn, goal)
        ok = p is not None and walk(c, p)
        check('WALK: from the spawn to %s' % name, ok, 'at %s, %d steps' % (P.player_pos(c), len(p) if p else -1))
        if name == "the Peddler's counter":
            P.hold(c, 'UP', 6)
            prio_front = hero_prio(c)
            P.press(c, 'A', 2, 30)
            count = P.r8(c, LP.ssym('sShopCount'))
            check('SHOP: the Peddler shows his wares over the counter', count > 0, 'wares %d' % count)
            P.snap(c, os.path.join(S, 'hall_shop.png'))
            for _ in range(3):
                P.press(c, 'B', 2, 20)
            CP.dismiss(c)
            P.run(c, 30)
            check('FRONT: in front of the counter, drawn over it', prio_front == 1, 'priority %d' % prio_front)
        if name == 'the Gatekeeper':
            before = P.r8(c, P.sym('gTbActive'))
            P.hold(c, 'UP', 6)
            P.press(c, 'A', 2, 30)
            tb = P.r8(c, P.sym('gTbActive')) and not before
            check('TALK: the Gatekeeper speaks', tb, 'box %d' % tb)
            P.snap(c, os.path.join(S, 'hall_gatekeeper.png'))
            CP.dismiss(c)
    CP.teleport(c, *spawn)
    P.run(c, 30)   # the camera catches up and the hero is on screen again
    check('FRONT: out on the floor, under the overlay', hero_prio(c) == 2, 'priority %d' % hero_prio(c))
    # SAFE: every cell the hero can stand in is plain ground
    types = P.sym('metatile_type')
    R = P.sym('gRoom')
    defs = B.definitions(os.path.join(P.ROOT, 'build', 'gen', 'assets.h'))
    tt = {n: defs['TT_' + n] for n in ('PIT', 'WATER')}
    bad = []
    for cy in range(h):
        for cx in range(w):
            if free(sol, w, h, cx * 16 + 8, cy * 16 + 14):
                mt = P.r16(c, R + 2 + (cy * 32 + cx) * 2) & 0xFFFF
                if P.r8(c, types + mt) in tt.values():
                    bad.append((cx, cy))
    check('SAFE: nothing to fall into where the hero stands', not bad, 'cells %s' % bad[:6])
    # ALIVE: the Peddler, from in front of his counter; the Gatekeeper
    # from her rug
    head, body, wizard, wisp = (B.sheet_metadata(c, defs['SHEET_' + name]) for name in
                                ('PEDDLER_HEAD', 'PEDDLER_BODY', 'GATEKEEPER', 'WISP'))
    CP.teleport(c, *peddler)
    P.run(c, 90)
    bodies, heads, _ = alive(c, body, head, 900)
    check('ALIVE: the Peddler idles, his frames streaming in',
          len(heads) >= 2 and len(bodies) >= 2 and len(heads) + len(bodies) >= 6,
          '%d head and %d body frames' % (len(heads), len(bodies)))
    CP.teleport(c, *gatekeeper)
    P.run(c, 90)
    glow_at = 0x05000200 + (wizard['pal'] * 16 + defs['ORB_GLOW_INDEX']) * 2
    seen, wisps, glows = alive(c, wizard, wisp, 600, glow_at)
    blinks = {defs['F_GATEKEEPER_' + pose] for pose in ('BLINK', 'BREATH_BLINK', 'KINDLE_BLINK')}
    glow_steps = {P.r32(c, P.sym('orb_glow') + 4 * i) for i in range(defs['ORB_GLOW_STEPS'])}
    check('ALIVE: the Gatekeeper breathes and blinks',
          {defs['F_GATEKEEPER_IDLE'], defs['F_GATEKEEPER_BREATH']} <= seen and bool(seen & blinks),
          '%d distinct frames' % len(seen))
    check('ALIVE: her wisp burns, her orb glows',
          len(wisps) >= 3 and len(glows) >= 4 and glows <= glow_steps,
          'wisp frames %d, glow pairs %d' % (len(wisps), len(glows)))
    # BEHIND: her sprite's place in OAM against the hero's
    def order(pos):
        CP.teleport(c, *pos)
        P.run(c, 60)
        hero = B.hero_oam(c)
        her = keeper_part(B.oam(c), wizard)
        return (hero['index'] if hero else -1), (her['index'] if her else -1)
    hero_i, her_i = order((21 * 16 - 22, 5 * 16 + 6))
    check('BEHIND: a step behind her, she is over the hero', 0 <= her_i < hero_i, 'oam hero %d, her %d' % (hero_i, her_i))
    P.snap(c, os.path.join(S, 'hall_behind.png'))
    hero_i, her_i = order(gatekeeper)
    check('BEHIND: in front of her, the hero is over her', 0 <= hero_i < her_i, 'oam hero %d, her %d' % (hero_i, her_i))
    # EXIT and RETURN
    CP.teleport(c, *mouth)
    P.hold(c, 'UP', 60)
    P.run(c, 40)
    check('EXIT: up the drain hole into the wood', CP.area(c) == 1, 'area %d' % CP.area(c))
    return_pos = (ex * 16 + 8, ey * 16 + 16 + 14)
    check('RETURN: the hole\'s mouth is floor to stand on', free(sol, w, h, *return_pos), 'at %s' % (return_pos,))
    print('RESULT %s %d/%d' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return 0 if all(res) else 1


if __name__ == '__main__':
    sys.exit(main())
