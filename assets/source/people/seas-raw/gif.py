"""Both loops in the room at the game's pace (a preview): gif.py <place.py's folder>: the room, each close up, every frame on a sheet."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
from clips import CLIPS, CYCLE, OUT, H
from place import scene, MIDS
T = Path(sys.argv[1]); bare = Image.open(T / "fwd-bare.png").convert("RGB")
def track(w): return [(n, i, round(100 / CLIPS[w][n][1])) for n, k in CYCLE[w] for _ in range(k) for i in range(len(CLIPS[w][n][0]))]
pic = {(w, n, i): Image.open(H.parent / OUT[w] / n / f"{i}.png") for w in CLIPS for n in CLIPS[w] for i in range(len(CLIPS[w][n][0]))}
tr = {w: track(w) for w in CLIPS}; L = {w: sum(t[2] for t in tr[w]) for w in tr}; print({w: v / 100 for w, v in L.items()})
def at(w, t):
    t %= L[w]
    for n, i, d in tr[w]:
        if t < d: return w, n, i
        t -= d
def shot(t): return scene(bare, pic[at("lady", t)], pic[at("man", t)])
END = 3 * L["man"]; ev = sorted({e for w in tr for r in range(END // L[w] + 1) for k in range(len(tr[w])) if (e := r * L[w] + sum(t[2] for t in tr[w][:k])) < END})
x, y = MIDS["lady"], MIDS["man"]
for name, crop, z in (("loops", (200, 12, 760, 172), 2), ("loop-lady", (x - 45, 62, x + 45, 152), 6), ("loop-man", (y - 45, 62, y + 45, 152), 6)):
    F = [shot(e).crop(crop) for e in ev]; keep = [0] + [i for i in range(1, len(F)) if F[i].tobytes() != F[i - 1].tobytes()]; times = [ev[i] for i in keep] + [END]
    G = [F[i].resize([v * z for v in F[i].size], 0) for i in keep]; G[0].save(T / f"{name}.gif", save_all=True, append_images=G[1:], duration=[max(20, (b - a) * 10) for a, b in zip(times, times[1:])], loop=0, disposal=1); print(name, len(G))
ks = list(pic); o = Image.new("RGB", (8 * 224, -(-len(ks) // 8) * 240), (14, 14, 20)); d = ImageDraw.Draw(o)
for j, k in enumerate(ks):
    b = scene(bare, pic[k] if k[0] == "lady" else pic[("lady", "hold", 0)], pic[k] if k[0] == "man" else pic[("man", "hold", 0)]); m = MIDS[k[0]] + (-12 if k[0] == "lady" else 12)
    o.paste(b.crop((m - 27, 76, m + 28, 132)).resize((220, 224), 0), (j % 8 * 224, j // 8 * 240 + 13)); d.text((j % 8 * 224 + 2, j // 8 * 240), " ".join(map(str, k)), fill=(255, 214, 80))
o.save(T / "frames.png")
