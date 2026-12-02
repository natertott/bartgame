"""Bloom's native profile, read across his movement and sword poses."""
from functools import lru_cache

from PIL import Image, ImageDraw


# Preserve the OBJ ink roles used by roots, covers and waterlines. Ink 1
# keeps its RGB555 value for the canopy renderer's covered-outline filter.
PALETTE = (
    '#000000', '#181820', '#a84850', '#d86050',
    '#f08850', '#f8c078', '#e8b080', '#f8f0c8',
    '#205058', '#308070', '#70b880', '#885848',
    '#d0a068', '#80b8b0', '#d8e8d0', '#f8f8e0',
)


@lru_cache(maxsize=4)
def head(facing):
    """Copper petal planes surround an ivory seed face or a jade calyx."""
    image = Image.new('P', (16, 14))
    draw = ImageDraw.Draw(image)
    draw.polygon([(0,5),(1,3),(3,2),(5,3),(5,1),(7,0),(10,0),
                  (12,2),(12,3),(14,3),(15,5),(15,7),(13,9),
                  (14,11),(12,13),(10,13),(8,12),(6,13),(3,13),
                  (1,11),(2,8),(0,7)], fill=1)
    draw.polygon([(1,5),(3,3),(6,4),(6,2),(8,1),(10,1),(11,3),
                  (11,5),(13,4),(14,5),(14,7),(12,8),(12,10),
                  (13,11),(11,12),(8,11),(5,12),(3,12),(2,11),
                  (3,8),(1,7)], fill=3)
    draw.polygon([(1,5),(3,3),(5,4),(7,6),(5,7),(3,8),(1,7)], fill=4)
    draw.line([(1,6),(3,4),(5,5)], fill=5)
    draw.polygon([(6,2),(8,1),(10,1),(11,3),(10,5),(8,4),(7,4)], fill=4)
    draw.line([(7,2),(9,2),(10,3)], fill=5)
    draw.polygon([(12,5),(13,4),(14,5),(14,7),(12,8),(11,7)], fill=4)
    draw.line([(12,8),(13,8),(14,7)], fill=2)
    draw.line([(3,10),(4,11),(6,11),(7,12)], fill=4)
    draw.line([(9,11),(10,12),(12,11)], fill=2)
    if facing == 'n':
        draw.polygon([(4,8),(6,9),(7,7),(9,9),(11,7),(12,9),
                      (11,11),(9,12),(7,12),(5,11)], fill=8)
        draw.line([(5,9),(7,10),(8,9),(10,10),(11,9)], fill=10)
        draw.line([(6,10),(8,11),(10,10)], fill=9)
        draw.point((8,12), fill=9)
    else:
        x = {'s': 4, 'e': 6, 'w': 2}[facing]
        # The whole face shifts toward the direction of travel. Its lights
        # stay upper left, including in Bloom's west-facing pose.
        draw.polygon([(x,6),(x+2,4),(x+5,4),(x+7,6),(x+7,9),
                      (x+5,11),(x+2,11),(x,9)], fill=2)
        draw.polygon([(x+1,6),(x+2,5),(x+5,5),(x+6,6),(x+6,9),
                      (x+4,10),(x+2,10),(x+1,9)], fill=6)
        draw.polygon([(x+1,6),(x+2,5),(x+5,5),(x+6,6),(x+6,8),
                      (x+5,9),(x+2,9),(x+1,8)], fill=7)
        eyes = (x+2, x+5) if facing == 's' else (x+5,) if facing == 'e' else (x+2,)
        for eye in eyes:
            draw.line((eye,7,eye,8), fill=1)
        if facing == 's':
            draw.point((x+1,9), fill=4)
            draw.point((x+6,9), fill=4)
            draw.point((x+4,10), fill=11)
        else:
            draw.point((x+3 if facing == 'e' else x+4,9), fill=4)
    return image
