"""Build the «Рівні загрози» image: three panels, one player looking forward, and what the player
knows about the enemy. Panel 1: nothing. Panel 2: the game's yellow "unknown" map symbol with «?».
Panel 3: the game's red enemy map symbol.

Usage: rivni.py <out-file> <fonts-folder>
<fonts-folder> is the site's node_modules: the labels use the site's own fonts.
Angles are degrees clockwise from up.
"""
import math, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite import soldier
from fonts import paths, font, text

OUT, NODE = sys.argv[1], sys.argv[2]
OSWALD, ROBOTO = paths(NODE)

SS = 4                       # supersampling for lines and shapes
LINE_W = 5                   # line width of the game images, px
PANEL_W, H = 500, 470
EYE = (120, 190)             # the player, facing right
VIEW, HALF = 300, 28         # length and half-angle of the view lines
MARK = (390, 190)            # center of the enemy symbol
UNKNOWN = ((249, 210, 103), (109, 85, 44))   # fill, outline: sampled from the game symbol
ENEMY = ((238, 49, 47), (122, 24, 24))

LEVELS = [
    ('Загроза малоймовірна', 'Знаємо: ворога немає', None),
    ('Загроза можлива', 'Не знаємо', 'unknown'),
    ('Загроза очікувана', 'Знаємо: ворог тут', 'enemy'),
]

def layer(img):
    big = Image.new('RGBA', (img.width * SS, img.height * SS), (0, 0, 0, 0))
    return big, ImageDraw.Draw(big)

def view_lines(d, ox):
    x, y = EYE[0] + ox, EYE[1]
    for a in (90 - HALF, 90 + HALF):
        r = math.radians(a)
        d.line([(x * SS, y * SS), ((x + VIEW * math.sin(r)) * SS, (y - VIEW * math.cos(r)) * SS)],
               fill=(0, 0, 0, 255), width=LINE_W * SS)

def unknown_symbol(d, ox):
    """The quatrefoil of the game's "unknown" symbol: four circles around a square."""
    fill, edge = UNKNOWN
    cx, cy, r, o = (MARK[0] + ox) * SS, MARK[1] * SS, 30 * SS, 26 * SS
    centers = [(cx, cy - o), (cx + o, cy), (cx, cy + o), (cx - o, cy)]
    w = LINE_W * SS
    for x, y in centers:
        d.ellipse([x - r - w, y - r - w, x + r + w, y + r + w], fill=edge + (255,))
    d.rectangle([cx - o, cy - o, cx + o, cy + o], fill=edge + (255,))
    for x, y in centers:
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill + (255,))
    d.rectangle([cx - o, cy - o, cx + o, cy + o], fill=fill + (255,))

def enemy_symbol(d, ox):
    fill, edge = ENEMY
    cx, cy, r = (MARK[0] + ox) * SS, MARK[1] * SS, 62 * SS
    w = LINE_W * SS
    d.polygon([(cx, cy - r - w), (cx + r + w, cy), (cx, cy + r + w), (cx - r - w, cy)], fill=edge + (255,))
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=fill + (255,))

img = Image.new('RGBA', (PANEL_W * 3, H), (255, 255, 255, 255))
big, d = layer(img)
for i, (_, _, mark) in enumerate(LEVELS):
    ox = i * PANEL_W
    view_lines(d, ox)
    if mark == 'unknown':
        unknown_symbol(d, ox)
    elif mark == 'enemy':
        enemy_symbol(d, ox)
    if i:
        d.line([(ox * SS, 30 * SS), (ox * SS, (H - 30) * SS)], fill=(200, 200, 200, 255), width=2 * SS)
img.alpha_composite(big.resize(img.size, Image.LANCZOS))

body = soldier(keep_stub=8)
body = body.resize((body.width * 3 // 2, body.height * 3 // 2), Image.LANCZOS).rotate(-90, Image.BICUBIC, expand=True)
title, sub, mark_font = font(OSWALD, 44, 600), font(ROBOTO, 32), font(OSWALD, 60, 700)
t = ImageDraw.Draw(img)
for i, (name, known, mark) in enumerate(LEVELS):
    ox = i * PANEL_W
    img.alpha_composite(body, (EYE[0] + ox - body.width // 2, EYE[1] - body.height // 2))
    if mark == 'unknown':
        text(t, (MARK[0] + ox, MARK[1] + 2), '?', mark_font, UNKNOWN[1])
    cx = ox + PANEL_W / 2
    text(t, (cx, 375), name, title, (20, 20, 20))
    text(t, (cx, 425), known, sub, (70, 70, 70))

img.convert('RGB').save(OUT)
print(OUT, img.size)
