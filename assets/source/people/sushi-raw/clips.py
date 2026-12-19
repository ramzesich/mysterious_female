"""The Sushi Bar's three, their clips from the raw frames (tries/): each frame the still's own pixels but for what truly moves, in the still's own colours, cut off the green, 80 x 80, the floor its foot: ../sushi_master/ (mirrored: people are kept facing east;
10 px up behind the counter, what it hides a plain block), ../sushi_tourist/ (with his stool, his plate), ../sushi_expert/ (as drawn, facing west; her stool, plate, tower).
His piece of sushi that slips is laid by rule: out of the sticks, over his hand, down on the plate. The trade (src/world/topdeck.js `SUSHI`): `take` and `take-back`, `give` and `give-back` (the flamingo on his palm), `catch` and `catch-back`; the hands measured: python clips.py prints them."""
import shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; R = H.parents[3]; sys.path.insert(0, str(H.parent / "lobos-raw"))
from cut import parts
from still import G, INK
sys.path.insert(0, str(R / "tools"))
styled = lambda a: a                                                                    # (their own painted colours, as the dining rooms' beside them: the user, 2026-12-19; `tools/house_style.py` on them till then)
Gr = np.array(G); SET = {n: np.array(Image.open(H / f"set-{n}.png").convert("RGB")) for n in ("chef", "man", "lady", "palm", "catch")}
ground = lambda a: np.abs(a.astype(int) - Gr).sum(-1) < 12
def pal(a): return np.unique(a[~ground(a)].reshape(-1, 3), axis=0).astype(int)
def raw(clip, i):
    """A raw frame on the one green: its blends off the outlines."""
    a = np.array(Image.open(H / f"tries/{clip}/{i:02d}.png").convert("RGB")).astype(int); d = a[..., 1] - np.maximum(a[..., 0], a[..., 2]); g = d > 70; t = ~g & (d > 8); a[t] = np.minimum(a[t], np.maximum(a[t, 0], a[t, 2])[:, None]); a[g] = G; return a
def snap(a, p):
    m = ~ground(a); c = a[m]; a = a.copy(); a[m] = p[(((c[:, None] - p[None]) ** 2) * np.array([2, 4, 3])).sum(-1).argmin(1)]; return a
def onto(a, s, thr=70, least=4):
    """`a` on the still `s`: only what differs, in pieces of some size."""
    o = s.astype(int).copy()
    for q in parts(np.abs(a - s).sum(-1) > thr):
        if len(q) >= least:
            for k in q: o[k] = a[k]
    return o
def specks(a, n=5):
    for q in parts(~ground(a)):
        if len(q) < n:
            for k in q: a[k] = G
    return a
def nigiri(a, x, y, fish="O", lit="o"): a[y, x:x + 4] = INK[fish]; a[y, x + 1] = INK[lit]; a[y + 1, x:x + 4] = INK["W"]; a[y + 2, x:x + 4] = INK["w"]
# ---- the master
BODY = (236, 238, 238)
def chef(clip, i):
    s = SET["chef"]; end = {"palm": "palm", "catch": "catch"}.get(clip)
    if i == 0: a = s.astype(int).copy()
    elif end and i == 12: a = SET[end].astype(int).copy()
    else: a = snap(raw(clip, i), pal(s[:56])); a = onto(a, (SET[end] if end and i >= 8 else s), 60, 3)
    a = a.copy(); a[55:] = G
    if clip == "catch" and i == 7: a[23:, :30] = G; a[:, :25] = G                          # (the blur of his hand)
    if clip == "catch" and i in (2, 3): a[:33, :38] = G
    a[:, 68:] = G; a = specks(a, 14); return a
def nod(a): b = a.copy(); b[24:46, 38:60] = a[23:45, 38:60]; return b
def warm(a):
    """The green ground's light off his white jacket (teal) and off his arm (olive)."""
    a = a.copy(); R, g, b = a[..., 0], a[..., 1], a[..., 2]; m = ~ground(a); teal = m & (g > R + 6) & (b < g + 26); v = a[teal].mean(-1); a[teal] = np.stack((v * 1.12, v * 1.07, v), -1).clip(0, 255)
    olive = m & (g > R * 0.86) & (g - b > 36); a[olive] = np.stack((np.full(olive.sum(), 232), np.full(olive.sum(), 168), np.full(olive.sum(), 128)), -1); return a
def cell_chef(a, bird=None):
    a = warm(a); a = with_bird(a, bird) if bird else a.copy(); a[55:86, 36:60] = BODY; r = np.dstack((a, np.where(ground(a), 0, 255))).astype(np.uint8)[6:86, 8:88]; return Image.fromarray(r[:, ::-1])
def flamingo():
    from PIL import ImageOps
    return np.array(Image.open(R / "assets/source/things/sardine-case.png").convert("RGBA"))      # (facing west, as he gives)
PALM = {12: (23, 44), 7: (23, 48), 6: (30, 53)}                                         # his open hand's middle and its top row in the set's px, by raw frame
def with_bird(a, i):
    b = flamingo(); x, y = PALM[i]; h, w = b.shape[:2]; x0, y0 = x - w // 2 + 1, y + 7 - h; o = a.copy()
    for v in range(h):
        for u in range(w):
            if b[v, u, 3] and y0 + v < 55: o[y0 + v, x0 + u] = b[v, u, :3]
    return o
# ---- the tourist
def fit():
    s, a = SET["man"].astype(float), raw("man", 19).astype(float); m = ~ground(SET["man"]) & ~ground(a.astype(int)); m[:, 36:] = False; m[:8] = False; return [np.polyfit(a[m][:, c], s[m][:, c], 1) for c in range(3)]
FIT = fit()
TIP = {3: ((39, 30, 39, 24), (41, 30, 40, 24), (38, 21))}
STK, STKD = (226, 176, 112), (168, 112, 68)
PIECE = {0: (42, 34), 1: (42, 33), 2: (40, 30), 3: (38, 21), 4: (35, 27), 5: (32, 25)}
def line(a, l, c):
    x0, y0, x1, y1 = l; n = max(abs(x1 - x0), abs(y1 - y0))
    for k in range(n + 1): a[round(y0 + (y1 - y0) * k / n), round(x0 + (x1 - x0) * k / n)] = c
def man(i, piece="held"):
    """His raw frame i; `piece`: held in the sticks, None, or (x, y) where it flies."""
    s = SET["man"]; i = 0 if i == 20 else i
    if i == 0: a = s.astype(int).copy(); a[30:38, 42:47] = G
    else:
        a = raw("man", i); m = ~ground(a)
        for c in range(3): a[..., c] = np.where(m, np.clip(np.polyval(FIT[c], a[..., c]), 0, 255), a[..., c])
        a = snap(a, pal(s)); a[:, 46:] = G
        if i in PIECE: x, y = PIECE[i]; a[y:y + 3, x:x + 4] = G
        if i in (18, 19): a[34:40, 41:46] = G
        Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; pale = ~ground(a) & (a.min(-1) > 150) & (a.max(-1) - a.min(-1) < 52) & (X >= 33) & (Y > 14) & (Y < 37)      # (its own piece, not where ours is; the tips of the sticks, left white)
        if i >= 12: a[26:38, 42:] = G
        if i in (1, 2, 3, 4, 5):
            for q in parts(pale):
                y0, y1, x0, x1 = min(p[0] for p in q) - 3, max(p[0] for p in q), min(p[1] for p in q) - 1, max(p[1] for p in q) + 1; f = (Y >= y0) & (Y <= y1) & (X >= x0) & (X <= x1) & (a[..., 0] > 200) & (a[..., 2] < 120) & (X > 34); a[f] = G
            a[pale] = G
        elif i >= 9: a[pale & (X < 42)] = STK
        if i in TIP: a[:28 if i == 3 else 24, 36:46] = G; line(a, TIP[i][0], STK); line(a, TIP[i][1], STKD)
        a = onto(a, s, 100, 3) if i in (1, 2, 3, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19) else a; a[40:, 33:46] = s[40:, 33:46] if i not in (6, 7, 8) else a[40:, 33:46]; a[46:, :] = s[46:, :]
        if i > 0: a[34:37, 42:46] = np.where(ground(s)[34:37, 42:46, None] | True, np.where(np.abs(a[34:37, 42:46] - s[34:37, 42:46]).sum(-1)[..., None] < 12, Gr, a[34:37, 42:46]), G)
    # (the counter is the room's own: only his plate and its two pieces kept)
    k = np.zeros(a.shape[:2], bool); k[42:, 33:] = True; a[k] = G; a[40, 38:58] = G; a[40, 40:57] = (236, 238, 240); a[41, 41:56] = (150, 158, 170); a[41, 36:41] = a[41, 56:60] = G; a[35:40, 46:] = G; nigiri(a, 47, 37); nigiri(a, 52, 37, "O", "o"); a[37, 52:56] = (200, 60, 56); a[37, 53] = (226, 110, 96)
    a[:, 58:] = G; a = specks(a, 3)
    p = PIECE.get(i) if piece == "held" else piece
    if p: nigiri(a, *p)
    return a
def cell_side(a, x0=0):
    a = styled(a); r = np.dstack((a, np.where(ground(a), 0, 255))).astype(np.uint8); c = np.zeros((80, 80, 4), np.uint8); c[8:80, 4:76] = r; return Image.fromarray(c)
# ---- the expert
def lady(i):
    s = SET["lady"]
    if i in (0, 16): a = s.astype(int).copy()
    else:
        a = snap(raw("lady", i), pal(s)); f = a[21:24, 45:50]; o = (f[..., 0] - f[..., 2] > 110); f[o] = (248, 210, 184); a = onto(a, s, 60, 2); a[46:] = s[46:]
        if i == 15: a[33:36, 38:41] = np.where((a[33:36, 38:41, 1] > a[33:36, 38:41, 0] + 20)[..., None], (10, 10, 14), a[33:36, 38:41])
    k = np.zeros(a.shape[:2], bool); k[42:, :38] = True; k[40:, :27] = False
    keep = a.copy(); a[42:, :37] = G; a[22:40, :27] = s[22:40, :27]; a[:22, :27] = np.where(ground(s)[:22, :27, None], Gr, s[:22, :27]); a[40, 10:27] = s[40, 10:27]; a[41, 10:27] = s[41, 10:27]
    a[:, :10] = G; return specks(a, 3)
OUT = {"sushi_master": {}, "sushi_tourist": {}, "sushi_expert": {}}
def build():
    c = lambda clip, *L: [cell_chef(chef(clip, i)) for i in L]
    press = c("press", *[0] * 6, 1, 2, 2, 3, 3, 4, 5, 6, 7, 8, 9, 9, 10, 11, 12, 13, 13, 14, 15, 15, 16, 17, 18, 19, *[0] * 4)
    s0, n = chef("palm", 0), nod(chef("palm", 0)); up = c("palm", 2, 3, 4)
    OUT["sushi_master"] = dict(press=press, set=[cell_chef(q) for q in (s0, s0, s0, n, n, s0, n, n, s0, s0)] + up + [up[2]] * 7 + up[::-1] + [cell_chef(s0)] * 5,
        take=c("palm", 0, 2, 3, 4, 6, 7, 12, 12, 12), **{"take-back": c("palm", 12, 7, 6, 4, 4)}, give=c("palm", 4, 4) + [cell_chef(chef("palm", i), i) for i in (6, 7, 12, 12)], **{"give-back": c("palm", 12, 7, 6, 4, 4, 3, 2, 0)},
        catch=c("catch", 2, 6, 7, 8, 12, 12, 12), **{"catch-back": c("catch", 12, 6, 4, 4)})
    # his try: up with great care, open wide, and out it shoots, over his hand, onto the plate; he looks at it, and takes it up again
    fly = [(37, 23), (39, 20), (41, 20), (42, 23), (43, 28), (43, 34), (42, 37)]; D = (42, 37)
    slip = [man(0)] * 5 + [man(1), man(1), man(2), man(2), man(3), man(3), man(4), man(4), man(4)] + [man(4, fly[0]), man(4, fly[1]), man(4, fly[2]), man(4, fly[3]), man(3, fly[4]), man(3, fly[5]), man(11, (42, 36)), man(12, D), man(13, D), man(13, D), man(13, D), man(13, D), man(15, D), man(15, D), man(17, D), man(19, D), man(19, (42, 36)), man(0, (42, 35))] + [man(0)] * 3
    eat = [man(0)] * 4 + [man(1), man(2), man(2), man(3), man(4), man(5), man(5), man(6, (31, 25)), man(7, None), man(8, None), man(8, None), man(9, None), man(10, None), man(11, None), man(12, None)] + [man(k, None) for k in (13, 13, 14, 14, 16, 16, 13, 13, 14, 14, 16, 16, 15, 17)]
    def pulled(i, x, y):                                                                # (the next piece, from behind the nearer of the two)
        a = man(i, None); t = a[37:40, 47:51].copy(); nigiri(a, x, y); a[37:40, 47:51] = t; return a
    eat += [pulled(19, 45, 37), pulled(19, 43, 37), pulled(19, 42, 36), man(0, (42, 35))] + [man(0)] * 2
    OUT["sushi_tourist"] = dict(slip=[cell_side(q) for q in slip], eat=[cell_side(q) for q in eat])
    OUT["sushi_expert"] = dict(eat=[cell_side(lady(i)) for i in (0, 0, 1, 2, 2, 3, 4, 5, 5, 6, 6, 7, 7, 8, 9, 10, 10, 11, 12, 13, 14, 15, 0, 0)])
    for who, L in OUT.items():
        o = H.parent / who; shutil.rmtree(o, ignore_errors=True); o.mkdir()
        for n, fr in L.items():
            (o / n).mkdir(); [f.save(o / n / f"{k}.png") for k, f in enumerate(fr)]
        next(iter(L.values()))[0].save(o / "stand.png"); print(who, {n: len(f) for n, f in L.items()})
def sheet():
    from PIL import ImageDraw, ImageFont
    F = ImageFont.truetype("arial.ttf", 15); rows = [(w, n, f) for w, L in OUT.items() for n, f in L.items()]; Z, N = 2, 11; tot = sum(-(-len(f) // N) for _, _, f in rows); o = Image.new("RGB", (80 * Z * N, tot * (64 * Z + 18)), (96, 100, 112)); d = ImageDraw.Draw(o); y = 0
    for w, n, f in rows:
        for k, q in enumerate(f):
            if k % N == 0 and k: y += 64 * Z + 18
            if k % N == 0: d.text((4, y), f"{w} {n} {k}", "white", F)
            t = q.crop((0, 0 if w == "sushi_master" else 16, 80, 64 if w == "sushi_master" else 80)).resize((80 * Z, 64 * Z), 0); o.paste(t, (k % N * 80 * Z, y + 18), t)
        y += 64 * Z + 18
    o.save(H / "tries/clips.png"); print(o.size)
def measures():
    """The trade's numbers for `SUSHI`: px ahead of his middle, px up from his feet."""
    x, y = PALM[12]; h, w = flamingo().shape[:2]; print("palm", [47 - x, 86 - y], "palmBack", [[47 - PALM[i][0], 86 - PALM[i][1]] for i in (12, 7, 6)], "tin", dict(left=48 - (x - w // 2 + 1) - w, w=w, bottom=86 - (y + 7)))
if __name__ == "__main__": build(); sheet(); measures()
