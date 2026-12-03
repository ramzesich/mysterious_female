"""Row 86: his walk home, awake and yawning (`clips/raw/home-<n>/`, PixMiniMax from his wake's frame 8, a loop of two
steps), walking across the corridor's own picture as a stand-in for his cabin's floor (the cabin is still to draw):
moved by its planted foot (about 3.5 px a frame), 10 frames a second, 2 px lower than his frames.
    python docs/part-11-round-3/deck6/r86_home.py  ->  r86-home-<n>.gif (2x)"""
import sys
import importlib.util
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import walk  # noqa: E402

spec = importlib.util.spec_from_file_location("r", HERE / "r86_rough.py"); r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
RAW = ROOT / "assets/source/people/sleepwalker-raw/clips/raw"
base = Image.open(walk.OUT / "r86-strip.png").convert("RGB")
x0 = walk.x_of(50)
a = walk.x_of(59.3) - x0 - 240
crop = base.crop((a, 0, a + 480, base.height)).convert("RGBA")
for n in (1, 2):
    fs = [Image.open(RAW / f"home-{n}" / f"{i}.png").convert("RGBA") for i in range(8)]
    seq, x = [], 60
    for k in range(64):
        im = crop.copy(); im.alpha_composite(fs[k % 8], (round(x) - 48, r.FLOOR - 81)); seq.append(im); x += 3.5
    big = [im.convert("RGB").resize((960, im.height * 2), Image.NEAREST) for im in seq]
    big[0].save(HERE / f"r86-home-{n}.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
print("ok")
