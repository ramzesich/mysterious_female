import json, math, sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path("C:/Users/ramze/Development/mysterious_female-fill-ship")
sys.path.insert(0, str(ROOT / "tools"))
import build_people
build_people.palettize = lambda im: im
from build_ship_map import exact_x
OUT = Path("C:/Users/ramze/AppData/Local/Temp/deck8")
R = ROOT / "assets/source/people/conga-raw"
X0, VY, FLOOR = 3048, 827.5, 992
def wx(m): return exact_x(m) - X0
BG = Image.open(OUT / "conga-bg-noher.png").convert("RGBA")
FY = int(FLOOR - VY + 0.5)                       # the floor row in the picture
SC = {"bowtie": 0.70, "yellow": 0.66, "dungarees": 0.60}
KIDS = ["bowtie", "yellow", "dungarees"]
spr = {n: {d: build_people.shrunk(Image.open(R / n / f"Idle/rotations/{d}.png").convert("RGBA"), SC[n])
           for d in ("east", "south")} for n in KIDS}
hd = json.load(open(ROOT / "assets/sprites/her.json")); hs = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
def her(n):
    c, k = hd["cell"], hd["cols"]; return hs.crop(((n % k) * c, (n // k) * c, (n % k) * c + c, (n // k) * c + c))
A = dict(hd["anims"])
V, GAP, GAPH, RAD, RUN, FPS = 29.0, 20, 24, 8, 140.0, 10
XA, XB = wx(56.8) + RAD, wx(64.5) - RAD          # where the turns start (their loops stay inside the stretch)

class Line:
    """The leader walks the stretch; every kid behind walks the leader's own trail (one entry a px)."""
    def __init__(s, x, d, lane):
        s.trail = []; s.x, s.d, s.lane, s.turn = x, d, lane, None
        for i in range(3 * GAP + GAPH + 200):     # a trail behind the leader to start with
            s.trail.insert(0, (x - d * (i + 1), d, lane, None))
        s.trail.append((x, d, lane, None)); s.p = 0.0
    def step(s, dt, turn_at=None):
        s.p += V * dt
        while s.p >= 1:
            s.p -= 1
            if s.turn is None:
                end = XA if s.d < 0 else XB
                if (s.d < 0 and s.x <= end) or (s.d > 0 and s.x >= end) or (turn_at is not None and s.d * (turn_at - s.x) <= 0):
                    s.turn = (0.0, s.x, s.d)
            if s.turn is not None:
                th, x0, d0 = s.turn; th += 1 / RAD
                if th >= math.pi:
                    s.turn = None; s.d = -d0; s.x = x0; s.lane = 1 - s.lane
                else:
                    s.turn = (th, x0, d0); s.x = x0 + d0 * RAD * math.sin(th)
            else:
                s.x += s.d
            s.trail.append((s.x, s.d, s.lane, s.turn[0] if s.turn else None))
    def at(s, back):                              # a place on the trail, px behind the leader
        return s.trail[max(0, len(s.trail) - 1 - int(back))]

def kid_img(n, x, d, th):
    if th is not None and math.pi / 3 < th < 2 * math.pi / 3: return spr[n]["south"]
    face = d if th is None or th <= math.pi / 2 else -d
    im = spr[n]["east"]; return im.transpose(Image.FLIP_LEFT_RIGHT) if face < 0 else im

def frame(line, t, me, label):
    im = BG.copy()
    kids = []
    for i, n in enumerate(KIDS):
        x, d, lane, th = line.at(i * GAP)
        bob = -1 if int(t * 4 + i) % 2 else 0
        kids.append(((lane, i), kid_img(n, x, d, th), x, bob))
    draws = [(k[0][0] * 10 - k[0][1], ("kid",) + k[1:]) for k in kids]
    if me: draws.append((me["z"], ("her", me["img"], me["x"], 0)))
    for _, (kind, img, x, bob) in sorted(draws, key=lambda q: q[0]):
        if kind == "her": im.alpha_composite(img, (int(round(x)) - 42, FY - 84 + 1 + 1))
        else: im.alpha_composite(img, (int(round(x)) - 32, FY - 64 + 1 + bob))
    im = im.crop((int(wx(54.0)), 60, int(wx(67.5)), 178)).resize((int(wx(67.5)) * 2 - int(wx(54.0)) * 2, 236), Image.NEAREST)
    dr = ImageDraw.Draw(im)
    for m in (56.8, 64.5):
        x = (wx(m) - int(wx(54.0))) * 2; dr.line((x, 222, x, 236), fill=(255, 210, 0), width=3)
    dr.rectangle((0, 0, im.width, 22), fill=(0, 0, 0)); dr.text((6, 2), label, fill=(255, 255, 255), font_size=16)
    return im.convert("RGB")

def herimg(clip, t, face):
    fr = A[clip]; f = her(fr[int(t * (12 if clip == "run" else 8)) % len(fr)])
    return f.transpose(Image.FLIP_LEFT_RIGHT) if face < 0 else f

def run(name, line, hx, title):
    frames = []; t = 0.0; dt = 1 / FPS; state = "run"; dz = 0; turn_at = None; sub = 0
    while t < 26:
        lab = title
        for _ in range(6):                          # six sub-steps a frame
            sdt = dt / 6
            if state == "run":
                hx -= RUN * sdt
                tx = line.at(2 * GAP)
                if name == "headon" and line.d > 0 and line.turn is None and hx - line.x < 40 and turn_at is None:
                    turn_at = line.x; state = "held"
                if name == "behind" and tx[1] < 0 and hx - tx[0] <= GAPH: state = "on"; back = 2 * GAP + (hx - tx[0])
            elif state == "held":
                tx = line.at(2 * GAP)
                if tx[1] < 0 and tx[3] is None and tx[0] < hx: state = "catch"
            elif state == "catch":
                tx = line.at(2 * GAP); hx -= 60 * sdt
                if hx - tx[0] <= GAPH: state = "on"; back = 2 * GAP + (hx - tx[0])
            elif state == "on":
                p = line.at(back); hx = p[0]; tp = line.at(2 * GAP)
                if tp[3] is not None and tp[0] <= XA + 1: state = "dizzy"; dz = 0
            elif state == "dizzy":
                dz += sdt
                if dz > 0.8: state = "off"
            elif state == "off":
                hx -= RUN * sdt
            line.step(sdt, turn_at if state in ("held",) else None)
            if line.turn is None and line.d < 0: turn_at = None
        clip = {"run": "run", "held": "stand", "catch": "walk", "on": "walk", "dizzy": "stand", "off": "run"}[state]
        img = herimg(clip, t, -1)
        if state == "dizzy": lab += "   (she lets go: a dizzy shake)"
        if state == "held": lab += "   (held while the snake turns in front of her)"
        if state == "catch": lab += "   (she steps up to the last kid)"
        if state == "on": lab += "   (holding the last kid's shoulders)"
        frames.append(frame(line, t, {"img": img, "x": hx, "z": 5 if state != "on" else -0.5}, lab))
        t += dt
        if state == "off" and hx < wx(53.5): break
    frames[0].save(OUT / f"conga-anim-{name}.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
    strip = Image.new("RGB", (frames[0].width, 236 * 10), "white")
    for i, k in enumerate(range(0, len(frames), max(1, len(frames) // 10))[:10]):
        strip.paste(frames[k], (0, i * 236))
    strip.save(OUT / f"conga-anim-{name}-strip.png")
    print(name, len(frames), "frames")

run("behind", Line(wx(63.0), -1, 0), wx(67.3), "Rough 1: from behind (stills slid, no steps yet)")
run("headon", Line(wx(57.5), 1, 1), wx(66.0), "Rough 2: head-on (stills slid, no steps yet)")
