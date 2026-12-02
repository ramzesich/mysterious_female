"""Row 81, the Photo Studio's Viking: his clips composed on the game's own picture of his spot (the renderer's snapshot,
her hidden), at game px, for the user's approval before anything is placed (2026-12-02). His look approved: "Approve"
(the shield on his near arm, the axe in his far hand).

    python docs/part-11-round-3/deck6/r81_preview.py [--shot]
--shot takes the spot's picture again (r81-bg.png). Into r81-preview.gif (2x), r81-preview-strip.png (each clip's frames).

The clips (assets/source/people/viking-raw/clips-clean/, cleaned of loose specks by its clean.py):
walk 0-7 (a loop), turn-e 0-4 (east to us), turn-w 0,2,3,4 (west to us; its frame 1 came round by his back), cry 2-8
(the battle cry; 0-2 are the same), guard 0,3,4 (the shield up; 1-2 the same as 0), chop 0-8, lift 3-8 (0-3 the same),
lower 0-4, catch-a and catch-b 0-4 (from walk frames 2 and 6 to the look; the user, 2026-12-02: "maybe he doesn't hack at
it mid flight, but just suddenly catches it with the axe's blade"). The walk is seed 5's, two steps a loop (the user: "He
walks weirdly, always the same leg forward"), then made again from his stride pinned to itself ("He still walks weirdly":
seed 5's had his feet together twice a loop): two steps, his standing foot sliding back 4.25 px a frame; `start` and
`stop` join it to his stand, `guard-a`/`guard-b` and `catch-a`/`catch-b` start from its two strides (frames 0 and 4). The
fruit on his axe: `tangerine-cut` (below), its middle on the blade's forward-most px.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

OUT = Path(__file__).resolve().parent
RAW = ROOT / "assets/source/people/viking-raw"
CLIPS = RAW / "clips-clean"
BG = OUT / "r81-bg.png"
M_VIEW = 98.0                    # the metre at the picture's middle
PAL = {"K": (46, 34, 47), "o": (251, 107, 29), "O": (234, 79, 54), "h": (253, 203, 176), "l": (35, 144, 99),
       "L": (22, 90, 76), "y": (251, 185, 84)}
FRUIT = ["....K.KK..", "...KlKllK.", "..KollLK..", ".KoooooOK.", "KoohhooOOK", "KohoooooOK", "KOoOoooOOK", ".KOOOOOOK.",
         "..KOOOOK..", "...KKKK..."]
# Cut halfway through from its back (the blade in it from the left): the fruit inside showing along the cut.
CUT = ["....K.KK..", "...KlKllK.", "..KollLK..", ".KoooooOK.", "KyyhhooOOK", "yyyyyoooOK", "KyyOoooOOK", ".KOOOOOOK.",
       "..KOOOOK..", "...KKKK..."]


def pic(rows):
    im = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in PAL:
                im.putpixel((x, y), PAL[c] + (255,))
    return im


def shoot():
    import playtest as pt
    import walk
    from playtest import D6, exact_x, wait
    S = "window.__ship"
    mid = exact_x(M_VIEW)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {mid - 600}, y: {D6}, route: 'inside'}}); {S}.scareContact = () => false")
        wait(1.5)
        b.eval(f"{S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({mid}, {D6 - 60})")
        b.advance(1 / 60, draw=True)
        b.advance(1 / 60, draw=True)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        walk.snap(b).save(BG)
        (OUT / "r81-bg.txt").write_text(f"{v[0]} {v[1]} {D6}\n")
    finally:
        b.close()


def frames(name, idx=None):
    fs = sorted((CLIPS / name).glob("*.png"), key=lambda p: int(p.stem))
    ims = [floored(Image.open(f).convert("RGBA")) for f in fs]
    return [ims[i] for i in idx] if idx else ims


def floored(im):
    """The frame moved so its lowest row is 94, the stand's (tools/build_people.py sets every clip's frames on the floor)."""
    low = im.getbbox()[3] - 1
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(im, (0, 94 - low))
    return out


def blade(im, west=False):
    """The axe's blade: the forward-most piece of light grey px (the helmet and the shield's boss lie behind it); facing
    forward (west) forward is the left."""
    px = im.load()
    grey = set()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a > 200 and max(r, g, b) - min(r, g, b) < 26 and 110 < (r + g + b) / 3 < 235:
                grey.add((x, y))
    seen, best = set(), None
    for p in grey:
        if p in seen:
            continue
        st, comp = [p], []
        seen.add(p)
        while st:
            q = st.pop(); comp.append(q)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (q[0] + dx, q[1] + dy)
                    if n in grey and n not in seen:
                        seen.add(n); st.append(n)
        if len(comp) >= 6:
            mx = min(c[0] for c in comp) if west else max(c[0] for c in comp)
            if best is None or (mx < best[0] if west else mx > best[0]):
                best = (mx, comp)
    mx, comp = best
    ys = [c[1] for c in comp if abs(c[0] - mx) <= 1]
    return mx, sum(ys) // len(ys)


def main():
    if "--shot" in sys.argv or not BG.exists():
        shoot()
    bg = Image.open(BG).convert("RGBA")
    vx, vy, d6 = (float(t) for t in (OUT / "r81-bg.txt").read_text().split())
    fy = round(d6 - vy)                                   # the floor line on the picture
    X = lambda m: round(m * 48 + 480 - vx)
    her = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84))
    cut, whole = pic(CUT), pic(FRUIT)

    def put(f, im, x, flip=False):
        """His canvas's middle at x, its feet row (95) 1 px under the floor line (the user: "Shift him 1 px down")."""
        if flip:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        f.alpha_composite(im, (x - 48, fy - 94))   # the canvas's middle at x, its feet row (95) on the floor
        return im

    out, labels = [], []
    T = 50                             # the preview's clock: frames a second (a GIF keeps 20 ms exactly)
    walk, tw, te = frames("walk")[:8], frames("turn-w"), frames("turn-e")
    # Facing forward (west) his own clips, never the east ones mirrored (the user, 2026-12-02: "His walk cannot be simply
    # mirrored ... The axe and the shield have to stay in the correct hands always"): from his first side view mirrored.
    walk_w, start_w, stop_w = frames("walk-w")[:8], frames("start-w"), frames("stop-w")
    guard_wa, guard_wb = frames("guard-wa"), frames("guard-wb")
    catch_wa, catch_wb = frames("catch-wa"), frames("catch-wb")
    chop_w, lift_w, lower_w = frames("chop-w"), frames("lift-w"), frames("lower-w")
    cry = frames("cry", list(range(2, 9)))
    guard_a, guard_b = frames("guard-a"), frames("guard-b")
    chop, lift, lower = frames("chop"), frames("lift", [3, 4, 5, 6, 7, 8]), frames("lower")
    catch_a, catch_b = frames("catch-a"), frames("catch-b")
    start, stop = frames("start"), frames("stop")
    WALK_FPS = 8
    SPEED = 4.25 * WALK_FPS            # px a second: his standing foot slides back 4.25 px a frame (0.71 m/s)
    WALK_FPS_W = SPEED / 6.5           # facing forward his stride is longer: 6.5 px a frame, at the same speed

    def frame(text, draw):
        f = bg.copy()
        draw(f)
        d = ImageDraw.Draw(f)
        b = d.textbbox((4, 4), text)
        d.rectangle((b[0] - 2, b[1] - 1, b[2] + 2, b[3] + 1), fill=(20, 20, 28))
        d.text((4, 4), text, fill=(255, 255, 0))
        out.append(f)
        labels.append(text)

    def stuck(f, im, x):
        bx, by = blade(im)
        f.alpha_composite(cut, (x - 48 + bx - 4, fy - 94 + by - 5))
        return bx, by

    class Him:
        """Where he is, which way he faces, and the clips played one after another, a tenth of a second a frame."""
        def __init__(self, x, face):
            self.x, self.face = float(x), face

        def clip(self, text, ims, fps=10, move=0.0, extra=None):
            n = max(1, round(len(ims) * T / fps))
            for i in range(n):
                im = ims[min(len(ims) - 1, int(i * fps / T))]
                x = round(self.x)

                def draw(f, im=im, x=x):
                    if extra:
                        extra(f)
                    put(f, im, x)
                frame(text, draw)
                self.x += move * 10 / T * self.face

        def walk(self, text, secs, phase=0, extra=None):
            for i in range(round(secs * T)):
                w, fps = (walk, WALK_FPS) if self.face > 0 else (walk_w, WALK_FPS_W)
                k = (phase + int(i / T * fps)) % 8
                x = round(self.x)

                def draw(f, k=k, x=x, w=w):
                    if extra:
                        extra(f)
                    put(f, w[k], x)
                frame(text, draw)
                self.x += SPEED / T * self.face

        def still(self, text, im, secs, extra=None):
            for i in range(round(secs * T)):
                x = round(self.x)

                def draw(f, x=x, i=i):
                    if extra:
                        extra(f, i)
                    put(f, im, x)
                frame(text, draw)

    # 1. His round: he marches forward to the sign, stops, turns to us, cries, turns aft and marches on.
    h = Him(X(97.6), -1)
    h.walk("1. marching forward", 1.5)
    h.clip("1. he stops at the sign", stop_w, fps=10, move=3.0)
    h.clip("1. he turns to us", tw, fps=8)
    h.face = 1
    h.clip("1. the battle cry", cry, fps=10)
    h.still("1. the battle cry", cry[-1], 1.6)
    h.clip("1. the battle cry", list(reversed(cry)), fps=12)
    h.clip("1. he turns aft", list(reversed(te)), fps=8)
    h.clip("1. marching aft", start, fps=10, move=2.0)
    h.walk("1. marching aft", 1.5)

    # 2. She runs into his front while he marches forward: the shield up (her stand in place of her bounce).
    h = Him(X(99.2), -1)
    h.walk("2. marching forward, she runs into him", 0.5)
    hx = round(h.x)
    herx = hx - 30
    h.clip("2. his shield up", guard_wa, fps=12, extra=lambda f: f.alpha_composite(her, (herx - 42, fy - 84)))
    h.still("2. his shield up", guard_wa[-1], 0.8, extra=lambda f, i: f.alpha_composite(her, (herx - 42, fy - 84)))
    h.clip("2. his shield down", list(reversed(guard_wb[2:])) + [walk_w[4]], fps=8)
    h.walk("2. marching on", 0.6, phase=4)

    # 3a. A tangerine rolling at his feet: he stops, the chop, stuck on the blade, he looks at it, lowers the axe.
    h = Him(X(97.6), 1)
    h.walk("3a. a tangerine rolling at him", 0.5)
    h.clip("3a. he stops", stop, fps=10, move=2.0)
    tx = round(h.x)
    land = blade(chop[-1])
    for i in range(6 * T // 10):
        frame("3a. it rolls to his feet", lambda f, i=i: (put(f, stop[-1], tx), f.alpha_composite(whole, (tx - 48 + land[0] - 5 + round((6 - i * 10 / T) * 7), fy - 10))))
    for j in range(len(chop) * T // 10):
        def c(f, k=j * 10 // T):
            put(f, chop[k], tx)
            if k < 5:
                f.alpha_composite(whole, (tx - 48 + land[0] - 5, fy - 10))
            else:
                f.alpha_composite(cut, (tx - 48 + land[0] - 4, fy - 94 + land[1] - 5))
        frame("3a. the chop", c)
    for j in range(len(lift) * T // 10):
        frame("3a. stuck on his axe: he looks at it", lambda f, k=j * 10 // T: stuck(f, put(f, lift[k], tx), tx))
    for k in range(20 * T // 10):
        def lk(f, k=k):
            im = put(f, lift[-1], tx)
            bx, by = blade(im)
            c2 = cut.copy()
            if k / T > 1.2:
                c2.putalpha(c2.getchannel("A").point(lambda a: int(a * max(0.0, 1 - (k / T - 1.2) / 0.7))))
            f.alpha_composite(c2, (tx - 48 + bx - 4, fy - 94 + by - 5))
        frame("3a. he looks at it while she passes", lk)
    h.clip("3a. he lowers the axe", lower, fps=10)
    h.clip("3a. marching on", start, fps=10, move=2.0)
    h.walk("3a. marching on", 0.6)

    # 3b. Thrown at him in the air while he marches: mid-step he snaps the axe up and the fruit flies onto the blade.
    # The catch is chosen by his step (catch-a from walk frames 7, 0, 1; catch-b from 3, 4, 5; at 2 and 6 the next).
    # Here it starts at frame 4: catch-b.
    h = Him(X(97.0), 1)
    her_x = X(101.6)
    herw = her.transpose(Image.FLIP_LEFT_RIGHT)
    she = lambda f, *a: f.alpha_composite(herw, (her_x - 42, fy - 84))
    end_blade = blade(catch_b[-1])
    hand = (her_x - 14, fy - 40)
    walk_s, catch_len, flight = 0.5, 0.4, 0.5
    stop_x = round(h.x + walk_s * SPEED)
    target = (stop_x - 48 + end_blade[0] - 4, fy - 94 + end_blade[1] - 5)
    t_throw = walk_s + catch_len - flight
    t = [0.0]

    def flying(f, *a):
        she(f)
        tt = t[0]
        if t_throw <= tt < walk_s + catch_len:
            u = (tt - t_throw) / flight
            fx = hand[0] + (target[0] - hand[0]) * u
            fz = hand[1] + (target[1] - hand[1]) * u - 22 * 4 * u * (1 - u)
            f.alpha_composite(whole, (round(fx), round(fz)))

    for i in range(round(walk_s * T)):
        t[0] = i / T
        k = int(i / T * WALK_FPS) % 8
        x = round(X(97.0) + i / T * SPEED)
        frame("3b. thrown at him: mid-step, he snaps the axe up", lambda f, k=k, x=x: (flying(f), put(f, walk[k], x)))
    for i in range(round(catch_len * T)):
        t[0] = walk_s + i / T
        im = catch_b[min(4, 1 + int(i / T * 12))]
        frame("3b. ... and catches it on the blade", lambda f, im=im: (flying(f), put(f, im, stop_x)))
    for k in range(22 * T // 10):
        def b3(f, k=k):
            she(f)
            put(f, catch_b[-1], stop_x)
            c2 = cut.copy()
            if k / T > 1.4:
                c2.putalpha(c2.getchannel("A").point(lambda a: int(a * max(0.0, 1 - (k / T - 1.4) / 0.7))))
            f.alpha_composite(c2, target)
        frame("3b. he looks at it while she passes", b3)
    h = Him(stop_x, 1)
    h.clip("3b. he lowers the axe", lower, fps=10, extra=she)
    h.clip("3b. marching on", start, fps=10, move=2.0, extra=she)
    # His round alone (the user: "Show me only the part where he does the battle cry"), closer: r81-cry.gif, 3x.
    one = [f for f, t in zip(out, labels) if t.startswith("1.")]
    box = (X(93.6), fy - 110, X(99.6), fy + 10)
    one = [f.crop(box).convert("RGB").resize(((box[2] - box[0]) * 3, (box[3] - box[1]) * 3), Image.NEAREST) for f in one]
    one[0].save(OUT / "r81-cry.gif", save_all=True, append_images=one[1:], duration=20, loop=0)
    big = [f.convert("RGB").resize((960, 540), Image.NEAREST) for f in out]
    big[0].save(OUT / "r81-preview.gif", save_all=True, append_images=big[1:], duration=20, loop=0)

    # Each clip's frames in a row, at 3x, with the fruit where it rides.
    rows = [("walk", walk), ("turn-w", tw), ("turn-e", te), ("cry", cry), ("chop", chop), ("lift", lift),
            ("lower", lower), ("catch-a", catch_a), ("catch-b", catch_b), ("start", start), ("stop", stop),
            ("guard-a", guard_a), ("guard-b", guard_b), ("walk-w", walk_w), ("start-w", start_w),
            ("stop-w", stop_w), ("guard-wa", guard_wa), ("guard-wb", guard_wb), ("catch-wa", catch_wa), ("catch-wb", catch_wb),
            ("chop-w", chop_w), ("lift-w", lift_w), ("lower-w", lower_w)]
    W = max(len(r[1]) for r in rows) * 64 + 60
    sheet = Image.new("RGBA", (W, 80 * len(rows)), (235, 230, 215, 255))
    d = ImageDraw.Draw(sheet)
    for r, (n, fs) in enumerate(rows):
        d.text((2, r * 80 + 36), n, fill=(0, 0, 0))
        for k, im in enumerate(fs):
            c = im.crop((16, 16, 80, 96)).copy()
            if n.startswith("lift") or (n.startswith("chop") and k >= (6 if n.endswith("-w") else 5)) or (n.startswith("catch") and k == len(fs) - 1):
                west = n.endswith("-w") or n.startswith("catch-w")
                bx, by = blade(im if n.startswith("lift") else fs[-1], west)
                if west:      # the fruit on the blade's other side, cut from the right
                    c.alpha_composite(cut.transpose(Image.FLIP_LEFT_RIGHT), (bx - 16 - 5, by - 16 - 5))
                else:
                    c.alpha_composite(cut, (bx - 16 - 4, by - 16 - 5))
            sheet.alpha_composite(c, (60 + k * 64, r * 80))
    sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(OUT / "r81-preview-strip.png")
    print(len(out), "frames")


if __name__ == "__main__":
    main()
