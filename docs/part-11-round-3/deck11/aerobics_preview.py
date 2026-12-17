"""11EJ and the elastic band, the generated art over the running game (nothing placed): aerobics-room.png, aerobics-preview.png (the moments), aerobics-preview.gif (in motion).
`shoot` takes the room from the game again."""
import base64, io, json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw, ImageFont, ImageOps  # noqa: E402
SRC = ROOT / "assets/source/aerobics"; X0 = 3576; FL = 140; MAN = 3846; BAR = 3785; WALL = (233, 223, 204)
F = ImageFont.truetype("arialbd.ttf", 20)


def b64(im): f = io.BytesIO(); im.save(f, "png"); return "data:image/png;base64," + base64.b64encode(f.getvalue()).decode()
def washed(im, k=.12):
    im = im.convert("RGBA"); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][3]: px[x, y] = tuple(round(c * (1 - k) + w * k) for c, w in zip(px[x, y][:3], WALL)) + (255,)
    return im


def shoot():
    import playtest as pt, walk
    S = "window.__ship"; Y = pt.floor_y(11); b = pt.Browser(stepped=True); L = json.load(open(ROOT / "assets/ship/aerobics/aerobics.json"))
    try:
        b.open("?reset&play&at=salon11", start=None); b.wait(0.8)
        shelf = Image.open(SRC / "tries/shelf-s3.png").convert("RGBA"); shelf = shelf.crop(shelf.getbbox())
        b.eval(f"{S}.textures.addBase64('try-room', {json.dumps(b64(Image.open(ROOT / 'assets/ship/aerobics/room.png')))}); {S}.textures.addBase64('try-shelf', {json.dumps(b64(washed(shelf)))})"); b.wait(0.3)
        b.eval(f"""(() => {{ const s = {S}, L = s.worldLayer, top = {Y} - 128;
            L.add(s.add.image(3600, top, 'try-room').setOrigin(0).setDepth(s.DEPTH.decor + 0.007)); L.add(s.add.image(3889, {Y}, 'try-shelf').setOrigin(0.5, 1).setDepth(3.1));
            for (const [x, y, w, h] of {json.dumps(L['panes'])}) s.windowView.mask.fillRect(3600 + x, top + y, w, h);
            for (const o of L.list) if (o.frame && Math.abs(o.y - {Y}) < 3) {{ const n = String(o.frame.name);
                if (o.x > 3840 && o.x < 3925 && /gym-bottle|yoga-mat|medicine|dumbbells|kettlebell/.test(n)) o.setVisible(false);
                if (/yoga-rack/.test(n) && o.x < 3700) o.x -= 20; }} }})()""")
        print(b.eval(f"{S}.worldLayer.list.filter(o => o.texture?.key === 'people' && Math.abs(o.y - {Y}) < 3 && o.x > 3600 && o.x < 3900).map(o => [o.x, o.y, o.originX, o.depth])"))
        b.teleport(pt.exact_x(69.5), Y); b.tap("right", 0.05); b.wait(1.8)
        b.eval(f"""(() => {{ const s = {S}; s.player.setAlpha(0).setVisible(false); for (const o of s.worldLayer.list) if (o.texture?.key === 'people' && Math.abs(o.y - {Y}) < 3) {{ if (o.x > 3700 && o.x < 3850) o.setAlpha(0); }} }})()"""); b.wait(0.02)
        v = b.eval(f"(() => {{ const c = {S}.cameras.main; return [c.worldView.x, c.worldView.y]; }})()"); im = walk.snap(b).convert("RGB"); print(v, b.eval("window.__errors || []"))
        o = Image.new("RGB", (480, 150)); o.paste(im.crop((0, round(Y - 140 - v[1]), 480, round(Y + 10 - v[1]))), (round(v[0]) - X0, 0)); o.save(HERE / "aerobics-base.png")
    finally:
        b.close()


hj = json.load(open(ROOT / "assets/sprites/her.json", encoding="utf8")); hs = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA"); hn = hs.width // 84
mj = json.load(open(ROOT / "assets/sprites/her-mishaps.json", encoding="utf8")); ms = Image.open(ROOT / "assets/sprites/her-mishaps.png").convert("RGBA")
def her(k, i): a = hj.get("anims", hj)[k]; f = a[i % len(a)]; return hs.crop((f % hn * 84, f // hn * 84, f % hn * 84 + 84, f // hn * 84 + 84))
def mis(k, i): f = mj["anims"][k][i]; c, n = mj["cell"], mj["cols"]; return ms.crop((f % n * c, f // n * c, f % n * c + c, f // n * c + c))
PULL = [Image.open(SRC / f"clips/pull/{i}.png") for i in range(9)]; TUG = [Image.open(SRC / f"clips/tug/{i}.png") for i in range(8)]; STR = [Image.open(SRC / f"tries/strain-2/{i}.png").convert("RGBA") for i in range(12)]
PF = [(42, 50), (44, 46), (45, 41), (46, 34), (46, 29), (46, 24), (46, 24), (46, 24), (46, 24)]; TF = [(46, 24), (69, 26), (67, 26), (61, 27), (61, 27), (59, 27), (53, 27), (49, 26)]
EAT = [Image.open(SRC / f"clips/bite/{i}.png") for i in range(8)]; HAND = [(45, 31), (47, 27), (41, 20), (40, 18), (39, 18), (42, 20), (45, 24), (45, 31)]
def fruit():
    import re
    js = (ROOT / "src/textures.js").read_text(encoding="utf8"); pal = dict(re.findall(r"'?(\S)'?: '?(?:#|0x)([0-9a-fA-F]{6})", js[js.index("const FRUIT_PALETTE"):js.index("const FRUIT = {")])); body = js[js.index("const FRUIT = {"):]; out = []
    for k in ("tangerine", "tangerine-bit1", "tangerine-bit2"):
        m = re.search(r"(?m)^    '?" + re.escape(k) + r"'?: \[(.*?)\]", body, re.S); rows = re.findall(r"'([^']*)'", m[1]); im = Image.new("RGBA", (max(map(len, rows)), len(rows)))
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c in pal: im.putpixel((x, y), tuple(int(pal[c][i:i + 2], 16) for i in (0, 2, 4)) + (255,))
        out.append(im)
    return out
FR = fruit()
WAIST = [(77, 81), (78, 82), (77, 83), (82, 84), (77, 85), (77, 86), (79, 86), (76, 86), (77, 86), (78, 86), (79, 86), (78, 86)]
UP, DN, SH = (94, 214, 160), (30, 120, 104), 30


def band(d, pts, close=True):
    for a, b in zip(pts, pts[1:]): d.line((a[0], a[1] + 1, b[0], b[1] + 1), fill=DN, width=2); d.line((*a, *b), fill=UP, width=2)
def frame(base, st):
    """One picture: the room, the band, her, him. st: man (clip, frame), her (image, x of her middle in it, x, px up), waist or None, slack"""
    im = base.copy(); d = ImageDraw.Draw(im); clip, i = st["man"]
    if clip == "eat":
        mx, bite = MAN - X0, st["bite"]; bar = (BAR - X0 + 2, FL - SH); hip = (mx, FL + 1 - 18); d.rectangle((bar[0] - 3, bar[1] - 2, bar[0] + 1, bar[1] + 2), fill=DN)
        pts = [(bar[0] + (hip[0] - bar[0]) * t / 16, min(FL - 2, (1 - t / 16) * bar[1] + t / 16 * hip[1] + 60 * 4 * (t / 16) * (1 - t / 16))) for t in range(17)]; band(d, pts); fig, cx, x, up = st["her"]; im.paste(fig, (round(x - cx), FL + 1 - 84), fig)
        pic = EAT[i].copy(); hx, hy = HAND[i]; t = FR[bite] if bite < 3 else None
        if t: pic.alpha_composite(t, (hx - t.width // 2, hy - t.height // 2))
        m = ImageOps.mirror(pic); im.paste(m, (mx - 48, FL + 1 - 67), m); return im
    pic, (fx, fy) = (PULL[i], PF[i]) if clip == "pull" else (TUG[i], TF[i]); mx = MAN - X0
    fist = (mx - (fx - 32), FL + 1 - (67 - fy)); bar = (BAR - X0 + 2, FL - SH); d.rectangle((bar[0] - 3, bar[1] - 2, bar[0] + 1, bar[1] + 2), fill=DN); w = st.get("waist")
    fig, cx, x, up = st["her"]; up = round(up); ax = round(x - cx)
    if w: band(d, [bar, (ax + w[0] - 8, FL + 2 - 110 + w[1] - up)])
    im.paste(fig, (ax, FL + 2 - 110 - up if fig.height == 112 else FL + 1 - 84 - up), fig); d = ImageDraw.Draw(im)
    if w: p = (ax + w[0], FL + 2 - 110 + w[1] - up); band(d, [(p[0] - 8, p[1]), p, fist])
    elif st.get("slack"): k = st["slack"]; band(d, [(bar[0] + (fist[0] - bar[0]) * t / 10, bar[1] + (fist[1] - bar[1]) * t / 10 + k * 4 * (t / 10) * (1 - t / 10)) for t in range(11)])
    else: band(d, [bar, fist])
    m = ImageOps.mirror(pic); im.paste(m, (mx - (80 - 32), FL + 1 - 67), m); d = ImageDraw.Draw(im); d.rectangle((fist[0] - 2, fist[1] - 3, fist[0] - 1, fist[1] + 3), fill=(60, 60, 72)); return im


PJ = json.load(open(ROOT / "assets/sprites/people.json", encoding="utf8"))
def stepper(i):
    p = PJ["people"]["stepper_a"]["anims"]["board"]; n, c, N = PJ["cols"], PJ["cell"], PJ["cols"] * PJ["rows"]; k, f = divmod(p[i % len(p)], N)
    return washed(Image.open(ROOT / f"assets/sprites/people-{k}.png").crop((f % n * c, f // n * c, f % n * c + c, f // n * c + c)))
WOMAN = [stepper(i) for i in range(12)]
def run(x, t): return (her("run", int(t * 12.5)), 42, x, 0)
def story():
    """The three cases on one clock, 40 ms a picture."""
    out = []; dt = .04
    def man(t):                                    # low 1.2 s, up .55, high 1.5, down .55
        t %= 3.8
        return ("pull", 0) if t < 1.2 else ("pull", min(8, int((t - 1.2) / .55 * 9))) if t < 1.75 else ("pull", 8) if t < 3.25 else ("pull", 8 - min(8, int((t - 3.25) / .55 * 9)))
    for k in range(0, 46):                         # the hop over it, low
        t = k * dt; x = 118 + 140 * t; tj = t - .56; up = 350 * tj - 450 * tj * tj if 0 < tj < .778 else 0
        h = run(x, t) if not up > 0 else (her("rise" if tj < .3 else "apex" if tj < .5 else "fall", 0), 42, x, up); out.append(("hop the low one", dict(man=man(t if t < 1.1 else 1.1), her=h)))
    x = 118
    for k in range(0, 66):                         # the crawl, high
        t = k * dt; crawl = 190 < x < 306; x += (88 if crawl else 140) * dt; c = her("crawl", int(t * 20)) if crawl else None
        out.append(("crawl under the high one", dict(man=man(1.8 + min(t, 1.4)) if t < 1.9 else man(3.25 + t - 1.9), her=(c, 42, x, -1) if crawl else run(x, t))))
    x = 118; t = 0
    while x < 226: out.append(("run into it", dict(man=("pull", 0), her=run(x, t)))); x += 140 * dt; t += dt
    for k in range(34):                            # caught: on it goes slower and slower, then held, then back
        s = k * dt; x = 226 + 78 * (1 - math.exp(-s / .22)); i = min(11, 1 + int(s * 12)) if s < .92 else 6 + int(s * 14) % 6; j = min(5, 1 + int(s / .16))
        out.append(("run into it", dict(man=("tug", j), her=(STR[i], 72, x + (k % 2 if s > .6 else 0), 0), waist=WAIST[i])))
    for k in range(60):
        s = k * dt; u = min(1, s / .46); x = 304 - 124 * u; i = min(5, int(s / .1)) if s < .5 else 5; up = 22 * 4 * u * (1 - u); j = min(7, 5 + int(s / .12)); sit = [0, 0, 0, 1, 1, 1][i]
        out.append(("... and it slings her back", dict(man=("tug", j) if s < .36 else ("pull", 8), her=(mis("cart-bounce", i), 74, x, up + sit), slack=10 * math.cos(s * 16) * math.exp(-s * 3) if s < 1.2 else 0)))
    for k in range(72):                            # he eats: three bites, the band slack, her way free
        s = k * dt; i = int(s / .12); r, i = divmod(i, 8); r = min(2, r); x = 118 + 140 * max(0, s - .5)
        out.append(("a tangerine: he eats, her way is free", dict(man=("eat", i), bite=r + (i >= 5), her=run(x, s) if s > .5 and x < 420 else (her("stand", 0), 42, 118 if s <= .5 else 420, 0))))
    return out


def label(im, t, z=3): im = im.crop((18, 10, 470, 150)).resize((452 * z, 140 * z), 0); d = ImageDraw.Draw(im); d.rectangle((0, 0, d.textlength(t, font=F) + 16, 30), fill="white"); d.text((8, 3), t, fill="black", font=F); return im
if __name__ == "__main__":
    if "shoot" in sys.argv: shoot()
    base = Image.open(HERE / "aerobics-base.png").convert("RGB"); bases = []
    for w in WOMAN: b2 = base.copy(); b2.paste(w, (3692 - X0 - w.width // 2, FL + 1 - w.height), w); bases.append(b2)
    S = [(n, frame(bases[int(k * .04 * 8) % 12], s)) for k, (n, s) in enumerate(story())]; print(len(S))
    pick = [int(a) for a in sys.argv if a.isdigit()] or [24, 72, 145, 160, 178, 224, 252]
    ims = [label(S[i][1], S[i][0]) for i in pick]; o = Image.new("RGB", (ims[0].width, (ims[0].height + 6) * len(ims))); [o.paste(i, (0, k * (ims[0].height + 6))) for k, i in enumerate(ims)]; o.save(HERE / "aerobics-preview.png")
    import numpy as np; from collections import Counter
    L2 = [label(i, n, 2) for n, i in S]; cnt = Counter()                  # one palette: the commonest colours, then whatever is far from all of them (a small thing's own)
    for q in L2[::6]: cnt.update(map(tuple, np.array(q)[::2, ::2].reshape(-1, 3)))
    cols = np.array([c for c, k in cnt.most_common(8000) if k > 2], dtype=int); pal = [cols[0]]; far = np.abs(cols - cols[0]).sum(1)      # (each next the one farthest from all so far)
    while len(pal) < 255 and far.max() > 0: n = cols[far.argmax()]; pal.append(n); far = np.minimum(far, np.abs(cols - n).sum(1))
    P8 = Image.new("P", (1, 1)); P8.putpalette([int(v) for c in pal for v in c] + [0] * (768 - 3 * len(pal)))
    g = [q.quantize(palette=P8, dither=Image.Dither.NONE) for q in L2]; g[0].save(HERE / "aerobics-preview.gif", save_all=True, append_images=g[1:], duration=40, loop=0, disposal=1)
