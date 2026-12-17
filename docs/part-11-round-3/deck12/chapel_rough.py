"""The ceremony laid out in the real chapel with the game's own pictures, before any new art: chapel-rough.png (12V)."""
import json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; R = HERE.parents[2]; S = R / "assets/sprites"; F = ImageFont.truetype("arialbd.ttf", 22); f2 = ImageFont.truetype("arialbd.ttf", 20)
room = Image.open(R / "assets/ship/chapel-room.png").convert("RGBA"); FL = 128
m = json.loads((S / "people.json").read_text(encoding="utf8")); SH = [Image.open(S / s).convert("RGBA") for s in m["sheets"]]; P = m["people"]
def fr(n):
    y = n // m["cols"] * 80
    for s in SH:
        if y < s.height: return s.crop((n % m["cols"] * 80, y, n % m["cols"] * 80 + 80, y + 80))
        y -= s.height
h = json.loads((S / "her.json").read_text(encoding="utf8")); HER = Image.open(S / "her.png").convert("RGBA"); c = h["cell"]
def her(n): return HER.crop((n % h["cols"] * c, n // h["cols"] * c, n % h["cols"] * c + c, n // h["cols"] * c + c))
cake = Image.open(R / "assets/source/things/wedding-cake.png").convert("RGBA"); tray = Image.open(R / "assets/ship/tray-cake.png").convert("RGBA")
bride = fr(P["wed_bride"]["stand"]); bq = bride.crop((44, 41, 56, 56))
def put(im, pic, x, foot, flip=False): pic = pic.transpose(0) if flip else pic; im.alpha_composite(pic, (round(x - pic.width / 2), round(foot - pic.height)))
def who(im, n, x, d=1, f=None): put(im, fr(f if f is not None else P[n]["stand"]), x, FL, d < 0)
def base():
    im = room.copy(); put(im, tray, 288, 102); put(im, cake, 288, 97); return im
def guests(im):
    who(im, "wed_guest_a", 92); who(im, "wed_guest_d", 118); who(im, "wed_guest_c", 146); who(im, "wed_guest_b", 246, -1); who(im, "planner", 268, -1)
def hf(name): q = h["anims"].get(name) or [h["frames"][name]]; return q[0] if isinstance(q, list) else q
im = []
a = base(); guests(a); who(a, "wed_groom", 192); who(a, "wed_bride", 214, -1); put(a, her(0), 59, FL + 1); im.append(("1  The kiss: hearts, and everyone claps", a))
b = base(); guests(b); who(b, "wed_groom", 186); who(b, "wed_bride", 212, 1); put(b, her(0), 74, FL + 1); d = ImageDraw.Draw(b)
pts = [(206, 62), (146, 58), (118, 58), (84, 58)]; tops = [22, 30, 30]
for (x0, y0), (x1, y1), t in zip(pts, pts[1:], tops):
    for i in range(25):
        k = i / 24; x = x0 + (x1 - x0) * k; y = y0 + (y1 - y0) * k - 4 * ((y0 + y1) / 2 - t) * k * (1 - k)
        if i % 2 == 0: d.rectangle((x, y, x + 1, y + 1), fill=(200, 30, 90, 255))
for x, y in ((178, 30), (132, 36), (101, 36)): b.alpha_composite(bq, (x - 6, y - 7))
im.append(("2  The bride throws it over her shoulder; the guests bat it on", b))
e = base(); guests(e); who(e, "wed_groom", 192); who(e, "wed_bride", 214, -1); put(e, her(h["frames"]["apex"] if "apex" in h["frames"] else 0), 101, FL - 22); e.alpha_composite(bq, (97, 30)); im.append(("3  She jumps and catches it", e))
W, H = 312 * 3, 130 * 3; o = Image.new("RGB", (W * 2 + 8, 2 * (H + 34)), "white"); d = ImageDraw.Draw(o)
for k, (t, i) in enumerate(im): x, y = k % 2 * (W + 8), k // 2 * (H + 34); d.text((x + 4, y + 5), "12V  " + t, fill="black", font=f2); o.paste(i.crop((0, 12, 312, 142)).resize((W, H), 0).convert("RGB"), (x, y + 32))
o.save(HERE / "chapel-rough.png"); print(o.size, list(h["frames"])[:14])
