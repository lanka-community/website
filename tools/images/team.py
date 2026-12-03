"""The squad's colours and labels: SL yellow, fireteam Alpha red, fireteam Bravo blue.
The same colours are used in every image of the guide, so a player learns them once."""
import numpy as np
from PIL import Image

SL, ALPHA, BRAVO = 'SL', 'A', 'B'
COLOUR = {SL: (226, 170, 0), ALPHA: (215, 38, 38), BRAVO: (30, 90, 215)}
LEADER = {SL: 'SL', ALPHA: 'FTL A', BRAVO: 'FTL B'}

def tint(img, rgb):
    """The same RGBA image with every visible pixel in `rgb`; the alpha (the stipple shape) stays."""
    a = np.array(img)
    a[..., :3] = rgb
    return Image.fromarray(a, 'RGBA')
