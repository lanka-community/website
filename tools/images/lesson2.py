"""Build the Lesson 2 drawings: the Wedge of Alpha, the squad in two Wedges, the switch from the
Column to the Wedge, and the mistake (the Column in contact).

Usage: lesson2.py <out-folder> <fonts-folder>
<fonts-folder> is the site's node_modules: the labels use the site's own fonts.
Travel is up, so the left of the screen is the left of the players. Angles are degrees clockwise
from up. 10 m in the game = GAP px. The Wedge arms go back at 45°, so a player on an arm is GAP
from the player before them.
"""
import math, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite import soldier
from fonts import paths, font, text
from team import SL, ALPHA, BRAVO, COLOUR, LEADER, tint
import symbols

OUT, NODE = sys.argv[1], sys.argv[2]
OSWALD, _ = paths(NODE)
LABEL = font(OSWALD, 30, 600)
TITLE = font(OSWALD, 40, 600)
SS = 4                 # supersampling for the lines
LINE_W = 5             # line width of the game images, px
GAP = 170              # 10 m between players
ARM = GAP / math.sqrt(2)   # the x and the y step along a 45° arm
VIEW, HALF = 150, 30   # length and half-angle of the sector lines
BODY = {team: tint(soldier(keep_stub=8), COLOUR[team]) for team in (SL, ALPHA, BRAVO)}
GHOST = {team: Image.blend(Image.new('RGBA', b.size, (0, 0, 0, 0)), b, 0.3) for team, b in BODY.items()}
INK = (0, 0, 0, 255)
BLOCKED = (215, 38, 38, 255)

# Sector directions.
FRONT, RIGHT, BACK, LEFT = 0, 90, 180, 270

# The Wedge of one fireteam, from its point: the point, the left, the right, the far right.
PLACES = [(0, 0), (-ARM, ARM), (ARM, ARM), (2 * ARM, 2 * ARM)]
ROLES = ['FTL A', 'MG', 'гранатометник', 'стрілець']

def canvas(w, h):
    return Image.new('RGBA', (w, h), (255, 255, 255, 255))

def layer(img):
    big = Image.new('L', (img.width * SS, img.height * SS), 0)
    return big, ImageDraw.Draw(big)

def ink(img, big, colour=INK):
    img.paste(colour, (0, 0), big.resize(img.size, Image.LANCZOS))

def line(d, a, b):
    d.line([(a[0] * SS, a[1] * SS), (b[0] * SS, b[1] * SS)], fill=255, width=LINE_W * SS)

def arrow(d, a, b, head=22):
    """A line from a to b with a head at b; the line stops 34 px before b, out of the body."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy); ux, uy = dx / n, dy / n
    a = (a[0] + ux * 34, a[1] + uy * 34); tip = (b[0] - ux * 34, b[1] - uy * 34)
    base = (tip[0] - ux * head, tip[1] - uy * head)
    line(d, a, base)
    px, py = -uy * head * 0.6, ux * head * 0.6
    d.polygon([(tip[0] * SS, tip[1] * SS), ((base[0] + px) * SS, (base[1] + py) * SS),
               ((base[0] - px) * SS, (base[1] - py) * SS)], fill=255)

def cross(d, c, r=16):
    line(d, (c[0] - r, c[1] - r), (c[0] + r, c[1] + r))
    line(d, (c[0] - r, c[1] + r), (c[0] + r, c[1] - r))

def draw(img, people, ghosts=()):
    """people: (x, y, facing, sector, team, label, label_at). sector False draws no lines.
    label_at is the (dx, dy) of the label center from the soldier, on the side free of lines.
    ghosts: (x, y, facing, team), soldiers drawn pale: where a player was before a move."""
    big, d = layer(img)
    for x, y, facing, sector, *_ in people:
        if sector:
            for a in (facing - HALF, facing + HALF):
                r = math.radians(a)
                line(d, (x, y), (x + VIEW * math.sin(r), y - VIEW * math.cos(r)))
    ink(img, big)
    for x, y, facing, team in ghosts:
        s = GHOST[team].rotate(-facing, Image.BICUBIC, expand=True)
        img.alpha_composite(s, (int(round(x - s.width / 2)), int(round(y - s.height / 2))))
    t = ImageDraw.Draw(img)
    for x, y, facing, _, team, label, at in people:
        s = BODY[team].rotate(-facing, Image.BICUBIC, expand=True)
        img.alpha_composite(s, (int(round(x - s.width / 2)), int(round(y - s.height / 2))))
        if label:
            text(t, (x + at[0], y + at[1]), label, LABEL, COLOUR[team])
    return img

def save(img, name):
    img.convert('RGB').save(os.path.join(OUT, name))
    print(name, img.size)

def wedge(x0, y0, team, sectors, labels, ats):
    return [(x0 + px, y0 + py, f, True, team, label, at)
            for (px, py), f, label, at in zip(PLACES, sectors, labels, ats)]

# 1. The Wedge of Alpha with the role of each place. FTL A looks to the front, the MG to the left,
#    the grenadier and the rifleman to the right.
W, H = 1000, 620; x0 = 440; y0 = 200
save(draw(canvas(W, H), wedge(x0, y0, ALPHA, [FRONT, LEFT, RIGHT, RIGHT], ROLES,
                              [(-80, 0), (0, -62), (-40, -60), (0, 62)])),
     'urok-2-klyn.png')

# 2. The squad: Alpha in front, the SL behind the middle of Alpha (GAP from the MG and from the
#    grenadier), Bravo GAP behind the SL. FTL B looks to the left, the last Bravo player to the
#    back. The SL has no sector. Only the leaders get a label.
W, H = 1000, 1100; x0 = 440; y0 = 200
sl = (x0, y0 + ARM + math.sqrt(GAP ** 2 - ARM ** 2))
fb = (x0, sl[1] + GAP)
alpha = wedge(x0, y0, ALPHA, [FRONT, LEFT, RIGHT, RIGHT], [LEADER[ALPHA], None, None, None],
              [(-80, 0), None, None, None])
bravo = wedge(fb[0], fb[1], BRAVO, [LEFT, LEFT, RIGHT, BACK], [LEADER[BRAVO], None, None, None],
              [(70, -50), None, None, None])
save(draw(canvas(W, H), alpha + [(sl[0], sl[1], FRONT, False, SL, LEADER[SL], (-75, 0))] + bravo),
     'urok-2-viddilennia.png')

# 3. «Клином»: Alpha walked in the Column (pale). FTL A stops, the MG moves to the left,
#    the grenadier and the rifleman move to the right.
W, H = 1000, 760; x0 = 420; y0 = 130
column = [(x0, y0 + i * GAP, FRONT, ALPHA) for i in range(4)]
img = canvas(W, H)
big, d = layer(img)
for (cx, cy, _, _), (px, py) in list(zip(column, PLACES))[1:]:
    arrow(d, (cx, cy), (x0 + px, y0 + py))
ink(img, big)
ats = [(0, -62), (-40, -55), (40, -55), (0, -62)]
save(draw(img, [(x0 + px, y0 + py, FRONT, False, ALPHA, label, at)
                for (px, py), label, at in zip(PLACES, ROLES, ats)], column[1:]),
     'urok-2-perehid.png')

# 4. The mistake: the enemy in front of Alpha. In the Column (left) only FTL A has a free line
#    of fire: the line of each other player ends at the player in front (red cross).
#    In the Wedge (right) the lines of all 4 players are free.
PANEL, H = 700, 1000
img = canvas(2 * PANEL, H)
enemy_y = 100
big, d = layer(img)
cx = PANEL / 2
col = [(cx, 340 + i * GAP) for i in range(4)]
line(d, col[0], (cx, enemy_y + 40))
for (x, y), (_, fy) in zip(col[1:], col):
    line(d, (x, y - 30), (x, fy + 60))
ink(img, big)
big, d = layer(img)
for (x, y), (_, fy) in zip(col[1:], col):
    cross(d, (x, fy + 60))
ink(img, big, BLOCKED)
wx, wy = PANEL + PANEL / 2 - ARM / 2, 340
big, d = layer(img)
for px, py in PLACES:
    line(d, (wx + px, wy + py), (PANEL + PANEL / 2, enemy_y + 40))
d.line([(PANEL * SS, 40 * SS), (PANEL * SS, (H - 40) * SS)], fill=255, width=2 * SS)
ink(img, big)
big = Image.new('RGBA', (img.width * SS, img.height * SS), (0, 0, 0, 0))
for ex in (cx, PANEL + PANEL / 2):
    symbols.enemy(ImageDraw.Draw(big), ex * SS, enemy_y * SS, 44 * SS, LINE_W * SS)
img.alpha_composite(big.resize(img.size, Image.LANCZOS))
people = [(x, y, FRONT, False, ALPHA, None, None) for x, y in col]
people += [(wx + px, wy + py, FRONT, False, ALPHA, None, None) for px, py in PLACES]
draw(img, people)
t = ImageDraw.Draw(img)
text(t, (cx, H - 45), 'Колона: стріляє 1', TITLE, (20, 20, 20))
text(t, (PANEL + PANEL / 2, H - 45), 'Клин: стріляють 4', TITLE, (20, 20, 20))
save(img, 'urok-2-pomylka.png')
