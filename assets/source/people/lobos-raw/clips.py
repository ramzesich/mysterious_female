"""The bartender's and her clips, cleaned: clean/<layer>-<clip>/NN.png. His canvas 128 x 128 (the floor's line row 124, room x = x + 16): `him` (he with his blender and what is on him, cut
at the counter's top, row 82), `juice` (the drink in the air and on the floor, in front of her). Hers 96 x 96 (feet's row 91). One ramp of green for the drink in all."""
import shutil
from pathlib import Path
import numpy as np
from PIL import Image
from cut import load, parts, palette
from starts import H
OUT = H / "clean"; TOP = 82
RAMP = [(72, 112, 44), (112, 156, 44), (152, 196, 46), (184, 220, 72), (214, 236, 132)]; CUTS = (118, 152, 184, 212)
lum = lambda c: (c[..., 0] * 3 + c[..., 1] * 6 + c[..., 2]) / 10
def lime(c): return (c[..., 1] > c[..., 0] + 8) & (c[..., 1] > c[..., 2] + 45) & (c[..., 1] > 84)
def green(a, m):
    """The drink's pixels set on the one ramp by their lightness."""
    a = a.copy(); i = np.searchsorted(CUTS, lum(a.astype(int)) * 1.0); a[m] = np.array(RAMP, np.uint8)[i][m]; return a
def ground(a, g):
    c = a.astype(int); g = np.array(g); return (np.abs(c - g).sum(-1) < 90) | ((c[..., 2] > c[..., 0] + 70) & (c[..., 2] > c[..., 1] + 60) if g[2] > 200 else (c[..., 1] > c[..., 0] + 90) & (c[..., 1] > c[..., 2] + 60))
def snap(a, m, pal):
    c = a[m].astype(int); d = ((c[:, None] - pal[None]) ** 2 * np.array([2, 4, 3])).sum(-1); a = a.copy(); a[m] = pal[d.argmin(1)]; return a
PAL = palette(*[H / f"starts/k-{n}.png" for n in ("base", "press", "hold")])
PAL = np.array([p for p in PAL if not (p[1] > p[0] + 8 and p[1] > p[2] + 20)])
B = load(H / "starts/k-base.png"); BOX = (slice(62, 82), slice(66, 84))                 # (the blender's place)
def blender(full=True):
    """Its own picture, once: RGBA of the canvas; emptied, two rows of drink left on the jug's floor."""
    g = ground(B, (0, 200, 60)); m = np.zeros((128, 128), bool); m[BOX] = ~g[BOX]; l = lime(B.astype(int)) & m; a = green(B, l)
    if not full:
        ys = np.where(l)[0]; m &= ~(l & (np.arange(128)[:, None] < ys.max() - 1))
    return np.dstack((a, np.where(m, 255, 0).astype(np.uint8)))
FULL, EMPTY = blender(), blender(False)
def over(*L):
    o = Image.new("RGBA", (L[0].shape[1], L[0].shape[0]))
    for a in L: o.alpha_composite(Image.fromarray(a))
    return np.array(o)
def rgba(a, m): return np.dstack((a, np.where(m, 255, 0).astype(np.uint8)))
def skin(c): return (c[..., 0] > c[..., 2] + 50) & (c[..., 0] > c[..., 1] + 25) & (c[..., 0] > 120)
def near(m, n=1):
    for _ in range(n): q = m.copy(); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; m = q
    return m
def him(n, i, keep=1, g=(0, 200, 60), drink=False):
    """He alone off the ground, the blender's place cleared but for his hand; specks gone. (bottle, if in the air, kept: the two largest)"""
    a = load(H / f"tries/{n}/{i:02d}.png"); m = ~ground(a, g); m[TOP:] = False; c = a.astype(int)
    hand = near(skin(c), 1) & (skin(c) | (c.max(2) < 75)); b = np.zeros_like(m); b[BOX] = True; b[:, :68] = False
    m &= ~b | hand; m &= ~((np.arange(128)[None] >= 84))
    q = np.zeros_like(m)
    for p in parts(m)[:keep]:
        for y, x in p: q[y, x] = True
    return a, q
def put(layer, n, k, o): d = OUT / f"{layer}-{n}"; d.mkdir(parents=True, exist_ok=True); Image.fromarray(o).save(d / f"{k:02d}.png")
def hugged(a, m):
    """The bottle hugged (fumble 16) with the wide eyes of fumble 8, whose own bottle's neck stood over his mouth."""
    b, n = him("fumble", 8); a, m = a.copy(), m.copy(); a[53:67, 40:58] = b[52:66, 40:58]; m[53:67, 40:58] = n[52:66, 40:58]; return a, m
def glass(o, level, up=9, x0=54):
    """His glass on the counter before him, by rule: `level` rows of juice in it; `up`: rows of it over the counter (coming up from under it)."""
    o = o.copy(); h = 9
    for r in range(up):
        for c in range(7):
            if c in (0, 6) or r == h - 1: col = (214, 218, 222) if c == 0 or r == h - 1 else (164, 170, 178)
            elif r >= h - 1 - level: col = (246, 160, 44) if r > h - 1 - level else (255, 204, 96)
            else: continue
            o[TOP - up + r, x0 + c] = (*col, 255)
    return o
def unglass(a, m, i, n):
    """The generated glass and the stream over it out: his apron's and shirt's own pixels of the still there."""
    s = load(H / "starts/k-base.png"); a, m = a.copy(), m.copy(); z = (slice(72, 82), slice(52, 62)); a[z] = s[z]; m[z] = ~ground(s, (0, 200, 60))[z]
    c = a.astype(int); st = np.zeros_like(m); st[71 if n == "squeeze" or i < 5 else 62:73, 55:60] = True; a[st & (c[..., 0] > 130) & (c[..., 1] > 80)] = (44, 46, 52)
    red = (c[..., 0] > 140) & (c[..., 1] < 110) & (c[..., 2] < 120) & (c[..., 0] > c[..., 1] + 70); red[:70] = False; red[:, :42] = red[:, 60:] = False; a[red] = (c[red] * np.array([0.72, 0.4, 0.5])).astype(np.uint8)
    return a, m
def clip(n, frames, keep=None):
    for k, i in enumerate(frames):
        a, m = him(n, abs(i), (keep or {}).get(i, 1))
        if i < 0: a, m = hugged(*him(n, 16))
        if n in ("squeeze", "nod"): a, m = unglass(a, m, i, n)
        o = over(FULL, rgba(snap(a, m, PAL), m))
        if n == "squeeze": o = glass(o, {10: 1, 11: 2, 15: 4, 16: 5}.get(i, 0), {0: 3, 3: 7}.get(i, 9))
        if n == "nod": o = glass(o, 6)
        if n == "squeeze" and i >= 10 or n == "nod" and i < 1: o[72:TOP - 3, 57] = (246, 160, 44, 255)
        put("him", n, k, o)
def shift(y, x, n, i):
    """The drink falling aft moved off the pinata, more as it falls."""
    if x < 88: return x
    return x - {("fall", 0): 0, ("fall", 1): 5, ("fall", 2): 10, ("fall", 3): 14}.get((n, i), 18)
def filled(l, y0):
    """The holes inside the drops below row y0 (their highlights, pale on the counter's own colours)."""
    from cut import flood
    q = np.zeros_like(l); q[y0:] = ~l[y0:] & ~flood(l)[y0:]; return q
def wet(n, frames, k0=0):
    """The burst and the fall: him, and the drink in the air apart."""
    for k, i in enumerate(frames):
        a = load(H / f"tries/{n}/{i:02d}.png"); c = a.astype(int); g = ground(a, (50, 110, 235)); l = lime(c) & ~g
        man = ~g; man[TOP:] = False; bl = np.zeros_like(man); bl[BOX] = True; bl[:, :68] = False; hand = near(skin(c), 1) & (skin(c) | (c.max(2) < 75))
        man &= ~l; man &= ~bl | hand; man[:, 84:] = False; P = parts(man); body = np.zeros_like(man)
        pale = lambda p: (lambda v: v[1] >= v[0] - 34 and v[1] > v[2] + 14 and sum(v) > 480)(np.mean([c[q] for q in p], 0))
        for j, p in enumerate(P):
            if j == 0 or (len(p) > 2 and not pale(p) and max(y for y, _ in p) > 54 and max(x for _, x in p) < 72):
                for y, x in p: body[y, x] = True
        drink = ~g & ~body & ~bl; drink[TOP:, 24:90] = False; l |= drink; l |= filled(l, TOP)
        box = near(body, 2); box[:, 68:] = False; on = np.zeros_like(man); fly = np.zeros_like(man); lo = l.copy(); lo[BOX[0], 68:82] = False
        for p in parts(lo):
            ys, xs = zip(*p); mid = np.mean(xs); touch = sum(box[q] for q in p) / len(p)
            t = on if (touch > 0.3 or (n == "fall" and i >= 4 and 30 < mid < 76 and max(ys) < 70)) else fly
            for q in p: t[q] = True
        # (a blob touching him in the fountain's column stays the fountain's)
        man = body | on; a = green(a, l); s = snap(a, body & ~on, PAL)
        jug = FULL if (n, i) in (("burst", 0), ("burst", 1)) else EMPTY
        j = rgba(a, l & bl) if n == "burst" or i < 3 else np.zeros((128, 128, 4), np.uint8)
        put("him", "wet", k + k0, over(j, jug, rgba(s, man)))
        o = np.zeros((128, 128, 4), np.uint8)
        for p in parts(fly):
            x0 = max(x for _, x in p); d = x0 - shift(0, x0, n, i) if np.mean([x for _, x in p]) > 88 else 0
            for y, x in p: o[y, x - d] = (*a[y, x], 255)
        put("juice", "wet", k + k0, o)
HP = palette(H / "starts/her-stand.png", H / "starts/her-run1.png", H / "starts/her-run3.png", H / "starts/her-run5.png")
LINE = np.array(min(HP.tolist(), key=sum))
def her(n, frames, ease=True):
    for k, i in enumerate(frames):
        a = load(H / f"tries/{n}/{i:02d}.png"); c = a.astype(int); g = ground(a, (50, 110, 235)); m = ~g; l = lime(c) & m
        P = parts(m); q = np.zeros_like(m)
        for j, p in enumerate(P):
            if j == 0 or any(l[t] for t in p): 
                for t in p: q[t] = True
        a = green(a, l & q); w = q & ~l; a = snap(a, w, HP) if i == 0 and n != "g-drip" else a
        c = a.astype(int); red = w & (c[..., 0] > c[..., 2] + 18) & (c.max(2) < 132) & (c[..., 1] < 75); tie = np.zeros_like(red); tie[36:56, 46:56] = True
        if n == "g-drip" or i >= 5: a[red & ~tie] = LINE
        put("her", n, k, rgba(a, q))
if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    clip("toss", range(16), {i: 2 for i in range(4, 13)}); clip("press", range(9)); clip("fumble", (0, 1, 2, 3, 4, 5, 6, -8, 16, 17, 18, 19), {2: 2, 3: 2, 4: 2}); clip("hold", (0, 1, 2, 3, 8)); clip("squeeze", (0, 3, 4, 5, 6, 10, 11, 15, 16)); clip("nod", (0, 5, 6, 7, 8, 9))
    wet("burst", range(9)); wet("fall", range(1, 17), 9)
    her("g-stand", (0, 1, 3, 4, 5, 6, 7, 8)); [her(f"g-run{n}", range(9)) for n in (1, 3, 5, 7)]; her("g-drip", range(16))
