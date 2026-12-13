"""Item 8 (P), SZ: her gag when a plane strikes her head, over the corridor between the cadets' doors at the game's px:
his plane glides in from aft-forward into her hair (she stands facing it), her own character's clip with the plane put in
by rule (assets/source/her-mishaps/plane-hair/held), 10 frames a second, the plane let go after frame 9 falling to the
floor, lying a second, gone. r8-hairgag.gif, r8-hairgag-strip.png.

    python docs/part-11-round-3/deck9/r8_hairgag.py"""
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
H = ROOT / "assets/source/her-mishaps/plane-hair"
bare = Image.open(OUT / "r8-doors.png").convert("RGBA")
info = json.loads((OUT / "r8-doors.json").read_text())
vx, vy = info["view"]
FLOOR = floor_y(9) - vy
clip = [Image.open(H / f"held/{i}.png").convert("RGBA") for i in range(12)]
ui = Image.open(ROOT / "assets/source/people/cadets-raw/plane-ui.png").convert("RGBA")
ui = ui.crop(ui.getbbox())
LOW = 78                                    # her feet's row in the clip's 96 px canvas
BX = round(X(47.0) - vx) - 48               # the clip's left: she at 47 m, facing aft (his door forward of her)
BY = FLOOR - LOW                            # her picture 1 px lower than her body's foot (PLAYER.sink): +1 - 1
nose = lambda: None
frames = []
# the plane coming at her head from the front (aft), nose first, gliding a little down
uin = ui.transpose(Image.FLIP_LEFT_RIGHT)
end = (BX + 47 - 0, BY + 20 - 4)            # where its nose sits in her hair in frame 0 (hold.py's HAIR), its top-left
for k in range(8, 0, -1):
    im = bare.copy()
    im.alpha_composite(clip[11], (BX, BY))  # her standing (the clip's last frame is her rest)
    im.alpha_composite(uin, (end[0] + 12 * k, end[1] - k))
    frames.append(im)
for i in range(10):
    im = bare.copy()
    im.alpha_composite(clip[i], (BX, BY))
    frames.append(im)
    if i in (2, 8):                         # a held beat: the look up, the look at it
        frames.append(im.copy())
# let go: from where frame 9 held it, falling to the floor, a second there, gone
a9 = np.array(clip[9])
sky = np.array(clip[10])
diff = (a9[..., 3] > 0) & ~(sky[..., 3] > 0)
ys, xs = np.nonzero(diff[:, 55:])
px, py = BX + 55 + int(xs.min()), BY + int(ys.min())
for k in range(1, 6):
    im = bare.copy()
    im.alpha_composite(clip[10 if k < 3 else 11], (BX, BY))
    y = py + (FLOOR - ui.height + 3 - py) * (k / 5) ** 1.5
    im.alpha_composite(uin, (px + k, round(y)))
    frames.append(im)
for _ in range(10):
    im = bare.copy()
    im.alpha_composite(clip[11], (BX, BY))
    im.alpha_composite(uin, (px + 5, FLOOR - ui.height + 3))
    frames.append(im)
for _ in range(5):
    im = bare.copy()
    im.alpha_composite(clip[11], (BX, BY))
    frames.append(im)
crop = (BX - 30, BY + 4, BX + 140, FLOOR + 6)
big = [f.crop(crop).resize(((crop[2] - crop[0]) * 3, (crop[3] - crop[1]) * 3), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for f in frames]
big[0].save(OUT / "r8-hairgag.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
keys = [0, 7, 10, 13, 15, 17, 20, 23, 30]
strip = Image.new("RGBA", (len(keys) * 90, crop[3] - crop[1]))
for j, k in enumerate(keys):
    strip.alpha_composite(frames[k].crop((BX + 10, crop[1], BX + 100, crop[3])), (j * 90, 0))
strip.resize((strip.width * 3, strip.height * 3), Image.NEAREST).save(OUT / "r8-hairgag-strip.png")
print(len(frames))
