"""Build the Lesson 4 drawings: the Line of Alpha, the switch from the Wedge to the Line, the squad
in the Line, «Стоп» in the Line with sectors, and the mistake (one player walks ahead of the Line).

Usage: lesson4.py <out-folder> <fonts-folder>
<fonts-folder> is the site's node_modules: the labels use the site's own fonts.
Travel is up, so the left of the screen is the left of the players. Angles are degrees clockwise
from up. 10 m in the game = GAP px. The order from the left is the same as in the Wedge of Lesson 2:
the MG, the FTL, the grenadier, the rifleman. The two teams are TEAM_GAP apart between their
nearest players.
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
ARM = GAP / math.sqrt(2)   # the x and the y step along a 45° arm of the Wedge
TEAM_GAP = 2 * GAP     # 20 m between the nearest players of the two teams
VIEW, HALF = 150, 30   # length and half-angle of the sector lines
BODY = {team: tint(soldier(keep_stub=8), COLOUR[team]) for team in (SL, ALPHA, BRAVO)}
GHOST = {team: Image.blend(Image.new('RGBA', b.size, (0, 0, 0, 0)), b, 0.3) for team, b in BODY.items()}
INK = (0, 0, 0, 255)
BLOCKED = (215, 38, 38, 255)

# Sector directions.
FRONT, RIGHT, BACK, LEFT = 0, 90, 180, 270

# The places from the FTL: the FTL, the left, the right, the far right.
WEDGE = [(0, 0), (-ARM, ARM), (ARM, ARM), (2 * ARM, 2 * ARM)]
LINE = [(0, 0), (-GAP, 0), (GAP, 0), (2 * GAP, 0)]
ROLES = ['FTL A', 'MG', 'гранатометник', 'стрілець']
BELOW = (0, 58)        # a label under the soldier: the sector lines go up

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

def team(x0, y0, places, team_, sectors, labels=None, ats=None):
    """A team in its places from the FTL at (x0, y0). sectors None draws no lines."""
    n = len(places)
    labels = (labels or []) + [None] * n; ats = (ats or []) + [None] * n
    return [(x0 + px, y0 + py, s if s is not None else FRONT, s is not None, team_, label, at)
            for (px, py), s, label, at in zip(places, sectors or [None] * n, labels, ats)]

# 1. The Line of Alpha on the move, with the role of each place. Every weapon points to the front.
W, H = 1000, 400; x0 = 415; y0 = 240
save(draw(canvas(W, H), team(x0, y0, LINE, ALPHA, [FRONT] * 4, ROLES, [BELOW] * 4)),
     'urok-4-liniia.png')

# 2. «Лінією»: Alpha walked in the Wedge (pale). FTL A stays, the others move up beside him.
W, H = 1000, 480; x0 = 415; y0 = 160
img = canvas(W, H)
big, d = layer(img)
for (ax, ay), (bx, by) in list(zip(WEDGE, LINE))[1:]:
    arrow(d, (x0 + ax, y0 + ay), (x0 + bx, y0 + by))
ink(img, big)
pale = [(x0 + px, y0 + py, FRONT, ALPHA) for px, py in WEDGE[1:]]
save(draw(img, team(x0, y0, LINE, ALPHA, None, ROLES, [(0, -62)] * 4), pale), 'urok-4-perehid.png')

# 3 and 4. The squad: Alpha on the left, Bravo on the right, the SL GAP behind the middle between
#    them. On the move every weapon points to the front, and the SL has no sector. On «Стоп» the two
#    outer players look to their sides, and the SL looks to the back.
W = 1660; xa = 320; y0 = 240
xb = xa + 2 * GAP + TEAM_GAP + GAP
xs = (xa + 2 * GAP + xb - GAP) / 2

def squad(name, h, alpha, bravo, sl_facing, sl_sector):
    people = team(xa, y0, LINE, ALPHA, alpha, [LEADER[ALPHA]], [BELOW])
    people += team(xb, y0, LINE, BRAVO, bravo, [LEADER[BRAVO]], [BELOW])
    people.append((xs, y0 + GAP, sl_facing, sl_sector, SL, LEADER[SL], (-75, 0)))
    save(draw(canvas(W, h), people), name)

squad('urok-4-viddilennia.png', 500, [FRONT] * 4, [FRONT] * 4, FRONT, False)
squad('urok-4-stop.png', 620, [FRONT, LEFT, FRONT, FRONT], [FRONT, FRONT, FRONT, RIGHT], BACK, True)

# 5. The mistake: the enemy in front of the MG. On the left the grenadier is 10 m ahead of the Line
#    and stands in the line of fire of the rifleman (red cross). On the right the Line is straight,
#    and the lines of all 4 players are free.
PANEL, H = 800, 880
y0 = 700
AIM = y0 - 3 * GAP     # the lines of fire meet here, so 10 m ahead is exactly on the rifleman's line
img = canvas(2 * PANEL, H)
broken = [(0, 0), (-GAP, 0), (GAP, -GAP), (2 * GAP, 0)]
lx, rx = PANEL / 2 - GAP / 2, PANEL + PANEL / 2 - GAP / 2
big, d = layer(img)
for x, places in ((lx, broken), (rx, LINE)):
    for px, py in places:
        end = (x - GAP, AIM)
        if places is broken and px == 2 * GAP:
            end = (x + GAP + 0.3 * GAP, y0 - 0.7 * GAP)
        line(d, (x + px, y0 + py), end)
d.line([(PANEL * SS, 40 * SS), (PANEL * SS, (H - 40) * SS)], fill=255, width=2 * SS)
ink(img, big)
big, d = layer(img)
cross(d, (lx + 1.3 * GAP, y0 - 0.7 * GAP))
ink(img, big, BLOCKED)
big = Image.new('RGBA', (img.width * SS, img.height * SS), (0, 0, 0, 0))
for x in (lx, rx):
    symbols.enemy(ImageDraw.Draw(big), (x - GAP) * SS, (AIM - 46) * SS, 44 * SS, LINE_W * SS)
img.alpha_composite(big.resize(img.size, Image.LANCZOS))
draw(img, team(lx, y0, broken, ALPHA, None) + team(rx, y0, LINE, ALPHA, None))
t = ImageDraw.Draw(img)
text(t, (PANEL / 2, H - 45), 'Один вийшов уперед: стріляють 3', TITLE, (20, 20, 20))
text(t, (PANEL + PANEL / 2, H - 45), 'Рівна лінія: стріляють 4', TITLE, (20, 20, 20))
save(img, 'urok-4-pomylka.png')
