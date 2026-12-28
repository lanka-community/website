"""Build the Lesson 13 drawing: the example plan of the Lesson on a simple map, one panel per phase.
Phase 1: both squads go to the edge of the forest. Phase 2: squad 1 covers and squad 2 attacks from
the right. Phase 3: squad 1 holds the sawmill to the north, squad 2 the crossroads to the east.

Usage: lesson13.py <out-folder> <fonts-folder>
<fonts-folder> is the site's node_modules: the labels use the site's own fonts.
North is up. The map is not to scale: the players of a squad stand closer than in the game. Each
squad has 5 players: the SL, two of Alpha, two of Bravo. Every line of fire is checked: it must
stay CLEAR px away from every friend.
"""
import math, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite import soldier
from fonts import paths, font, text
from team import SL, ALPHA, BRAVO, COLOUR, tint
import symbols

OUT, NODE = sys.argv[1], sys.argv[2]
OSWALD, _ = paths(NODE)
LABEL = font(OSWALD, 38, 600)
TITLE = font(OSWALD, 54, 600)
SS = 4                 # supersampling for the lines
LINE_W = 5             # line width of the game images, px
CLEAR = 34             # the smallest distance from a line of fire to a friend
PANEL, W, H = 720, 2160, 1190
BODY = {team: tint(soldier(keep_stub=8), COLOUR[team]) for team in (SL, ALPHA, BRAVO)}
GHOST = {team: Image.blend(Image.new('RGBA', b.size, (0, 0, 0, 0)), b, 0.3) for team, b in BODY.items()}
INK, TEXT = (0, 0, 0, 255), (20, 20, 20)
OUTLINE, PALE = (125, 125, 125, 255), (190, 190, 190, 255)
FOREST, FOREST_TEXT = (216, 230, 210, 255), (80, 115, 72)
ROAD, HOUSE, MAP_TEXT = (214, 210, 202, 255), (150, 150, 150, 255), (95, 95, 95)
NORTH, EAST, WEST = 0, 90, 270

# The places of a squad that looks up: Alpha left, Bravo right, the SL behind. (x, y, team)
SQUAD = [(-81, -28, ALPHA), (-27, -28, ALPHA), (27, -28, BRAVO), (81, -28, BRAVO), (0, 30, SL)]
HALF_W, HALF_H = 118, 68       # half of the dashed outline around a squad

# The map, from the left edge of a panel.
EDGE = 740                     # the edge of the southern forest
ROAD_X, ROAD_Y = 440, 270      # the crossroads
MILL = (210, 370, 340, 460)    # the sawmill
FOE = (275, 415)

def layer(img):
    big = Image.new('L', (img.width * SS, img.height * SS), 0)
    return big, ImageDraw.Draw(big)

def ink(img, big, colour=INK):
    img.paste(colour, (0, 0), big.resize(img.size, Image.LANCZOS))

def line(d, a, b, w=LINE_W):
    d.line([(a[0] * SS, a[1] * SS), (b[0] * SS, b[1] * SS)], fill=255, width=w * SS)

def arrow(d, a, b, head=26):
    n = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    base = (b[0] - ux * head, b[1] - uy * head)
    line(d, a, base, 7)
    px, py = -uy * head * 0.65, ux * head * 0.65
    d.polygon([(b[0] * SS, b[1] * SS), ((base[0] + px) * SS, (base[1] + py) * SS),
               ((base[0] - px) * SS, (base[1] - py) * SS)], fill=255)

def turn(x, y, facing):
    c, s = math.cos(math.radians(facing)), math.sin(math.radians(facing))
    return x * c - y * s, x * s + y * c

def places(cx, cy, facing):
    return [(cx + turn(x, y, facing)[0], cy + turn(x, y, facing)[1], team) for x, y, team in SQUAD]

def squad(img, cx, cy, facing, name=None, at=None, pale=False):
    """A squad with its dashed outline. `at` is the center of the label `name`."""
    big, d = layer(img)
    corners = [turn(x, y, facing) for x, y in ((-HALF_W, -HALF_H), (HALF_W, -HALF_H), (HALF_W, HALF_H), (-HALF_W, HALF_H))]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        n = math.dist(a, b); step = 1 / round(n / 22)
        for i in range(round(1 / step)):
            p, q = i * step, (i + 0.55) * step
            line(d, *[(cx + a[0] + (b[0] - a[0]) * t, cy + a[1] + (b[1] - a[1]) * t) for t in (p, q)], 3)
    ink(img, big, PALE if pale else OUTLINE)
    for x, y, team in places(cx, cy, facing):
        s = (GHOST if pale else BODY)[team].rotate(-facing, Image.BICUBIC, expand=True)
        img.alpha_composite(s, (int(round(x - s.width / 2)), int(round(y - s.height / 2))))
    if name:
        text(ImageDraw.Draw(img), at, name, LABEL, TEXT)

def fire(img, shots, friends):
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
        line(d, a, b)
    ink(img, big)

def moves(img, pairs):
    big, d = layer(img)
    for a, b in pairs:
        arrow(d, a, b)
    ink(img, big)

def symbol(img, draw_symbol, x, y, *size):
    big = Image.new('RGBA', (img.width * SS, img.height * SS), (0, 0, 0, 0))
    draw_symbol(ImageDraw.Draw(big), x * SS, y * SS, *(v * SS for v in size))
    img.alpha_composite(big.resize(img.size, Image.LANCZOS))

def panel(title):
    """The empty map with its title. The three panels have the same map."""
    img = Image.new('RGBA', (PANEL, H), (255, 255, 255, 255))
    d = ImageDraw.Draw(img)
    top = 110
    d.rectangle([0, EDGE, PANEL, H], fill=FOREST)
    d.rectangle([540, 360, PANEL, EDGE], fill=FOREST)
    d.rectangle([ROAD_X - 17, top, ROAD_X + 17, H], fill=ROAD)
    d.rectangle([0, ROAD_Y - 17, PANEL, ROAD_Y + 17], fill=ROAD)
    d.rectangle(MILL, fill=HOUSE)
    text(d, (PANEL / 2, 52), title, TITLE, TEXT)
    text(d, (100, 215), 'північ', LABEL, MAP_TEXT)
    big, dd = layer(img)
    arrow(dd, (100, 188), (100, 122))
    ink(img, big, MAP_TEXT + (255,))
    return img

def mill_label(img):
    text(ImageDraw.Draw(img), (120, 415), 'тартак', LABEL, MAP_TEXT)

one, two = (190, 840), (580, 840)      # the squads at the edge of the forest
under = HALF_H + 32                    # from the center of a squad to its label
panels = []

# 1. Both squads go through the forest to its edge.
img = panel('Фаза 1: підхід')
mill_label(img)
t = ImageDraw.Draw(img)
text(t, (190, 600), 'поле', LABEL, MAP_TEXT)
text(t, (630, 550), 'ліс', LABEL, FOREST_TEXT)
symbol(img, symbols.enemy, *FOE, 34, LINE_W)
for (x, y), name in ((one, 'Відділення 1'), (two, 'Відділення 2')):
    squad(img, x, y + 270, NORTH, pale=True)
    moves(img, [((x, y + 270 - HALF_H - 8), (x, y + under + 24))])
    squad(img, x, y, NORTH, name, (x, y + under))
panels.append(img)

# 2. Squad 1 shoots from the edge. Squad 2 goes through the eastern forest and attacks from the right.
img = panel('Фаза 2: атака')
mill_label(img)
side = (630, 490)
squad(img, *two, NORTH, pale=True)
moves(img, [((630, two[1] - HALF_H - 8), (630, side[1] + HALF_W + 62)), ((side[0] - HALF_H - 8, 425), (MILL[2] + 12, 425))])
shooters = [p[:2] for p in places(*one, NORTH) if p[2] != SL]
friends = [p[:2] for p in places(*one, NORTH) + places(*side, WEST)]
fire(img, [(p, (FOE[0] - 42 + 28 * i, MILL[3])) for i, p in enumerate(shooters)], friends)
symbol(img, symbols.enemy, *FOE, 34, LINE_W)
squad(img, *one, NORTH, 'Відділення 1', (one[0], one[1] + under))
squad(img, *side, WEST, 'Відділення 2', (595, side[1] + HALF_W + 32))
panels.append(img)

# 3. The squads hold. The enemy can come along the two roads.
img = panel('Фаза 3: оборона')
hold_one, hold_two = (275, 415), (530, 305)
big, d = layer(img)
for (x, y), facing, reach in ((hold_one, NORTH, 190), (hold_two, EAST, 150)):
    for a in (-32, 32):
        start = turn(math.copysign(HALF_W - 30, a), -HALF_H - 6, facing)
        r = math.radians(facing + a)
        line(d, (x + start[0], y + start[1]), (x + start[0] + reach * math.sin(r) * 0.6, y + start[1] - reach * math.cos(r) * 0.6))
ink(img, big)
squad(img, *hold_one, NORTH, 'Відділення 1', (hold_one[0], hold_one[1] + under))
squad(img, *hold_two, EAST, 'Відділення 2', (570, hold_two[1] + HALF_W + 48))
for x, y in ((ROAD_X, 140), (682, ROAD_Y)):
    symbol(img, symbols.unknown, x, y, 13, 12, 4)
panels.append(img)

out = Image.new('RGBA', (W, H), (255, 255, 255, 255))
for i, img in enumerate(panels):
    out.paste(img, (i * PANEL, 0))
d = ImageDraw.Draw(out)
for i in (1, 2):
    d.rectangle([i * PANEL - 4, 0, i * PANEL + 3, H], fill=(255, 255, 255, 255))
    d.line([(i * PANEL, 0), (i * PANEL, H)], fill=INK, width=2)
out.convert('RGB').save(os.path.join(OUT, 'urok-13-fazy.png'))
print('urok-13-fazy.png', out.size)
