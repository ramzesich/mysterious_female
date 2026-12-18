"""The Sushi Bar and Teppanyaki as they stand (174 to 194 m), each joined in one picture at the game's px: asian-now.png (twice the size, labelled), asian-now-1x.png."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "tools"))
import playtest as pt, walk
from playtest import exact_x, wait
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; b = pt.Browser(stepped=True); F = ImageFont.truetype("arialbd.ttf", 20)
try:
    b.open("?reset&play&at=sushi&did=bb1,bb5&regions=1,2,3,4,5,6,7,8&cards=all", start=None); wait(0.5)
    parts = []
    for m in (175.0, 180.0, 184.0, 188.0, 193.0):
        b.teleport(exact_x(m), pt.D12); wait(0.5)
        b.eval(f"{S}.player.setAlpha(0)"); wait(0.05)
        im = walk.snap(b).convert("RGB"); v = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]"); parts.append((round(v[0]), im)); print(m, v)
    x0, x1 = round(exact_x(172.6)), round(exact_x(195.2)); y = round(pt.D12 - v[1]); o = Image.new("RGB", (x1 - x0, 176))
    for vx, im in parts: o.paste(im.crop((0, y - 150, im.width, y + 26)), (vx - x0, 0))
    o.save(Path(__file__).with_name("asian-now-1x.png")); cut = round(exact_x(182)) - x0
    rows = [("SUSHI BAR, now (174 to 182 m)", o.crop((0, 0, cut + 40, 176))), ("TEPPANYAKI, now (182 to 194 m)", o.crop((cut - 40, 0, o.width, 176)))]
    w = max(r.width for _, r in rows) * 2; s = Image.new("RGB", (w, 2 * 384), "white"); d = ImageDraw.Draw(s)
    for i, (t, r) in enumerate(rows): d.text((6, i * 384 + 3), t, "black", F); s.paste(r.resize((r.width * 2, 352), 0), (0, i * 384 + 28))
    s.save(Path(__file__).with_name("asian-now.png")); print(o.size, b.errors[:3])
finally: b.close()
