"""The deliveries' doors opening a little as the hand takes the load in (the user, 2026-11-30: "Yes, the rest of the door
deliveries should use the new door openings ... show me the gif"): each of the three in the running game, the load taken
from its table, E at its door, a frame every tenth of a second round the door from the renderer's snapshot, into one GIF
(and a sheet to read it whole)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
import playtest as pt
import walk
from playtest import floor_y
from PIL import Image, ImageDraw

OUT = Path(__file__).parent / "gifs"
S, W = walk.S, walk.W
RUNS = [("src_vase", "dlv_vase", 8, "hall8"), ("src_tea", "dlv_tea", 10, "hall10"), ("src_pillows", "dlv_pillows", 9, "hall10")]
frames, labels = [], []
b = pt.Browser(stepped=True)
try:
    for src, dlv, deck, at in RUNS:
        b.open(f"?reset&play&at={at}", start=None)
        b.wait(0.6)
        fy = floor_y(deck)
        x = b.eval(f"{W}.things.find(t => t.id === '{src}').x")
        b.teleport(x - 14, fy)
        b.wait(0.4)
        b.tap("e")
        b.wait(0.6)
        door = b.eval(f"{W}.things.find(t => t.id === '{dlv}').x")
        b.teleport(door + 6, fy)
        b.wait(0.6)
        b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({door}, {fy - 60}); }})()")
        b.advance(0.1)

        def grab(tag):
            img = walk.snap(b)
            sx, sy = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
            cx, cy = round(door - sx), round(fy - sy)
            frames.append(img.crop((cx - 80, cy - 110, cx + 80, cy + 8)))
            labels.append(tag)

        for _ in range(4):
            grab(dlv)
            b.advance(0.1)
        b.tap("e")
        for _ in range(42):
            grab(dlv)
            b.advance(0.1)
finally:
    b.close()
z = 3
seq = [f.resize((f.width * z, f.height * z), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for f in frames]
seq[0].save(OUT / "deliveries.gif", save_all=True, append_images=seq[1:], duration=100, loop=0)
w, h = frames[0].size
cols = 8
sheet = Image.new("RGB", (cols * w, ((len(frames) + cols - 1) // cols) * (h + 12)), (255, 255, 255))
d = ImageDraw.Draw(sheet)
for i, (f, t) in enumerate(zip(frames, labels)):
    x, y = (i % cols) * w, (i // cols) * (h + 12)
    sheet.paste(f, (x, y + 12))
    d.text((x + 2, y), f"{i} {t}", fill=(200, 0, 0))
sheet.save(OUT / "deliveries-sheet.png")
print(OUT / "deliveries.gif", len(frames))
