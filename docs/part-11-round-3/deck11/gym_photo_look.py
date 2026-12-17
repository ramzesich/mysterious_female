"""11EQ: the gym after the user's photo of the real one (wooden columns with white tops, mirrors in dark wood, the sand-coloured floor, a clock, silver weight machines), a flat rough: gym-photo-look.png."""
import random
import gym_looks as L
from gym_looks import *
WOOD, DARK, LITE = (150, 84, 50), (112, 58, 38), (184, 112, 68); MAH, MAHD, MAHL = (110, 56, 48), (84, 40, 38), (134, 74, 58); BRASS = (214, 176, 96)
def column(d, x):
    """15 px wide, round: light a little left of its middle, the grain down it, a white top."""
    tone = [DARK, DARK, WOOD, WOOD, LITE, LITE, (200, 130, 82), LITE, LITE, WOOD, WOOD, WOOD, DARK, DARK, (84, 42, 32)]
    for k, c in enumerate(tone): d.line((x - 7 + k, 20, x - 7 + k, FL), fill=c)
    r = random.Random(x)
    for k in range(9): q = x - 5 + r.randrange(10); y = r.randrange(24, 118); d.line((q, y, q, y + r.randrange(8, 24)), fill=DARK)
    for k in range(17): d.line((x - 8 + k, 12, x - 8 + k, 22), fill=(250, 248, 242) if 3 < k < 10 else (224, 222, 218) if k < 14 else (190, 188, 188))
    d.line((x - 8, 23, x + 8, 23), fill=(120, 100, 96))
def real(d, w):
    d.rectangle((W0, 0, W1, FL), fill=(232, 224, 210))
    for a, b in ((W0, 101), (800, W1)):
        d.rectangle((a, 0, b, FL), fill=MAH); [d.line((x, 0, x, FL), fill=MAHD) for x in range(a, b, 12)]; [d.line((x + 1, 0, x + 1, FL), fill=MAHL) for x in range(a, b, 12)]
    for k in range(5):
        x = 112 + k * 138; x1 = x + 122
        frame(d, x, 24, x1, 126); view(w, x, x1, 24, 126); d.rectangle((x + 60, 24, x + 62, 126), fill=(246, 244, 238))
    d.rectangle((101, 131, 800, FL), fill=MAH); d.line((101, 131, 800, 131), fill=MAHL)
    for k in range(6): column(d, 104 + k * 138)
    x, x1 = 818, 988; d.rectangle((x - 2, 24, x1 + 2, 130), fill=BRASS); d.rectangle((x, 26, x1, 128), fill=(176, 200, 208))
    for q in range(x + 8, x1 - 30, 52): d.line((q, 127, q + 34, 27), fill=(216, 232, 236), width=4)
    [d.line((q, 26, q, 128), fill=(140, 160, 168)) for q in (x + 57, x + 114)]; clock(d, 82, 40)
def stack():
    """A weight machine of the photo's: the silver stack's housing in its dark frame, the seat with its back rest, the lever."""
    m = Image.new("RGBA", (52, 60)); d = ImageDraw.Draw(m); K = (46, 40, 50)
    d.rounded_rectangle((0, 2, 21, 57), 5, fill=K); d.rounded_rectangle((3, 5, 18, 54), 3, fill=(168, 172, 178)); d.rectangle((4, 6, 6, 53), fill=(200, 204, 208)); d.rectangle((10, 16, 13, 50), fill=K); d.rectangle((8, 8, 15, 10), fill=(230, 190, 70)); d.rectangle((11, 36, 12, 37), fill=(240, 200, 80)); d.rectangle((2, 57, 20, 59), fill=(90, 88, 98))
    d.line((20, 54, 48, 54), fill=K, width=3); d.line((36, 40, 36, 56), fill=K, width=3); d.rectangle((26, 37, 43, 41), fill=K); d.line((26, 37, 43, 37), fill=(92, 84, 100)); d.line((42, 38, 47, 18), fill=K, width=5); d.line((22, 34, 30, 46), fill=(110, 106, 120), width=2); d.ellipse((27, 43, 34, 50), fill=K); d.rectangle((44, 55, 49, 59), fill=K)
    return m
w = Image.new("RGB", E.size); real(ImageDraw.Draw(w), w); o = E.copy(); shade(w, o)
real_piece = L.piece
def piece2(k): return stack() if k == "exercise-bike-lt" and piece2.n() == 2 else real_piece(k)
c = [0]
def n(): c[0] += 1; return c[0]
piece2.n = n; L.piece = piece2; things(None, o); L.piece = real_piece
r = random.Random(4); d = ImageDraw.Draw(o)
for x in range(W0 - 2, 1009):
    for y in range(FL, FL + 4): b = (186, 154, 108) if y > FL else (206, 176, 128); t = r.randrange(-14, 15); o.putpixel((x, y), tuple(max(0, min(255, v + t)) for v in b) if x % 48 else (140, 112, 80))
now = Image.open(H / "gym-empty.png").convert("RGB")
out = Image.new("RGB", (1944, 330 * 2 + 560), "white"); d = ImageDraw.Draw(out)
for k, (t, i) in enumerate((("The gym now", now), ("11EQ: after your photo", o))): d.text((6, k * 330 + 8), t, fill="black", font=F); out.paste(i.crop((40, 8, 1012, 150)).resize((1944, 284), 0), (0, k * 330 + 40))
d.text((6, 668), "11EQ, its two ends closer", fill="black", font=F); out.paste(o.crop((46, 8, 366, 150)).resize((960, 426), 0), (0, 700)); out.paste(o.crop((688, 8, 1008, 150)).resize((960, 426), 0), (984, 700))
out = out.crop((0, 0, 1944, 1130)); out.save(H / "gym-photo-look.png"); o.save(H / "gym-photo-look-1x.png")
