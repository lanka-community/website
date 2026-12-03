"""Each image script makes the same pixels as the image on the site. The scripts need the game
pictures: run `pnpm images:unpack "<game folder>"` once before these tests."""
import os, subprocess, sys
import numpy as np
import pytest
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
IMAGES = os.path.join(ROOT, 'tools', 'images')
NODE = os.path.join(ROOT, 'node_modules')
ASSETS = os.path.join(ROOT, 'src', 'assets')


def run(script, out):
    subprocess.run([sys.executable, '-I', os.path.join(IMAGES, script), out, NODE], check=True)


def same_pixels(made, site):
    a = np.array(Image.open(made).convert('RGB'))
    b = np.array(Image.open(site).convert('RGB'))
    assert a.shape == b.shape, f'{made}: size {a.shape}, the site image has {b.shape}'
    assert (a == b).all(), f'{made}: {(a != b).any(axis=2).sum()} pixels differ from {site}'


@pytest.mark.parametrize('name', ['kolona', 'stop', 'kolo', 'pomylka'])
def test_lesson1(tmp_path, name):
    run('lesson1.py', str(tmp_path))
    same_pixels(tmp_path / f'urok-1-{name}.png', os.path.join(ASSETS, 'navchannia', f'urok-1-{name}.png'))


@pytest.mark.parametrize('name', ['klyn', 'viddilennia', 'perehid', 'pomylka'])
def test_lesson2(tmp_path, name):
    run('lesson2.py', str(tmp_path))
    same_pixels(tmp_path / f'urok-2-{name}.png', os.path.join(ASSETS, 'navchannia', f'urok-2-{name}.png'))


@pytest.mark.parametrize('name', ['pary', 'viddilennia', 'stop', 'pomylka'])
def test_lesson3(tmp_path, name):
    run('lesson3.py', str(tmp_path))
    same_pixels(tmp_path / f'urok-3-{name}.png', os.path.join(ASSETS, 'navchannia', f'urok-3-{name}.png'))


def test_rivni(tmp_path):
    run('rivni.py', str(tmp_path / 'rivni.png'))
    same_pixels(tmp_path / 'rivni.png', os.path.join(ASSETS, 'rivni-zahrozy.png'))


def test_squad(tmp_path):
    run('squad.py', str(tmp_path / 'squad.png'))
    same_pixels(tmp_path / 'squad.png', os.path.join(ASSETS, 'struktura', 'viddilennia.png'))
