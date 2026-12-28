"""The Lesson 0 script makes the same pixels as its images on the site."""
import os
import pytest
from test_images import ASSETS, run, same_pixels


@pytest.mark.parametrize('name', ['ukryttia', 'ruh', 'sektor'])
def test_lesson0(tmp_path, name):
    run('lesson0.py', str(tmp_path))
    same_pixels(tmp_path / f'urok-0-{name}.png', os.path.join(ASSETS, 'navchannia', f'urok-0-{name}.png'))
