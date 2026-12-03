"""Build the squad-size image for «Структура сторони»: one row for each squad size from 3 to 9.
Each row: the SL, then fireteam Alpha, then fireteam Bravo, as coloured dots. A leader's dot holds
a letter: «SL», «A» (FTL A) or «B» (FTL B).

Usage: squad.py <out-file> <fonts-folder>
<fonts-folder> is the site's node_modules: the labels use the site's own fonts.
"""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonts import paths, font, text
from team import SL, ALPHA, BRAVO, COLOUR

OUT, NODE = sys.argv[1], sys.argv[2]
OSWALD, ROBOTO = paths(NODE)
SS = 4                     # supersampling for the dots
R = 22                     # dot radius, px
STEP = 58                  # from one dot to the next inside a group
GROUP_GAP = 96             # from the last dot of a group to the first dot of the next
ROW_H = 76
LEFT = 200                 # x of the first dot; the size label is left of it
TOP = 120                  # y of the first row
W = LEFT + STEP * 8 + GROUP_GAP * 2 + 60
H = TOP + ROW_H * 7 - 10
A0 = LEFT + GROUP_GAP            # x of FTL A: Alpha and Bravo start in the same column in every row
B0 = A0 + 3 * STEP + GROUP_GAP   # x of FTL B, after the 4 places of Alpha

def split(size):
    """The rule of the guide: the SL is apart; up to 4 players make one fireteam (Alpha);
    from 5 players the rest split in half, and Alpha gets the extra player.
    Returns (Alpha, Bravo) player counts."""
    rest = size - 1
    if rest <= 3:
        return rest, 0
    return (rest + 1) // 2, rest // 2

def players(word):
    return 'гравці' if word in (2, 3, 4) else 'гравців'

big = Image.new('RGBA', (W * SS, H * SS), (255, 255, 255, 255))
d = ImageDraw.Draw(big)
dots = []                  # (x, y, team, letter)
for i, size in enumerate(range(3, 10)):
    y = TOP + i * ROW_H
    dots.append((LEFT, y, SL, 'SL'))
    for team, n, x0, letter in zip((ALPHA, BRAVO), split(size), (A0, B0), 'AB'):
        for k in range(n):
            dots.append((x0 + k * STEP, y, team, letter if k == 0 else None))
for x, y, team, _ in dots:
    d.ellipse([(x - R) * SS, (y - R) * SS, (x + R) * SS, (y + R) * SS], fill=COLOUR[team])
img = big.resize((W, H), Image.LANCZOS)

t = ImageDraw.Draw(img)
letter, label, head = font(OSWALD, 22, 600), font(ROBOTO, 28), font(OSWALD, 28, 600)
for x, y, team, ch in dots:
    if ch:
        text(t, (x, y), ch, letter, (255, 255, 255))
for i, size in enumerate(range(3, 10)):
    text(t, (LEFT / 2 - 10, TOP + i * ROW_H), f'{size} {players(size)}', label, (40, 40, 40))
# Column heads over the groups of the 9-player row.
for x, s, team in ((LEFT, 'SL', SL), (A0 + 1.5 * STEP, 'Alpha', ALPHA), (B0 + 1.5 * STEP, 'Bravo', BRAVO)):
    text(t, (x, 50), s, head, COLOUR[team])
img.convert('RGB').save(OUT)
print(OUT, img.size)
