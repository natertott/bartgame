"""Bloom's native profile, read across his movement and sword poses."""
from functools import lru_cache

from PIL import Image, ImageDraw


# Preserve the OBJ ink roles used by roots, material icons and waterlines.
PALETTE = (
    '#000000', '#181820', '#782838', '#c84038',
    '#f06840', '#f8a050', '#f0c880', '#f8f0b8',
    '#203828', '#387050', '#70a858', '#604030',
    '#b89058', '#90b0a8', '#d8e8d0', '#f8f8d8',
)


@lru_cache(maxsize=4)
def head(facing):
    """Six connected petal planes around a bright face or shaded calyx."""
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
    draw.polygon([(1,5),(3,3),(5,4),(6,6),(4,7),(1,7)], fill=4)
    draw.polygon([(6,2),(8,1),(10,1),(11,3),(9,4),(7,4)], fill=4)
    draw.line([(2,5),(3,4),(4,4)], fill=5)
    draw.line((7,2,9,2), fill=5)
    draw.line([(4,11),(6,10),(8,11),(10,11),(11,12)], fill=2)
    if facing == 'n':
        draw.polygon([(5,6),(7,4),(10,4),(12,6),(10,9),(9,12),
                      (7,12),(6,9)], fill=2)
        draw.polygon([(6,6),(8,5),(10,5),(11,6),(9,8),(7,8)], fill=3)
        draw.line([(7,7),(8,9),(8,11)], fill=8)
        draw.line((8,8,8,9), fill=9)
    else:
        x = {'s': 4, 'e': 6, 'w': 2}[facing]
        # The whole face shifts toward the direction of travel. Its lights
        # stay upper left, including in Bloom's west-facing pose.
        draw.polygon([(x,6),(x+2,4),(x+5,4),(x+7,6),(x+7,9),
                      (x+5,11),(x+2,11),(x,9)], fill=2)
        draw.polygon([(x+1,6),(x+2,5),(x+5,5),(x+6,6),(x+6,9),
                      (x+4,10),(x+2,10),(x+1,9)], fill=6)
        draw.polygon([(x+1,6),(x+2,5),(x+5,5),(x+5,6),(x+2,7),
                      (x+1,8)], fill=7)
        eyes = (x+2, x+5) if facing == 's' else (x+5,) if facing == 'e' else (x+2,)
        for eye in eyes:
            draw.line((eye,7,eye,8), fill=1)
    return image
