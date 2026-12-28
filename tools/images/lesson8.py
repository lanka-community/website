"""Build the Lesson 8 drawings: the way around (Bravo holds the enemy with fire, Alpha goes around on
the left), the assault (the fire moves right, then stops), the end of the attack, one group in
pairs, and the mistake (the way around is too close to the line of fire).

Usage: lesson8.py <out-folder> <fonts-folder>
<fonts-folder> is the site's node_modules: the labels use the site's own fonts.
The enemy is at the top and looks down, at the group that covers. 10 m between players = GAP px, but
the enemy and the way around are drawn closer than in the game. Angles are degrees clockwise from
up. Every line of fire is checked: a friend in front of the shooter must be at least CLEAR px from
it, and a player of the group that goes around at least 10 m from it.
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
TITLE = font(OSWALD, 42, 600)
SS = 4                 # supersampling for the lines
LINE_W = 5             # line width of the game images, px
GAP = 120              # 10 m between players
ARM = GAP / math.sqrt(2)   # the x and the y step along a 45° arm of the Wedge
CLEAR = 34             # the smallest distance from a line of fire to a friend, px
BODY = {team: tint(soldier(keep_stub=8), COLOUR[team]) for team in (SL, ALPHA, BRAVO)}
GHOST = {team: Image.blend(Image.new('RGBA', b.size, (0, 0, 0, 0)), b, 0.3) for team, b in BODY.items()}
INK, GREY, PALE = (0, 0, 0, 255), (125, 125, 125, 255), (175, 175, 175, 255)
TEXT = (20, 20, 20)
WOOD = (200, 214, 186, 255)
UP, RIGHT, DOWN = 0, 90, 180

# The Wedge places from the point: the point (FTL), the left (MG), the right, the far right.
PLACES = [(0, 0), (-ARM, ARM), (ARM, ARM), (2 * ARM, 2 * ARM)]

def canvas(w, h):
    return Image.new('RGBA', (w, h), (255, 255, 255, 255))

def layer(img):
    big = Image.new('L', (img.width * SS, img.height * SS), 0)
    return big, ImageDraw.Draw(big)

def ink(img, big, colour=INK):
    img.paste(colour, (0, 0), big.resize(img.size, Image.LANCZOS))

def aim(a, b):
    return math.degrees(math.atan2(b[0] - a[0], a[1] - b[1]))

def line(d, a, b, w=LINE_W):
    d.line([(a[0] * SS, a[1] * SS), (b[0] * SS, b[1] * SS)], fill=255, width=w * SS)

def dashes(img, a, b, colour=PALE, on=18, off=13):
    big, d = layer(img)
    n = math.dist(a, b); ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    s = 0
    while s < n:
        e = min(s + on, n)
        line(d, (a[0] + ux * s, a[1] + uy * s), (a[0] + ux * e, a[1] + uy * e))
        s += on + off
    ink(img, big, colour)

def arrow(img, points, inset=34, head=22, colour=INK):
    """An arrow along a list of points. It keeps `inset` px free at both ends."""
    def cut(a, b, by):
        n = math.dist(a, b)
        return (a[0] + (b[0] - a[0]) / n * by, a[1] + (b[1] - a[1]) / n * by)
    a, b = points[0], points[-1]
    inner = [p for p in points[1:-1] if math.dist(p, a) > inset and math.dist(p, b) > inset + head]
    start, tip = cut(a, (inner or [b])[0], inset), cut(b, (inner or [a])[-1], inset)
    base = cut(tip, (inner or [a])[-1], head)
    n = math.dist(tip, base); px, py = -(tip[1] - base[1]) / n * head * 0.6, (tip[0] - base[0]) / n * head * 0.6
    big, d = layer(img)
    d.line([(x * SS, y * SS) for x, y in [start] + inner + [base]], fill=255, width=LINE_W * SS, joint='curve')
    d.polygon([(x * SS, y * SS) for x, y in (tip, (base[0] + px, base[1] + py), (base[0] - px, base[1] - py))],
              fill=255)
    ink(img, big, colour)

def curve(*p, n=40):
    """A smooth cubic curve through the first and the last of four points."""
    return [tuple(sum(c * q[i] for c, q in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), p))
                  for i in (0, 1)) for t in (k / n for k in range(n + 1))]

def off_line(p, a, b):
    """The distance from p to the line of fire from a through b. Behind the shooter it is safe."""
    n = math.dist(a, b); ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    along = (p[0] - a[0]) * ux + (p[1] - a[1]) * uy
    return math.inf if along <= 0 else abs((p[0] - a[0]) * uy - (p[1] - a[1]) * ux)

def fire(img, shots, own, others=()):
    """Lines of fire: (from, to). The script stops when one passes near a friend. `others` is the
    group that goes around: it must be at least 10 m away."""
    big, d = layer(img)
    for a, b in shots:
        for f, clear in [(f, CLEAR) for f in own] + [(f, GAP) for f in others]:
            if f != a:
                assert off_line(f, a, b) >= clear, \
                    f'the line of fire {a} -> {b} passes {off_line(f, a, b):.0f} px from a friend at {f}'
        line(d, a, b)
    ink(img, big)

def body(img, p, facing, team, pale=False):
    s = (GHOST if pale else BODY)[team].rotate(-facing, Image.BICUBIC, expand=True)
    img.alpha_composite(s, (int(round(p[0] - s.width / 2)), int(round(p[1] - s.height / 2))))

def cover(img, p, facing, colour=GREY, away=40, half=30):
    """Cover in front of a player: a thick bar."""
    r = math.radians(facing)
    cx, cy = p[0] + away * math.sin(r), p[1] - away * math.cos(r)
    ux, uy = half * math.cos(r), half * math.sin(r)
    big, d = layer(img)
    line(d, (cx - ux, cy - uy), (cx + ux, cy + uy), 14)
    ink(img, big, colour)

def enemies(img, points, r=30):
    """Each enemy has cover only from below, where the covering group is."""
    for p in points:
        cover(img, p, DOWN, away=52, half=42)
    big = Image.new('RGBA', (img.width * SS, img.height * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    for x, y in points:
        symbols.enemy(d, x * SS, y * SS, r * SS, LINE_W * SS)
    img.alpha_composite(big.resize(img.size, Image.LANCZOS))

def wood(img, x0, y0, x1, y1):
    """Trees from above: overlapping circles in one pale green."""
    big, d = layer(img)
    n = max(2, round(math.dist((x0, y0), (x1, y1)) / 55))
    for i in range(n + 1):
        x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
        r = 50 if i % 2 else 62
        d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=255)
    ink(img, big, WOOD)

def wedge(x, y, facing=UP, size=4):
    """The Wedge places with the point at (x, y), turned to `facing`."""
    c, s = math.cos(math.radians(facing)), math.sin(math.radians(facing))
    return [(x + px * c - py * s, y + px * s + py * c) for px, py in PLACES[:size]]

def row(x, y, size=4, gap=GAP):
    """The Line of a group that looks right, from its left end (the MG): MG, FTL, the right, the far
    right. `y` is the height of the middle."""
    return [(x, y + (i - (size - 1) / 2) * gap) for i in range(size)]

def label(img, p, s, colour=TEXT, fonts=LABEL):
    text(ImageDraw.Draw(img), p, s, fonts, colour)

def save(img, name):
    img.convert('RGB').save(os.path.join(OUT, name))
    print(name, img.size)

# The places that the first three drawings share.
W, H = 1500, 1290
FOE_Y = 330
FOES = [(800, FOE_Y), (920, FOE_Y)]
MID = (860, FOE_Y)
turn = aim((1150, 860), (1010, FOE_Y))     # between the old and the new place of the fire
bravo = wedge(1150, 860, turn)
sl = (1130, 1180)
START, NEAR, END = 330, FOES[0][0] - GAP, FOES[1][0] + 2 * GAP   # Alpha: «Готові», 10 m, 20 m past

def at_enemy(places, target, spread):
    """The line of fire of each player, from left to right, so that the lines do not cross."""
    order = sorted(places, key=lambda p: math.atan2(p[0] - target[0], p[1] - target[1]))
    return [(p, (target[0] + (i - (len(order) - 1) / 2) * spread, target[1])) for i, p in enumerate(order)]

def covering(img):
    """Bravo and the SL behind it, each behind cover."""
    for p in bravo:
        cover(img, p, turn)
        body(img, p, turn, BRAVO)
    cover(img, sl, turn)
    body(img, sl, turn, SL)
    label(img, (bravo[0][0], bravo[0][1] + 48), LEADER[BRAVO], COLOUR[BRAVO])
    label(img, (sl[0] - 60, sl[1] + 15), LEADER[SL], COLOUR[SL])

HOLD = (MID[0], FOE_Y + 66)      # the fire ends at the cover of the enemy

# 1. The way around. Bravo holds the enemy with fire. Alpha went around behind the trees and stands
#    in a Line to the side of the enemy, ready.
img = canvas(W, H)
old = wedge(420, 900)
alpha = row(START, FOE_Y)
wood(img, 380, 740, 380, 640)
wood(img, 500, 520, 560, 640)
fire(img, at_enemy(bravo, HOLD, 45), bravo + [sl], alpha)
arrow(img, curve((320, 940), (60, 800), (60, 420), (START - 30, FOE_Y)), inset=20)
for p in old:
    body(img, p, UP, ALPHA, pale=True)
for p in alpha:
    cover(img, p, RIGHT)
    body(img, p, RIGHT, ALPHA)
covering(img)
enemies(img, FOES)
label(img, (alpha[1][0] - 80, alpha[1][1]), LEADER[ALPHA], COLOUR[ALPHA])
label(img, (START, 80), '«Готові»', fonts=TITLE)
label(img, (1300, 640), '«Криємо»', fonts=TITLE)
save(img, 'urok-8-obkhid.png')

# 2. The assault. Alpha is 10 m from the enemy, so Bravo's fire has moved 20 m to the right. The
#    scale above shows where each Command comes.
img = canvas(W, H)
alpha = row(NEAR, FOE_Y)
aside = (FOES[1][0] + 2.2 * GAP, HOLD[1] - 66)
for a, b in at_enemy(bravo, HOLD, 45):
    dashes(img, a, b)
fire(img, at_enemy(bravo, aside, 45), bravo + [sl], alpha)
for p, q in zip(row(START, FOE_Y), alpha):
    body(img, p, RIGHT, ALPHA, pale=True)
    arrow(img, [p, q])
    body(img, q, RIGHT, ALPHA)
arrow(img, [(FOES[1][0] + 40, FOE_Y - 60), (aside[0] - 70, FOE_Y - 60)], inset=0)
covering(img)
enemies(img, FOES)
label(img, (alpha[1][0] - 20, alpha[1][1] - 45), LEADER[ALPHA], COLOUR[ALPHA])
label(img, (aside[0], FOE_Y - 125), '«Вогонь правіше»', fonts=TITLE)
save(img, 'urok-8-shturm.png')

# 3. The end. Alpha went through the enemy position and 20 m more. The front is now where the attack
#    went. Bravo comes up and stands on the right of Alpha. The SL is behind the middle and looks back, as in Lesson 4.
W3, H3 = 1500, 1290
img = canvas(W3, H3)
alpha = row(END, FOE_Y)
gone = row(END, FOE_Y + 5 * GAP)
back = [(p[0] - 500, p[1] + 170) for p in bravo]
sl_end = (END - 1.5 * GAP, FOE_Y + 2.5 * GAP)
sl_old = (back[0][0] - 60, 1230)
big, d = layer(img)
for p, look in [(p, RIGHT) for p in alpha[1:] + gone[:-1]] + [(alpha[0], UP), (gone[-1], DOWN)]:
    for a in (look - 30, look + 30):
        r = math.radians(a)
        line(d, p, (p[0] + 120 * math.sin(r), p[1] - 120 * math.cos(r)))
ink(img, big)
arrow(img, [(NEAR - 200, FOE_Y - 130), (END - 60, FOE_Y - 130)], inset=0)
arrow(img, [(back[0][0] + 130, 990), (END - 60, 960)], inset=0)
for p in back:
    body(img, p, turn, BRAVO, pale=True)
body(img, sl_old, turn, SL, pale=True)
for team, places in ((ALPHA, alpha), (BRAVO, gone)):
    for p in places:
        look = UP if p == alpha[0] else DOWN if p == gone[-1] else RIGHT
        body(img, p, look, team)
body(img, sl_end, RIGHT + 180, SL)
enemies(img, FOES)
label(img, (alpha[1][0] - 70, alpha[1][1]), LEADER[ALPHA], COLOUR[ALPHA])
label(img, (gone[1][0] - 70, gone[1][1]), LEADER[BRAVO], COLOUR[BRAVO])
label(img, (sl_end[0] + 60, sl_end[1]), LEADER[SL], COLOUR[SL])
label(img, (END + 150, 150), '«Стоп»', fonts=TITLE)
save(img, 'urok-8-pislia.png')

# 4. One group in pairs. The MG pair on the right covers, the FTL pair on the left goes around. Only
#    one enemy.
W4, H4 = 1300, 1010
foe = (760, 200)
img = canvas(W4, H4)
turn4 = aim((960, 680), foe)
mg = [(960, 680), (960 + ARM, 680 + 0.6 * ARM)]
pair = row(300, foe[1], 2)
sl4 = (930, 900)
wood(img, 380, 600, 380, 500)
wood(img, 480, 380, 530, 470)
fire(img, [(mg[0], (foe[0] - 12, foe[1] + 66)), (mg[1], (foe[0] + 25, foe[1] + 66))], mg + [sl4], pair)
arrow(img, curve((310, 780), (60, 660), (60, 300), (270, foe[1])), inset=20)
for p in ((400, 760), (400 - ARM, 760 + ARM)):
    body(img, p, UP, ALPHA, pale=True)
for p in pair:
    cover(img, p, RIGHT)
    body(img, p, RIGHT, ALPHA)
for p in mg:
    cover(img, p, turn4)
    body(img, p, turn4, ALPHA)
cover(img, sl4, turn4)
body(img, sl4, turn4, SL)
enemies(img, [foe])
label(img, (pair[1][0], pair[1][1] + 55), LEADER[ALPHA], COLOUR[ALPHA])
label(img, (mg[0][0] - 60, mg[0][1] + 15), 'MG', COLOUR[ALPHA])
label(img, (sl4[0] - 60, sl4[1] + 15), LEADER[SL], COLOUR[SL])
label(img, (300, 60), '«Готові»', fonts=TITLE)
save(img, 'urok-8-pary.png')

# 5. The mistake. Left: Alpha takes the short way, next to the line of fire, so Bravo must stop
#    shooting. Right: the wide way around, and Bravo shoots all the time.
PANEL, H5 = 760, 1060
img = canvas(2 * PANEL, H5)
big, d = layer(img)
line(d, (PANEL, 30), (PANEL, H5 - 30), 2)
ink(img, big)
for x0, title in ((0, 'Надто близько: вогонь зникає'), (PANEL, 'Широко: вогонь не зникає')):
    good = x0 > 0
    foe = (x0 + 480, 220)
    team = wedge(x0 + 560, 800, aim((x0 + 560, 800), foe), 3)
    look = aim(team[0], foe)
    shots = at_enemy(team, (foe[0], foe[1] + 66), 28)
    if good:
        movers = [(x0 + 130, 170), (x0 + 130, 270)]
        wood(img, x0 + 270, 420, x0 + 270, 560)
        fire(img, shots, team, movers)
        arrow(img, curve((x0 + 200, 860), (x0 + 40, 700), (x0 + 60, 420), (x0 + 125, 300)), inset=20)
    else:
        movers = [(x0 + 440, 440), (x0 + 495, 535)]
        assert any(off_line(p, a, b) < CLEAR for p in movers for a, b in shots), 'Alpha must block the fire'
        for a, b in shots:
            dashes(img, a, b)
        arrow(img, [(x0 + 250, 860), (x0 + 435, 545)], inset=10)
    for p in movers:
        body(img, p, RIGHT if good else aim(p, foe), ALPHA)
    for p in team:
        cover(img, p, look)
        body(img, p, look, BRAVO)
    enemies(img, [foe])
    label(img, (x0 + PANEL / 2, 60), title, fonts=TITLE)
    label(img, (x0 + 210, 900), 'Alpha', COLOUR[ALPHA])
    label(img, (team[0][0] + 5, team[0][1] + 48), 'Bravo', COLOUR[BRAVO])
save(img, 'urok-8-pomylka.png')
