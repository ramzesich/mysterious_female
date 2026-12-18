"""Le Bistro and Los Lobos as they stand (202 to 214 m): the two joined in one picture. restaurants-now.png"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, wait
from PIL import Image
S = "window.__ship"; b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=terrace&did=bb1,bb5&regions=1,2,3,4,5,6,7&cards=all", start=None); wait(0.5)
    parts = []
    for m in (204.6, 210.4):
        b.teleport(exact_x(m), pt.D12); wait(1.2); im = walk.snap(b).convert("RGB"); v = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]"); parts.append((round(v[0]), im)); print(m, v)
    x0 = exact_x(201) ; x1 = exact_x(217.2); y = round(pt.D12 - v[1]); o = Image.new("RGB", (int(x1 - x0), 176))
    for vx, im in parts: o.paste(im.crop((0, y - 150, im.width, y + 26)), (int(vx - x0), 0))
    o.resize((o.width * 2, o.height * 2), 0).save(Path(__file__).with_name("restaurants-now.png")); print(o.size, b.errors[:3])
finally: b.close()
