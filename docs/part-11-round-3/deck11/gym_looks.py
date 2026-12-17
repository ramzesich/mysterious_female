"""Three looks for the gym with the man and his barbell in it (11EK), flat roughs by rule, the pieces the game's own, nothing generated: gym-looks.png."""
from gym_ideas import *
E = Image.open(H / "gym-empty.png").convert("RGB"); X0 = 4368; W0, W1 = 54, 1002      # the room between its two posts, px of the picture
E.paste(bare.crop((31, 0, 250, 139)), (5117 - 4368 + 31, 0))                      # the view without the old trainer
PLAIN = (222, 230, 232); CX = 5300 - X0                                              # the man's middle
panes = [(x, x + 61) for x in (110, 175, 239, 304, 368, 433, 498, 562, 627, 692, 756, 821, 885)]
def at(im, fig, x, up=0): im.paste(fig, (x - X0 - fig.width // 2, FL - up - fig.height), fig)
def person(f): return man(f)
def things(d, w):
    for k, x in (("treadmill-lt", 4531), ("treadmill-lt", 4637), ("treadmill-lt", 4742), ("exercise-bike-lt", 4838), ("exercise-bike-lt", 4925), ("cross-trainer-lt", 5021), ("rowing-machine-lt", 5126), ("dumbbell-rack-lt", 5214)): at(w, piece(k), x)
    at(w, piece("yoga-rack"), 5076)
    w.paste(E.crop((X0 - X0 + 270, 76, 302, 137)), (270, 76), mask(E.crop((270, 76, 302, 137)), (270, 76)))
    w.paste(E.crop((67, 46, 98, FL)), (67, 46), mask(E.crop((67, 46, 98, FL)), (67, 46), True))
    q = trunk(); w.paste(q, (CX - q.width // 2, FL - q.getbbox()[3]), q); dd = ImageDraw.Draw(w); arms(dd, CX, 96, 66); bar(dd, CX, 66)
    for im, x in ((purple, 4832), (blue, 5131)): at(w, im, x)
    put(w, she("run", 2), CX - 70)
def mask(c, at_, door=False):
    """The runner and the door by what is not the wall's, the window's or the sky's colour."""
    m = Image.new("L", c.size)
    for x in range(c.width):
        for y in range(c.height):
            p = c.getpixel((x, y))
            if door: v = y >= 20 and 1 <= x < 30 or (12 <= x <= 19 and 11 <= y <= 14)
            else: r = (184 + 0, 0, 0); v = not (p[2] > 150 and p[0] > 100 and p[1] > 150 and p[2] >= p[0]) or min(p) > 244
            m.putpixel((x, y), 255 if v else 0)
    return m
import json as _j
T2 = _j.load(open(A / "things.json", encoding="utf8")); T2 = T2.get("frames", T2); tp = Image.open(A / "things.png").convert("RGBA")
def ball(k): f = T2[k]; f = f.get("frame", f); return tp.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))
purple, blue = ball("gym-ball-purple-01"), ball("gym-ball-blue-12")
def view(w, x0, x1, y0, y1):
    """The live view as today's panes show it (rows 40 to 88 of the picture), carried on up as sky and down as sea."""
    for x in range(x0, x1):
        p = next((q for q in panes if q[0] <= x < q[1]), None); sx = x if p else min((q[i] - i for q in panes for i in (0, 1)), key=lambda v: abs(v - x))
        sx = min(max(sx, 112), 940)
        while E.getpixel((sx, 70))[0] > 215: sx += 5
        for y in range(y0, y1):
            if y < 44: c = E.getpixel((sx + 0, 44))
            elif y <= 85: c = E.getpixel((sx, y))
            else: k = (y - 85) / 50; c = tuple(round(a * (1 - k) + b * k) for a, b in zip((142, 198, 232), (92, 150, 200))); c = (190, 222, 240) if (x * 7 + y * 13) % 61 < 5 and y % 6 == 0 else c
            w.putpixel((x, y), c)
def shade(w, o):
    for x in range(W0, W1):
        for y in range(12, FL):
            k = min(1, E.getpixel((104, y))[0] / PLAIN[0]) if y < 36 else 1; o.putpixel((x, y), tuple(round(c * k) for c in w.getpixel((x, y))))
def frame(d, x0, y0, x1, y1, c=(246, 244, 238), s=(176, 178, 180)): d.rectangle((x0 - 4, y0 - 4, x1 + 3, y1 + 3), fill=c); d.line((x0 - 4, y1 + 4, x1 + 3, y1 + 4), fill=s)
def clock(d, x, y): d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(46, 34, 47)); d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(250, 246, 236)); d.line((x, y, x, y - 5), fill=(46, 34, 47)); d.line((x, y, x + 4, y + 2), fill=(200, 60, 60))
def glass(d, w):
    d.rectangle((W0, 0, W1, FL), fill=(232, 222, 204))
    for k in range(6):
        x = 112 + k * 136 + (0 if k < 6 else 0); x1 = x + 124
        frame(d, x, 26, x1, 128); view(w, x, x1, 26, 128); d.rectangle((x + 60, 26, x + 62, 128), fill=(246, 244, 238)); d.rectangle((x, 98, x1, 100), fill=(200, 160, 116))
    d.rectangle((W0, 133, W1, FL), fill=(150, 122, 100)); clock(d, 82, 40)
def stripes(d, w):
    d.rectangle((W0, 0, W1, FL), fill=(240, 234, 220)); frame(d, panes[0][0], 40, panes[-1][1], 88)
    for a, b in panes: view(w, a, b, 40, 88)
    d.rectangle((W0, 98, W1, FL), fill=(44, 92, 122)); [d.rectangle((W0, 94 + y, W1, 94 + y + 3), fill=c) for y, c in ((0, (236, 110, 70)), (4, (246, 178, 84)), (8, (250, 232, 196)))]; clock(d, 82, 36)
def wood(d, w):
    d.rectangle((W0, 0, W1, FL), fill=(236, 222, 200)); d.rectangle((W0, 94, W1, FL), fill=(206, 164, 118)); [d.line((x, 96, x, FL), fill=(190, 146, 102)) for x in range(W0, W1, 12)]; d.rectangle((W0, 92, W1, 94), fill=(150, 108, 74))
    for k in range(5):
        x = 112 + k * 136; frame(d, x, 32, x + 124, 86); view(w, x, x + 124, 32, 86); d.rectangle((x + 60, 32, x + 62, 86), fill=(246, 244, 238))
    x, x1 = 808, 984; d.rectangle((x - 3, 25, x1 + 3, 134), fill=(150, 108, 74)); d.rectangle((x, 28, x1, 131), fill=(184, 208, 214)); d.rectangle((x, 118, x1, 131), fill=(150, 168, 176))
    for q in range(x + 10, x1 - 30, 46): d.line((q, 116, q + 30, 30), fill=(208, 226, 230), width=5); d.line((q + 9, 116, q + 39, 30), fill=(208, 226, 230), width=1)
    [d.line((q, 28, q, 131), fill=(140, 160, 168)) for q in (x + 58, x + 117)]
rows = []
for f, t in ((glass, "11EN: windows from the floor to the ceiling, as the real ship's gym has"), (stripes, "11EO: the windows as now; navy below them, with the sun's stripes"), (wood, "11EP: honey wood as the aerobics next door, and a mirrored wall behind the weights")):
    w = Image.new("RGB", E.size); f(ImageDraw.Draw(w), w); o = E.copy(); shade(w, o); things(None, o)
    rows.append((t, o.crop((40, 8, 1012, 150)).resize((1944, 284), 0)))
out = Image.new("RGB", (1944, 330 * 3), "white"); d = ImageDraw.Draw(out)
for k, (t, i) in enumerate(rows): d.text((6, k * 330 + 8), t, fill="black", font=F); out.paste(i, (0, k * 330 + 40))
out.save(H / "gym-looks.png")
