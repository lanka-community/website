"""Build the Lesson 9 drawings: the way to the door, the same with one fireteam, how a pair enters
a room, how the group clears the next room, and the mistake (the first player stops in the door).

Usage: lesson9.py <out-folder> <fonts-folder>
<fonts-folder> is the site's node_modules: the labels use the site's own fonts.
The building is a simple floor plan, up is away from the squad. The players are drawn larger than
the building. Angles are degrees clockwise from up. A line of fire that passes near a friend or
through a wall stops the script.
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
WALL = 16              # thickness of a wall
CLEAR = 45             # the smallest gap between a line of fire and a friend, px
BODY = {team: tint(soldier(keep_stub=8), COLOUR[team]) for team in (SL, ALPHA, BRAVO)}
GHOST = {team: Image.blend(Image.new('RGBA', b.size, (0, 0, 0, 0)), b, 0.3) for team, b in BODY.items()}
INK = (0, 0, 0, 255)
WALLS, GLASS, FLOOR = (70, 74, 80, 255), (90, 175, 225, 255), (244, 243, 239, 255)
COVER, STEP = (165, 168, 172, 255), (150, 150, 150, 255)
VIEW = [(250, 205, 205, 255), (250, 225, 190, 255), (243, 190, 175, 255)]   # part 1, part 2, both
TEXT, ENEMY_TEXT, CLEAR_TEXT = (20, 20, 20), (170, 30, 30), (30, 120, 60)


def canvas(w, h):
    return Image.new('RGBA', (w, h), (255, 255, 255, 255))

def layer(img):
    big = Image.new('L', (img.width * SS, img.height * SS), 0)
    return big, ImageDraw.Draw(big)

def ink(img, big, colour=INK):
    img.paste(colour, (0, 0), big.resize(img.size, Image.LANCZOS))

def line(d, a, b, w=LINE_W):
    d.line([(a[0] * SS, a[1] * SS), (b[0] * SS, b[1] * SS)], fill=255, width=w * SS)

def aim(a, b):
    return math.degrees(math.atan2(b[0] - a[0], a[1] - b[1]))

def arrow(img, points, head=22):
    """A move along `points`, with a head at the last one."""
    big, d = layer(img)
    (ax, ay), tip = points[-2:]
    n = math.hypot(tip[0] - ax, tip[1] - ay)
    ux, uy = (tip[0] - ax) / n, (tip[1] - ay) / n
    base = (tip[0] - ux * head, tip[1] - uy * head)
    line_points = points[:-1] + [base]
    d.line([(x * SS, y * SS) for x, y in line_points], fill=255, width=LINE_W * SS, joint='curve')
    px, py = -uy * head * 0.6, ux * head * 0.6
    d.polygon([(tip[0] * SS, tip[1] * SS), ((base[0] + px) * SS, (base[1] + py) * SS),
               ((base[0] - px) * SS, (base[1] - py) * SS)], fill=255)
    ink(img, big)

class Plan:
    """The walls of a building. A wall is a horizontal or vertical line (a, b) with openings:
    (kind, from, to), where from and to are the coordinates along the wall."""

    def __init__(self, floor, walls):
        self.floor, self.solid, self.glass = floor, [], []
        for (x1, y1), (x2, y2), openings in walls:
            flat = y1 == y2
            at = (lambda v: (v, y1)) if flat else (lambda v, x=x1: (x, v))
            start, end = (x1, x2) if flat else (y1, y2)
            for kind, lo, hi in sorted(openings, key=lambda o: o[1]):
                self.solid.append((at(start), at(lo)))
                if kind == 'window':
                    self.glass.append((at(lo), at(hi)))
                start = hi
            self.solid.append((at(start), at(end)))

    def draw(self, img):
        d = ImageDraw.Draw(img)
        d.rectangle(self.floor, fill=FLOOR)

    def draw_walls(self, img):
        d = ImageDraw.Draw(img)
        h = WALL // 2
        for (x1, y1), (x2, y2) in self.solid:
            d.rectangle([x1 - h, y1 - h, x2 + h, y2 + h], fill=WALLS)
        for (x1, y1), (x2, y2) in self.glass:
            flat = y1 == y2
            box = [x1 + h, y1 - 5, x2 - h, y2 + 5] if flat else [x1 - 5, y1 + h, x1 + 5, y2 - h]
            d.rectangle(box, fill=GLASS)

    def blocks(self, a, b):
        """True when the line from a to b crosses a solid part of a wall."""
        def side(p, q, r):
            return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return any(side(a, b, p) * side(a, b, q) < 0 and side(p, q, a) * side(p, q, b) < 0
                   for p, q in self.solid)

def fire(img, plan, shots, friends, start=30):
    """Lines from a player to the place that the player watches: (from, to)."""
    big, d = layer(img)
    for a, b in shots:
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy)
        assert not plan.blocks(a, b), f'the line of fire {a} -> {b} goes through a wall'
        for f in friends:
            if f == a:
                continue
            t = max(0, min(1, ((f[0] - a[0]) * dx + (f[1] - a[1]) * dy) / (n * n)))
            gap = math.hypot(a[0] + t * dx - f[0], a[1] + t * dy - f[1])
            assert gap >= CLEAR, f'the line of fire {a} -> {b} passes {gap:.0f} px from a friend at {f}'
        line(d, (a[0] + dx / n * start, a[1] + dy / n * start), b)
    ink(img, big)

def body(img, at, facing, team, bodies=BODY):
    s = bodies[team].rotate(-facing, Image.BICUBIC, expand=True)
    img.alpha_composite(s, (int(round(at[0] - s.width / 2)), int(round(at[1] - s.height / 2))))

def label(img, at, s, colour=TEXT, fonts=LABEL):
    text(ImageDraw.Draw(img), at, s, fonts, colour)

def cover(img, at, facing):
    """Cover in front of a player: a thick grey bar, 40 px from the center."""
    r = math.radians(facing)
    cx, cy = at[0] + 40 * math.sin(r), at[1] - 40 * math.cos(r)
    ux, uy = 30 * math.cos(r), 30 * math.sin(r)
    big, d = layer(img)
    line(d, (cx - ux, cy - uy), (cx + ux, cy + uy), 14)
    ink(img, big, COVER)

def enemy(img, at, r=30):
    big = Image.new('RGBA', (img.width * SS, img.height * SS), (0, 0, 0, 0))
    symbols.enemy(ImageDraw.Draw(big), at[0] * SS, at[1] * SS, r * SS, LINE_W * SS)
    img.alpha_composite(big.resize(img.size, Image.LANCZOS))

def views(img, parts):
    """The part of the room that each of two players watches; where the parts meet is darker."""
    masks = []
    for points in parts:
        big, d = layer(img)
        d.polygon([(x * SS, y * SS) for x, y in points], fill=255)
        masks.append(big.resize(img.size, Image.LANCZOS))
    for mask, colour in zip(masks, VIEW):
        img.paste(colour, (0, 0), mask)
    both = Image.composite(masks[0], Image.new('L', img.size, 0), masks[1])
    img.paste(VIEW[2], (0, 0), both)

def save(img, name):
    img.convert('RGB').save(os.path.join(OUT, name))
    print(name, img.size)


# 1 and 2. The way to the door. The left wall has no windows, so the group comes from that side and
# stands beside the door. The others watch the front window, the door and the right window.
HOUSE = Plan((280, 90, 1020, 520), [
    ((280, 90), (1020, 90), [('window', 390, 500), ('window', 800, 910)]),
    ((280, 90), (280, 520), []),
    ((1020, 90), (1020, 520), [('window', 260, 370)]),
    ((280, 520), (1020, 520), [('door', 600, 680), ('window', 810, 920)]),
    ((550, 90), (550, 520), [('door', 280, 350)]),
    ((730, 90), (730, 520), [('door', 280, 350)]),
])
DOOR, FRONT_WINDOW, SIDE_WINDOW = (650, 520), (865, 520), (1020, 315)
AT_WALL = 570          # the y of the players beside the front wall

def approach(name, inside, outside, sl, height):
    """inside: (x, facing, label) of the players at the wall. outside: (at, target, label, label_at)."""
    img = canvas(1300, height)
    HOUSE.draw(img)
    HOUSE.draw_walls(img)
    enemy(img, (900, 200))
    label(img, (900, 262), 'ворог', ENEMY_TEXT)
    label(img, (640, 480), 'двері')
    label(img, (150, 230), 'стіна')
    label(img, (150, 270), 'без вікон')
    last = min(x for x, _, _ in inside)
    arrow(img, [(150, height - 110), (190, 660), (last - 45, AT_WALL + 25)])
    friends = [(x, AT_WALL) for x, _, _ in inside] + [at for at, *_ in outside] + [sl]
    for at, target, _, _ in outside:
        cover(img, at, aim(at, target))
    fire(img, HOUSE, [(at, target) for at, target, _, _ in outside], friends)
    for x, facing, name_ in inside:
        body(img, (x, AT_WALL), facing, ALPHA)
        if name_:
            label(img, (x, AT_WALL + 55), name_, COLOUR[ALPHA])
    team = BRAVO if len(inside) > 2 else ALPHA
    for at, target, name_, (dx, dy) in outside:
        body(img, at, aim(at, target), team)
        if name_:
            label(img, (at[0] + dx, at[1] + dy), name_, COLOUR[team])
    cover(img, sl, 0)
    body(img, sl, 0, SL)
    label(img, (sl[0], sl[1] + 55), LEADER[SL], COLOUR[SL])
    save(img, name)

approach('urok-9-pidkhid.png',
         [(555, 90, None), (490, 90, LEADER[ALPHA]), (425, 90, None), (360, 270, None)],
         [((760, 880), DOOR, None, (0, 0)), ((880, 860), FRONT_WINDOW, LEADER[BRAVO], (0, 60)),
          ((1130, 860), SIDE_WINDOW, None, (0, 0)), ((1200, 930), (1280, 780), None, (0, 0))],
         (900, 1050), 1150)
approach('urok-9-pary.png',
         [(555, 90, None), (490, 270, LEADER[ALPHA])],
         [((800, 860), FRONT_WINDOW, 'MG', (0, 60)), ((1130, 860), SIDE_WINDOW, 'стрілець', (0, 60))],
         (960, 1010), 1110)

# 3. A pair enters a room. The first player goes to one near corner, the second to the other.
X1, Y1, X2, Y2 = 150, 80, 950, 580
ROOM = Plan((X1, Y1, X2, Y2), [
    ((X1, Y1), (X2, Y1), [('window', 470, 630)]),
    ((X1, Y1), (X1, Y2), []),
    ((X2, Y1), (X2, Y2), []),
    ((X1, Y2), (X2, Y2), [('door', 500, 600)]),
])
img = canvas(1100, 760)
ROOM.draw(img)
P1, P2 = (X1 + 60, Y2 - 60), (X2 - 60, Y2 - 60)
views(img, [[P1, (X1, Y1), (X2, Y1)], [P2, (X2, Y1), (X1, Y1)]])
ROOM.draw_walls(img)
arrow(img, [(530, 640), (530, 555), (500, 520), (P1[0] + 42, P1[1])])
arrow(img, [(570, 640), (570, 555), (600, 520), (P2[0] - 42, P2[1])])
body(img, (455, 640), 90, ALPHA, GHOST)
body(img, (390, 640), 90, ALPHA, GHOST)
body(img, (325, 640), 90, ALPHA)
body(img, (260, 640), 270, ALPHA)
body(img, P1, 35, ALPHA)
body(img, P2, -35, ALPHA)
label(img, (P1[0] + 10, P1[1] - 62), '1', COLOUR[ALPHA], TITLE)
label(img, (P2[0] - 10, P2[1] - 62), '2', COLOUR[ALPHA], TITLE)
label(img, (455, 698), '1', COLOUR[ALPHA], TITLE)
label(img, (390, 698), '2', COLOUR[ALPHA], TITLE)
label(img, (265, 698), 'друга двійка', COLOUR[ALPHA])
label(img, (265, 290), 'дивиться 1')
label(img, (835, 290), 'дивиться 2')
label(img, (550, 190), 'дивляться обидва')
save(img, 'urok-9-vkhid.png')

# 4. The next room. The first room is clear. The FTL pair is in the second room, the MG pair holds
# the corridor: the MG watches the stairs, the rifleman the door of the room that nobody has seen.
FLAT = Plan((60, 60, 1140, 760), [
    ((60, 60), (1140, 60), [('window', 200, 320), ('window', 880, 1000)]),
    ((60, 60), (60, 760), []),
    ((1140, 60), (1140, 760), [('window', 340, 460)]),
    ((60, 760), (1140, 760), [('window', 200, 320), ('door', 560, 640)]),
    ((460, 60), (460, 760), [('door', 220, 310), ('door', 520, 610)]),
    ((740, 60), (740, 760), [('door', 390, 480)]),
    ((60, 410), (460, 410), []),
])
img = canvas(1200, 830)
FLAT.draw(img)
R1, R2 = (800, 700), (800, 120)
views(img, [[R1, (1140, 760), (1140, 60)], [R2, (1140, 60), (1140, 760)]])
big, d = layer(img)
for y in range(84, 240, 26):
    line(d, (620, y), (732, y), 4)
line(d, (620, 68), (620, 240), 4)
ink(img, big, STEP)
FLAT.draw_walls(img)
MG, RIFLE = (675, 640), (530, 640)
fire(img, FLAT, [(MG, (675, 225)), (RIFLE, (475, 290))], [MG, RIFLE, R1, R2])
body(img, MG, 0, ALPHA)
body(img, RIFLE, aim(RIFLE, (475, 290)), ALPHA)
body(img, R1, 60, ALPHA)
body(img, R2, 120, ALPHA)
label(img, (675, 700), 'MG', COLOUR[ALPHA])
label(img, (530, 700), 'стрілець', COLOUR[ALPHA])
label(img, (880, 712), LEADER[ALPHA], COLOUR[ALPHA])
label(img, (260, 590), '«Чисто»', CLEAR_TEXT, TITLE)
label(img, (260, 235), 'ще не були')
label(img, (560, 150), 'сходи')
save(img, 'urok-9-kimnaty.png')

# 5. The mistake. On the left the first player stops in the door, and the three behind him stand in
# the open. On the right two are in the corners, and the other two stand beside the door.
PANEL, H = 700, 840
img = canvas(2 * PANEL, H)
for left in (0, PANEL):
    x1, y1, x2, y2 = left + 110, 60, left + 590, 460
    mid = left + PANEL / 2
    room = Plan((x1, y1, x2, y2), [
        ((x1, y1), (x2, y1), []), ((x1, y1), (x1, y2), []), ((x2, y1), (x2, y2), []),
        ((x1, y2), (x2, y2), [('door', mid - 45, mid + 45)]),
    ])
    room.draw(img)
    room.draw_walls(img)
    foe = (mid, 130)
    if left == 0:
        people = [((mid, 455), 0), ((mid, 535), 0), ((mid - 10, 612), 0), ((mid + 10, 690), 0)]
        fire(img, room, [((mid, 455), (mid, 172))], [at for at, _ in people])
    else:
        a, b = (x1 + 60, y2 - 60), (x2 - 60, y2 - 60)
        people = [(a, aim(a, foe)), (b, aim(b, foe)), ((mid - 95, 515), 90), ((mid - 160, 515), 270)]
        fire(img, room, [(a, (foe[0] - 28, foe[1] + 28)), (b, (foe[0] + 28, foe[1] + 28))],
             [at for at, _ in people])
    enemy(img, foe)
    for at, facing in people:
        body(img, at, facing, ALPHA)
big, d = layer(img)
line(d, (PANEL, 40), (PANEL, H - 40), 2)
ink(img, big)
label(img, (PANEL / 2, H - 70), 'Перший став у дверях: стріляє 1', TEXT, TITLE)
label(img, (PANEL + PANEL / 2, H - 70), 'Двійка в кутах: стріляють 2', TEXT, TITLE)
save(img, 'urok-9-pomylka.png')
