"""Build the Lesson 7 drawings: the two steps of the squad's way out of a fight, the same with one
fireteam in two pairs, and the mistake (everyone runs at the same time).

Usage: lesson7.py <out-folder> <fonts-folder>
<fonts-folder> is the site's node_modules: the labels use the site's own fonts.
The enemy is up and the squad moves down, away from the enemy. A player who faces the enemy has
Alpha on the left, as in Lesson 3. Angles are degrees clockwise from up. 10 m in the game = GAP px;
the enemy and the smoke stand closer than in the game. Every bound in the drawings is 20 m.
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
BOUND = 2 * GAP        # 20 m, away from the enemy
VIEW, HALF = 150, 30   # length and half-angle of the sector lines
BODY = {team: tint(soldier(keep_stub=8), COLOUR[team]) for team in (SL, ALPHA, BRAVO)}
GHOST = {team: Image.blend(Image.new('RGBA', b.size, (0, 0, 0, 0)), b, 0.3) for team, b in BODY.items()}
INK = (0, 0, 0, 255)
SMOKE, SMOKE_TEXT = (222, 224, 227, 255), (110, 115, 122)
ENEMY_TEXT = (170, 30, 30)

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
    """Arrows from where a team was (point at y0) to where it is now (BOUND farther from the enemy)."""
    big, d = layer(img)
    for px, py in places:
        arrow(d, (x0 + px, y0 + py), (x0 + px, y0 + py + BOUND))
    ink(img, big)

def right_of(x0, left_places, right_places):
    """The point x of the right team: TEAM_GAP right of the rightmost player of the left team."""
    return x0 + max(px for px, _ in left_places) + TEAM_GAP - min(px for px, _ in right_places)

def enemy(img, x, y, label=True):
    big = Image.new('RGBA', (img.width * SS, img.height * SS), (0, 0, 0, 0))
    symbols.enemy(ImageDraw.Draw(big), x * SS, y * SS, 44 * SS, LINE_W * SS)
    img.alpha_composite(big.resize(img.size, Image.LANCZOS))
    if label:
        text(ImageDraw.Draw(img), (x + 100, y), 'ворог', LABEL, ENEMY_TEXT)

def smoke(img, x, y, width):
    """A cloud of smoke, `width` px wide, between the squad and the enemy."""
    big, d = layer(img)
    n = round(width / 60)
    for i in range(n + 1):
        cx = x - width / 2 + i * width / n
        r = 34 if i in (0, n) else (50, 42, 56)[i % 3]
        cy = y + (-8, 10, 0)[i % 3]
        d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], fill=255)
    ink(img, big, SMOKE)
    text(ImageDraw.Draw(img), (x, y), 'дим', LABEL, SMOKE_TEXT)

# 1. The squad, step 1. «Відходимо перекатами, Alpha прикриває»: Alpha on the left stays and covers to the
#    enemy, its last player looks to the left. Bravo on the right went back behind the smoke and
#    faces the enemy again. The SL stays with Alpha, behind the middle between the two teams.
W, H = 1460, 1100; xa = 320; y0 = 460
xb = right_of(xa, PLACES, PLACES)
mid = (xa + 2 * ARM + xb - ARM) / 2
sl_y = y0 + 2 * ARM + GAP
COVER_A = [FRONT, FRONT, FRONT, LEFT]
COVER_B = [FRONT, FRONT, FRONT, RIGHT]
img = canvas(W, H)
enemy(img, mid, 75); smoke(img, mid, 215, 900)
bound(img, xb, y0, PLACES)
alpha = team(xa, y0, PLACES, ALPHA, COVER_A, [LEADER[ALPHA]], [(0, 70)])
bravo = team(xb, y0 + BOUND, PLACES, BRAVO, None, [LEADER[BRAVO]], [(0, 60)])
people = alpha + bravo + [(mid, sl_y, FRONT, False, SL, LEADER[SL], (-75, 0))]
save(draw(img, people, ghosts(xb, y0, PLACES, BRAVO)), 'urok-7-krok-1.png')

# 2. The squad, step 2: Bravo covers from its new place, its last player looks to the right.
#    Alpha and the SL go back, and Alpha stands beside Bravo on its own side.
W, H = 1460, 1270
img = canvas(W, H)
enemy(img, mid, 75); smoke(img, mid, 215, 900)
bound(img, xa, y0, PLACES)
bound(img, mid, sl_y, [(0, 0)])
alpha = team(xa, y0 + BOUND, PLACES, ALPHA, None, [LEADER[ALPHA]], [(0, 60)])
bravo = team(xb, y0 + BOUND, PLACES, BRAVO, COVER_B, [LEADER[BRAVO]], [(0, 70)])
people = alpha + bravo + [(mid, sl_y + BOUND, FRONT, False, SL, LEADER[SL], (-75, 0))]
pale = ghosts(xa, y0, PLACES, ALPHA) + [(mid, sl_y, FRONT, SL)]
save(draw(img, people, pale), 'urok-7-krok-2.png')

# 3. One fireteam in two pairs. «Відходимо перекатами, двійка MG прикриває»: the MG pair on the right covers
#    to the enemy, its last player looks to the outer side (right). The FTL pair on the left went back.
W, H = 1060, 1040; xf = 440; y0 = 460
xm = right_of(xf, PAIR, PAIR)
mid = (xf + xm - ARM) / 2
img = canvas(W, H)
enemy(img, mid, 75); smoke(img, mid, 215, 660)
bound(img, xf, y0, PAIR)
ftl = team(xf, y0 + BOUND, PAIR, ALPHA, None, ['FTL A', 'гранатометник'], [(80, 0), (0, 55)])
mg = team(xm, y0, PAIR, ALPHA, [FRONT, RIGHT], ['MG', 'стрілець'], [(-60, 0), (0, 62)])
save(draw(img, ftl + mg, ghosts(xf, y0, PAIR, ALPHA)), 'urok-7-pary.png')

# 4. The mistake, with one fireteam in two pairs. On the left both pairs run from the enemy at the
#    same time, their backs to it, and no line of fire covers them. On the right only the FTL pair
#    went back, and both players of the MG pair have a line of fire to the enemy.
PANEL, H = 800, 1120
img = canvas(2 * PANEL, H)
enemy_y, y0 = 100, 480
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
for ex in (PANEL / 2, PANEL + PANEL / 2):
    enemy(img, ex, enemy_y)
runners = [(x + px, y0 + BOUND + py, BACK, False, ALPHA, None, None) for x in (lf, lm) for px, py in PAIR]
people = runners + team(rf, y0 + BOUND, PAIR, ALPHA, None) + team(rm, y0, PAIR, ALPHA, None)
pale = ghosts(lf, y0, PAIR, ALPHA) + ghosts(lm, y0, PAIR, ALPHA) + ghosts(rf, y0, PAIR, ALPHA)
draw(img, people, pale)
t = ImageDraw.Draw(img)
text(t, (PANEL / 2, H - 45), 'Біжать обидві: прикриває 0', TITLE, (20, 20, 20))
text(t, (PANEL + PANEL / 2, H - 45), 'Відходить одна: прикривають 2', TITLE, (20, 20, 20))
save(img, 'urok-7-pomylka.png')
