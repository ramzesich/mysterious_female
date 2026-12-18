"""Los Lobos' blender played over the game's view at game speed: blender-preview.gif (she is caught; he ducks and refills), blender-dash.gif (she dashes through; a tangerine), blender-frames.png (the beats)."""
import sys, json
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "tools")]
import playtest as pt, walk
from build_atrium import washed
from playtest import exact_x, wait
from PIL import Image, ImageDraw, ImageFont, ImageOps
S = "window.__ship"; OUT = Path(__file__).resolve().parent; P = R / "assets/source/people/lobos-raw/clean"; W = 0.20; STEP = 40
b = pt.Browser(stepped=True)
try:
    b.open("?reset&play&at=terrace&cards=all", start=None); b.teleport(exact_x(210.2), pt.D12); wait(1.2); b.eval(f"{S}.player.setVisible(false); 1"); wait(0.1)
    bg = walk.snap(b).convert("RGBA"); v = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
finally: b.close()
RX, FL = round(exact_x(208) - v[0]), round(416 - v[1])
load = lambda d: [Image.open(f).convert("RGBA") for f in sorted((P / d).glob("*.png"))]
HIM = {n: load(f"him-{n}") for n in ("toss", "press", "fumble", "hold", "squeeze", "nod", "wet")}; HIM = {n: [washed(m, W) for m in L] for n, L in HIM.items()}; JUICE = load("juice-wet")
GAG = {n: load(f"her-g-{n}") for n in ("stand", "run1", "run3", "run5", "run7", "drip")}
sh = Image.open(R / "assets/sprites/her.png").convert("RGBA"); A = json.load(open(R / "assets/sprites/her.json"))["anims"]
def her(clip, i): k = A[clip][i % len(A[clip])]; return sh.crop((k % 48 * 84, k // 48 * 84, k % 48 * 84 + 84, k // 48 * 84 + 84))
def sunk(m, d):
    o = Image.new("RGBA", m.size); o.paste(m.crop((0, 0, 128, 82 - d)), (0, d)); return o
def shaken(m, d):
    o = m.copy(); q = m.crop((68, 60, 84, 77)); o.paste((0, 0, 0, 0), (68, 60, 84, 77)); o.paste(q, (68 + d, 60)); return o
LEN = {"toss": 1150, "press": 560, "judder": 480, "wet": 2 * 0 + 1640, "green": 1100, "reach": 160, "sink": 360, "under": 500, "rise": 360, "back": 420}
def wet(t):
    """The burst's frames (from 2) and the fall's, by ms: its frame."""
    return min(24, 2 + int(t // 62)) if t < 62 * 7 else min(24, 9 + int((t - 62 * 7) // 76))
def round_(t):
    """The round from the press: his picture, the drink's."""
    for s in ("press", "judder", "wet", "green", "reach", "sink", "under", "rise", "back"):
        if t < LEN[s]: break
        t -= LEN[s]
    else: return None, None
    k = t / LEN[s]
    if s == "press": return HIM["press"][int(k * 9)], None
    if s == "judder": return shaken(HIM["wet"][int(t // 70) % 2], (-1, 1)[int(t // 50) % 2]), None
    if s == "wet": i = wet(t); return HIM["wet"][i], JUICE[i]
    if s == "green": return HIM["wet"][24], None
    if s == "reach": return HIM["wet"][23], None
    if s == "sink": return sunk(HIM["wet"][23], int(k * 36)), None
    if s == "under": return sunk(HIM["wet"][23], 60), None
    if s == "rise": return sunk(HIM["press"][8], 36 - int(k * 36)), None
    return HIM["press"][8 - int(k * 9)], None
def frame(him, h=None, x=0, w=84, juice=None, fruit=None):
    im = bg.copy(); im.alpha_composite(him, (RX + 16, FL - 124))
    if h is not None: im.alpha_composite(ImageOps.mirror(h), (round(RX + x) - w // 2, FL + 1 - (84 if w == 84 else 92)))
    if juice is not None: im.alpha_composite(juice, (RX + 16, FL - 124))
    if fruit: ImageDraw.Draw(im).ellipse([RX + fruit[0] - 3, FL - fruit[1] - 3, RX + fruit[0] + 3, FL - fruit[1] + 3], (249, 130, 40), (120, 50, 30))
    return im.convert("RGB").crop((RX - 20, FL - 134, RX + 260, FL + 10)).resize((1120, 576), 0)
toss = lambda t: HIM["toss"][min(15, int((t % (LEN["toss"] + 500)) // 72))]
def caught():
    """She comes from the terrace, on hands and knees under the pinata, up, and runs into it."""
    F, T = [], 0; x, pose, hit = 290.0, "run", None; start = None; crawl = None
    while True:
        dt = STEP / 1000; h = None; w = 84
        if hit is None:
            if x > 168 or x < 110: x -= 140 * dt; h = her("run", int(T // 70))
            else: x -= 88 * dt; h = her("crawl", int(T // 100))
            if start is None and x < 272: start = T
        him, j = toss(T), None
        if start is not None:
            q, j = round_(T - start); him = q or him; tw = T - start - LEN["press"] - LEN["judder"]
            if hit is None and x < 116 and 0 < tw < LEN["wet"] and wet(tw) >= 10: hit = (T, x)
        if hit:
            t = T - hit[0]; x0 = hit[1]; w = 96
            if t < 8 * 72: i = (0, 2, 3, 4, 5, 6, 7, 8)[int(t // 72)]; h = GAG["run5"][i]; s = min(t, 330) / 330; x = x0 - 12 - 110 * 0.33 * (s - s * s / 2)
            elif t < 8 * 72 + 16 * 110: h = GAG["drip"][int((t - 576) // 110)]
            else: h = None
        F.append((T, frame(him, h, x, w, j)));
        if start is not None and T - start > sum(LEN.values()) - LEN["toss"] + 1700: break
        T += STEP
    return F
def through():
    """She dashes through the burst; he fumbles the bottle; then a tangerine."""
    F, T = [], 0; x = 200.0; n = len(A.get("lunge", [])) or 1
    while T < 6600:
        dt = STEP / 1000; him, j, fruit = toss(T), None, None
        if 700 <= T < 700 + 12 * 90 + 500:
            t = T - 700; i = min(6, int(t // 90)) if t < 630 else 7 if t < 1130 else min(11, 8 + int((t - 1130) // 110)); him = HIM["fumble"][i]
        t = T - 3000
        if t >= 0:
            if t < 360: him = HIM["hold"][min(3, int(t // 90))]; k = t / 360; fruit = (10 + 73 * k, 34 + 24 * k + 60 * k * (1 - k))
            elif t < 560: him = HIM["hold"][4]
            elif t < 560 + 9 * 110: him = HIM["squeeze"][int((t - 560) // 110)]
            elif t < 1550 + 300: him = HIM["squeeze"][8]
            elif t < 1850 + 220: him = HIM["nod"][int((t - 1850) // 110)]
            elif t < 2900: him = HIM["nod"][2 + (int((t - 2070) // 240) % 2)]
            elif t < 3010: him = HIM["nod"][5]
        if T < 1900: x -= (280 if 500 < T < 1500 else 140) * dt; h = her("run", int(T // 70))
        else: h = her("stand", 0)
        x = max(x, 8); F.append((T, frame(him, (ImageOps.mirror(h) if T > 2300 else h), x, 84, j, fruit))); T += STEP
    return F
if __name__ == "__main__":
    C, D = caught(), through(); E = ImageFont.truetype("arialbd.ttf", 20)
    for n, F in (("blender-preview", C), ("blender-dash", D)): L = [f.quantize(128) for _, f in F]; L[0].save(OUT / f"{n}.gif", save_all=True, append_images=L[1:], duration=STEP, loop=0, disposal=1); print(n, len(F), F[-1][0])
    import pickle; step = max(1, len(C) // 15); o = Image.new("RGB", (4 * 566, 4 * 294), "white")
    pick = [int(a) for a in sys.argv[1:]] or [i * step for i in range(16)]
    for k, i in enumerate(pick[:16]): im = C[min(i, len(C) - 1)][1].resize((560, 288), 0); d = ImageDraw.Draw(im); d.text((5, 3), f"{C[min(i, len(C)-1)][0] / 1000:.2f} s", "white", E); o.paste(im, (k % 4 * 566, k // 4 * 294))
    o.save(OUT / "blender-frames.png")
    o = Image.new("RGB", (4 * 566, 4 * 294), "white")
    for k in range(16): i = [8, 18, 21, 24, 27, 33, 42, 56, 78, 83, 86, 90, 102, 110, 118, 132][k]; im = D[min(i, len(D) - 1)][1].resize((560, 288), 0); ImageDraw.Draw(im).text((5, 3), f"{D[min(i, len(D)-1)][0] / 1000:.2f} s", "white", E); o.paste(im, (k % 4 * 566, k // 4 * 294))
    o.save(OUT / "blender-dash-frames.png")
