"""The Lesson 4 script makes the same pixels as the images on the site. It needs the game pictures:
run `pnpm images:unpack "<game folder>"` once before these tests."""
import os

import pytest

from test_images import ASSETS, run, same_pixels


@pytest.mark.parametrize('name', ['liniia', 'perehid', 'viddilennia', 'stop', 'pomylka'])
def test_lesson4(tmp_path, name):
    run('lesson4.py', str(tmp_path))
    same_pixels(tmp_path / f'urok-4-{name}.png', os.path.join(ASSETS, 'navchannia', f'urok-4-{name}.png'))
