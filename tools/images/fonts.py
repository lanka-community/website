"""The site's fonts for image labels. Each font comes in subset files: Cyrillic letters in one,
Latin letters and signs («:», «?») in another, so `text()` picks the file per character."""
import os
from PIL import ImageFont

def paths(node):
    """Return (OSWALD, ROBOTO): the subset files of each font in the site's node_modules `node`."""
    oswald = [os.path.join(node, f'@fontsource-variable/oswald/files/oswald-{s}-wght-normal.woff2')
              for s in ('cyrillic', 'latin')]
    roboto = [os.path.join(node, f'@fontsource/roboto-condensed/files/roboto-condensed-{s}-500-normal.woff2')
              for s in ('cyrillic', 'latin')]
    return oswald, roboto

def font(paths, size, weight=None):
    # The basic layout engine: some Pillow builds have Raqm and some do not, and the two engines
    # place letters a little differently. With one engine every build draws the same image.
    fonts = [ImageFont.truetype(p, size, layout_engine=ImageFont.Layout.BASIC) for p in paths]
    if weight:
        for f in fonts:
            f.set_variation_by_axes([weight])
    return fonts

def text(t, center, s, fonts, fill):
    """Draw `s` centered on `center`: Cyrillic letters from fonts[0], the rest from fonts[1]."""
    runs = []
    for ch in s:
        f = fonts[0] if '\u0400' <= ch <= '\u04ff' else fonts[1]
        if runs and runs[-1][1] is f:
            runs[-1][0] += ch
        else:
            runs.append([ch, f])
    width = sum(f.getlength(r) for r, f in runs)
    x = center[0] - width / 2
    for r, f in runs:
        t.text((x, center[1]), r, font=f, fill=fill, anchor='lm')
        x += f.getlength(r)
