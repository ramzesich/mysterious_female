"""The spa's reception as built (11DX with the old painting, 11EA), the sauna, Teppanyaki's bamboo on deck 12: spa-built.png; laid over the approved mock-up;
the tangerine in the bowl taken with real keys."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageChops, ImageDraw, ImageFont  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
S = "window.__ship"; Y = pt.floor_y(11); pics = []
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=spa&did=bb1,bb2,bb3,bb4,bb5,horn,wedding,cake_done,party_chapel&cards=all", start=None); b.wait(0.5)
    snap = lambda: walk.snap(b).convert("RGB")
    b.teleport(pt.exact_x(34.42), Y); b.tap("right", 0.05); b.wait(1.6); pics.append(("the reception", snap()))
    print(b.eval(f"{S}.worldLayer.list.filter(o => o.visible && o.frame && o.x > 2060 && o.x < 2400 && Math.abs(o.y - {Y}) < 130).map(o => [o.texture.key, o.frame.name, o.x, o.y, o.displayWidth, o.displayHeight, o.depth].join(' ')).join('\\n')"))
    n = b.eval(f"{S}.save.collected.length"); b.teleport(pt.exact_x(35.3) - 30, Y); b.hold("right", 0.05); b.tap("space", 0.3); b.wait(0.2); b.hold("right", 0.4); b.wait(0.6)
    print("taken", n, b.eval(f"{S}.save.collected.slice(-2)"))
    b.teleport(pt.exact_x(39.2), Y); b.tap("left", 0.05); b.wait(1.6); pics.append(("its aft end", snap()))
    b.teleport(pt.exact_x(49.2), Y); b.tap("right", 0.05); b.wait(1.6); pics.append(("the sauna", snap()))
    b.teleport(pt.exact_x(191.6), pt.floor_y(12)); b.tap("right", 0.05); b.wait(1.6); pics.append(("deck 12, Teppanyaki", snap()))
    print("errors", b.eval("window.__errors || []"))
finally:
    b.close()
F = ImageFont.truetype("arialbd.ttf", 20); o = Image.new("RGB", (960 * 2 + 6, 2 * 470 + 6))
for k, (t, p) in enumerate(pics):
    p = p.resize((960, 540), 0).crop((0, 60, 960, 530)); d = ImageDraw.Draw(p); d.rectangle((0, 0, d.textlength(t, font=F) + 16, 30), fill="white"); d.text((8, 3), t, fill="black", font=F); o.paste(p, (k % 2 * 966, k // 2 * 476))
o.save(HERE / "spa-built.png")
m = Image.open(HERE / "spa-mock-2.png").crop((0, 2 * 420 + 40, 1020, 3 * 420 - 6)).resize((340, 125), 0); q = pics[0][1].crop((140, 40, 480, 178))
m = Image.open(HERE / "spa-mock-2.png").crop((0, 840, 1020, 840 + 414)).resize((340, 138), 0); df = ImageChops.difference(m, q).convert("L").point(lambda v: 255 if v > 12 else 0); df.paste(0, (0, 0, 160, 14)); print("differs from the approved", df.getbbox(), sum(v > 0 for v in df.tobytes()))
