"""Build the Lesson 1 drawings from the game's soldier figure: File, «Стоп», «Коло», the mistake.

Usage: lesson1.py <out-folder> <fonts-folder>
<fonts-folder> is the site's node_modules: the labels use the site's own fonts.
Five players: SL + Alpha 2 + Bravo 2. Each soldier is drawn in the colour of their fireteam,
and the leaders get a label. Angles are degrees clockwise from up. 10 m in the game = GAP px.
"""
import math, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite import soldier
from fonts import paths, font, text
from team import SL, ALPHA, BRAVO, COLOUR, LEADER, tint

OUT, NODE = sys.argv[1], sys.argv[2]
OSWALD, _ = paths(NODE)
LABEL = font(OSWALD, 30, 600)
SS = 4                 # supersampling for the lines
LINE_W = 5             # line width of the game images, px
GAP = 170              # 10 m between players in File
LABEL_DY = 60          # label center above (-) or below (+) the soldier center, px
BODY = {team: tint(soldier(keep_stub=8), COLOUR[team]) for team in (SL, ALPHA, BRAVO)}

# The column from the front: FTL A, Alpha, SL, FTL B, Bravo. True marks a leader.
COLUMN = [(ALPHA, True), (ALPHA, False), (SL, True), (BRAVO, True), (BRAVO, False)]

def canvas(w, h):
    return Image.new('RGBA', (w, h), (255, 255, 255, 255))

def draw(img, people, length, half):
    """people: (x, y, facing, sector, team, label) — sector False draws no lines; label is
    None, 'up' or 'down': where the leader's label goes, on the side free of view lines."""
    lines = Image.new('L', (img.width * SS, img.height * SS), 0)
    d = ImageDraw.Draw(lines)
    for x, y, facing, sector, _, _ in people:
        if not sector:
            continue
        for a in (facing - half, facing + half):
            r = math.radians(a)
            ex, ey = x + length * math.sin(r), y - length * math.cos(r)
            d.line([(x * SS, y * SS), (ex * SS, ey * SS)], fill=255, width=LINE_W * SS)
    mask = lines.resize(img.size, Image.LANCZOS)
    img.paste((0, 0, 0, 255), (0, 0), mask)
    t = ImageDraw.Draw(img)
    for x, y, facing, _, team, label in people:
        s = BODY[team].rotate(-facing, Image.BICUBIC, expand=True)
        img.alpha_composite(s, (int(round(x - s.width / 2)), int(round(y - s.height / 2))))
        if label:
            dy = -LABEL_DY if label == 'up' else LABEL_DY
            text(t, (x, y + dy), LEADER[team], LABEL, COLOUR[team])
    return img

def save(img, name):
    img.convert('RGB').save(os.path.join(OUT, name))
    print(name, img.size)

def file_row(facings, labels, w=1100, h=420):
    """Five players in one line, travel to the right; facings and label sides from the first
    (FTL A, right) on."""
    xs = [w / 2 + 2 * GAP - i * GAP for i in range(5)]
    return [(x, h / 2, f, True, team, side if lead else None)
            for x, f, side, (team, lead) in zip(xs, facings, labels, COLUMN)]

# 1. Column on the move: FTL A looks forward, the middle players look forward-left and
#    forward-right in turn, the last Bravo player looks back.
save(draw(canvas(1100, 420), file_row([90, 45, 135, 45, 270], ['down', None, 'up', 'down', None]), 150, 28),
     'urok-1-kolona.png')

# 2. «Стоп»: FTL A forward, then up, down, up, the last Bravo player back (as on the Lesson page).
save(draw(canvas(1100, 420), file_row([90, 0, 180, 0, 270], ['down', None, 'up', 'down', None]), 150, 38),
     'urok-1-stop.png')

# 3. «Коло»: the SL in the center with no sector, 4 players at 15-20 m (about 300 px), facing out.
#    Alpha holds the front and the right, Bravo the back and the left.
W = 1000; c = W / 2; R = 300
RING = [(0, ALPHA, 'down'), (90, ALPHA, None), (180, BRAVO, 'up'), (270, BRAVO, None)]
ring = [(c + R * math.sin(math.radians(a)), c - R * math.cos(math.radians(a)), a, True, team, label)
        for a, team, label in RING]
save(draw(canvas(W, W), ring + [(c, c, 0, False, SL, 'up')], 190, 45), 'urok-1-kolo.png')

# 4. The mistake: FTL A stopped, the 4 players behind ran into that player.
#    Same scale as image 1, so the lost 10 m gaps show. No labels: the pile is too tight for them.
w, h = 1100, 420; x0 = w / 2 + 2 * GAP; y = h / 2
pile = [(x0, y, 90), (x0 - 34, y + 6, 75), (x0 - 66, y - 8, 105), (x0 - 100, y + 9, 80), (x0 - 132, y - 5, 100)]
save(draw(canvas(w, h), [(x, y, f, False, team, None) for (x, y, f), (team, _) in zip(pile, COLUMN)], 0, 0),
     'urok-1-pomylka.png')
