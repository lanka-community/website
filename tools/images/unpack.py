"""Unpack the game pictures that the image scripts need (game.NEEDED) into game.GAME_DIR as PNG.

Usage: unpack.py <game-folder>
<game-folder> is the folder of the installed game, for example
"/mnt/d/Games/steamapps/common/Arma Reforger".
"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract import extract
from edds2png import convert
from game import GAME_DIR, NEEDED

game = sys.argv[1]
os.makedirs(GAME_DIR, exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    found = extract(game, NEEDED, tmp)
    missing = [p for p in NEEDED if p.lower() not in {f.lower() for f in found}]
    if missing:
        raise SystemExit(f'Not found in the .pak files of {game}: {missing}')
    for p in found:
        dst = os.path.join(GAME_DIR, os.path.basename(p).rsplit('.', 1)[0] + '.png')
        print(dst, convert(os.path.join(tmp, p), dst))
