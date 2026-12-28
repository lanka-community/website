"""Build the Lesson 0 drawings: cover (beside a rock and behind it), the way from cover to cover,
and own sector (every player looks at one enemy, and every player holds their own sector).

Usage: lesson0.py <out-folder> <fonts-folder>
<fonts-folder> is the site's node_modules: the labels use the site's own fonts.
The enemy is always up. Angles are degrees clockwise from up. In each drawing the left panel is
the wrong way and the right panel is the right way.
"""
import math, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite import soldier
from fonts import paths, font, text
from team import ALPHA, COLOUR, tint
import symbols

OUT, NODE = sys.argv[1], sys.argv[2]
OSWALD, _ = paths(NODE)
LABEL = font(OSWALD, 30, 600)
TITLE = font(OSWALD, 38, 600)
SS = 4                 # supersampling for the lines
LINE_W = 5             # line width of the game images, px
GAP = 170              # 10 m between players
ARM = GAP / math.sqrt(2)   # the x and the y step along a 45° arm of the Wedge
VIEW, HALF = 150, 30   # length and half-angle of the sector lines
BODY = tint(soldier(keep_stub=8), COLOUR[ALPHA])
GHOST = Image.blend(Image.new('RGBA', BODY.size, (0, 0, 0, 0)), BODY, 0.3)
INK = (0, 0, 0)
SEEN = (215, 38, 38)            # a line on which the enemy sees the player
ROCK = ((165, 165, 160), (80, 80, 76))   # fill, outline
SHADOW = (223, 236, 223)        # the ground that the enemy does not see
CAPTION = (20, 20, 20)
FRONT, RIGHT, LEFT = 0, 90, 270

# The outline of a rock around (0, 0), for a rock 2 units wide.
SHAPE = [(-1, 0.1), (-0.75, -0.4), (-0.2, -0.55), (0.4, -0.5), (0.85, -0.25), (1, 0.15), (0.6, 0.45),
         (-0.1, 0.5), (-0.7, 0.42)]

def canvas(w, h):
    return Image.new('RGBA', (w, h), (255, 255, 255, 255))

class Layer:
    """A supersampled drawing over an image. Sizes and places are in image pixels."""
    def __init__(self, img):
        self.img = img
        self.big = Image.new('RGBA', (img.width * SS, img.height * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.big)

    def line(self, a, b, colour=INK, width=LINE_W):
        self.d.line([(a[0] * SS, a[1] * SS), (b[0] * SS, b[1] * SS)], fill=colour + (255,), width=width * SS)

    def polygon(self, points, colour):
        self.d.polygon([(x * SS, y * SS) for x, y in points], fill=colour + (255,))

    def arrow(self, a, b, colour=INK, head=22, start=34, stop=34):
        """A line from a to b with a head at b; it leaves out `start` and `stop` px at the ends."""
        n = math.dist(a, b); ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
        a = (a[0] + ux * start, a[1] + uy * start); tip = (b[0] - ux * stop, b[1] - uy * stop)
        base = (tip[0] - ux * head, tip[1] - uy * head)
        self.line(a, base, colour)
        px, py = -uy * head * 0.6, ux * head * 0.6
        self.polygon([tip, (base[0] + px, base[1] + py), (base[0] - px, base[1] - py)], colour)

    def sector(self, x, y, facing, view=VIEW):
        for a in (facing - HALF, facing + HALF):
            r = math.radians(a)
            self.line((x, y), (x + view * math.sin(r), y - view * math.cos(r)))

    def rock(self, x, y, r):
        self.polygon(rock_points(x, y, r + LINE_W), ROCK[1])
        self.polygon(rock_points(x, y, r), ROCK[0])

    def enemy(self, x, y, r=40):
        symbols.enemy(self.d, x * SS, y * SS, r * SS, LINE_W * SS)

    def divider(self, x):
        self.line((x, 40), (x, self.img.height - 40), width=2)

    def done(self):
        self.img.alpha_composite(self.big.resize(self.img.size, Image.LANCZOS))

def rock_points(x, y, r):
    return [(x + px * r, y + py * r) for px, py in SHAPE]

def player(img, x, y, facing, body=BODY):
    s = body.rotate(-facing, Image.BICUBIC, expand=True)
    img.alpha_composite(s, (int(round(x - s.width / 2)), int(round(y - s.height / 2))))

def save(img, name):
    img.convert('RGB').save(os.path.join(OUT, name))
    print(name, img.size)

def captions(img, panel, left, right):
    t = ImageDraw.Draw(img)
    text(t, (panel / 2, img.height - 45), left, TITLE, CAPTION)
    text(t, (panel + panel / 2, img.height - 45), right, TITLE, CAPTION)

# 1. Cover. The same rock and the same enemy. Beside the rock the enemy sees the player (red
#    line). Behind the rock the player is on the ground that the enemy does not see (green).
PANEL, H, R = 600, 760, 75
img = canvas(2 * PANEL, H)
under, d = Layer(img), Layer(img)
enemy_y, rock_y, player_y = 90, 400, 505
for left in (0, PANEL):
    cx = left + PANEL / 2
    edges = [min(rock_points(cx, rock_y, R)), max(rock_points(cx, rock_y, R))]
    far = [(cx + (x - cx) * (640 - enemy_y) / (y - enemy_y), 640) for x, y in edges]
    under.polygon([edges[0], edges[1], far[1], far[0]], SHADOW)
    d.rock(cx, rock_y, R)
    d.enemy(cx, enemy_y)
wrong, right = (PANEL / 2 + 150, rock_y), (PANEL + PANEL / 2, player_y)
d.arrow((PANEL / 2, enemy_y), wrong, SEEN, start=62)
d.arrow((PANEL + PANEL / 2, enemy_y), (PANEL + PANEL / 2, rock_y - 0.55 * R), SEEN, start=62, stop=8)
d.divider(PANEL)
under.done(); d.done()
player(img, *wrong, FRONT)
player(img, *right, FRONT)
captions(img, PANEL, 'Поруч із каменем: ворог бачить', 'За каменем: ворог не бачить')
save(img, 'urok-0-ukryttia.png')

# 2. From cover to cover. The same start and the same end. On the left one long way in the open.
#    On the right three short ways, and a stop behind a rock after each one.
PANEL, H, R = 600, 1080, 52
BEHIND = 72            # the player behind a rock: px from the center of the rock
START, END = (300, 900), (300, 300)
STOPS = [(460, 710), (150, 500)]
SIDE = 85              # a player leaves the rock at its side, SIDE px from the middle
img = canvas(2 * PANEL, H)
d = Layer(img)
for left in (0, PANEL):
    d.enemy(left + PANEL / 2, 60, 34)
    for x, y in [START, END] + STOPS:
        d.rock(left + x, y - BEHIND, R)
way = [START, STOPS[0], STOPS[1], END]
def go(left, a, side, b, colour):
    corner = (left + a[0] + side * SIDE, a[1] - 15)
    d.line((left + a[0] + side * 34, a[1] - 6), corner, colour)
    d.arrow(corner, (left + b[0], b[1]), colour, start=0)
go(0, START, 1, END, SEEN)
for a, side, b in zip(way, (1, -1, 1), way[1:]):
    go(PANEL, a, side, b, INK)
d.divider(PANEL)
d.done()
player(img, *START, FRONT, GHOST)
player(img, *END, FRONT)
for x, y in way[:-1]:
    player(img, PANEL + x, y, FRONT, GHOST)
player(img, PANEL + END[0], END[1], FRONT)
captions(img, PANEL, 'Один довгий шлях', 'Три короткі шляхи')
save(img, 'urok-0-ruh.png')

# 3. Own sector: Alpha in its Wedge from Lesson 2, one enemy in front and one on the left. On the
#    left panel all four players look at the enemy in front, and nobody sees the enemy on the
#    left. On the right panel each player holds the sector from Lesson 2, and the MG sees them.
PANEL, H = 860, 860
PLACES = [(0, 0), (-ARM, ARM), (ARM, ARM), (2 * ARM, 2 * ARM)]
SECTORS = [FRONT, LEFT, RIGHT, RIGHT]
NAMES = [('FTL A', (-80, 0)), ('MG', (0, 62)), ('гранатометник', (-30, 62)), ('стрілець', (0, 62))]
img = canvas(2 * PANEL, H)
d = Layer(img)
x0, y0 = 420, 330
front, side = (x0, 80), (90, y0 + ARM)
for left in (0, PANEL):
    d.enemy(left + front[0], front[1])
    d.enemy(left + side[0], side[1])
for (px, py), facing in zip(PLACES, SECTORS):
    x, y = x0 + px, y0 + py
    to_enemy = math.degrees(math.atan2(front[0] - x, y - front[1]))
    d.sector(x, y, to_enemy, 105)
    d.sector(PANEL + x, y, facing)
d.divider(PANEL)
d.done()
t = ImageDraw.Draw(img)
for (px, py), facing, (name, at) in zip(PLACES, SECTORS, NAMES):
    x, y = x0 + px, y0 + py
    player(img, x, y, math.degrees(math.atan2(front[0] - x, y - front[1])))
    player(img, PANEL + x, y, facing)
    text(t, (PANEL + x + at[0], y + at[1]), name, LABEL, COLOUR[ALPHA])
    if name == 'гранатометник':
        at = (140, -50)         # on the left panel the view line of the last player is below
    text(t, (x + at[0], y + at[1]), name, LABEL, COLOUR[ALPHA])
captions(img, PANEL, 'Усі дивляться в один бік', 'Кожен тримає свій сектор')
save(img, 'urok-0-sektor.png')
