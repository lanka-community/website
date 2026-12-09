"""Build the «Зони загрози» image: three panels, one player looking forward, and what the player
sees there. A thin bar in the zone colour runs above each panel. Panel 1, green zone: nothing.
Panel 2, yellow zone: the game's yellow "unknown" map symbol with «?». Panel 3, red zone: the
game's red enemy map symbol.

Usage: zony.py <out-file> <fonts-folder>
<fonts-folder> is the site's node_modules: the labels use the site's own fonts.
Angles are degrees clockwise from up.
"""
import math, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite import soldier
from fonts import paths, font, text
import symbols
from symbols import UNKNOWN

OUT, NODE = sys.argv[1], sys.argv[2]
OSWALD, ROBOTO = paths(NODE)

SS = 4                       # supersampling for lines and shapes
LINE_W = 5                   # line width of the game images, px
PANEL_W, H = 500, 470
EYE = (120, 190)             # the player, facing right
VIEW, HALF = 300, 28         # length and half-angle of the view lines
MARK = (390, 190)            # center of the enemy symbol
BAR_Y, BAR_H, BAR_PAD = 10, 12, 40  # the zone colour bar: top, height, gap to the panel sides

ZONES = [
    ('Зелена зона', 'Ворога немає: 99%', None, (40, 167, 69)),
    ('Жовта зона', '50 на 50', 'unknown', (245, 197, 24)),
    ('Червона зона', 'Контакт буде: 99%', 'enemy', (220, 38, 38)),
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
    symbols.unknown(d, (MARK[0] + ox) * SS, MARK[1] * SS, 30 * SS, 26 * SS, LINE_W * SS)

def enemy_symbol(d, ox):
    symbols.enemy(d, (MARK[0] + ox) * SS, MARK[1] * SS, 62 * SS, LINE_W * SS)

img = Image.new('RGBA', (PANEL_W * 3, H), (255, 255, 255, 255))
big, d = layer(img)
for i, (_, _, mark, colour) in enumerate(ZONES):
    ox = i * PANEL_W
    d.rectangle([(ox + BAR_PAD) * SS, BAR_Y * SS, (ox + PANEL_W - BAR_PAD) * SS, (BAR_Y + BAR_H) * SS],
                fill=colour + (255,))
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
for i, (name, known, mark, _) in enumerate(ZONES):
    ox = i * PANEL_W
    img.alpha_composite(body, (EYE[0] + ox - body.width // 2, EYE[1] - body.height // 2))
    if mark == 'unknown':
        text(t, (MARK[0] + ox, MARK[1] + 2), '?', mark_font, UNKNOWN[1])
    cx = ox + PANEL_W / 2
    text(t, (cx, 375), name, title, (20, 20, 20))
    text(t, (cx, 425), known, sub, (70, 70, 70))

img.convert('RGB').save(OUT)
print(OUT, img.size)
