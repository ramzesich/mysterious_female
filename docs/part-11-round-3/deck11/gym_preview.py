"""The man with the barbell in motion in the new gym, the cleaned clips over the composed room (nothing in the game): gym-preview.gif, its moments gym-preview.png."""
import json
from gym_pieces import *
from aerobics_preview import FR
G = R / "assets/source/gym/clips"; B = json.load(open(G / "bar.json")); CX = 932; X1, X2 = 778, 1034; DT = 40; RUN = 170 * DT / 1000
clip = {n: [Image.open(G / n / f"{i}.png") for i in range(len(B[n]))] for n in B}
BG = scene(False)
# everything but the ball's shot in front of him: the bare room
STEP = {0: 900, 1: 80, 2: 80, 3: 100, 4: 260, 5: 100, 6: 120, 7: 60, 8: 60}                           # ms of each picture of the lift on the way up
DOWN = {8: 80, 7: 80, 4: 200, 3: 110, 2: 90, 1: 80}
HAND = [(86, 55), (65, 49), (57, 48), (56, 46), (56, 45), (57, 47), (65, 50), (84, 55)]
class Man:
    def __init__(s): s.q = []; s.pic = ("lift", 0); s.left = 0; s.mode = "low"; s.k = 0
    def go(s, seq, mode): s.q = list(seq); s.mode = mode; s.left = 0
    def step(s):
        s.left -= DT
        while s.left <= 0:
            if not s.q:
                if s.mode == "low": s.go([(("lift", i), STEP[i]) for i in range(1, 9)], "up")
                elif s.mode in ("up", "snatch", "hoist"): s.go([(("hold", i % 8), 110) for i in range(16)], "kick" if s.mode == "hoist" else "held")
                elif s.mode in ("held", "kick", "ate"): s.go([(("lift", i), DOWN[i]) for i in (8, 7, 4, 3, 2, 1)], "drop" if s.mode == "kick" else "down")
                elif s.mode in ("down", "drop"): s.go([(("lift", 0), 1500 if s.mode == "drop" else STEP[0])], "low")
                elif s.mode == "shift": s.go([(("bite", i % 8), 120) for i in range(24)], "eat")
                elif s.mode == "eat": s.go([(("shift", i), 70) for i in (3, 2, 1, 0)], "ate")
            s.pic, t = s.q.pop(0); s.left += t
    @property
    def h(s): return B[s.pic[0]][s.pic[1]]
    def rise(s, mode, ms):
        at_ = s.pic[1] if s.pic[0] == "lift" else 9; s.go([(("lift", i), ms) for i in range(at_, 9) if mode == "hoist" or i not in (5, 6)], mode)
def draw(m, hx=None, hp=None, fruit=None, words=None, t=None, over=None):
    im = BG.copy(); im.paste(clip[m.pic[0]][m.pic[1]], (CX - 56, FL - 100), clip[m.pic[0]][m.pic[1]])
    if hp: put(im, she(*hp), round(hx))
    if over: g, x, y = over; im.paste(g, (round(x) - 32, y), g)
    if fruit: f, x, y = fruit; im.paste(f, (round(x) - f.width // 2, round(y) - f.height // 2), f)
    c = im.crop((X1, 8, X2, 150)).resize(((X2 - X1) * 4, 142 * 4), 0); d = ImageDraw.Draw(c); w = d.textlength(t, font=F); d.rectangle((0, 0, w + 14, 32), fill="white"); d.text((7, 4), t, fill="black", font=F)
    if words: w = d.textlength(words, font=F); x = (hx - X1) * 4 - w / 2; d.rounded_rectangle((x - 8, 150, x + w + 8, 184), 8, fill="white", outline="black", width=3); d.text((x, 155), words, fill="black", font=F)
    return c
OUT = []; KEY = []
def key(): KEY.append(OUT[-1])
def wait_run(t, x0=772):
    """She runs up, waits, and goes under as the bar is up."""
    m = Man(); x = x0; k = 0; gone = False; shown = set()
    for n in range(400):
        m.step(); free = m.mode == "held"
        if x < CX - 66 or gone or free: x += RUN; k += 1; pose = ("run", k // 2 % 8); gone = gone or free and x > CX - 64
        else: pose = ("stand", 0)
        OUT.append(draw(m, x, pose, t=t))
        if pose[0] == "stand" and 0 not in shown: shown.add(0); key()
        if abs(x - CX) < 6 and 1 not in shown: shown.add(1); key()
        if x > 1060: break
def caught(t):
    m = Man(); x = 772; k = 0; st = "run"; n2 = 0; shown = set(); m.go([(("lift", 0), 250)], "low")
    for n in range(400):
        m.step()
        if st == "run":
            x += RUN; k += 1; OUT.append(draw(m, x, ("run", k // 2 % 8), t=t))
            if x >= CX - 27 and m.h > 12: x = CX - 27; st = "held"; m.rise("hoist", 80)
            elif x >= CX - 27: x = CX - 27
            continue
        h = m.h
        if st == "held" and m.mode == "drop" and h <= 24: st = "sit"; n2 = 0
        if st == "held":
            if h > 72: j = n // 3 % 8; g = clip["her-kick"][j]; bh = B["her-kick"][j][0]
            else: j = min(range(6), key=lambda i: abs(B["her-up"][i][0] - h)); g = clip["her-up"][j]; bh = B["her-up"][j][0]
            y = FL - 90 - max(0, h - bh) if h >= 24 else FL - 90; OUT.append(draw(m, t=t, over=(g, x, y)))
            for a, c in (("a", m.mode == "hoist" and h > 45), ("b", m.mode == "kick" and j in (2, 6))):
                if c and a not in shown: shown.add(a); key()
        else:
            j = min(5, n2 * DT // 90); n2 += 1; OUT.append(draw(m, t=t, over=(clip["her-sit"][j], x, FL - 90)))
            if j == 5 and "c" not in shown: shown.add("c"); key()
            if n2 > 40: break
def dash(t):
    m = Man(); x = 772; k = 0; cried = None; done = False
    for n in range(200):
        m.step()
        if cried is None and x > CX - 90: cried = n; m.rise("snatch", 40)
        v = RUN * (2.4 if cried is not None and n - cried > 2 else 1); x += v; k += 1; OUT.append(draw(m, x, ("run", k // 2 % 8), t=t, words="Excuse me!!!" if cried is not None and n - cried < 18 else None))
        if cried is not None and not done and x > CX - 20: done = True; key()
        if x > 1060 and n - cried > 45: break
def eat(t):
    m = Man(); m.go([(("hold", i), 110) for i in range(5)], "held"); x = 806; st = 0; fx = fy = None; b0 = None; keyed = False; run = False
    for n in range(400):
        m.step(); fr = None
        if n == 8: m.go([(("shift", i), 80) for i in range(1, 5)], "shift")
        if 3 <= n and m.mode != "eat" and b0 is None:
            u = min(1, (n - 3) / 11); fr = (FR[0], x + 8 + (CX + 29 - x - 8) * u, FL - 45 - 26 * 4 * u * (1 - u) * .6 - 2 * u)
        if m.mode == "eat":
            if b0 is None: b0 = n
            q = (n - b0) * DT // 120; r, i = q // 8, q % 8; s = r + (1 if i >= 4 else 0); hx, hy = HAND[i]; im = FR[r] if i < 4 else FR[r + 1] if r < 2 else None
            if im: fr = (im, CX - 56 + hx, FL - 100 + hy - 2)
            if i == 3 and not keyed: keyed = True
            elif keyed is True and n - b0 > 6: key(); keyed = 2
        if n > 60: run = True
        if run: x += RUN
        OUT.append(draw(m, x, ("run", n // 2 % 8) if run else ("throw", min(n // 2, len(h["throw"]) - 1)) if n < 14 else ("stand", 0), fruit=fr, t=t))
        if m.mode == "ate" : break
if __name__ == "__main__":
    for f, t in ((wait_run, "1  Down: she waits. Up: she runs under it"), (caught, "2  Run into it: up she goes"), (dash, "3  Her dash: he snatches it up"), (eat, "4  A tangerine: one hand for each")):
        n = len(OUT); f(t); print(t, len(OUT) - n)
    pal = Image.new("RGB", (OUT[0].width, OUT[0].height * 4)); [pal.paste(OUT[i], (0, k * OUT[0].height)) for k, i in enumerate((20, len(OUT) // 3, len(OUT) // 2, len(OUT) - 30))]; pal = pal.quantize(255, method=Image.Quantize.MAXCOVERAGE)
    P_ = [f.quantize(palette=pal, dither=0) for f in OUT]; P_[0].save(H / "gym-preview.gif", save_all=True, append_images=P_[1:], duration=DT, loop=0, disposal=1)
    w, hh = KEY[0].size; w, hh = w * 3 // 4, hh * 3 // 4; s = Image.new("RGB", (w * 2 + 8, (hh + 8) * ((len(KEY) + 1) // 2)), "white"); [s.paste(i.resize((w, hh), 0), (k % 2 * (w + 8), k // 2 * (hh + 8))) for k, i in enumerate(KEY)]; s.save(H / "gym-preview.png"); print(len(KEY), s.size)
