"""Los Lobos' bartender behind his bar, two looks composed over the game's picture: tender-looks.png (12AT, 12AU)."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "tools")]
import playtest as pt, walk
from build_atrium import washed
from playtest import exact_x, wait
from PIL import Image, ImageDraw, ImageFont
S = "window.__ship"; OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 18); P = R / "assets/source/people/lobos-raw/tries"; W = 0.20
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=terrace&cards=all", start=None); b.teleport(exact_x(208.7), pt.D12); wait(1.2); b.hold("right", 0.05); wait(0.8)
    bg = walk.snap(b).convert("RGBA"); v = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]"); print(b.state()["x"] / 48 - 10)
finally: b.close()
RX, TOP = round(exact_x(208) - v[0]), round(288 - v[1])          # (the room's picture: 288 x 128, its foot the floor)
def scene(who, at=66, up=10):
    im = bg.copy(); p = washed(Image.open(P / f"{who}-south.png").convert("RGBA"), W); bar = im.crop((RX + 36, TOP + 86, RX + 106, TOP + 128))
    im.alpha_composite(p, (RX + at - 32, TOP + 128 + 1 - 62 - up)); im.paste(bar, (RX + 36, TOP + 86)); return im.convert("RGB")
cut = lambda im: im.crop((RX - 24, TOP - 6, RX + 176, TOP + 140)).resize((200 * 5, 146 * 5), 0)
if __name__ == "__main__":
    L = (("A", "12AT"), ("B", "12AU")); o = Image.new("RGB", (2 * 1010 - 10, 730 + 28 + 400), "white"); d = ImageDraw.Draw(o)
    for i, (n, t) in enumerate(L):
        d.text((i * 1010 + 6, 4), t, "black", F); o.paste(cut(scene(n)), (i * 1010, 28))
        for k, f in enumerate(("south", "south-east", "east")):
            q = Image.open(P / f"{n}-{f}.png").convert("RGBA"); q = q.crop((8, 0, 56, 64)).resize((48 * 6, 64 * 6), 0); o.paste(q, (i * 1010 + k * 310 + 20, 766), q)
    o.save(OUT / "tender-looks.png")
