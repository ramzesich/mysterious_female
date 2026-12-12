"""watch-l: frames 9 to 12 had a stray hook over the wrist (the other hand's finger tapping, drawn without its hand):
the box over the wrist (x 19-28, y 29-37) is laid back from frame 8. Writes tries/watch-l-fix/ (the raw kept)."""
import shutil
from pathlib import Path
from PIL import Image
here = Path(__file__).parent
src, dst = here / "watch-l", here / "watch-l-fix"
dst.mkdir(exist_ok=True)
for f in sorted(src.glob("*.png")):
    shutil.copy(f, dst / f.name)
f8 = Image.open(src / "frame_008.png").convert("RGBA")
box = (19, 29, 29, 38)
for k in range(9, 13):
    im = Image.open(src / f"frame_{k:03d}.png").convert("RGBA")
    im.paste(f8.crop(box), box[:2])
    im.save(dst / f"frame_{k:03d}.png")

# Frame 4: the sleeve's top edge drawn twice over the raised forearm (a white stub over the watch, the user: "Fix the
# watch here"). Its forearm is frame 5's one row lower: laid back from frame 5, moved down a row (x 17-26, y 33-41).
f4, f5 = Image.open(dst / "frame_004.png").convert("RGBA"), Image.open(dst / "frame_005.png").convert("RGBA")
for x in range(17, 27):
    for y in range(33, 42):
        f4.putpixel((x, y), f5.getpixel((x, y - 1)))
f4.save(dst / "frame_004.png")
