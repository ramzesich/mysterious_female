"""Three ideas for the gym's man as an obstacle, roughed over the gym's bare aft end with figures the game has (stand-ins, nothing generated): gym-ideas.png."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
H = Path(__file__).resolve().parent; R = H.parents[2]; FL = 140; A = R / "assets/sprites"
bare = Image.open(H / "gym-bare.png").convert("RGB"); F = ImageFont.truetype("arialbd.ttf", 22); G = ImageFont.truetype("arialbd.ttf", 17)
P = json.load(open(A / "people.json", encoding="utf8")); C, N = P["cell"], P["cols"] * P["rows"]; T = P["people"]["lifter"]
h = json.load(open(A / "her.json", encoding="utf8"))["anims"]; her = Image.open(A / "her.png").convert("RGBA"); n = her.width // 84
J = json.load(open(R / "assets/ship/ship.json", encoding="utf8")); J = J.get("frames", J); atlas = Image.open(R / "assets/ship/ship.png").convert("RGBA")
SK, SD, OUT, IRON, LIT = (222, 150, 106), (158, 84, 58), (46, 34, 47), (62, 53, 70), (127, 112, 138)
def man(f):
    s, f = divmod(f, N); c, r = f % P["cols"], f // P["cols"]; return Image.open(A / f"people-{s}.png").convert("RGBA").crop((c * C, r * C, c * C + C, r * C + C))
def she(k, i=0):
    f = h[k][i]; return her.crop((f % n * 84, f // n * 84, f % n * 84 + 84, f // n * 84 + 84))
def piece(k):
    f = J[k]; f = f.get("frame", f); return atlas.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))
def put(im, fig, x, up=0, flip=False):
    fig = ImageOps.mirror(fig) if flip else fig; im.paste(fig, (x - fig.width // 2, FL - up - fig.getbbox()[3]), fig)
def bar(d, x, y, w=43):
    d.rectangle((x - w - 4, y - 1, x + w + 4, y + 1), fill=LIT, outline=OUT)
    for s in (-1, 1):
        for k, (o, r) in enumerate(((w - 6, 12), (w - 1, 12), (w + 4, 8))): d.rectangle((x + s * o - 2, y - r, x + s * o + 2, y + r), fill=IRON, outline=OUT)
def arms(d, x, y0, y1):
    for s in (-1, 1): d.line((x + s * 14, y0, x + s * 17, y1), fill=OUT, width=9); d.line((x + s * 14, y0, x + s * 17, y1), fill=SK, width=6); d.rectangle((x + s * 17 - 4, y1 - 3, x + s * 17 + 4, y1 + 3), fill=SD)
def trunk():
    """His front picture with the hanging arms and dumbbells off (a rough's cut by columns)."""
    m = man(T["front"]); w = m.width // 2; b = m.getbbox(); y = b[1]
    for yy in range(y + 12, y + 48):
        for xx in range(m.width):
            if abs(xx - w) > 13: m.putpixel((xx, yy), (0, 0, 0, 0))
    return m
def view(t):
    return bare.copy()
def done(im, t):
    im = im.crop((70, 14, 262, 150)).resize((576, 408), 0); d = ImageDraw.Draw(im); w = d.textlength(t, font=G); d.rectangle((0, 408 - 26, w + 14, 408), fill="white"); d.text((7, 408 - 23), t, fill="black", font=G); return im
rows = []
X = 166
# 11EK
a = []; im = bare.copy(); d = ImageDraw.Draw(im); put(im, trunk(), X); arms(d, X, 96, 66); bar(d, X, 66); put(im, she("run", 2), 140); a.append(done(im, "up: she runs under it"))
im = bare.copy(); d = ImageDraw.Draw(im); put(im, trunk(), X); arms(d, X, 97, 116); bar(d, X, 127); put(im, she("run", 2), 88); a.append(done(im, "down: it stands in her way (wait, or hop)"))
im = bare.copy(); d = ImageDraw.Draw(im); put(im, trunk(), X); arms(d, X, 96, 64); bar(d, X, 64); put(im, she("climb", 0), X - 32, 15); a.append(done(im, "run into it: up she goes with it, then down"))
rows.append(("11EK  The barbell: he lifts it over his head and sets it down again, all across her way", a))
# 11EL
a = []; K = T["anims"]["curl"]
def bell(im, x, y): d = ImageDraw.Draw(im); d.ellipse((x - 6, y - 2, x + 6, y + 10), fill=IRON, outline=OUT); d.arc((x - 4, y - 8, x + 4, y + 2), 170, 370, fill=OUT, width=2)
im = bare.copy(); put(im, man(K[0]), 184, flip=True); bell(im, 196, 112); put(im, she("run", 2), 128); a.append(done(im, "back between his knees: she may pass"))
im = bare.copy(); d = ImageDraw.Draw(im); put(im, man(T["stand"]), 184, flip=True); d.line((180, 96, 152, 92), fill=OUT, width=8); d.line((180, 96, 152, 92), fill=SK, width=5); bell(im, 146, 92); put(im, she("crawl", 1), 108); a.append(done(im, "up and forward: wait, or crawl under"))
im = bare.copy(); d = ImageDraw.Draw(im); put(im, man(T["stand"]), 184, flip=True); d.line((180, 98, 152, 104), fill=OUT, width=8); d.line((180, 98, 152, 104), fill=SK, width=5); bell(im, 146, 104); put(im, she("hit", 0), 120); a.append(done(im, "run into it: it bowls her back"))
rows.append(("11EL  The kettlebell: he swings it to and fro, a pendulum across her way", a))
# 11EM
a = []
def dumb(im, x, y): d = ImageDraw.Draw(im); d.rectangle((x - 7, y - 1, x + 7, y + 1), fill=LIT); [d.rectangle((x + s - 3, y - 5, x + s + 3, y + 5), fill=IRON, outline=OUT) for s in (-8, 8)]
im = bare.copy(); put(im, piece("dumbbell-rack"), 226); put(im, man(K[4]), 180, flip=True); put(im, she("run", 2), 110); a.append(done(im, "he lifts: the tell"))
im = bare.copy(); d = ImageDraw.Draw(im); put(im, piece("dumbbell-rack"), 226, 3); put(im, man(K[1]), 180, flip=True); dumb(im, 168, 134); dumb(im, 192, 134)
for r in (20, 38, 58): d.arc((180 - r, 134 - r // 4, 180 + r, 134 + r // 4), 150, 390, fill=(255, 255, 255), width=2)
put(im, she("rise", 0), 112, 24); a.append(done(im, "he drops them, the floor jolts: be in the air"))
im = bare.copy(); d = ImageDraw.Draw(im); put(im, piece("dumbbell-rack"), 226, 3); put(im, man(K[1]), 180, flip=True); dumb(im, 168, 134); dumb(im, 192, 134)
put(im, she("dazed-sit-plain", 2), 112, 12); a.append(done(im, "feet on the floor: it throws her onto her bottom"))
rows.append(("11EM  The drop: every time he lets his dumbbells go, the floor jolts round him", a))
o = Image.new("RGB", (576 * 3 + 16, 450 * 3), "white"); d = ImageDraw.Draw(o)
for k, (t, a) in enumerate(rows):
    d.text((6, k * 450 + 7), t, fill="black", font=F); [o.paste(i, (j * 584, k * 450 + 36)) for j, i in enumerate(a)]
o.save(H / "gym-ideas.png")
