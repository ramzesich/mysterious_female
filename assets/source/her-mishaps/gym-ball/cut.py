"""Her frames cut out of the four clips (tries/tip, swing, fall, lie): the green and the ball's disc out, loose specks out, her standing foot on the ball's top (row 81) in every frame of the balance, her back on the floor's last row (105) once she lies (the lowest row of 40 px or more); on the game's palette, her blouse's blues
grey, as the sheet's build does. clip/00.png to 32.png, 128 x 106 (her middle column 52, the foot of the canvas the floor): 0-5 tip, 6-13 swing, 14-24 fall, 25-32 her legs swaying. Prints each frame's rows; tries/cut.png all of them."""
import shutil, sys
import numpy as np
from PIL import Image, ImageDraw
from sets import H, G, BALL, FLOOR, R, her
sys.path.insert(0, str(R / "tools")); from palettize import palettize, blouse_grey
SEQ = [("tip", i) for i in range(3, 9)] + [("swing", i) for i in range(1, 9)] + [("fall", i) for i in range(2, 13)] + [("lie", i) for i in range(1, 9)]
def parts(m):
    m = m.copy(); out = []
    for y, x in zip(*np.where(m)):
        if not m[y, x]: continue
        q, st = [], [(y, x)]; m[y, x] = False
        while st:
            v, u = st.pop(); q.append((v, u))
            for b in range(max(0, v - 1), min(m.shape[0], v + 2)):
                for c in range(max(0, u - 1), min(m.shape[1], u + 2)):
                    if m[b, c]: m[b, c] = False; st.append((b, c))
        out.append(q)
    return out
def cut(c, i):
    a = np.array(Image.open(H / f"tries/{c}/{i:02d}.png").convert("RGB")).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    green = (g - np.maximum(r, b)) > 40; mag = (np.minimum(r, b) - g > 90) & (np.abs(r - b) < 90); m = ~green & ~mag
    if c in ("tip", "swing") or c == "fall" and i == 2: m[82:] = False                           # (under her sole: the ball's, its rim's leftovers)
    if c in ("fall", "lie") and i > 2: m[:, 98:] = False                                       # (ahead of her shoes: the ball's highlights)
    ps = sorted(parts(m), key=len); k = np.zeros_like(m)
    for q in ps:
        if q is ps[-1]: k[tuple(np.array(q).T)] = True
    spill = k & (g > np.maximum(r, b)); a[..., 1][spill] = np.maximum(r, b)[spill]
    ys, _ = np.where(k); low = ys.max(); want = 81 if c in ("tip", "swing") or (c, i) == ("fall", 2) else 105 if c == "lie" or i == 9 or i == 12 else low
    # (Lying: her back and her arm on the floor, the lowest row as wide as she is; not the tips of her hair, which hung 3 px under them, so that she hovered (the user, 2026-12-19). What of her hair would go under the floor lies on it.)
    if c == "lie" or (c, i) == ("fall", 12): low = max(y for y in range(k.shape[0]) if k[y].sum() >= 40)
    o = np.dstack((a, k * 255)).astype(np.uint8); o = np.roll(o, want - low, 0); under = o[FLOOR:, :, 3].any(0); o = o[:FLOOR]
    if c == "lie" or (c, i) == ("fall", 12): m = under & (o[-1, :, 3] > 0); o[-1, m, :3] = (46, 34, 47)
    return Image.fromarray(o), low, want
if __name__ == "__main__":
    D = H / "clip"; shutil.rmtree(D, ignore_errors=True); D.mkdir(); W = Image.new("RGB", (128 * 3 * 8, 124 * 3 * 5), (126, 140, 150)); d = ImageDraw.Draw(W)
    for n, (c, i) in enumerate(SEQ):
        im, low, want = cut(c, i); im = palettize(im); im = blouse_grey(im) or im; im.save(D / f"{n:02d}.png"); x, y = n % 8 * 384, n // 8 * 372; d.text((x + 4, y + 2), f"{n}: {c} {i}  {low}>{want}", "black"); q = im.resize((384, 318), 0); W.paste(q, (x, y + 20), q)
    W.save(H / "tries/cut.png")
