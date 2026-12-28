"""The Lesson 5 script makes the same pixels as the images on the site."""
import os, sys
import pytest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_images import ASSETS, run, same_pixels


@pytest.mark.parametrize('name', ['viddilennia', 'zmina', 'vbik', 'pomylka'])
def test_lesson5(tmp_path, name):
    run('lesson5.py', str(tmp_path))
    same_pixels(tmp_path / f'urok-5-{name}.png', os.path.join(ASSETS, 'navchannia', f'urok-5-{name}.png'))
