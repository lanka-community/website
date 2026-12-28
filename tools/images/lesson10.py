"""Build the Lesson 10 drawings: two squads in Bounding on two sides of a road, the attack of two
squads in two moments (one suppresses and the other goes around, then the assault), and the mistake
(both squads shoot at one enemy and nobody watches the other side).

Usage: lesson10.py <out-folder> <fonts-folder>
<fonts-folder> is the site's node_modules: the labels use the site's own fonts.
The enemy is up, so the left of the screen is the left of the squads. Angles are degrees clockwise
from up. Inside a squad 10 m in the game = GAP px. The squads and the enemy are drawn closer to each
other than in the game. Every line of fire is checked: it must stay CLEAR px away from every friend.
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
GAP = 120              # 10 m between players
ARM = GAP / math.sqrt(2)   # the x and the y step along a 45° arm of the Wedge
TEAM_GAP = 2 * GAP     # 20 m between the nearest players of the two teams
BOUND = 2 * GAP        # a bound of 20 m
CLEAR = 36             # 3 m: the smallest distance from a line of fire to a friend
VIEW, HALF = 105, 30   # length and half-angle of the sector lines
BODY = {team: tint(soldier(keep_stub=8), COLOUR[team]) for team in (SL, ALPHA, BRAVO)}
GHOST = {team: Image.blend(Image.new('RGBA', b.size, (0, 0, 0, 0)), b, 0.3) for team, b in BODY.items()}
INK = (0, 0, 0, 255)
PALE = (195, 195, 195, 255)
GREY = (125, 125, 125, 255)
ROAD = (232, 228, 220, 255)
TEXT = (20, 20, 20)
GREY_TEXT = (100, 100, 100)
FRONT, RIGHT, LEFT = 0, 90, 270

# A squad of 5 from the point of Alpha: Alpha is a pair on the left, Bravo a pair on the right (a pair
# is a Wedge of 2: the point and the left), and the SL is behind the middle.
BRAVO_X = TEAM_GAP + ARM
SQUAD_5 = [(0, 0, ALPHA, LEADER[ALPHA]), (-ARM, ARM, ALPHA, None),
           (BRAVO_X, 0, BRAVO, LEADER[BRAVO]), (BRAVO_X - ARM, ARM, BRAVO, None),
           ((BRAVO_X - ARM) / 2, 1.9 * GAP, SL, LEADER[SL])]
SECTORS = [FRONT, LEFT, FRONT, RIGHT, None]
# The smallest squad, 3 players: the Alpha pair and the SL behind it.
SQUAD_3 = [(0, 0, ALPHA, LEADER[ALPHA]), (-ARM, ARM, ALPHA, None), (0, 1.9 * GAP, SL, LEADER[SL])]

def canvas(w, h):
    return Image.new('RGBA', (w, h), (255, 255, 255, 255))

def layer(img):
    big = Image.new('L', (img.width * SS, img.height * SS), 0)
    return big, ImageDraw.Draw(big)

def ink(img, big, colour=INK):
    img.paste(colour, (0, 0), big.resize(img.size, Image.LANCZOS))

def toward(a, b, start, stop):
    """The points `start` px after a and `stop` px before b on the line from a to b."""
    n = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    return (a[0] + ux * start, a[1] + uy * start), (b[0] - ux * stop, b[1] - uy * stop)

def aim(a, b):
    return math.degrees(math.atan2(b[0] - a[0], a[1] - b[1]))

def line(d, a, b, w=LINE_W):
    d.line([(a[0] * SS, a[1] * SS), (b[0] * SS, b[1] * SS)], fill=255, width=round(w * SS))

def head(d, a, tip, size=22):
    """The head of an arrow that comes from a and ends at tip."""
    n = math.dist(a, tip)
    ux, uy = (tip[0] - a[0]) / n, (tip[1] - a[1]) / n
    bx, by = tip[0] - ux * size, tip[1] - uy * size
    px, py = -uy * size * 0.6, ux * size * 0.6
    d.polygon([(x * SS, y * SS) for x, y in (tip, (bx + px, by + py), (bx - px, by - py))], fill=255)
    return bx, by

def arrow(d, a, tip):
    line(d, a, head(d, a, tip))

def dashed(d, points, w=LINE_W, on=14, off=10):
    """A dashed line along the corners `points`."""
    for a, b in zip(points, points[1:]):
        n, at = math.dist(a, b), 0
        while at < n:
            end = min(at + on, n)
            line(d, *(tuple(a[i] + (b[i] - a[i]) * s / n for i in (0, 1)) for s in (at, end)), w)
            at += on + off

def road(img, x, w=120):
    """The road is the line between the sides of the two squads."""
    ImageDraw.Draw(img).rectangle([x - w / 2, 0, x + w / 2, img.height], fill=ROAD)
    big, d = layer(img)
    for edge in (x - w / 2, x + w / 2):
        line(d, (edge, 0), (edge, img.height), 2)
    ink(img, big, GREY)

def fire(img, shots, friends, old=False):
    """Lines of fire: (from, to). A line that passes near a friend stops the script. `old` lines, where
    the fire was before, are pale and dashed."""
    big, d = layer(img)
    for a, b in shots:
        dx, dy = b[0] - a[0], b[1] - a[1]
        for f in friends:
            if f == a:
                continue
            t = max(0, min(1, ((f[0] - a[0]) * dx + (f[1] - a[1]) * dy) / (dx * dx + dy * dy)))
            gap = math.hypot(a[0] + t * dx - f[0], a[1] + t * dy - f[1])
            assert old or gap >= CLEAR, f'the line of fire {a} -> {b} passes {gap:.0f} px from a friend at {f}'
        dashed(d, [a, b]) if old else line(d, a, b)
    ink(img, big, PALE if old else INK)

def sectors(img, people, facings):
    big, d = layer(img)
    for (x, y, *_), facing in zip(people, facings):
        if facing is not None:
            for a in (facing - HALF, facing + HALF):
                r = math.radians(a)
                line(d, (x, y), (x + VIEW * math.sin(r), y - VIEW * math.cos(r)))
    ink(img, big)

def cover(img, x, y, facing):
    """Cover in front of a player: a thick grey bar, 40 px from the center."""
    r = math.radians(facing)
    cx, cy = x + 40 * math.sin(r), y - 40 * math.cos(r)
    ux, uy = 28 * math.cos(r), 28 * math.sin(r)
    big, d = layer(img)
    line(d, (cx - ux, cy - uy), (cx + ux, cy + uy), 12)
    ink(img, big, GREY)

def enemies(img, points, r=32):
    big = Image.new('RGBA', (img.width * SS, img.height * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    for x, y in points:
        symbols.enemy(d, x * SS, y * SS, r * SS, LINE_W * SS)
    img.alpha_composite(big.resize(img.size, Image.LANCZOS))

def at(squad, x, y):
    return [(x + px, y + py, team, label) for px, py, team, label in squad]

def spots(people):
    return [(x, y) for x, y, *_ in people]

def draw(img, people, facings, bodies=BODY, label_at=(0, 50)):
    """The players. label_at is the (dx, dy) of an FTL's label from the player."""
    t = ImageDraw.Draw(img)
    for (x, y, team, label), facing in zip(people, facings):
        s = bodies[team].rotate(-(facing or 0), Image.BICUBIC, expand=True)
        img.alpha_composite(s, (round(x - s.width / 2), round(y - s.height / 2)))
        if label and bodies is BODY:
            dx, dy = label_at if team != SL else (0, 50) if facing == LEFT else (-58, 0)
            text(t, (x + dx, y + dy), label, LABEL, COLOUR[team])

def outline(img, people, name, pad=(62, 60, 62, 48), below=True, colour=GREY):
    """The thin grey dashed outline of a squad with its name under it or over it."""
    xs, ys = zip(*spots(people))
    x0, y0, x1, y1 = min(xs) - pad[0], min(ys) - pad[1], max(xs) + pad[2], max(ys) + pad[3]
    big, d = layer(img)
    dashed(d, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], 3)
    ink(img, big, colour)
    if name:
        text(ImageDraw.Draw(img), ((x0 + x1) / 2, y1 + 28 if below else y0 - 28), name, LABEL, GREY_TEXT)

def say(img, x, y, words):
    text(ImageDraw.Draw(img), (x, y), words, TITLE, TEXT)

def save(img, name):
    img.convert('RGB').save(os.path.join(OUT, name))
    print(name, img.size)

# 1. Bounding of two squads. Squad 1, left of the road, covers. Squad 2, right of the road, went 20 m
#    forward. The arrow between the squads is the distance.
W, H = 1700, 1010; ROAD_X = 850; y0 = 520
one, was = at(SQUAD_5, 260, y0), at(SQUAD_5, 1170, y0)
two = at(SQUAD_5, 1170, y0 - BOUND)
img = canvas(W, H)
road(img, ROAD_X, 150)
big, d = layer(img)
for a, b in zip(spots(was), spots(two)):
    arrow(d, *toward(a, b, 34, 88 if b in (spots(two)[0], spots(two)[2]) else 34))
ink(img, big)
sectors(img, one, SECTORS)
draw(img, was, [FRONT] * 5, GHOST)
draw(img, one, SECTORS, label_at=(-66, 0))
draw(img, two, [FRONT] * 5)
outline(img, one, 'Відділення 1')
outline(img, two, 'Відділення 2', below=False)
say(img, 420, 340, '«Відділення 1: криємо»')
say(img, 1330, 880, '«Відділення 2: рухаємось»')
left, right = one[2][0] + 62, two[1][0] - 62
big, d = layer(img)
for a, b in (((ROAD_X, 640), (left + 8, 640)), ((ROAD_X, 640), (right - 8, 640))):
    arrow(d, a, b)
ink(img, big, GREY)
t = ImageDraw.Draw(img)
text(t, (ROAD_X, 605), '50–100 м', LABEL, GREY_TEXT)
text(t, (ROAD_X, 60), 'дорога', LABEL, GREY_TEXT)
save(img, 'urok-10-perekaty.png')

# 2-3. The attack. The enemy is on the side of squad 1, which found him and suppresses him. Squad 2 goes
#      around on the right and attacks across the road. It faces left, so its Alpha is on the lower side.
#      The last player of Alpha in squad 1 does not shoot: he watches the open side of the squad.
W, H = 1700, 1290; ROAD_X = 942
foes = [(500, 250), (500, 350)]
one = at(SQUAD_5, 350, 900)
start = at(SQUAD_5, 1200, 900)
shooters = [one[0], one[2], one[3]]

def assault_line(x):
    """Squad 2 in a Line that faces left, the SL behind it."""
    return [(x, 420, ALPHA, LEADER[ALPHA]), (x, 540, ALPHA, None), (x, 60, BRAVO, LEADER[BRAVO]),
            (x, 180, BRAVO, None), (x + 150, 300, SL, LEADER[SL])]

def squad_one(img, shots, friends, old=()):
    fire(img, old, [], old=True)
    fire(img, shots, friends)
    a, b, c = (aim(*shot) for shot in shots)
    facings = [a, LEFT, b, c, FRONT]
    sectors(img, one[1:2], [LEFT])
    for (x, y, *_), f in zip(one, facings):
        cover(img, x, y, f)
    draw(img, one, facings)
    outline(img, one, 'Відділення 1')

old = [(p, toward(p, foes[1], 0, 44)[1]) for p in spots(shooters)]

# 2. Squad 1 suppresses, squad 2 has gone around and is ready.
img = canvas(W, H)
road(img, ROAD_X)
two = assault_line(1230)
draw(img, start, [FRONT] * 5, GHOST)
big, d = layer(img)
way = [(1360, 850), (1590, 760), (1590, 300), (1465, 300)]
dashed(d, way)
head(d, way[-2], (way[-1][0] - 12, way[-1][1]))
ink(img, big)
squad_one(img, old, spots(one) + spots(two))
for x, y, *_ in two:
    cover(img, x, y, LEFT)
draw(img, two, [LEFT] * 5, label_at=(68, 0))
outline(img, two, 'Відділення 2', pad=(62, 45, 62, 48))
enemies(img, foes)
say(img, 470, 1255, '«Відділення 1: криємо»')
say(img, 1290, 690, '«Відділення 2: готові»')
text(ImageDraw.Draw(img), (ROAD_X, 1260), 'дорога', LABEL, GREY_TEXT)
save(img, 'urok-10-obkhid.png')

# 3. The assault: squad 2 crossed the road, and the fire of squad 1 moved 20 m to the left.
img = canvas(W, H)
road(img, ROAD_X)
was, two = assault_line(1230), assault_line(665)
aside = [(foes[1][0] - BOUND + 14 * i, 310) for i in (0, 2, 1)]
draw(img, was, [LEFT] * 5, GHOST)
big, d = layer(img)
for a, b in list(zip(spots(was), spots(two)))[:4]:
    arrow(d, *toward(a, b, 34, 128 if a[1] in (60, 420) else 34))
for x, y in spots(two)[:4]:
    arrow(d, (x - 34, y), (x - 150, y))
ink(img, big)
squad_one(img, list(zip(spots(shooters), aside)), spots(one) + spots(two), old)
draw(img, two, [LEFT] * 5, label_at=(68, 0))
outline(img, two, 'Відділення 2', pad=(62, 45, 62, 48))
enemies(img, foes)
say(img, 1330, 700, '«Відділення 2: вогонь лівіше»')
text(ImageDraw.Draw(img), (ROAD_X, 1260), 'дорога', LABEL, GREY_TEXT)
save(img, 'urok-10-shturm.png')

# 4. The mistake, with two squads of 3. Left: both squads shoot at the first enemy, and the second enemy
#    comes from the right. Right: squad 1 shoots, squad 2 watches its side and shoots at the second one.
PANEL, W, H = 860, 1720, 1040; y0 = 660
img = canvas(W, H)
for panel, good in ((0, False), (PANEL, True)):
    one, two = at(SQUAD_3, panel + 210, y0), at(SQUAD_3, panel + 560, y0)
    first, second = (panel + 230, 200), (panel + 770, 330)
    if good:           # the pair of squad 2 turns its Wedge to the second enemy
        (x, y, *_), r = two[0], math.radians(aim(two[0][:2], second))
        two[1] = (x - ARM * (math.cos(r) + math.sin(r)), y + ARM * (math.cos(r) - math.sin(r)), ALPHA, None)
    friends = spots(one) + spots(two)
    shots = [(p, toward(p, first, 0, 44)[1]) for p in spots(one)[:2]]
    target = second if good else first
    shots += [(p, toward(p, target, 0, 44)[1]) for p in spots(two)[:2]]
    fire(img, shots, friends)
    facings = [aim(a, b) for a, b in shots]
    draw(img, one, facings[:2] + [FRONT])
    draw(img, two, facings[2:] + [FRONT])
    outline(img, one, 'Відділення 1')
    outline(img, two, 'Відділення 2')
    enemies(img, [first, second])
    if not good:
        big, d = layer(img)
        arrow(d, (second[0], second[1] + 45), (second[0] - 45, second[1] + 190))
        ink(img, big)
    say(img, panel + PANEL / 2, 60, 'Кожне дивиться у свій бік' if good else 'Усі дивляться в один бік')
big, d = layer(img)
line(d, (PANEL, 30), (PANEL, H - 30), 2)
ink(img, big)
save(img, 'urok-10-pomylka.png')
