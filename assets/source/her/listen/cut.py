"""Her listen at the choir's door (deck 8, 39.3 m; the user, 2026-12-09) -> clip/0..3.png, on her sheet's colours.

The held pose is the user's: `poses2/4-noglass-by-hand.png` (the user's Paint touch on pose 4 of four end poses, job
ae3e6314, its glass taken out by an edit, job f9f68fb2; magenta empty; never written by a tool). The way into it is
PixMiniMax try F (job 77eed72f, 1 generation): her stand `stand-84.png` to that pose, pinned; its frames 1 to 4 are her
stand (and 4 shuffles her feet), so the clip is its frames 5, 6, 7 and then the user's pose itself (try F's own last
frame was within 35 px of it)."""
import sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools"))
from palettize import palettize, blouse_grey, hex_rgb
REMAP = {hex_rgb(a): hex_rgb(b) for a, b in {"3e3546": "45293f", "966c6c": "f68181"}.items()}

def theirs():
    im = Image.open(HERE / "poses2/4-noglass-by-hand.png").convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][:3] == (255, 0, 255): px[x, y] = (0, 0, 0, 0)
    return im

frames = [Image.open(HERE / f"try-f/{i}.png").convert("RGBA") for i in (5, 6, 7)] + [theirs()]
(HERE / "clip").mkdir(exist_ok=True)
for k, im in enumerate(frames):
    out = blouse_grey(palettize(im, REMAP))
    out.save(HERE / f"clip/{k}.png")
    print(k, out.getbbox())
