"""Build the Lesson 12 drawings: the sectors of one squad, the border between two squads, when to
start to shoot, and the mistake (everyone looks where the shots are).

Usage: lesson12.py <out-folder> <fonts-folder>
<fonts-folder> is the site's node_modules: the labels use the site's own fonts.
The enemy is up, so the left of the screen is the left of the players. Angles are degrees clockwise
from up. 10 m in the game = GAP px; the enemy, the landmarks and the next squad are drawn closer than
in the game. Every line of fire is checked: it must stay CLEAR px away from every friend.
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
STEP = font(OSWALD, 36, 500)
TITLE = font(OSWALD, 42, 600)
SS = 4                 # supersampling for the lines
LINE_W = 5             # line width of the game images, px
GAP = 170              # 10 m between players
CLEAR = 34             # 2 m: the smallest distance from a line of fire to a friend
BODY = {team: tint(soldier(keep_stub=8), COLOUR[team]) for team in (SL, ALPHA, BRAVO)}
INK = (0, 0, 0, 255)
GREY = (125, 125, 125, 255)
PALE = (175, 175, 175, 255)
TREE, TREE_TEXT = (104, 142, 88, 255), (62, 98, 48)
TEXT = (20, 20, 20)
FRONT, RIGHT, BACK, LEFT = 0, 90, 180, 270

def canvas(w, h):
    return Image.new('RGBA', (w, h), (255, 255, 255, 255))

def layer(img):
    big = Image.new('L', (img.width * SS, img.height * SS), 0)
    return big, ImageDraw.Draw(big)

def ink(img, big, colour=INK, strength=1.0):
    mask = big.resize(img.size, Image.LANCZOS).point(lambda v: round(v * strength))
    img.paste(colour, (0, 0), mask)

def scaled(points):
    return [(x * SS, y * SS) for x, y in points]

def at(p, angle, r):
    """The point `r` px from p in the direction `angle`."""
    a = math.radians(angle)
    return p[0] + r * math.sin(a), p[1] - r * math.cos(a)

def aim(a, b):
    return math.degrees(math.atan2(b[0] - a[0], a[1] - b[1]))

def line(d, a, b, w=LINE_W):
    d.line(scaled([a, b]), fill=255, width=w * SS)

def dashed(d, a, b, on=20, off=14, w=LINE_W):
    n = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    s = 0
    while s < n:
        e = min(s + on, n)
        line(d, (a[0] + ux * s, a[1] + uy * s), (a[0] + ux * e, a[1] + uy * e), w)
        s += on + off

def arrow(d, a, tip, head=22):
    n = math.dist(a, tip)
    ux, uy = (tip[0] - a[0]) / n, (tip[1] - a[1]) / n
    base = (tip[0] - ux * head, tip[1] - uy * head)
    line(d, a, base)
    px, py = -uy * head * 0.6, ux * head * 0.6
    d.polygon(scaled([tip, (base[0] + px, base[1] + py), (base[0] - px, base[1] - py)]), fill=255)

def area(img, points, colour, strength):
    """A pale area. Where two areas overlap, the colour is stronger."""
    big, d = layer(img)
    d.polygon(scaled(points), fill=255)
    ink(img, big, colour, strength)

def sector(img, p, facing, team, half=25, length=390):
    """The sector of one player: a pale fan in the colour of the team."""
    fan = [p] + [at(p, facing + a, length) for a in range(-half, half + 1)]
    area(img, fan, COLOUR[team] + (255,), 0.2)

def views(img, people, length=110, half=28):
    """Two short lines from each player: where he looks."""
    big, d = layer(img)
    for p, facing, _ in people:
        for a in (facing - half, facing + half):
            line(d, p, at(p, a, length))
    ink(img, big)

def cover(img, p, facing):
    """Cover in front of a player: a thick grey bar, 40 px from the center."""
    c = at(p, facing, 40)
    big, d = layer(img)
    line(d, at(c, facing - 90, 30), at(c, facing + 90, 30), 14)
    ink(img, big, GREY)

def player(img, p, facing, team):
    cover(img, p, facing)
    s = BODY[team].rotate(-facing, Image.BICUBIC, expand=True)
    img.alpha_composite(s, (int(round(p[0] - s.width / 2)), int(round(p[1] - s.height / 2))))

def enemies(img, points, r=36):
    big = Image.new('RGBA', (img.width * SS, img.height * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    for x, y in points:
        symbols.enemy(d, x * SS, y * SS, r * SS, LINE_W * SS)
    img.alpha_composite(big.resize(img.size, Image.LANCZOS))

def tree(img, x, y, r=36):
    """A lone tree from above: the thing that everybody can see."""
    big, d = layer(img)
    for a in range(0, 360, 60):
        cx, cy = at((x, y), a, r * 0.62)
        q = r * 0.55
        d.ellipse([(cx - q) * SS, (cy - q) * SS, (cx + q) * SS, (cy + q) * SS], fill=255)
    d.ellipse([(x - r * 0.7) * SS, (y - r * 0.7) * SS, (x + r * 0.7) * SS, (y + r * 0.7) * SS], fill=255)
    ink(img, big, TREE)

def fire(img, shots, friends):
    """Lines of fire: (from, to). A line that passes near a friend stops the script."""
    big, d = layer(img)
    for a, b in shots:
        dx, dy = b[0] - a[0], b[1] - a[1]
        for f in friends:
            if f == a:
                continue
            t = max(0, min(1, ((f[0] - a[0]) * dx + (f[1] - a[1]) * dy) / (dx * dx + dy * dy)))
            gap = math.dist((a[0] + t * dx, a[1] + t * dy), f)
            assert gap >= CLEAR, f'the line of fire {a} -> {b} passes {gap:.0f} px from a friend at {f}'
        n = math.dist(a, b)
        line(d, a, (b[0] - dx / n * 44, b[1] - dy / n * 44))
    ink(img, big)

def write(img, p, s, fonts=LABEL, colour=TEXT):
    text(ImageDraw.Draw(img), p, s, fonts, colour)

def save(img, name):
    img.convert('RGB').save(os.path.join(OUT, name))
    print(name, img.size)

# 1. One full squad, «фронт на північ». Alpha on the left, Bravo on the right, 20 m between them. The
#    outer players look to the sides, one player looks back. The sectors of the groups meet at the tree.
W, H = 1960, 1060; y0 = 600
alpha = [((x, y0), f, ALPHA) for x, f in ((420, LEFT), (590, FRONT), (760, FRONT), (930, FRONT))]
bravo = [((x, y0), f, BRAVO) for x, f in ((1270, FRONT), (1440, FRONT), (1610, RIGHT))]
bravo.append(((1440, y0 + GAP), BACK, BRAVO))
sl = (1100, y0 + GAP)
img = canvas(W, H)
for p, facing, team in alpha + bravo:
    if facing in (LEFT, RIGHT):
        sector(img, p, facing, team, 60, 260)
    else:
        sector(img, p, facing, team, length=470 if facing == FRONT else 260)
tree(img, 1100, 175)
write(img, (1100, 110), 'самотнє дерево', LABEL, TREE_TEXT)
big, d = layer(img)
arrow(d, (150, 330), (150, 170))
ink(img, big)
write(img, (150, 135), 'північ')
for p, facing, team in alpha + bravo + [(sl, FRONT, SL)]:
    player(img, p, facing, team)
write(img, (760, y0 + 55), LEADER[ALPHA], LABEL, COLOUR[ALPHA])
write(img, (1270, y0 + 55), LEADER[BRAVO], LABEL, COLOUR[BRAVO])
write(img, (sl[0] - 60, sl[1]), LEADER[SL], LABEL, COLOUR[SL])
save(img, 'urok-12-sektory.png')

# 2. Two squads of five. The tree is the border: the sector of each squad goes a little past it. The
#    outer players look to the sides, and one player of each squad looks back.
W, H = 1960, 1010; y0 = 620; mid = W / 2
img = canvas(W, H)
over = 90
for side in (-1, 1):
    area(img, [(mid + side * 230, y0 - 70), (mid + side * 840, y0 - 70), (mid + side * 930, 200), (mid - side * over, 200)],
         GREY, 0.3)
big, d = layer(img)
dashed(d, (mid, 255), (mid, 900))
ink(img, big, GREY)
tree(img, mid, 200)
write(img, (mid, 135), 'самотнє дерево — межа', LABEL, TREE_TEXT)
people = []
for side, name in ((-1, 'Відділення 1'), (1, 'Відділення 2')):
    x0 = mid + side * 535
    # From the left to the right: Alpha, Alpha, Bravo, Bravo. The outer player stands farthest from the border.
    xs = [x0 - 235, x0 - 85, x0 + 85, x0 + 235]
    facing = [LEFT, FRONT, FRONT, BACK] if side < 0 else [BACK, FRONT, FRONT, RIGHT]
    ys = [y0 + (70 if f == BACK else 0) for f in facing]
    people += [((x, y), f, t) for x, y, f, t in zip(xs, ys, facing, (ALPHA, ALPHA, BRAVO, BRAVO))]
    people.append(((x0, y0 + 130), FRONT, SL))
    a, b = (x0 - 310, y0 - 100), (x0 + 310, y0 + 260)
    big, d = layer(img)
    for p, q in (((a[0], a[1]), (b[0], a[1])), ((b[0], a[1]), (b[0], b[1])),
                 ((b[0], b[1]), (a[0], b[1])), ((a[0], b[1]), (a[0], a[1]))):
        dashed(d, p, q, 14, 10, 3)
    ink(img, big, GREY)
    write(img, (x0, b[1] + 40), name, TITLE, (95, 95, 95))
    write(img, (x0 - 60, y0 + 130), LEADER[SL], LABEL, COLOUR[SL])
views(img, [q for q in people if q[2] != SL], 80)
for p, facing, team in people:
    player(img, p, facing, team)
save(img, 'urok-12-mezha.png')

# 3. When to shoot. The enemy comes from the top. Far: only a report. At the line that the SL chose: his
#    «Вогонь». Within a grenade throw: everybody shoots without a Command.
W, H = 1560, 1230; y0 = 1020; lane = 430
img = canvas(W, H)
big, d = layer(img)
for y in (450, 780):
    dashed(d, (60, y), (W - 60, y))
ink(img, big, GREY)
steps = [(190, 'Далеко', ['«Контакт!» і 3D', 'Не стріляємо, чекаємо']),
         (450, 'Рубіж: дорога', ['SL: «Вогонь»', 'Стріляють усі, кожен у свій сектор']),
         (780, 'Кидок гранати', ['«Близько!»', 'Стріляємо без команди'])]
for y, head, lines in steps:
    top = y if y == 190 else y + 50
    write(img, (1080, top), head, TITLE, COLOUR[ALPHA])
    for i, s in enumerate(lines):
        write(img, (1080, top + 52 + i * 46), s, STEP)
big, d = layer(img)
for a, b in ((190, 450), (450, 780)):
    for dx in (-70, 70):
        arrow(d, (lane + dx, a + 52), (lane + dx, b - 52))
ink(img, big, PALE)
for y in (190, 450, 780):
    enemies(img, [(lane - 70, y), (lane + 70, y)])
for x, team in ((130, ALPHA), (270, ALPHA), (590, BRAVO), (730, BRAVO)):
    player(img, (x, y0), FRONT, team)
player(img, (lane, y0 + 110), FRONT, SL)
write(img, (270, y0 + 55), LEADER[ALPHA], LABEL, COLOUR[ALPHA])
write(img, (590, y0 + 55), LEADER[BRAVO], LABEL, COLOUR[BRAVO])
write(img, (lane - 60, y0 + 110), LEADER[SL], LABEL, COLOUR[SL])
save(img, 'urok-12-vohon.png')

# 4. The mistake. Left: all four shoot at the enemy in front, and nobody sees the enemy on the right.
#    Right: the last player of Bravo keeps his sector and shoots at him.
PANEL, H = 860, 1010; y0 = 780
img = canvas(2 * PANEL, H)
big, d = layer(img)
line(d, (PANEL, 40), (PANEL, H - 40), 2)
ink(img, big)
for left, keeps in ((0, False), (PANEL, True)):
    foe, flank = (left + 330, 130), (left + 730, 480)
    group = [((left + x, y0), team) for x, team in ((90, ALPHA), (250, ALPHA), (410, BRAVO), (570, BRAVO))]
    targets = [foe, foe, foe, flank if keeps else foe]
    fire(img, [(p, t) for (p, _), t in zip(group, targets)], [p for p, _ in group])
    if not keeps:
        big, d = layer(img)
        arrow(d, (flank[0] - 18, flank[1] + 58), (left + 625, y0 - 65))
        ink(img, big, (190, 30, 30, 255))
    enemies(img, [foe, flank])
    for (p, team), t in zip(group, targets):
        player(img, p, aim(p, t), team)
    write(img, (left + PANEL / 2, H - 70), 'Збоку не дивиться ніхто' if not keeps else 'Останній тримає свій бік', TITLE)
save(img, 'urok-12-pomylka.png')
