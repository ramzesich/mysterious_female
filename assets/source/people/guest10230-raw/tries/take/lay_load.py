"""His take: the game's own tray and teapot (load.png, as the game draws them) laid over each frame where the clip has
them (the lid's knob measured per frame), the clip's copy cleared round it: what is left of his take is his own.
clip-1/ to clip-1-load/ (frame 8 is the pinned end, kept as a frame: his hold). He stands 1 px lower than the
clip (the user); until his hands are under it (frames 0 to 3) the tray is where her hands hold it, 1 px higher in his
frames (measured against hers in the running game, she 30 px from the door); from frame 4, his grip, where the
clip has it."""
from pathlib import Path
from PIL import Image
here = Path(__file__).parent
# (Turned as in her hands, facing him: she faces left, and the pot is the same pot, so its spout stays toward him.)
load = Image.open(here / "load.png").convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT)
LX, LY, KX = 48 - 14, 18, 48     # (the load 28 px wide since the tea's generated tray, centred 16 px ahead of his middle)
out = here / "clip-1-load"; out.mkdir(exist_ok=True)
def knob(im):
    for y in range(64):
        for x in range(40, 64):
            p = im.getpixel((x, y))
            if p[3] and sum(p[:3]) < 150: return x
def skin(p):
    r, g, b, a = p
    return a and r > g > b and r - b > 50
places = {}
for k in range(9):
    im = Image.open(here / f"clip-1/{k}.png").convert("RGBA")
    dx = knob(im) - KX
    x0, y0 = LX + dx, LY
    # The clip's load cleared: in the box of the load it was made with (the 22 px bar's, its left at 37) and a px round it, all
    # but his skin (his fingers) and what is left of him behind the pot (left of the pot's own pixels, his robe).
    c0 = 37 + dx
    for y in range(y0 - 1, y0 + 13 + 1):
        for x in range(c0 - 1, c0 + 22 + 2):
            p = im.getpixel((x, y))
            if not p[3] or skin(p): continue
            ly = y - y0
            body = x < 40 + (0 if k < 5 else -1) and ly < 11   # his chest's edge, left of the pot
            if not body: im.putpixel((x, y), (0, 0, 0, 0))
    lead = {0: 1, 1: 1, 2: 1, 3: 1}.get(k, 0)   # (measured in the game against her hands' tray, both sides)
    im.alpha_composite(load, (x0, y0 - lead))
    im.save(out / f"{k}.png")
    places[k] = dx
print(places)
