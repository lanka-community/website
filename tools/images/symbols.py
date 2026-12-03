"""The game's map symbols for an enemy: the yellow "unknown" quatrefoil and the red enemy diamond.
The colours are sampled from the game symbols. Every function draws on a supersampled layer:
`cx`, `cy` and the sizes are already multiplied by the supersampling factor."""

UNKNOWN = ((249, 210, 103), (109, 85, 44))   # fill, outline
ENEMY = ((238, 49, 47), (122, 24, 24))

def unknown(d, cx, cy, r, o, w):
    """The quatrefoil: four circles of radius `r` at distance `o` around a square, outline `w`."""
    fill, edge = UNKNOWN
    centers = [(cx, cy - o), (cx + o, cy), (cx, cy + o), (cx - o, cy)]
    for x, y in centers:
        d.ellipse([x - r - w, y - r - w, x + r + w, y + r + w], fill=edge + (255,))
    d.rectangle([cx - o, cy - o, cx + o, cy + o], fill=edge + (255,))
    for x, y in centers:
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill + (255,))
    d.rectangle([cx - o, cy - o, cx + o, cy + o], fill=fill + (255,))

def enemy(d, cx, cy, r, w):
    """The diamond with half-diagonal `r` and outline `w`."""
    fill, edge = ENEMY
    d.polygon([(cx, cy - r - w), (cx + r + w, cy), (cx, cy + r + w), (cx - r - w, cy)], fill=edge + (255,))
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=fill + (255,))
