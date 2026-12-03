"""Cut the middle soldier of the game's line-formation image and erase its sector lines."""
import os
import numpy as np
from PIL import Image
from game import picture

CX, CY = 520.4, 268.0          # where the two lines meet: the soldier's center
HALF = 38.0                    # half-angle of the game's V, degrees from the facing
R = 26                         # radius of the cut-out

def soldier(keep_stub=0.0):
    """The soldier facing up, as an RGBA image of size 2R+1, centered. Line pixels farther than
    `keep_stub` px from the center are erased."""
    im = np.array(Image.open(picture('line-formation_UI.png'))).astype(float)
    x0, y0 = int(round(CX)) - R, int(round(CY)) - R
    cut = im[y0:y0 + 2 * R + 1, x0:x0 + 2 * R + 1].copy()
    yy, xx = np.mgrid[0:2 * R + 1, 0:2 * R + 1]
    dx, dy = xx + x0 - CX, yy + y0 - CY
    dist = np.hypot(dx, dy)
    erase = dist > R
    for sign in (-1, 1):
        a = np.radians(sign * HALF)
        ux, uy = np.sin(a), -np.cos(a)            # unit vector of the line, up is -y
        t = dx * ux + dy * uy                     # distance along the line
        n = np.abs(dx * uy - dy * ux)             # distance from the line
        erase |= (t > keep_stub) & (n < 4.2)
    cut[erase, 3] = 0
    return Image.fromarray(cut.astype(np.uint8), 'RGBA')

