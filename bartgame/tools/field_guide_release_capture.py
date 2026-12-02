#!/usr/bin/env python3
"""Record controller-driven mGBA footage and native frames for the field guide.

The gallery records the final ROM, deterministic seeds and the setup for each
shot. Selected combat scenes use the live room loader and hero approach
fixtures. The emulator supplies every game frame and both audio channels.
"""

import argparse
from array import array
from collections import Counter, deque
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
from types import SimpleNamespace
import wave
from weakref import WeakKeyDictionary

import mgba.core
from mgba._pylib import ffi
from PIL import Image, ImageDraw, ImageFont

import critical_path as C
import probe as P
from trophy_case_native import CASE, CREAM, DRAIN, FOREST, TrophyReview
from trading_cards_native import loot_roll


GBA_RATE = '262144/4389'
AUDIO_RATE = 48000
CAPTURE_SEED = 0xb4a7
SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'


class SceneRecorder:
    def __init__(self, work):
        self.work = work
        self.work.mkdir(parents=True, exist_ok=True)
        self.feeds = WeakKeyDictionary()
        self.scenes = {}
        self.original = mgba.core.Core.run_frame

    @contextmanager
    def active(self):
        def record(core):
            if not hasattr(core, 'bg_video'):
                return self.original(core)
            if core not in self.feeds:
                core.set_audio_buffer_size(2048)
                stereo = core.get_audio_channels()
                stereo.set_rate(AUDIO_RATE)
                stereo.clear()
                addresses = tuple(P.sym(name) for name in ('gGame', 'gActors', 'gCreamNode'))
                self.feeds[core] = (stereo, deque(maxlen=240), addresses)
            stereo, packets, (game, player, cream_node) = self.feeds[core]
            self.original(core)
            pixels = bytes(ffi.buffer(core.bg_video.buffer))
            count = stereo.available
            audio = ffi.new('short[]', max(2 * count, 2))
            recorded = stereo.read_into(audio, count) if count else 0
            area = P.r8(core, game + 1)
            action = P.r8(core, player + 2)
            node = P.r8(core, cream_node) if area == CREAM else None
            cell = P.r8(core, game + 2)
            packets.append((pixels, bytes(ffi.buffer(audio, 4 * recorded)), (area, cell, action, node)))
        mgba.core.Core.run_frame = record
        try:
            yield
        finally:
            mgba.core.Core.run_frame = self.original

    def clip(self, core, name, caption, frames):
        if name in self.scenes:
            return
        packets = list(self.feeds[core][1])[-frames:]
        if len(packets) < frames:
            raise RuntimeError(f'{name} has only {len(packets)} native frames')
        video = self.work / f'{name}.rgbx'
        audio = self.work / f'{name}.wav'
        with video.open('wb') as stream:
            for pixels, _, _ in packets:
                stream.write(pixels)
        with wave.open(str(audio), 'wb') as stream:
            stream.setparams((2, 2, AUDIO_RATE, 0, 'NONE', 'not compressed'))
            for _, sound, _ in packets:
                stream.writeframesraw(sound)
        distinct = len({hashlib.blake2b(pixels, digest_size=8).digest() for pixels, _, _ in packets})
        if distinct < 2:
            raise AssertionError(f'{name} did not contain moving emulator frames')
        samples = array('h', b''.join(sound for _, sound, _ in packets))
        actions = Counter(action for _, _, (_, _, action, _) in packets)
        cream_nodes = list(dict.fromkeys(node for _, _, (_, _, _, node) in packets if node is not None))
        cream_cells = list(dict.fromkeys(cell for _, _, (area, cell, _, _) in packets if area == CREAM))
        self.scenes[name] = dict(name=name, caption=caption, native_frames=frames,
                                 distinct_frames=distinct, stereo_sample_pairs=len(samples) // 2,
                                 audio_peak=max(map(abs, samples), default=0),
                                 actor_state_frames=actions, cream_nodes=cream_nodes, cream_cells=cream_cells,
                                 video=video.name, audio=audio.name,
                                 by_frame_sha256=sha(video), audio_sha256=sha(audio))


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


class CaptureReview(TrophyReview):
    def __init__(self, args):
        super().__init__(SimpleNamespace(out=args.work / 'replay', seed=args.seed))
        self.gallery = args.out
        self.gallery.mkdir(parents=True, exist_ok=True)

    def shot(self, c, name):
        image = self.gallery / f'{name}.png'
        P.snap(c, str(image))
        self.media.append(dict(file=image.name, sha256=sha(image), dimensions=[240, 160]))


def capture_basic(review, recorder):
    c = review.fresh('recorded-opening', start=False)
    P.run(c, 104)
    review.shot(c, '01-title')
    review.press(c, 'DOWN', 2, 18)
    review.press(c, 'UP', 2, 34)
    recorder.clip(c, 'title', 'A Game Boy Advance adventure', 145)
    review.press(c, 'DOWN', 2, 8)
    review.press(c, 'A', 2, 32)
    review.shot(c, '02-title-options')
    review.press(c, 'B', 2, 12)
    review.press(c, 'UP', 2, 12)
    review.w32(c, P.sym('gSeedOverride'), CAPTURE_SEED)
    review.fixtures.append(dict(kind='title run seed', seed=CAPTURE_SEED))
    review.press(c, 'START', 2, 12)
    for _ in range(200):
        if review.mode(c) == 1:
            break
        if review.value(c, 'gTbActive'):
            review.press(c, 'A', 2, 14)
        else:
            P.run(c, 8)
    if review.mode(c) != 1:
        raise AssertionError('The title input did not reach the starting gifts')
    P.run(c, 38)
    review.shot(c, '03-starting-gift')
    review.press(c, 'DOWN', 2, 44)
    review.press(c, 'UP', 2, 44)
    recorder.clip(c, 'draft', 'Choose a tool, a supply and a skill', 115)
    review.settle(c, DRAIN)

    review.walk(c, 248, 270)
    review.walk(c, 248, 142)
    review.walk(c, 344, 142)
    recorder.clip(c, 'drain', 'Meet the keepers of the Drain', 175)
    review.front(c, 344, 117)
    review.press(c, 'A', 2, 95)
    review.shot(c, '04-drain-wizard')
    review.settle(c, DRAIN)

    review.open_case(c)
    review.shot(c, '05-trophy-case')
    review.press(c, 'R', 2, 21)
    review.press(c, 'SELECT', 2, 17)
    review.press(c, 'A', 2, 42)
    review.shot(c, '06-item-exhibit')
    recorder.clip(c, 'trophy', 'Keep a record of what you find', 115)
    review.press(c, 'B', 2, 8)
    if C.gstate(c) == CASE:
        review.press(c, 'B', 2, 10)
    review.settle(c, DRAIN)

    review.ladder(c, 152, 94, FOREST)
    P.hold(c, 'UP', 76)
    P.run(c, 14)
    review.shot(c, '07-forest-entry')
    recorder.clip(c, 'forest', 'Explore the Blighted Forest', 118)
    return c


def capture_forest(review, recorder, c):
    boss = review.forest_boss(c)
    world = C.world(c)
    cells = sorted((i for i in range(25) if i != boss),
                   key=lambda i: (world['cells'][i]['stage'] not in (1, 2), i))
    for cell in cells:
        review.load_room(c, FOREST, cell)
        enemies = [enemy for enemy in review.actors(c, 2) if enemy['type'] == 3 and not enemy['z']
                   and 65 <= enemy['x'] <= 445 and 65 <= enemy['y'] <= 320]
        for enemy in enemies:
            approach = next((point for turn in range(16)
                             if (point := C.trial_attack_position(c, enemy, turn)) is not None), None)
            if approach is None:
                continue
            x, y, direction = approach
            room = P.sym('gRoom') + 4098
            obstructions = sum(P.r8(c, room + row * 64 + col) != 0
                               for row in range((y - 40) // 8, (y + 17) // 8)
                               for col in range((x - 34) // 8, (x + 34) // 8))
            if obstructions > 6:
                continue
            review.nav(c, x, y, ('UP', 'RIGHT', 'DOWN', 'LEFT').index(direction))
            P.run(c, 63)
            if P.actor(c, 0)['state'] != 0:
                continue
            now = P.actor(c, enemy['index'])
            approach = C.trial_attack_position(c, now, 0)
            if not approach or abs(approach[0] - x) > 90 or abs(approach[1] - y) > 60:
                continue
            x, y, direction = approach
            review.nav(c, x, y, ('UP', 'RIGHT', 'DOWN', 'LEFT').index(direction))
            P.run(c, 16)
            P.hold(c, (direction, 'B'), 2)
            P.run(c, 4)
            if P.actor(c, 0)['state'] != 2:
                continue
            review.shot(c, '08-forest-sword')
            P.run(c, 13)
            P.hold(c, ('L', direction), 15)
            P.hold(c, ('R', direction), 16)
            P.run(c, 12)
            P.hold(c, (direction, 'B'), 2)
            P.run(c, 54)
            recorder.clip(c, 'battle', 'Strike, guard and roll', 115)
            return
    raise AssertionError('The capture seed did not produce a visible low Pear Bladder encounter')


def capture_heart(review, recorder):
    c = review.fresh('forest-heart-scene', seed=CAPTURE_SEED)
    review.load_room(c, FOREST, review.forest_boss(c))
    heart = next(enemy for enemy in review.actors(c, 2) if enemy['type'] == 5)
    for attempt in range(12):
        review.normal(c)
        heart = dict(P.actor(c, heart['index']), index=heart['index'])
        left = attempt % 2 == 0
        direction = 'RIGHT' if left else 'LEFT'
        approach = 29 if attempt < 2 else 24
        review.nav(c, heart['x'] + (-approach if left else approach), heart['y'] + 12,
                   1 if left else 3)
        P.run(c, 30 if attempt == 0 else 12)
        still = P.actor(c, heart['index'])
        if still['kind'] != 2 or still['hp'] <= 0:
            break
        P.hold(c, direction, 5)
        P.hold(c, (direction, 'B'), 2)
        P.run(c, 4)
        if not review.seen_frames(c, 10, lambda: P.actor(c, heart['index'])['hp'] < still['hp']):
            continue
        review.shot(c, '20-forest-heart')
        P.run(c, 12)
        P.hold(c, ('L', direction), 20)
        for _ in range(3):
            P.hold(c, direction, 4)
            P.hold(c, (direction, 'B'), 2)
            P.run(c, 20)
        P.run(c, 22)
        recorder.clip(c, 'heart', 'Face the Blight Heart', 145)
        review.check('the recorded Forest battle cuts the live Blight Heart', True,
                     dict(initial_health=still['hp'], after=P.actor(c, heart['index'])['hp']))
        return
    raise AssertionError('The recorded battle never hit the Blight Heart')


def capture_menu(review, recorder, c):
    review.settle(c, FOREST)
    review.normal(c)
    review.press(c, 'START', 2, 26)
    review.shot(c, '09-field-inventory')
    review.press(c, 'SELECT', 2, 24)
    review.press(c, 'R', 2, 30)
    review.shot(c, '10-regional-map')
    review.press(c, 'A', 2, 40)
    recorder.clip(c, 'atlas', 'Read the regional atlas', 108)
    review.press(c, 'START', 2, 18)
    review.settle(c, FOREST)


def capture_cards(review, recorder, c):
    card = 2
    review.loot_card(c, card, loot_roll(card), {review.forest_boss(c)})
    review.normal(c)
    review.press(c, 'START', 2, 30)
    for _ in range(3):
        if review.value(c, 'gMenuStudyPage') == 1:
            break
        review.press(c, 'R', 2, 14)
    review.press(c, 'A', 2, 12)
    if review.card_mode(c) != 1:
        raise AssertionError(('The live pause menu did not open the card collection', review.state(c)))
    review.shot(c, '11-card-collection')
    review.choose_card(c, card)
    review.press(c, 'A', 2, 100)
    review.shot(c, '12-card-inspection')
    recorder.clip(c, 'cards', 'Collect illustrated cards', 136)
    review.close_collection(c)
    review.load_room(c, DRAIN, 0)
    review.approach_trader(c)
    P.run(c, 80)
    if not review.start_trade(c):
        raise AssertionError('The live Peddler did not offer his trade')
    review.shot(c, '13-billious-trader')
    P.run(c, 35)
    recorder.clip(c, 'trade', 'Trade with the Billious Peddler', 124)


CREAM_BEATS = {
    'wall-climb-start': ('14-grip-bracelet', None, '', 0),
    'wall-sword': ('15-wall-sword', 'climb', 'Scale marked rock with the Grip Bracelet', 122),
    'wall-hit': ('16-wall-fall', None, '', 0),
    'wall-hit-landing': (None, 'fall', 'A hit can knock Bloom off the face', 125),
    'long-drop-landed': ('17-cream-descent', 'drop', 'Commit to a descent across several rooms', 185),
    'peak-pacci-exposes-core': ('18-summit-pacci', None, '', 0),
    'peak-core-hit': ('19-summit-fight', 'summit', 'Find a way onto the summit guardian', 126),
}


def capture_cream(review, recorder, bundle, work):
    runtime = Path(__file__).with_name('cream_runtime_review.py')
    current_argv, native_snap = sys.argv, P.snap
    captured = set()

    def observe(core, path):
        native_snap(core, path)
        stem = Path(path).stem
        pattern = 'peak-core-hit' if stem.startswith('peak-core-hit-') else stem
        if pattern not in CREAM_BEATS or pattern in captured:
            return
        name, clip, caption, frames = CREAM_BEATS[pattern]
        captured.add(pattern)
        if name:
            review.shot(core, name)
        if clip:
            recorder.clip(core, clip, caption, frames)

    try:
        P.snap = observe
        sys.argv = [str(runtime), '--bundle', str(bundle), '--out', str(work / 'cream-verification'),
                    '--wall-mechanics']
        results = runpy.run_path(str(runtime), run_name='__main__')
    finally:
        P.snap, sys.argv = native_snap, current_argv
    if captured != set(CREAM_BEATS):
        raise RuntimeError(f'Uncaptured Cream scenes: {set(CREAM_BEATS) - captured}')
    return results['fixtures']


def compile_trailer(recorder, output):
    pieces = []
    order = ('title', 'draft', 'drain', 'forest', 'battle', 'heart', 'climb', 'fall', 'drop', 'atlas',
             'trophy', 'cards', 'trade', 'summit')
    for name in order:
        clip = recorder.scenes[name]
        caption = clip['caption'].replace("'", "’").replace(',', r'\,')
        duration = clip['native_frames'] * 4389 / 262144
        canvas = (
            'scale=960:640:flags=neighbor,pad=1280:720:160:24:color=0x0b171a,setsar=1,'
            'drawbox=x=158:y=22:w=964:h=644:color=0x8c6941:t=2,'
            'drawbox=x=154:y=18:w=972:h=652:color=0x233638:t=1,'
            'drawbox=x=160:y=678:w=960:h=1:color=0x3c514c:t=fill,'
            f'drawtext=fontfile={SERIF}:text=BARTGAME:fontsize=19:fontcolor=0xd8b278:x=160:y=690,'
            f'drawtext=fontfile={SANS}:text=FIELD GUIDE EDITION:fontsize=11:fontcolor=0x899e95:x=287:y=694,'
            f'drawtext=fontfile={SANS}:text={caption}:fontsize=19:fontcolor=0xeadac0:x=1120-tw:y=689'
        )
        segment = recorder.work / f'{name}.mp4'
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
                        '-f', 'rawvideo', '-pixel_format', 'rgb0', '-video_size', '240x160',
                        '-framerate', GBA_RATE, '-i', str(recorder.work / clip['video']),
                        '-i', str(recorder.work / clip['audio']), '-vf', canvas,
                        '-af', f'apad,afade=t=in:d=0.035,afade=t=out:st={duration - 0.035:.6f}:d=0.035',
                        '-t', f'{duration:.6f}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', str(segment)], check=True)
        pieces.append(segment.name)
    segments = recorder.work / 'segments.txt'
    segments.write_text(''.join(f"file '{piece}'\n" for piece in pieces))
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0',
                    '-i', str(segments), '-c', 'copy', '-movflags', '+faststart',
                    '-metadata', 'title=BARTGAME Field Guide Edition', str(output)], check=True)
    return order


def make_overview(gallery):
    selected = [
        ('01-title', 'Title screen'), ('03-starting-gift', 'Starting gifts'),
        ('04-drain-wizard', 'The Drain Wizard'), ('05-trophy-case', 'Trophy Case'),
        ('07-forest-entry', 'The Blighted Forest'), ('20-forest-heart', 'The Blight Heart'),
        ('09-field-inventory', 'Equipment'), ('10-regional-map', 'Regional atlas'),
        ('12-card-inspection', 'Card exhibit'), ('13-billious-trader', 'The Billious Peddler'),
        ('14-grip-bracelet', 'The Curdled Cream'), ('19-summit-fight', 'Summit guardian'),
    ]
    margin, stride_x, stride_y = 30, 252, 202
    paper = Image.new('RGB', (1056, 722), '#0b171a')
    draw = ImageDraw.Draw(paper)
    font = ImageFont.truetype(SANS, 17)
    heading = ImageFont.truetype(SERIF, 28)
    draw.text((margin, 20), 'BARTGAME', font=heading, fill='#d8b278')
    draw.text((margin, 57), 'FIELD GUIDE EDITION  /  NATIVE GBA SCREENSHOTS', font=font, fill='#9cb1a5')
    for index, (stem, label) in enumerate(selected):
        x = margin + index % 4 * stride_x
        y = 90 + index // 4 * stride_y
        with Image.open(gallery / f'{stem}.png') as frame:
            if frame.size != (240, 160):
                raise AssertionError(f'{stem} was not a native GBA frame')
            paper.paste(frame, (x, y))
        draw.rectangle((x-1, y-1, x+240, y+160), outline='#80613d')
        draw.text((x, y+171), label, font=font, fill='#eadac0')
    paper.save(gallery / 'screenshots.png', optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--work', type=Path, required=True)
    args = parser.parse_args()
    args.bundle, args.work, args.out = (path.resolve() for path in (args.bundle, args.work, args.out))
    args.seed = CAPTURE_SEED
    recorder = SceneRecorder(args.work)
    review = CaptureReview(args)
    review.configure(args.bundle)
    with recorder.active():
        c = capture_basic(review, recorder)
        capture_forest(review, recorder, c)
        capture_menu(review, recorder, c)
        capture_cards(review, recorder, c)
        capture_heart(review, recorder)
        cream_fixtures = capture_cream(review, recorder, args.bundle, args.work)
    trailer = args.out / 'gameplay-trailer.mp4'
    order = compile_trailer(recorder, trailer)
    make_overview(args.out)
    report = dict(source_commit=(args.bundle / 'source-commit.txt').read_text().strip(),
                  rom_sha256=sha(args.bundle / 'bartgame.gba'), mGBA='0.10.5',
                  description=__doc__, scenes=[recorder.scenes[name] for name in order],
                  native_stills=review.media, setup=review.fixtures,
                  cream_setup=cream_fixtures,
                  trailer_sha256=sha(trailer))
    (args.out / 'capture-provenance.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
