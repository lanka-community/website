"""The Lesson 13 script makes the same pixels as the image on the site. It needs the game
pictures: run `pnpm images:unpack "<game folder>"` once before this test."""
import os
from test_images import ASSETS, run, same_pixels


def test_lesson13(tmp_path):
    run('lesson13.py', str(tmp_path))
    same_pixels(tmp_path / 'urok-13-fazy.png', os.path.join(ASSETS, 'navchannia', 'urok-13-fazy.png'))
