"""Build the Lesson 5 drawings: Alpha suppresses while Bravo makes its bound, the change (Bravo
suppresses while Alpha moves up), the move of the fire to the side, and the mistake (everyone
shoots at once and then everyone reloads) as two timelines.

Usage: lesson5.py <out-folder> <fonts-folder>
<fonts-folder> is the site's node_modules: the labels use the site's own fonts.
Travel is up, so the left of the screen is the left of the players. 10 m in the game = GAP px.
Teams stand as in Lesson 3. The place with the enemy is much closer than in the game, so that it
fits. A line from a player to the place is a line of fire: `check_clear` stops the script when a
friend is too close to one.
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
BODY_R = 32            # half of the soldier's width with a small margin
BODY = {team: tint(soldier(keep_stub=8), COLOUR[team]) for team in (SL, ALPHA, BRAVO)}
GHOST = {team: Image.blend(Image.new('RGBA', b.size, (0, 0, 0, 0)), b, 0.3) for team, b in BODY.items()}
INK, PALE, DARK = (0, 0, 0, 255), (165, 165, 165, 255), (20, 20, 20)
HEDGE = (176, 190, 160)
HEDGE_W, HEDGE_H = 1.4 * GAP, 44

# The Wedge places from the point: the point, the left (MG), the right, the far right.
PLACES = [(0, 0), (-ARM, ARM), (ARM, ARM), (2 * ARM, 2 * ARM)]
SHOOTERS = 3           # the last player of a team watches its outer side and does not shoot

W = 1460
XA = 320                                # the point of Alpha
XB = XA + 2 * ARM + TEAM_GAP + ARM      # the point of Bravo
MID = (XA + XB) / 2 + ARM / 2           # the middle between the two teams
SL_BACK = 2 * ARM + GAP                 # the SL is this far behind the points

def layer(img):
    big = Image.new('L', (img.width * SS, img.height * SS), 0)
    return big, ImageDraw.Draw(big)

def ink(img, big, colour=INK):
    img.paste(colour, (0, 0), big.resize(img.size, Image.LANCZOS))

def line(d, a, b):
    d.line([(a[0] * SS, a[1] * SS), (b[0] * SS, b[1] * SS)], fill=255, width=LINE_W * SS)

def dashes(d, a, b, on=20, off=14):
    n = math.dist(a, b); ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    s = 0
    while s < n:
        e = min(s + on, n)
        line(d, (a[0] + ux * s, a[1] + uy * s), (a[0] + ux * e, a[1] + uy * e))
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

def places(x0, y0):
    return [(x0 + px, y0 + py) for px, py in PLACES]

def fire(x0, y0, place):
    """The lines of fire of a team: each shooter takes the part of the place on their side."""
    aims = {0: 0, 1: -0.4 * HEDGE_W, 2: 0.4 * HEDGE_W}
    return [(p, (place[0] + aims[i], place[1] + HEDGE_H / 2 + 6))
            for i, p in enumerate(places(x0, y0)[:SHOOTERS])]

def off_line(p, a, b):
    """The distance from p to the line of fire a-b, px. A player behind the shooter is safe."""
    n = math.dist(a, b); ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    along = (p[0] - a[0]) * ux + (p[1] - a[1]) * uy
    return math.inf if along <= 0 else abs((p[0] - a[0]) * uy - (p[1] - a[1]) * ux)

def check_clear(fires, own, others):
    """No body of the own team on a line of fire, and the other players at least 10 m away."""
    for a, b in fires:
        assert all(off_line(p, a, b) > BODY_R for p in own if p != a), 'a team mate is on a line of fire'
        assert all(off_line(p, a, b) >= GAP for p in others), 'a friend is closer than 10 m to a line of fire'

def hedge(img, x, y, enemy=True):
    """The place that the team shoots at: bushes from above, and the enemy behind them."""
    big = Image.new('RGBA', (img.width * SS, img.height * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    d.rounded_rectangle([(x - HEDGE_W / 2) * SS, (y - HEDGE_H / 2) * SS, (x + HEDGE_W / 2) * SS,
                         (y + HEDGE_H / 2) * SS], radius=HEDGE_H / 2 * SS, fill=HEDGE + (255,))
    if enemy:
        symbols.enemy(d, x * SS, (y - 62) * SS, 32 * SS, LINE_W * SS)
    img.alpha_composite(big.resize(img.size, Image.LANCZOS))

def body(img, x, y, team, look=0, pale=False):
    s = (GHOST if pale else BODY)[team].rotate(-look, Image.BICUBIC, expand=True)
    img.alpha_composite(s, (int(round(x - s.width / 2)), int(round(y - s.height / 2))))

def aim(a, b):
    return math.degrees(math.atan2(b[0] - a[0], a[1] - b[1]))

def squad(h, place, alpha, bravo, shooting, moved, sl, old_place=None):
    """alpha, bravo: the y of the point of the team. shooting: the team that suppresses.
    moved: the team that made its bound, or None. sl: the y of the SL. old_place: where the team
    shot before it moved the fire."""
    img = Image.new('RGBA', (W, h), (255, 255, 255, 255))
    points = {ALPHA: (XA, alpha), BRAVO: (XB, bravo)}
    fires = fire(*points[shooting], place)
    other = BRAVO if shooting == ALPHA else ALPHA
    check_clear(fires, places(*points[shooting]), places(*points[other]) + [(MID, sl)])
    if old_place:
        big, d = layer(img)
        for a, b in fire(*points[shooting], old_place):
            dashes(d, a, b)
        ink(img, big, PALE)
    big, d = layer(img)
    for a, b in fires:
        line(d, a, b)
    side = -90 if shooting == ALPHA else 90      # Alpha's last player looks left, Bravo's right
    last = places(*points[shooting])[-1]
    for a in (side - HALF, side + HALF):
        r = math.radians(a)
        line(d, last, (last[0] + VIEW * math.sin(r), last[1] - VIEW * math.cos(r)))
    if moved:
        for x, y in places(*points[moved]):
            arrow(d, (x, y + BOUND), (x, y))
        if moved == ALPHA:                        # the SL walks with the team that covered before
            arrow(d, (MID, sl + BOUND), (MID, sl))
    if old_place:
        y = place[1] - 60
        arrow(d, (old_place[0] - HEDGE_W / 2, y), (place[0] + HEDGE_W / 2 - 40, y), inset=0)
    ink(img, big)
    if moved:
        for x, y in places(*points[moved]):
            body(img, x, y + BOUND, moved, pale=True)
        if moved == ALPHA:
            body(img, MID, sl + BOUND, SL, pale=True)
    for team in (ALPHA, BRAVO):
        looks = [aim(a, b) for a, b in fires] + [side] if team == shooting else [0] * 4
        for (x, y), look in zip(places(*points[team]), looks):
            body(img, x, y, team, look)
    body(img, MID, sl, SL)
    if old_place:
        hedge(img, *place, enemy=False)
        hedge(img, *old_place)
    else:
        hedge(img, *place)
    t = ImageDraw.Draw(img)
    for team, dx in ((ALPHA, -85), (BRAVO, 85)):   # the label stays off the lines of fire
        x, y = points[team]
        at = (x, y + 65) if team == shooting else (x + dx, y)
        text(t, at, LEADER[team], LABEL, COLOUR[team])
    mg = places(*points[shooting])[1]
    text(t, (mg[0] - 60, mg[1]), 'MG', LABEL, COLOUR[shooting])
    text(t, (MID - 65, sl), LEADER[SL], LABEL, COLOUR[SL])
    return img, t

def save(img, name):
    img.convert('RGB').save(os.path.join(OUT, name))
    print(name, img.size)

# 1. «Придушуємо: кущі». Alpha on the left suppresses, Bravo on the right makes its bound.
TOP = 120
near, far = TOP + 3 * GAP, TOP + 5 * GAP
H = int(far + SL_BACK + 80)
img, _ = squad(H, (MID, TOP), far, near, ALPHA, BRAVO, far + SL_BACK)
save(img, 'urok-5-viddilennia.png')

# 2. The change. Bravo suppresses the same place, Alpha and the SL move up next to it.
img, _ = squad(H, (MID, TOP), near, near, BRAVO, ALPHA, near + SL_BACK)
save(img, 'urok-5-zmina.png')

# 3. «Вогонь лівіше». Bravo came closer than 10 m to the old line of fire (dashed), so Alpha moves
#    the fire 20 m to the left.
old = (MID + 0.75 * GAP, TOP)
new = (old[0] - 2 * GAP, TOP)
bravo = TOP + 1.8 * GAP
nearest = min(off_line(p, a, b) for a, b in fire(XA, far, old) for p in places(XB, bravo))
assert BODY_R < nearest < GAP, f'Bravo must be near the old line of fire, not on it: {nearest:.0f} px'
img, t = squad(H, new, far, bravo, ALPHA, None, far + SL_BACK, old_place=old)
save(img, 'urok-5-vbik.png')

# 4. The mistake as two timelines. A filled bar is a burst, an empty bar is a reload. Above, all
#    shoot and then all reload, so nobody shoots. Below, every slot has one burst: the MG shoots
#    every second one, and the rifleman shoots for a player who reloads.
NAMES = ['MG', 'FTL A', 'гранатометник', 'стрілець']
SLOTS, X0, SLOT, ROW, BAR = 16, 280, 70, 62, 36
H = 890
img = Image.new('RGBA', (W, H), (255, 255, 255, 255)); t = ImageDraw.Draw(img)

def bars(y0, bursts, reloads):
    for i, name in enumerate(NAMES):
        y = y0 + i * ROW
        text(t, (140, y), name, LABEL, COLOUR[ALPHA])
        t.line([(X0, y), (X0 + SLOTS * SLOT, y)], fill=(215, 215, 215), width=2)
        for s in bursts[i]:
            t.rectangle([X0 + s * SLOT + 5, y - BAR / 2, X0 + (s + 1) * SLOT - 5, y + BAR / 2], fill=COLOUR[ALPHA])
        for a, b in reloads[i]:
            t.rectangle([X0 + a * SLOT + 5, y - BAR / 2, X0 + b * SLOT - 5, y + BAR / 2],
                        fill=(255, 255, 255), outline=COLOUR[ALPHA], width=4)

all_at_once = [s for s in range(SLOTS) if not 6 <= s < 10]
text(t, (W / 2, 45), 'Усі разом: вогонь зникає', TITLE, DARK)
t.rectangle([X0 + 6 * SLOT, 85, X0 + 10 * SLOT, 85 + 4 * ROW + 50], fill=(255, 236, 196))
bars(125, [all_at_once] * 4, [[(6, 10)]] * 4)
text(t, (X0 + 8 * SLOT, 85 + 4 * ROW + 25), 'ніхто не стріляє', LABEL, DARK)

turns = [[0, 2, 4, 6, 12, 14], [1, 5, 9, 13], [3, 7, 11, 15], [8, 10]]
assert sorted(sum(turns, [])) == list(range(SLOTS)), 'every slot needs one burst'
text(t, (W / 2, 475), 'По черзі: вогонь не зникає', TITLE, DARK)
bars(545, turns, [[(7, 12)], [], [], []])

t.rectangle([X0, 825, X0 + 60, 825 + BAR], fill=COLOUR[ALPHA])
text(t, (X0 + 120, 843), 'черга', LABEL, DARK)
t.rectangle([X0 + 240, 825, X0 + 300, 825 + BAR], fill=(255, 255, 255), outline=COLOUR[ALPHA], width=4)
text(t, (X0 + 400, 843), 'перезарядка', LABEL, DARK)
text(t, (X0 + 1000, 843), 'час', LABEL, DARK)
big, d = layer(img)
arrow(d, (X0 + 1030, 843), (X0 + SLOTS * SLOT, 843), inset=0)
ink(img, big, DARK + (255,))
save(img, 'urok-5-pomylka.png')
