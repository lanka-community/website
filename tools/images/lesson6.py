"""Build the Lesson 6 drawings: the decision (far or near), far contact of a squad, and near
contact in two moments (fire and smoke, then the attack through the enemy).

Usage: lesson6.py <out-folder> <fonts-folder>
<fonts-folder> is the site's node_modules: the labels use the site's own fonts.
The enemy is up, so the left of the screen is the left of the players. Angles are degrees clockwise
from up. In the squad drawings 10 m in the game = GAP px, but the far enemy is drawn closer than he
is. Every line of fire is checked: it must stay CLEAR px away from every friend.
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
STEP = font(OSWALD, 38, 500)
TITLE = font(OSWALD, 52, 600)
SS = 4                 # supersampling for the lines
LINE_W = 5             # line width of the game images, px
GAP = 170              # 10 m between players
ARM = GAP / math.sqrt(2)   # the x and the y step along a 45° arm of the Wedge
CLEAR = 34             # 2 m: the smallest distance from a line of fire to a friend
BODY = {team: tint(soldier(keep_stub=8), COLOUR[team]) for team in (SL, ALPHA, BRAVO)}
GHOST = {team: Image.blend(Image.new('RGBA', b.size, (0, 0, 0, 0)), b, 0.3) for team, b in BODY.items()}
INK = (0, 0, 0, 255)
GREY = (125, 125, 125, 255)
TEXT = (20, 20, 20)
SMOKE = (150, 160, 168)
FRONT = 0

# The Wedge places from the point: the point, the left, the right, the far right.
PLACES = [(0, 0), (-ARM, ARM), (ARM, ARM), (2 * ARM, 2 * ARM)]

def canvas(w, h):
    return Image.new('RGBA', (w, h), (255, 255, 255, 255))

def layer(img):
    big = Image.new('L', (img.width * SS, img.height * SS), 0)
    return big, ImageDraw.Draw(big)

def ink(img, big, colour=INK):
    img.paste(colour, (0, 0), big.resize(img.size, Image.LANCZOS))

def toward(a, b, start, stop):
    """The points `start` px after a and `stop` px before b on the line from a to b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    return ((a[0] + dx / n * start, a[1] + dy / n * start), (b[0] - dx / n * stop, b[1] - dy / n * stop))

def aim(a, b):
    return math.degrees(math.atan2(b[0] - a[0], a[1] - b[1]))

def line(d, a, b, w=LINE_W):
    d.line([(a[0] * SS, a[1] * SS), (b[0] * SS, b[1] * SS)], fill=255, width=w * SS)

def dashes(d, points, on=3, off=3):
    """A dashed line through a dense list of points."""
    for i in range(0, len(points) - on, on + off):
        for a, b in zip(points[i:i + on], points[i + 1:i + on + 1]):
            line(d, a, b)

def arrow(d, a, b, head=22):
    """An arrow for a move: a line from a to b with a head at b."""
    (ax, ay), tip = a, b
    n = math.hypot(tip[0] - ax, tip[1] - ay)
    ux, uy = (tip[0] - ax) / n, (tip[1] - ay) / n
    base = (tip[0] - ux * head, tip[1] - uy * head)
    line(d, a, base)
    px, py = -uy * head * 0.6, ux * head * 0.6
    d.polygon([(tip[0] * SS, tip[1] * SS), ((base[0] + px) * SS, (base[1] + py) * SS),
               ((base[0] - px) * SS, (base[1] - py) * SS)], fill=255)

def fire(img, shots, friends, colour=INK):
    """Lines of fire: (from, to). A line that passes near a friend stops the script."""
    big, d = layer(img)
    for a, b in shots:
        dx, dy = b[0] - a[0], b[1] - a[1]
        for f in friends:
            if f == a:
                continue
            t = max(0, min(1, ((f[0] - a[0]) * dx + (f[1] - a[1]) * dy) / (dx * dx + dy * dy)))
            gap = math.hypot(a[0] + t * dx - f[0], a[1] + t * dy - f[1])
            assert gap >= CLEAR, f'the line of fire {a} -> {b} passes {gap:.0f} px from a friend at {f}'
        line(d, *toward(a, b, 0, 0))
    ink(img, big, colour)

def moves(img, pairs):
    big, d = layer(img)
    for a, b in pairs:
        arrow(d, *toward(a, b, 34, 34))
    ink(img, big)

def body(img, x, y, facing, team, bodies=BODY):
    s = bodies[team].rotate(-facing, Image.BICUBIC, expand=True)
    img.alpha_composite(s, (int(round(x - s.width / 2)), int(round(y - s.height / 2))))

def cover(img, x, y, facing):
    """Cover in front of a player: a thick grey bar, 40 px from the center."""
    r = math.radians(facing)
    cx, cy = x + 40 * math.sin(r), y - 40 * math.cos(r)
    ux, uy = 30 * math.cos(r), 30 * math.sin(r)
    big, d = layer(img)
    line(d, (cx - ux, cy - uy), (cx + ux, cy + uy), 14)
    ink(img, big, GREY)

def enemies(img, points, r=34):
    big = Image.new('RGBA', (img.width * SS, img.height * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    for x, y in points:
        symbols.enemy(d, x * SS, y * SS, r * SS, LINE_W * SS)
    img.alpha_composite(big.resize(img.size, Image.LANCZOS))

def smoke(img, cx, cy, w, label_dx=0):
    """A smoke cloud of width w: circles in one pale colour, so that lines stay visible behind it."""
    big, d = layer(img)
    for dx, dy, r in ((-0.34, 0.03, 0.15), (-0.14, -0.05, 0.19), (0.1, 0.02, 0.19), (0.33, -0.01, 0.16)):
        x, y, r = cx + dx * w, cy + dy * w, r * w
        d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=255)
    mask = big.resize(img.size, Image.LANCZOS).point(lambda v: v * 200 // 255)
    img.paste(SMOKE + (255,), (0, 0), mask)
    text(ImageDraw.Draw(img), (cx + label_dx, cy), 'дим', LABEL, TEXT)

def wedge(x, y, facing=FRONT):
    """The four Wedge places with the point at (x, y), turned to `facing`."""
    c, s = math.cos(math.radians(facing)), math.sin(math.radians(facing))
    return [(x + px * c - py * s, y + px * s + py * c) for px, py in PLACES]

def save(img, name):
    img.convert('RGB').save(os.path.join(OUT, name))
    print(name, img.size)

# 1. The decision. One question: does a grenade fly to the enemy? The dashed arc is the range of a
#    throw. Left, far: cover and fire. Right, near: smoke and forward, past the enemy.
PANEL, W, H = 800, 1600, 1290
me_y, reach = 900, 400
img = canvas(W, H)
t = ImageDraw.Draw(img)
text(t, (W / 2, 50), 'Докинеш гранату до ворога?', TITLE, TEXT)
big, d = layer(img)
for x in (PANEL / 2, PANEL + PANEL / 2):
    arc = [(x + reach * math.sin(math.radians(a / 2)), me_y - reach * math.cos(math.radians(a / 2)))
           for a in range(-104, 105)]
    dashes(d, arc)
ink(img, big, GREY)
big, d = layer(img)
line(d, (PANEL, 110), (PANEL, H - 40), 2)
ink(img, big)
for x, answer in ((PANEL / 2, 'Ні — далеко'), (PANEL + PANEL / 2, 'Так — близько')):
    text(t, (x, 135), answer, TITLE, COLOUR[ALPHA])
    text(t, (x + 250, me_y - 225), 'кидок гранати', LABEL, GREY)
x = PANEL / 2; me, foe = (x, me_y), (x, 250)
fire(img, [(me, (x, 292))], [me])
cover(img, *me, FRONT)
body(img, *me, FRONT, ALPHA)
enemies(img, [foe])
x = PANEL + PANEL / 2; me, foe = (x, me_y), (x, me_y - 290)
big, d = layer(img)
line(d, (x, me_y - 34), (x, foe[1] + 42))
arrow(d, (x, foe[1] - 42), (x, foe[1] - 200))
ink(img, big)
smoke(img, x, me_y - 145, 230, 50)
body(img, *me, FRONT, ALPHA)
enemies(img, [foe])
for x, steps in ((PANEL / 2, ['1. «Контакт!» і вогонь', '2. В укриття', '3. Доповідь 3D', '4. SL вирішує, що далі']),
                 (PANEL + PANEL / 2, ['1. «Близько!» і вогонь', '2. Дим', '3. Вперед, крізь ворога', 'Команди не чекаємо'])):
    for i, s in enumerate(steps):
        text(t, (x, 1010 + i * 62), s, STEP, TEXT)
save(img, 'urok-6-rishennia.png')

# 2. Far contact of a squad: every player is behind cover, Alpha left and Bravo right in their
#    Wedges turned to the enemy, and all shoot at him. The SL is behind the middle and does not shoot.
W, H = 1660, 1070; foe = (790, 110)
alpha, bravo = (wedge(x, 560, aim((x, 560), foe)) for x in (390, 1190))
sl = (790, 990)
img = canvas(W, H)
friends = alpha + bravo + [sl]
fire(img, [(p, (foe[0] + (12 if p in bravo else -12), foe[1] + 38)) for p in alpha + bravo], friends)
for places, team in ((alpha, ALPHA), (bravo, BRAVO)):
    for p in places:
        cover(img, *p, aim(p, foe))
        body(img, *p, aim(p, foe), team)
cover(img, *sl, FRONT)
body(img, *sl, FRONT, SL)
enemies(img, [foe])
t = ImageDraw.Draw(img)
text(t, (alpha[0][0], alpha[0][1] + 52), LEADER[ALPHA], LABEL, COLOUR[ALPHA])
text(t, (bravo[0][0], bravo[0][1] + 52), LEADER[BRAVO], LABEL, COLOUR[BRAVO])
text(t, (sl[0] - 60, sl[1]), LEADER[SL], LABEL, COLOUR[SL])
save(img, 'urok-6-dalnii.png')

# 3-4. Near contact. Alpha is under fire, 25 m from the enemy. Bravo on the right has turned to the
#      enemy and shoots past Alpha. The SL stays behind Bravo.
W, H = 1460, 1010; y0 = 620
foes = [(300, y0 - 2.5 * GAP), (470, y0 - 2.5 * GAP)]
mid = (385, foes[0][1])
alpha = wedge(345, y0)
turn = aim((1000, y0), mid)
bravo = wedge(1000, y0, turn)
sl = (1190, 860)

def near(img, alpha, team_shots, label_at):
    """The parts that both moments share. label_at is the (dx, dy) of the label «FTL A» from FTL A."""
    fire(img, team_shots, alpha + bravo + [sl])
    t = ImageDraw.Draw(img)
    text(t, (alpha[0][0] + label_at[0], alpha[0][1] + label_at[1]), LEADER[ALPHA], LABEL, COLOUR[ALPHA])
    text(t, (bravo[0][0] + 72, bravo[0][1] + 38), LEADER[BRAVO], LABEL, COLOUR[BRAVO])
    text(t, (sl[0] - 60, sl[1]), LEADER[SL], LABEL, COLOUR[SL])
    body(img, *sl, turn, SL)
    enemies(img, foes)

# 3. Fire and smoke: every player shoots, and the smoke lies between Alpha and the enemy.
img = canvas(W, H)
targets = [foes[0], foes[0], foes[1], foes[1]]
own = [(p, toward(p, f, 0, 42)[1]) for p, f in zip(alpha, targets)]
other = [(p, toward(p, foes[1], 0, 42)[1]) for p in bravo]
near(img, alpha, own + other, (0, 52))
smoke(img, 385, y0 - 215, 420)
for p, f in zip(alpha, targets):
    body(img, *p, aim(p, f), ALPHA)
for p in bravo:
    body(img, *p, aim(p, foes[1]), BRAVO)
save(img, 'urok-6-blyzhnii-vohon.png')

# 4. The attack: Alpha has gone 15 m forward and goes on past the enemy. Bravo's fire has moved to the
#    right, away from Alpha; the pale lines show where it was.
img = canvas(W, H)
step = 1.5 * GAP
gone = [(x, y - step) for x, y in alpha]
aside = [(675 + 20 * i, foes[1][1] - 20) for i in range(4)]
order = sorted(bravo, key=lambda p: -p[1])
big, d = layer(img)
for p in bravo:
    a, b = toward(p, foes[1], 0, 42)
    n = int(math.dist(a, b) / 6)
    dashes(d, [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)], 2, 3)
ink(img, big, (205, 205, 205, 255))
for p in alpha:
    body(img, *p, FRONT, ALPHA, GHOST)
moves(img, list(zip(alpha, gone)))
near(img, gone, list(zip(order, aside)), (-75, 0))
big, d = layer(img)
arrow(d, (foes[1][0] + 60, foes[1][1] - 60), (foes[1][0] + 200, foes[1][1] - 60))
for x in (foes[0][0] - 60, 385):
    arrow(d, (x, foes[0][1] + 50), (x, foes[0][1] - 110))
ink(img, big)
for p in gone:
    body(img, *p, FRONT, ALPHA)
for p, b in zip(order, aside):
    body(img, *p, aim(p, b), BRAVO)
text(ImageDraw.Draw(img), (890, 80), '«Вогонь правіше»', TITLE, TEXT)
save(img, 'urok-6-blyzhnii-ataka.png')
