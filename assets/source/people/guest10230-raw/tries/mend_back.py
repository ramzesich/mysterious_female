"""back-l (his look back facing left): frame 10's far hand at his back drawn black (a doubled outline), frame 11 a black
block beside his near hand. Writes tries/back-l-fix/ (the raw kept): frame 10's back edge (x 23-25, y 45-54) is frame
9's one px aft, which has the hand in skin; frame 11's front (x 31-42, y 44-56) is frame 12's one px forward."""
import shutil
from pathlib import Path
from PIL import Image
here = Path(__file__).parent
src, dst = here / "back-l", here / "back-l-fix"
dst.mkdir(exist_ok=True)
for f in sorted(src.glob("*.png")):
    shutil.copy(f, dst / f.name)
def fr(k): return Image.open(src / f"frame_{k:03d}.png").convert("RGBA")
f9, f10, f11, f12 = fr(9), fr(10), fr(11), fr(12)
for y in range(45, 55):
    for x in range(23, 26):
        f10.putpixel((x, y), f9.getpixel((x - 1, y)))
for y in range(44, 57):
    for x in range(31, 43):
        f11.putpixel((x, y), f12.getpixel((x - 1, y)))
f10.save(dst / "frame_010.png"); f11.save(dst / "frame_011.png")
