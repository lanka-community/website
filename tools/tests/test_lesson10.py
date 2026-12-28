"""The Lesson 10 script makes the same pixels as the images on the site. The script itself stops when a
line of fire passes near a friend."""
import os

import pytest
from test_images import ASSETS, run, same_pixels


@pytest.fixture(scope='module')
def made(tmp_path_factory):
    out = tmp_path_factory.mktemp('lesson10')
    run('lesson10.py', str(out))
    return out


@pytest.mark.parametrize('name', ['perekaty', 'obkhid', 'shturm', 'pomylka'])
def test_lesson10(made, name):
    same_pixels(made / f'urok-10-{name}.png', os.path.join(ASSETS, 'navchannia', f'urok-10-{name}.png'))
