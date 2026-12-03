"""Inspect a loaded room's native BG1/BG2 art and gameplay metatile names.

    import roomdump; roomdump.render(c, 'out.png')
    python3 tools/roomdump.py CELL OUT.png

The command enters the Forest and loads the requested cell through the normal
room transition. The PNG assembles actual tile and palette memory without
camera cropping, brightness effects, sprites, or the HUD.
"""
import argparse
from functools import lru_cache
from pathlib import Path
import re

from PIL import Image

import probe as P


VRAM = 0x06000000
BG_PALETTES = 0x05000000
BG1CNT, BG2CNT = 0x0400000A, 0x0400000C
ROOM_STRIDE = 32


def gba_color(value):
    channels = (value & 31, (value >> 5) & 31, (value >> 10) & 31)
    return tuple((channel << 3) | (channel >> 2) for channel in channels)


def bg_tile(c, address, entry, colors):
    tile = Image.new('RGBA', (8, 8))
    bank = (entry >> 12) * 16
    pixels = []
    for offset in range(32):
        packed = P.r8(c, address + offset)
        for index in (packed & 15, packed >> 4):
            pixels.append((*colors[bank + index], 255) if index else (0, 0, 0, 0))
    tile.putdata(pixels)
    if entry & 0x0400:
        tile = tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if entry & 0x0800:
        tile = tile.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    return tile


def render(c, out, scale=2):
    room = P.sym('gRoom')
    width, height = P.r8(c, room), P.r8(c, room + 1)
    colors = [gba_color(P.r16(c, BG_PALETTES + index * 2)) for index in range(256)]
    composed = Image.new('RGB', (width * 16, height * 16), colors[0])

    @lru_cache(maxsize=None)
    def image_for(char_base, entry):
        return bg_tile(c, char_base + (entry & 0x03ff) * 32, entry, colors)

    for control in (BG2CNT, BG1CNT):
        config = P.r16(c, control)
        char_base = VRAM + ((config >> 2) & 3) * 0x4000
        screen_base = VRAM + ((config >> 8) & 31) * 0x800
        blocks_per_row = 1 + ((config >> 14) & 1)
        for y in range(height * 2):
            for x in range(width * 2):
                block = (y // 32) * blocks_per_row + x // 32
                slot = (y % 32) * 32 + x % 32
                entry = P.r16(c, screen_base + block * 0x800 + slot * 2) & 0xffff
                tile = image_for(char_base, entry)
                composed.paste(tile, (x * 8, y * 8), tile)

    if scale != 1:
        composed = composed.resize((composed.width * scale, composed.height * scale),
                                   Image.Resampling.NEAREST)
    composed.save(out)

    header = Path(P.ROOT) / 'build' / 'gen' / 'assets.h'
    names = {int(index): name.lower()[:10] for name, index in
             re.findall(r'^#define MT_(\w+) (\d+)$', header.read_text(), re.M)}
    ground = room + 2
    return [[names.get(P.r16(c, ground + (y * ROOM_STRIDE + x) * 2) & 0xffff, '--')
             for x in range(width)] for y in range(height)]


def main():
    from critical_path import FOREST_CELLS, cell, world
    from lift_probe import warp

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('cell', nargs='?', type=int, metavar='CELL')
    parser.add_argument('out', nargs='?', type=Path, default=Path('/tmp/room.png'))
    args = parser.parse_args()
    if args.cell is not None and not 0 <= args.cell < FOREST_CELLS:
        parser.error(f'CELL must be in 0..{FOREST_CELLS - 1}')

    c = P.boot()
    P.enter_forest(c)
    if args.cell is not None and cell(c) != args.cell:
        gates = world(c)['cells'][args.cell]['gate']
        side = next(side for side, gate in enumerate(gates) if gate)
        warp(c, args.cell, side)
        if cell(c) != args.cell:
            raise RuntimeError(f'Forest transition reached cell {cell(c)}, expected {args.cell}')

    for row in render(c, args.out):
        print(' '.join(f'{name:<10}' for name in row))
    print(f'wrote Forest cell {cell(c)} to {args.out}')


if __name__ == '__main__':
    main()
