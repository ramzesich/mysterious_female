"""The steward's trolley without its laundry sack (deck 9, finding 4, 2026-12-13: a pile of pillows stands there instead, of its
own): out of every frame of his `tug` and `tugwalk` (`with-sack/` to `pair/`; then `apart.py`), and out of the world's trolley, mirrored so that its
handle is forward (`../../things/steward-trolley-bare.png`). The frames with it kept in `with-sack/`. And where the trolley
stands in each frame, px from where the world's is (printed: `STEWARD.tugAt`, `STEWARD.walkAt` in src/config.js), and the
start picture for his clip wheeling it away (`wheel-start.png`)."""
import shutil
from pathlib import Path
from PIL import Image, ImageOps
HERE = Path(__file__).resolve().parent
MAN, KEPT, THINGS = HERE.parent / "steward", HERE / "with-sack", HERE.parents[1] / "things"
# (Its grey-blue: on the palette, the world's; the clips' own.)
STEEL = ((155, 171, 178), (128, 139, 147))
def steel(q): return q[3] and any(max(abs(q[i] - c[i]) for i in range(3)) < 14 for c in STEEL)
def rail(im):
    """The top rail: the first row with a run of its grey-blue 26 px or more; the row, the run's two ends."""
    for y in range(12, 45):
        n = best = end = 0
        for x in range(im.width):
            n = n + 1 if steel(im.getpixel((x, y))) else 0
            if n > best: best, end = n, x
        if best >= 24: return y, end - best + 1, end
    raise SystemExit("no rail")
def bare(im):
    """Everything over the rail but the far post (its right end, dark)."""
    im = im.copy(); y0, x0, x1 = rail(im)
    for y in range(y0):
        for x in range(x0 - 4, im.width):
            q = im.getpixel((x, y))
            if x < x1 - 1 or (q[3] and min(q[:3]) > 100): im.putpixel((x, y), (0, 0, 0, 0))
    return im
def main():
    world = bare(ImageOps.mirror(Image.open(THINGS / "steward-trolley.png").convert("RGBA")))
    world = world.crop(world.getbbox())
    # (Its far post straight: nicks and a loose pixel along it, right by her face as she pushes.)
    for y in range(2, 49):
        for x, c in ((39, (49, 54, 56)), (40, (46, 34, 47)), (41, (98, 85, 101))): world.putpixel((x, y), c + (255,))
    world.putpixel((37, 5), (0, 0, 0, 0))
    world.save(THINGS / "steward-trolley-bare.png")
    wy, wx = 6, 8      # (its rail, read off the picture: broken by the box behind it); print("world", world.size, "rail", wy, wx, "up", world.height - wy)
    frames = {}
    for clip in ("tug", "tugwalk"):
        (KEPT / clip).mkdir(parents=True, exist_ok=True); (HERE / "pair" / clip).mkdir(parents=True, exist_ok=True); at = []
        for k in range(8):
            src = KEPT / clip / f"{k}.png"
            if not src.exists(): shutil.copy(HERE / "pair" / clip / f"{k}.png", src)
            im = Image.open(src).convert("RGBA"); y, x, x1 = rail(im)
            out = bare(im); out.save(HERE / "pair" / clip / f"{k}.png"); frames[clip, k] = out
            # (The world's stands with its middle 17 px ahead of his frame's middle, `STEWARD_TUG`.)
            at.append((x - (40 + 17 - world.width // 2 + wx) , (im.height - y) - (world.height - wy)))
        print(clip, at)
    start = Image.new("RGBA", (128, 128), (0, 0, 0, 0)); start.alpha_composite(frames["tug", 1], (20, 40)); start.save(HERE / "wheel-start.png")
    s = Image.new("RGB", (80 * 8, 160), (236, 226, 204))
    for (clip, k), im in frames.items(): s.paste(im, (k * 80, 80 * (clip == "tugwalk")), im)
    s.resize((s.width * 3, s.height * 3), Image.NEAREST).save(HERE / "unsacked.png")
if __name__ == "__main__": main()
