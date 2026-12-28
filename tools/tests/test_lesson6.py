"""The Lesson 6 script makes the same pixels as the images on the site. The script itself stops when a
line of fire passes near a friend."""
import os

import pytest
from test_images import ASSETS, run, same_pixels


@pytest.fixture(scope='module')
def made(tmp_path_factory):
    out = tmp_path_factory.mktemp('lesson6')
    run('lesson6.py', str(out))
    return out


@pytest.mark.parametrize('name', ['rishennia', 'dalnii', 'blyzhnii-vohon', 'blyzhnii-ataka'])
def test_lesson6(made, name):
    same_pixels(made / f'urok-6-{name}.png', os.path.join(ASSETS, 'navchannia', f'urok-6-{name}.png'))
