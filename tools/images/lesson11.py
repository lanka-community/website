"""Build the Lesson 11 drawings: the two machine guns cover a squad from the side, the move of the
fire away from the squad, the crews changing place one after the other, and the mistake (the guns
stand behind the squad).

Usage: lesson11.py <out-folder> <fonts-folder>
<fonts-folder> is the site's node_modules: the labels use the site's own fonts.
The enemy is up, so the left of the screen is the left of the players. 10 m in the game = GAP px,
but the enemy and the guns are drawn closer than in the game. `check` stops the script when a line
of fire passes closer than 10 m to a friend.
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
GAP = 110              # 10 m between players
ARM = GAP / math.sqrt(2)   # the x and the y step along a 45° arm of the Wedge
BOUND = 2 * GAP        # 20 m
GUN = 'GUN'            # the weapons squad: the crews and the WSL
COLOURS = {**COLOUR, GUN: (70, 70, 70)}
BODY = {team: tint(soldier(keep_stub=8), rgb) for team, rgb in COLOURS.items()}
GHOST = {team: Image.blend(Image.new('RGBA', b.size, (0, 0, 0, 0)), b, 0.3) for team, b in BODY.items()}
INK, PALE, GREY, DARK = (0, 0, 0, 255), (165, 165, 165, 255), (125, 125, 125, 255), (20, 20, 20)
HEDGE = (176, 190, 160)
HEDGE_W, HEDGE_H = 260, 44
HEDGE_Y = 130

# The Wedge places from the point: the point, the left, the right, the far right.
PLACES = [(0, 0), (-ARM, ARM), (ARM, ARM), (2 * ARM, 2 * ARM)]

def canvas(w, h):
    return Image.new('RGBA', (w, h), (255, 255, 255, 255))

def layer(img):
    big = Image.new('L', (img.width * SS, img.height * SS), 0)
    return big, ImageDraw.Draw(big)

def ink(img, big, colour=INK):
    img.paste(colour, (0, 0), big.resize(img.size, Image.LANCZOS))

def line(d, a, b, w=LINE_W):
    d.line([(a[0] * SS, a[1] * SS), (b[0] * SS, b[1] * SS)], fill=255, width=w * SS)

def dashes(d, a, b, on=20, off=14, w=LINE_W):
    n = math.dist(a, b); ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    s = 0
    while s < n:
        e = min(s + on, n)
        line(d, (a[0] + ux * s, a[1] + uy * s), (a[0] + ux * e, a[1] + uy * e), w)
        s += on + off

def arrow(d, a, b, head=22, inset=34):
    """A line from a to b with a head at b; it keeps `inset` px free at both ends."""
    n = math.dist(a, b); ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    a = (a[0] + ux * inset, a[1] + uy * inset); tip = (b[0] - ux * inset, b[1] - uy * inset)
    base = (tip[0] - ux * head, tip[1] - uy * head)
    line(d, a, base)
    px, py = -uy * head * 0.6, ux * head * 0.6
    d.polygon([(tip[0] * SS, tip[1] * SS), ((base[0] + px) * SS, (base[1] + py) * SS),
               ((base[0] - px) * SS, (base[1] - py) * SS)], fill=255)

def aim(a, b):
    return math.degrees(math.atan2(b[0] - a[0], a[1] - b[1]))

def off_line(p, a, b):
    """The distance from p to the line of fire a-b, px. A player behind the shooter is safe."""
    n = math.dist(a, b); ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    along = (p[0] - a[0]) * ux + (p[1] - a[1]) * uy
    return math.inf if along <= 0 else abs((p[0] - a[0]) * uy - (p[1] - a[1]) * ux)

def nearest(shots, friends):
    return min(off_line(p, a, b) for a, b in shots for p in friends if p != a)

def check(shots, friends):
    gap = nearest(shots, friends)
    assert gap >= GAP, f'a line of fire passes {gap / GAP * 10:.0f} m from a friend'

def shots_at(guns, x):
    """The left gun shoots at the left half of the bushes, the right gun at the right half."""
    y = HEDGE_Y + HEDGE_H / 2 + 6
    return [(g, (x + dx * HEDGE_W, y)) for g, dx in zip(guns, (-0.25, 0.25))]

def body(img, p, team, look=0, pale=False):
    s = (GHOST if pale else BODY)[team].rotate(-look, Image.BICUBIC, expand=True)
    img.alpha_composite(s, (int(round(p[0] - s.width / 2)), int(round(p[1] - s.height / 2))))

def hedge(img, x, extra=0):
    """The place that the guns shoot at: bushes from above, `extra` px longer on the left, and the
    enemy behind them."""
    big = Image.new('RGBA', (img.width * SS, img.height * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    d.rounded_rectangle([(x - HEDGE_W / 2 - extra) * SS, (HEDGE_Y - HEDGE_H / 2) * SS, (x + HEDGE_W / 2) * SS,
                         (HEDGE_Y + HEDGE_H / 2) * SS], radius=HEDGE_H / 2 * SS, fill=HEDGE + (255,))
    symbols.enemy(d, x * SS, (HEDGE_Y - 62) * SS, 32 * SS, LINE_W * SS)
    img.alpha_composite(big.resize(img.size, Image.LANCZOS))

def cover(img, p, look):
    """Cover in front of a player: a thick grey bar, 40 px from the center."""
    r = math.radians(look)
    cx, cy = p[0] + 40 * math.sin(r), p[1] - 40 * math.cos(r)
    ux, uy = 30 * math.cos(r), 30 * math.sin(r)
    big, d = layer(img)
    line(d, (cx - ux, cy - uy), (cx + ux, cy + uy), 14)
    ink(img, big, GREY)

def outline(img, players, label, pad=60, above=False):
    """The thin dashed outline of a squad. Its label is under it, or above its right corner."""
    x0, x1 = min(p[0] for p in players) - pad, max(p[0] for p in players) + pad
    y0, y1 = min(p[1] for p in players) - pad, max(p[1] for p in players) + pad
    big, d = layer(img)
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        dashes(d, a, b, 14, 10, 2)
    ink(img, big, GREY)
    text(ImageDraw.Draw(img), (x1, y0 - 28) if above else ((x0 + x1) / 2, y1 + 28), label, LABEL, GREY[:3])

def helper(gun):
    """The assistant stands 10 m from the MG, on the left and behind him."""
    return (gun[0] - ARM, gun[1] + ARM)

def crew(img, gun, name, target, shoots=True):
    look = aim(gun, target)
    for p in (gun, helper(gun)):
        if shoots:
            cover(img, p, look)
        body(img, p, GUN, look)
    at = (gun[0] + 10, gun[1] + ARM + 58) if shoots else (gun[0] + 105, gun[1])
    text(ImageDraw.Draw(img), at, name, LABEL, COLOURS[GUN])

def wedge(x, y):
    return [(x + px, y + py) for px, py in PLACES]

def save(img, name):
    img.convert('RGB').save(os.path.join(OUT, name))
    print(name, img.size)

# 1. The guns on the left, the squad on the right. Bravo makes its bound, Alpha and the SL watch.
W, H = 1640, 1150
Y = 760                                # the y of the points of the teams that stand
GUNS = [(210, Y), (210 + ARM + 2 * GAP, Y)]
WSL = ((GUNS[0][0] + GUNS[1][0]) / 2 - 20, Y + 2.4 * GAP)
XA = 920
XB = XA + 3 * ARM + 2 * GAP
SL_AT = ((XA + XB + ARM) / 2, Y + 2 * ARM + GAP)
PLACE = 940
GUNNERS = GUNS + [helper(g) for g in GUNS] + [WSL]

def guns(img, x):
    """Both crews at their cover, aiming at the place x, and the WSL behind them."""
    for (gun, target), name in zip(shots_at(GUNS, x), ('Кулемет 1', 'Кулемет 2')):
        crew(img, gun, name, target)
    body(img, WSL, GUN)
    text(ImageDraw.Draw(img), (WSL[0] - 70, WSL[1]), 'WSL', LABEL, COLOURS[GUN])

def squad(img, alpha, bravo, sl):
    for places, team in ((alpha, ALPHA), (bravo, BRAVO)):
        for p in places:
            body(img, p, team)
        x, y = places[0]                       # the label stays off the arrows
        at = (x, y + 55) if team == ALPHA else (x + 78, y)
        text(ImageDraw.Draw(img), at, LEADER[team], LABEL, COLOUR[team])
    body(img, sl, SL)
    text(ImageDraw.Draw(img), (sl[0] - 55, sl[1]), LEADER[SL], LABEL, COLOUR[SL])
    outline(img, alpha + bravo + [sl], 'Відділення 1')

img = canvas(W, H)
start, alpha, bravo = wedge(XB, Y), wedge(XA, Y), wedge(XB, Y - BOUND)
shots = shots_at(GUNS, PLACE)
check(shots, GUNNERS + alpha + start + bravo + [SL_AT])
big, d = layer(img)
for a, b in shots:
    line(d, a, b)
for a, b in zip(start, bravo):
    arrow(d, a, b)
ink(img, big)
for p in start:
    body(img, p, BRAVO, pale=True)
guns(img, PLACE)
squad(img, alpha, bravo, SL_AT)
hedge(img, PLACE)
save(img, 'urok-11-mistse.png')

# 2. «Вогонь лівіше», right after the first drawing. The next bound of Alpha (the pale arrows) would
#    end closer than 20 m to the old line of fire (dashed), so the fire moves 20 m to the left first.
img = canvas(W, H)
after = wedge(XA, Y - BOUND)
old, new = shots_at(GUNS, PLACE), shots_at(GUNS, PLACE - 2 * GAP)
check(old, GUNNERS + alpha + bravo + [SL_AT])
check(new, GUNNERS + after + bravo + [SL_AT])
assert nearest(old, after) < 2 * GAP <= nearest(old, alpha), 'the next bound must come closer than 20 m'
assert nearest(new, after) >= 2 * GAP, 'the new line of fire must leave 20 m'
big, d = layer(img)
for a, b in old:
    dashes(d, a, b)
for a, b in zip(alpha, after):
    arrow(d, a, b)
ink(img, big, PALE)
big, d = layer(img)
for a, b in new:
    line(d, a, b)
arrow(d, (PLACE - 60, HEDGE_Y - 62), (PLACE - 2 * GAP - 60, HEDGE_Y - 62), inset=0)
ink(img, big)
guns(img, PLACE - 2 * GAP)
squad(img, alpha, bravo, SL_AT)
hedge(img, PLACE, extra=2 * GAP)
save(img, 'urok-11-vohon.png')

# 3. The crews change place: «Кулемет 2» shoots while «Кулемет 1» moves up 20 m, then the other way.
PANEL, H = 800, 1070
img = canvas(2 * PANEL, H)
t = ImageDraw.Draw(img)
y, x_place = 800, 600
one, two = (170, y), (170 + ARM + 2 * GAP, y)
one_up, two_up = (one[0], y - BOUND), (two[0], y - BOUND)
def change(x0, title, shooter, moved):
    """One panel. shooter: the gun that shoots; moved: (from, to) of the other gun."""
    at = lambda p: (p[0] + x0, p[1])
    shot = (at(shooter[0]), (x0 + x_place, HEDGE_Y + HEDGE_H / 2 + 6))
    a, b = moved[0]
    friends = [at(p) for g in (shooter[0], a, b) for p in (g, helper(g))]
    check([shot], friends)
    big, d = layer(img)
    line(d, *shot)
    for p, q in ((at(a), at(b)), (helper(at(a)), helper(at(b)))):
        arrow(d, p, q)
    ink(img, big)
    for p in (at(a), helper(at(a))):
        body(img, p, GUN, pale=True)
    hedge(img, x0 + x_place)
    crew(img, at(b), moved[1], (at(b)[0], 0), shoots=False)
    crew(img, at(shooter[0]), shooter[1], shot[1])
    text(t, (x0 + PANEL / 2, 1020), title, TITLE, DARK)
change(0, '«Кулемет 2: криємо»', (two, 'Кулемет 2'), ((one, one_up), 'Кулемет 1'))
change(PANEL, '«Кулемет 1: криємо»', (one_up, 'Кулемет 1'), ((two, two_up), 'Кулемет 2'))
big, d = layer(img)
line(d, (PANEL, 40), (PANEL, H - 40), 2)
ink(img, big)
save(img, 'urok-11-zmina.png')

# 4. The mistake. On the left the gun stands behind the squad, and its line of fire passes through
#    friends. On the right it stands to the side, and the line is free.
H = 1130
img = canvas(2 * PANEL, H)
t = ImageDraw.Draw(img)
def cross(p, r=34):
    big, d = layer(img)
    for s in (-1, 1):
        line(d, (p[0] - r, p[1] - s * r), (p[0] + r, p[1] + s * r), 9)
    ink(img, big, COLOUR[ALPHA] + (255,))
for x0, title, gun_x, squad_x, blocked in ((0, 'Кулемет позаду: стріляти не можна', 400, 400, True),
                                           (PANEL, 'Кулемет збоку: лінія вогню вільна', 190, 530, False)):
    gun = (x0 + gun_x, 880)
    team = wedge(x0 + squad_x, 440)[:3]
    sl = (x0 + squad_x, 440 + 2 * ARM + 20)
    target = (x0 + 400, HEDGE_Y + HEDGE_H / 2 + 6)
    shot = [(gun, target)]
    gap = nearest(shot, team + [sl, helper(gun)])
    if blocked:
        assert gap < 32, 'the line of fire must pass through a friend'
    else:
        check(shot, team + [sl, helper(gun)])
    big, d = layer(img)
    (dashes if blocked else line)(d, gun, target)
    ink(img, big)
    crew(img, gun, 'Кулемет 1', target)
    for p in team:
        body(img, p, ALPHA)
    body(img, sl, SL)
    if blocked:
        cross((gun[0], 745))
    outline(img, team + [sl], 'Відділення 1', above=True)
    hedge(img, x0 + 400)
    text(t, (x0 + PANEL / 2, 1070), title, TITLE, DARK)
big, d = layer(img)
line(d, (PANEL, 40), (PANEL, H - 40), 2)
ink(img, big)
save(img, 'urok-11-pomylka.png')
