"""The violinist's frames mended and cut out of the green, into ../violinist/ (80 x 80 each, her body's middle the picture's, the
floor its foot): stand.png, back.png, walk/ (gliding, a whole bow down and up), play/ (the same from behind), note/ (the bow slips,
her eyes fly open), bat/ (the bow drawn back and flicked out ahead).

By rule: the ground keyed; specks apart from her gone; a pupil in her startled eyes; the bow seen from behind never longer than the
bow is (it grew to half her height). Two frames give way to their neighbours: the flick's streaked one (6), a fringed braid (note 14)."""
import shutil
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; OUT = H.parent / "violinist"
BOW = 19                                    # px of bow past the violin, seen from behind


def comps(m):
    """Labels of the joined pieces of a mask (8 ways), and their sizes."""
    lab = np.zeros(m.shape, int); sizes = [0]
    for s in zip(*np.where(m)):
        if lab[s]: continue
        n = len(sizes); lab[s] = n; todo = [s]; k = 0
        while todo:
            y, x = todo.pop(); k += 1
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    q = y + dy, x + dx
                    if 0 <= q[0] < m.shape[0] and 0 <= q[1] < m.shape[1] and m[q] and not lab[q]: lab[q] = n; todo.append(q)
        sizes.append(k)
    return lab, sizes


def cut(path, kind, k):
    a = np.array(Image.open(path).convert("RGB")).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    on = ~(g - np.maximum(r, b) > 60)
    tint = on & (g > np.maximum(r, b) + 14)
    a[tint, 1] = np.maximum(r, b)[tint]
    lab, sizes = comps(on); big = int(np.argmax(sizes)); gone = 0
    for n in range(1, len(sizes)):
        if n != big and (sizes[n] < 14 or kind == "play"): on[lab == n] = False; gone += sizes[n]
    if kind == "play":
        # The bow: what is up and left of the violin's top, a line; cut at its length from where it meets the violin.
        Y, X = np.mgrid[:88, :88]; line = on & (Y < 36) & (X < 43 - np.clip((Y - 20) // 4, 0, 0))
        hair = (a[..., 0] > 150) & (a[..., 1] < 90)
        line &= ~hair & (X + (Y - 14) * 0 < 41)
        if line.any():
            ys, xs = np.where(line); j = np.argmax(ys); y0, x0 = ys[j], xs[j]
            far = line & (np.hypot(Y - y0, X - x0) > BOW); on &= ~far
            rest = line & ~far; d = np.where(rest, np.hypot(Y - y0, X - x0), -1)
            if far.any(): a[d > d.max() - 2.2] = (70, 34, 30)
    if kind == "note":
        # Her open eye: the white in her face; its fore part the pupil.
        f = on[22:34, 30:46] & (a[22:34, 30:46].min(2) > 170) & (a[22:34, 30:46, 2] > 185)
        l2, s2 = comps(f)
        for n in range(1, len(s2)):
            ys, xs = np.where(l2 == n)
            if s2[n] >= 3 and xs.min() + 30 > 36:
                for y in sorted(set(ys))[:2] if len(set(ys)) < 3 else sorted(set(ys))[1:3]: a[22 + y, 30 + xs[ys == y].max()] = (28, 40, 84)
    out = np.zeros((88, 88, 4), np.uint8); out[..., :3] = np.clip(a, 0, 255); out[..., 3] = on * 255; out[~on] = 0
    mid = 48 if kind in ("play", "back") else 39
    c = Image.new("RGBA", (80, 80)); c.paste(Image.fromarray(out), (40 - mid, -4))
    return c, gone


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    for kind, src, ks in (("walk", "walk-s21", range(16)), ("play", "back-s5", range(16)), ("note", "note-s21", [*range(14), 15]), ("bat", "bat-s21", [*range(6), 7, 7, 8, 9, 10, 11])):
        (OUT / kind).mkdir(parents=True)
        for i, k in enumerate(ks):
            im, gone = cut(H / "tries" / src / f"{k:02d}.png", kind, k); im.save(OUT / kind / f"{i}.png")
            if gone: print(kind, i, "specks", gone, end="; ")
    print(); shutil.copy(OUT / "walk" / "0.png", OUT / "stand.png"); shutil.copy(OUT / "play" / "0.png", OUT / "back.png")
