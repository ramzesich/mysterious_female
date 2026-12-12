"""His take facing left (the user, 2026-12-12: she hands it over from the side she stands, "make her pass the tea from the
right" or the left): as lay_load.py, mirrored. The game's own tray and pot (load.png as drawn: she faces aft, so its spout is
toward him) laid over each frame where the clip has them (the lid's knob per frame), the clip's copy cleared round it.
clip-l-1/ to clip-l-1-load/; frames 0 to 3 1 px higher (where her hands hold it, measured in the running game)."""
from pathlib import Path
from PIL import Image
here = Path(__file__).parent
load = Image.open(here / "load.png").convert("RGBA")
LX, LY = 32 - 16 - 14, 18
out = here / "clip-l-1-load"; out.mkdir(exist_ok=True)
def knob(im):
    for y in range(64):
        for x in range(0, 24):
            p = im.getpixel((x, y))
            if p[3] and sum(p[:3]) < 150: return x
KX = knob(Image.open(here / "start-l.png").convert("RGBA"))
def skin(p):
    r, g, b, a = p
    return a and r > g > b and r - b > 50
places = {}
for k in range(9):
    im = Image.open(here / f"clip-l-1/{k}.png").convert("RGBA")
    # (Where her hands hold it until his grip, frame 4: the generator moved it toward him from frame 2; then half way,
    # then where the clip has it.)
    dx = {0: 0, 1: 0, 2: 0, 3: 0, 4: (knob(im) - KX) // 2}.get(k, knob(im) - KX)
    cx = 5 + knob(im) - KX
    x0, y0 = LX + dx, LY
    # (The clip's copy cleared where the clip drew it, to the tray's last row: the row under it is his hands' outline.)
    for y in range(y0 - 1, y0 + load.height):
        for x in range(min(5 + dx, cx) - 2, max(5 + dx, cx) + 22 + 1):     # (the box of the 22 px bar it was made with)
            p = im.getpixel((x, y))
            if not p[3] or skin(p): continue
            ly = y - y0
            body = x > 23 - (0 if k < 5 else -1) and ly < 11   # his chest's edge, right of the pot
            if not body: im.putpixel((x, y), (0, 0, 0, 0))
    lead = {0: 1, 1: 1, 2: 1, 3: 1}.get(k, 0)   # (measured in the game against her hands' tray, both sides)
    im.alpha_composite(load, (x0, y0 - lead))
    im.save(out / f"{k}.png")
    places[k] = dx
print("knob at start", KX, places)
