"""Paint the opening at build time. Each GBA mode 4 page keeps the
previous picture drawn to it, so DMA only needs the spans that changed
since two pictures ago. No decoder or extra frame buffers in work RAM.
"""
from pathlib import Path
from struct import pack
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'art'))
import opening
import ui_font


def colors(rgb):
    return b''.join(pack('<H', (r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10))
                    for r, g, b in rgb)


def prompt():
    """One 32x16 OBJ, set in the game's own type."""
    im = Image.new('P', (32, 16))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 1, 31, 14), 5, 1, 2)
    d.ellipse((1, 2, 12, 13), 3, 4)
    for x, y, word, ink in [(5, 4, 'A', 1), (14, 4, 'Skip', 5)]:
        for ch in word:
            width, rows = ui_font.glyph(ch)
            for j, row in enumerate(rows):
                for i, c in enumerate(row):
                    if c == '#':
                        d.point((x+i, y+j), ink)
            x += width + 1
    yield colors([(0, 0, 0), (32, 16, 32), (128, 72, 40), (248, 200, 96),
                  (248, 248, 192), (248, 240, 208)]).ljust(32, b'\0')
    for y in range(0, 16, 8):
        for x in range(0, 32, 8):
            tile = im.crop((x, y, x+8, y+8)).tobytes()
            yield bytes(a | (b << 4) for a, b in zip(tile[::2], tile[1::2]))


def spans(now, old):
    # 32-byte granularity bounds DMA setup time even on busy frames.
    start = None
    for i in range(0, len(now), 32):
        if now[i:i+32] != old[i:i+32]:
            if start is None:
                start = i
        elif start is not None:
            yield pack('<HH', start//4, (i-start)//4) + now[start:i]
            start = None
    if start is not None:
        yield pack('<HH', start//4, (len(now)-start)//4) + now[start:]
    yield pack('<I', 0)


def build(path):
    # Reserve the same palette slots from the first toast through the last
    # embers. Page flips then involve only a display register write.
    if 60 % opening.FPS:
        raise ValueError('Opening FPS must divide the 60 Hz animation clock')
    hold = 60 // opening.FPS
    rgb555 = [v & 248 for v in range(256)] * 3
    frames = [opening.frame(i / opening.FPS).point(rgb555)
              for i in range(opening.SECONDS * opening.FPS)]
    rgb = sorted({c for im in frames for _, c in im.getcolors(im.width * im.height)})
    if len(rgb) > 256:
        raise ValueError(f'Opening needs {len(rgb)} colors, mode 4 allows 256')
    pal = Image.new('P', (1, 1))
    pal.putpalette(bytes(v for c in rgb for v in c))

    pages = [b'', b'']
    with path.open('wb') as f:
        f.write(pack('<II', len(frames) * hold, hold))
        f.writelines(prompt())
        f.write(colors(rgb).ljust(512, b'\0'))
        for i, im in enumerate(frames):
            now = im.quantize(palette=pal, dither=0).tobytes()
            f.writelines(spans(now, pages[i % 2]))
            pages[i % 2] = now
    print('Opening:', path.stat().st_size, 'bytes')


if __name__ == '__main__':
    build(Path(sys.argv[1]))
