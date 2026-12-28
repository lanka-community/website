"""The Lesson 11 script makes the same pixels as the images on the site. The script itself stops when
a line of fire passes closer than 10 m to a friend."""
import os

import pytest
from test_images import ASSETS, run, same_pixels


@pytest.fixture(scope='module')
def made(tmp_path_factory):
    out = tmp_path_factory.mktemp('lesson11')
    run('lesson11.py', str(out))
    return out


@pytest.mark.parametrize('name', ['mistse', 'vohon', 'zmina', 'pomylka'])
def test_lesson11(made, name):
    same_pixels(made / f'urok-11-{name}.png', os.path.join(ASSETS, 'navchannia', f'urok-11-{name}.png'))
