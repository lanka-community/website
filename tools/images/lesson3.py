"""Build the Lesson 3 drawings: one bound of one fireteam in two pairs, one bound of the squad,
«Стоп» in bounding with sectors, and the mistake (both teams move at the same time).

Usage: lesson3.py <out-folder> <fonts-folder>
<fonts-folder> is the site's node_modules: the labels use the site's own fonts.
Travel is up, so the left of the screen is the left of the players. Angles are degrees clockwise
from up. 10 m in the game = GAP px. Each team stands in its Wedge from Lesson 2. The two teams are
TEAM_GAP apart between their nearest players. Every bound in the drawings is 20 m: a bound in
the forest, where the covering team still sees the moving team.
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
BOUND = 2 * GAP        # 20 m
VIEW, HALF = 150, 30   # length and half-angle of the sector lines
BODY = {team: tint(soldier(keep_stub=8), COLOUR[team]) for team in (SL, ALPHA, BRAVO)}
GHOST = {team: Image.blend(Image.new('RGBA', b.size, (0, 0, 0, 0)), b, 0.3) for team, b in BODY.items()}
INK = (0, 0, 0, 255)

# Sector directions.
FRONT, RIGHT, BACK, LEFT = 0, 90, 180, 270

# The Wedge places from the point: the point, the left, the right, the far right.
PLACES = [(0, 0), (-ARM, ARM), (ARM, ARM), (2 * ARM, 2 * ARM)]
PAIR = PLACES[:2]      # a pair: the point and the left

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
    """A team in its Wedge places from the point (x0, y0). sectors None draws no lines."""
    n = len(places)
    labels = (labels or []) + [None] * n; ats = (ats or []) + [None] * n
    return [(x0 + px, y0 + py, s if s is not None else FRONT, s is not None, team_, label, at)
            for (px, py), s, label, at in zip(places, sectors or [None] * n, labels, ats)]

def ghosts(x0, y0, places, team_):
    return [(x0 + px, y0 + py, FRONT, team_) for px, py in places]

def bound(img, x0, y0, places):
    """Arrows from where a team was (point at y0) to where it is now (BOUND ahead)."""
    big, d = layer(img)
    for px, py in places:
        arrow(d, (x0 + px, y0 + py), (x0 + px, y0 + py - BOUND))
    ink(img, big)

def right_of(x0, left_places, right_places):
    """The point x of the right team: TEAM_GAP right of the rightmost player of the left team."""
    return x0 + max(px for px, _ in left_places) + TEAM_GAP - min(px for px, _ in right_places)

# 1. One fireteam in two pairs. «Рух перекатами, двійка MG прикриває»: the MG pair on the right covers to
#    the front, its last player looks to the outer side (right). The FTL pair on the left makes
#    its bound: pale where it was, solid where it is now.
W, H = 1060, 720; xf = 440; y0 = 440
xm = right_of(xf, PAIR, PAIR)
img = canvas(W, H)
bound(img, xf, y0, PAIR)
ftl = team(xf, y0 - BOUND, PAIR, ALPHA, None, ['FTL A', 'гранатометник'], [(-80, 0), (-130, 0)])
mg = team(xm, y0, PAIR, ALPHA, [FRONT, RIGHT], ['MG', 'стрілець'], [(-60, 0), (0, 62)])
save(draw(img, ftl + mg, ghosts(xf, y0, PAIR, ALPHA)), 'urok-3-pary.png')

# 2. The squad. «Рух перекатами, Alpha прикриває»: Alpha on the left covers to the front, its last
#    player looks to the left. Bravo on the right makes its bound. The SL stays with the covering
#    team, behind the middle between the two teams, and has no sector.
W, H = 1460, 960; xa = 320; y0 = 460
xb = right_of(xa, PLACES, PLACES)
img = canvas(W, H)
bound(img, xb, y0, PLACES)
alpha = team(xa, y0, PLACES, ALPHA, [FRONT, FRONT, FRONT, LEFT], [LEADER[ALPHA]], [(0, 70)])
bravo = team(xb, y0 - BOUND, PLACES, BRAVO, None, [LEADER[BRAVO]], [(-80, 0)])
sl = ((xa + 2 * ARM + xb - ARM) / 2, y0 + 2 * ARM + GAP)
people = alpha + bravo + [(sl[0], sl[1], FRONT, False, SL, LEADER[SL], (-75, 0))]
save(draw(img, people, ghosts(xb, y0, PLACES, BRAVO)), 'urok-3-viddilennia.png')

# 3. «Стоп»: both teams stand side by side in their Wedges, the SL behind the middle between
#    them. Every weapon points to the front; the last player of Alpha looks to the left, the last
#    player of Bravo to the right.
W, H = 1460, 700; xa = 320; y0 = 200
xb = right_of(xa, PLACES, PLACES)
alpha = team(xa, y0, PLACES, ALPHA, [FRONT, FRONT, FRONT, LEFT], [LEADER[ALPHA]], [(0, 70)])
bravo = team(xb, y0, PLACES, BRAVO, [FRONT, FRONT, FRONT, RIGHT], [LEADER[BRAVO]], [(0, 70)])
sl = ((xa + 2 * ARM + xb - ARM) / 2, y0 + 2 * ARM + GAP)
people = alpha + bravo + [(sl[0], sl[1], FRONT, False, SL, LEADER[SL], (-75, 0))]
save(draw(canvas(W, H), people), 'urok-3-stop.png')

# 4. The mistake: the enemy in front of one fireteam in two pairs. On the left both pairs make a
#    bound at the same time, and no line of fire covers them. On the right the FTL pair makes its
#    bound, and both players of the MG pair have a line of fire to the enemy.
PANEL, H = 800, 1060
img = canvas(2 * PANEL, H)
enemy_y, y0 = 100, 780
span = max(px for px, _ in PAIR) - min(px for px, _ in PAIR)
cols = []
for left in (0, PANEL):
    xf = left + (PANEL - (2 * span + TEAM_GAP)) / 2 + span
    cols.append((xf, right_of(xf, PAIR, PAIR)))
(lf, lm), (rf, rm) = cols
for x in (lf, lm, rf):
    bound(img, x, y0, PAIR)
big, d = layer(img)
for px, py in PAIR:
    line(d, (rm + px, y0 + py), (PANEL + PANEL / 2, enemy_y + 40))
d.line([(PANEL * SS, 40 * SS), (PANEL * SS, (H - 40) * SS)], fill=255, width=2 * SS)
ink(img, big)
big = Image.new('RGBA', (img.width * SS, img.height * SS), (0, 0, 0, 0))
for ex in (PANEL / 2, PANEL + PANEL / 2):
    symbols.enemy(ImageDraw.Draw(big), ex * SS, enemy_y * SS, 44 * SS, LINE_W * SS)
img.alpha_composite(big.resize(img.size, Image.LANCZOS))
people = team(lf, y0 - BOUND, PAIR, ALPHA, None) + team(lm, y0 - BOUND, PAIR, ALPHA, None)
people += team(rf, y0 - BOUND, PAIR, ALPHA, None) + team(rm, y0, PAIR, ALPHA, None)
pale = ghosts(lf, y0, PAIR, ALPHA) + ghosts(lm, y0, PAIR, ALPHA) + ghosts(rf, y0, PAIR, ALPHA)
draw(img, people, pale)
t = ImageDraw.Draw(img)
text(t, (PANEL / 2, H - 45), 'Рухаються обидві: прикриває 0', TITLE, (20, 20, 20))
text(t, (PANEL + PANEL / 2, H - 45), 'Рухається одна: прикривають 2', TITLE, (20, 20, 20))
save(img, 'urok-3-pomylka.png')
