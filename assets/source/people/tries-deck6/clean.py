"""Deck 6's tries cleaned (2026-12-01): every clip frame's loose specks taken out (pieces of fewer than 6 px not joined
to the figure: the dust PixMiniMax drew round the cleaner's duster, a fleck in the model ship's guest's bite), into
clips-clean/<clip>/. Run from this folder: python clean.py"""
from pathlib import Path
from PIL import Image

def pieces(im):
    a = im.split()[3].load(); w, h = im.size; seen = set(); out = []
    for y in range(h):
        for x in range(w):
            if a[x, y] < 40 or (x, y) in seen: continue
            st = [(x, y)]; seen.add((x, y)); comp = []
            while st:
                p = st.pop(); comp.append(p)
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        q = (p[0] + dx, p[1] + dy)
                        if 0 <= q[0] < w and 0 <= q[1] < h and q not in seen and a[q] >= 40:
                            seen.add(q); st.append(q)
            out.append(comp)
    return out

for d in sorted(Path("clips").iterdir()):
    if not d.is_dir(): continue
    o = Path("clips-clean", d.name); o.mkdir(parents=True, exist_ok=True)
    for f in sorted(d.glob("*.png"), key=lambda p: int(p.stem)):
        im = Image.open(f).convert("RGBA"); px = im.load()
        comps = sorted(pieces(im), key=len)
        gone = 0
        for c in comps[:-1]:
            if len(c) < 6:
                for p in c: px[p] = (0, 0, 0, 0)
                gone += len(c)
        im.save(o / f.name)
        if gone: print(d.name, f.name, gone, "px")

# Her blast (the guitarist's solo): frames 1 and 2 are the generator's burst and wind streaks round her, left out (the
# game draws its own blast over the moment). clips-clean/blast is 15 frames.
o = Path("clips-clean", "blast")
for f in o.glob("*.png"):
    f.unlink()
fr = [Image.open(f"clips/blast/{i}.png").convert("RGBA") for i in range(17)]
for n, i in enumerate([0] + list(range(3, 17))):
    im = fr[i]
    px = im.load()
    for c in sorted(pieces(im), key=len)[:-1]:          # (the wind's loose streaks: any piece under 20 px)
        if len(c) < 20:
            for p in c:
                px[p] = (0, 0, 0, 0)
    im.save(o / f"{n}.png")

# The reader's gust in his deck chair: only its moving region kept over the still (gust_fix.py), after the specks above.
import runpy  # noqa: E402
runpy.run_path("gust_fix.py")

# The reader's gust made again: his still but the newspaper's box (flutter_fix.py).
runpy.run_path("flutter_fix.py")
