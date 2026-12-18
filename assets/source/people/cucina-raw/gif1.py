"""Both loops in La Cucina at the game's pace (a preview): a GIF of the room, one of each close up, and every frame on a sheet."""
import os
from PIL import Image, ImageDraw, ImageOps
from clips import CLIPS, CYCLE, X0, H
from place1 import now, T
def track(who):
    out = []
    for n, k in CYCLE[who]:
        fps = CLIPS[who][n][2]
        for _ in range(k):
            for i in range(len(CLIPS[who][n][1])): out.append((n, i, round(100 / fps)))       # (hundredths)
    return out
base = now.copy()
for who, mid in (("lady", 187), ("man", 394)):
    s = -1 if who == "lady" else 1; x0 = mid - 33 if s < 0 else mid + 2; box = (x0, 129, x0 + 31, 176); base.paste(ImageOps.mirror(now.crop((2 * mid - box[2], 129, 2 * mid - box[0], 176))), box[:2])
pic = {(w, n, i): Image.open(H.parent / f"cucina_{w}" / n / f"{i}.png") for w in CLIPS for n in CLIPS[w] for i in range(len(CLIPS[w][n][1]))}
tr = {w: track(w) for w in CLIPS}; L = {w: sum(t[2] for t in tr[w]) for w in tr}; print({w: v / 100 for w, v in L.items()})
def at(w, t):
    t %= L[w]
    for n, i, d in tr[w]:
        if t < d: return n, i
        t -= d
def scene(t):
    b = base.copy()
    for w, mid in (("lady", 187), ("man", 394)): p = pic[(w, *at(w, t))]; b.paste(p, (mid - 64 + X0[w], 96), p)
    return b
if __name__ == "__main__":
    ev = sorted({round(s + r * L[w]) for w in tr for r in range(3) for s in [sum(t[2] for t in tr[w][:k]) for k in range(len(tr[w]))]}); END = 2 * L["lady"]; ev = [e for e in ev if e < END]
    for name, crop, z in (("cucina-loops", (90, 55, 480, 200), 2), ("cucina-lady", (140, 110, 230, 182), 6), ("cucina-man", (350, 110, 440, 182), 6)):
        F = [scene(e).crop(crop) for e in ev]; keep = [0] + [i for i in range(1, len(F)) if F[i].tobytes() != F[i - 1].tobytes()]
        times = [ev[i] for i in keep] + [END]; G = [F[i].resize([v * z for v in F[i].size], 0) for i in keep]
        G[0].save(T + name + ".gif", save_all=True, append_images=G[1:], duration=[max(20, (b - a) * 10) for a, b in zip(times, times[1:])], loop=0, disposal=1); print(name, len(G))
    ks = list(pic); o = Image.new("RGB", (9 * 220, ((len(ks) + 8) // 9) * 236), (14, 14, 20)); d = ImageDraw.Draw(o)
    for j, (w, n, i) in enumerate(ks):
        b = base.copy(); p = pic[(w, n, i)]; mid = 187 if w == "lady" else 394; b.paste(p, (mid - 64 + X0[w], 96), p); x = mid - 40 if w == "lady" else mid - 14
        o.paste(b.crop((x, 122, x + 54, 178)).resize((216, 224), 0), (j % 9 * 220, j // 9 * 236 + 12)); d.text((j % 9 * 220, j // 9 * 236), f"{w} {n} {i}", fill=(255, 214, 80))
    o.save(T + "cucina-frames.png")
