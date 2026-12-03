"""`pnpm images:unpack` wrote the game pictures the scripts need, as readable PNG files."""
import os, sys
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'images'))
from game import NEEDED, picture


def test_every_needed_picture_is_a_png():
    for inside in NEEDED:
        name = os.path.basename(inside).rsplit('.', 1)[0] + '.png'
        with Image.open(picture(name)) as img:
            assert img.format == 'PNG' and img.mode == 'RGBA' and img.width > 0
