"""The four loops in the room at the game's pace (a preview): gif.py <place.py's folder>: the two pairs close up, the room; frames.png every frame in its place."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
from clips import CLIPS, CYCLE, OUT, H
from place import scene, SEATS
T = Path(sys.argv[1]); bare = Image.open(T / "fwd-bare.png").convert("RGB")
def track(w): return [(n, i, round(100 / CLIPS[w][n][2])) for n, k in CYCLE[w] for _ in range(k) for i in range(len(CLIPS[w][n][1]))]
pic = {(w, n, i): Image.open(H.parent / OUT[w] / n / f"{i}.png") for w in CLIPS for n in CLIPS[w] for i in range(len(CLIPS[w][n][1]))}
tr = {w: track(w) for w in CLIPS}; L = {w: sum(t[2] for t in tr[w]) for w in tr}; print({w: v / 100 for w, v in L.items()})
def at(w, t):
    t %= L[w]
    for n, i, d in tr[w]:
        if t < d: return w, n, i
        t -= d
END = 2000                                                      # (20 s of it)
ev = sorted({e for w in tr for r in range(END // L[w] + 1) for k in range(len(tr[w])) if (e := r * L[w] + sum(t[2] for t in tr[w][:k])) < END})
S = [scene(bare, {w: pic[at(w, e)] for w in tr}) for e in ev]
for name, crop, z in (("loops", (76, 66, 476, 156), 2), ("loop-chairs", (80, 92, 170, 156), 6), ("loop-sofa", (385, 92, 475, 156), 6)):
    F = [s.crop(crop) for s in S]; keep = [0] + [i for i in range(1, len(F)) if F[i].tobytes() != F[i - 1].tobytes()]; times = [ev[i] for i in keep] + [END]
    G = [F[i].resize([v * z for v in F[i].size], 0) for i in keep]; G[0].save(T / f"{name}.gif", save_all=True, append_images=G[1:], duration=[max(20, (b - a) * 10) for a, b in zip(times, times[1:])], loop=0, disposal=1); print(name, len(G))
ks = [k for k in pic if k[1] != "hold"]; C = 9; o = Image.new("RGB", (C * 208, -(-len(ks) // C) * 236), (14, 14, 20)); d = ImageDraw.Draw(o); rest = {w: pic[(w, "hold", 0)] for w in tr}
for j, k in enumerate(ks):
    b = scene(bare, {**rest, k[0]: pic[k]}); m = SEATS[k[0]][0]; o.paste(b.crop((m - 26, 97, m + 25, 152)).resize((204, 220), 0), (j % C * 208, j // C * 236 + 13)); d.text((j % C * 208 + 2, j // C * 236), " ".join(map(str, k)), fill=(255, 214, 80))
o.save(T / "frames.png")
