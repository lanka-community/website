"""The Lesson 7 script makes the same pixels as the images on the site. It needs the game
pictures: run `pnpm images:unpack "<game folder>"` once before these tests."""
import os
import pytest
from test_images import ASSETS, run, same_pixels


@pytest.mark.parametrize('name', ['krok-1', 'krok-2', 'pary', 'pomylka'])
def test_lesson7(tmp_path, name):
    run('lesson7.py', str(tmp_path))
    same_pixels(tmp_path / f'urok-7-{name}.png', os.path.join(ASSETS, 'navchannia', f'urok-7-{name}.png'))
