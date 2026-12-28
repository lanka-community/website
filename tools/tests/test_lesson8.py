"""The Lesson 8 script makes the same pixels as the images on the site. The script itself stops when a
line of fire passes near a friend."""
import os

import pytest
from test_images import ASSETS, run, same_pixels


@pytest.fixture(scope='module')
def made(tmp_path_factory):
    out = tmp_path_factory.mktemp('lesson8')
    run('lesson8.py', str(out))
    return out


@pytest.mark.parametrize('name', ['obkhid', 'shturm', 'pislia', 'pary', 'pomylka'])
def test_lesson8(made, name):
    same_pixels(made / f'urok-8-{name}.png', os.path.join(ASSETS, 'navchannia', f'urok-8-{name}.png'))
