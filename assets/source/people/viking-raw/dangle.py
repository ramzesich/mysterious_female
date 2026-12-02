"""The 1 px wide hangs under his boots cut out (the user, 2026-12-02: "On some of the frames, there's one or two pixels
dangling vertically from his boot. Cut them out"): in his boots' rows (the lowest 6 of each frame; higher up the cape's
tip hangs so and is kept) of every clip in clips-clean/ but the chop (its axe lies on the floor), a run of one or two px
down that is 1 px wide (nothing either side of it in its rows) and hangs from what is above it. In place.
Run after clean.py: python dangle.py"""
from pathlib import Path
from PIL import Image

for d in sorted(Path("clips-clean").iterdir()):
    if d.name == "chop":
        continue
    for f in sorted(d.glob("*.png"), key=lambda p: int(p.stem)):
        im = Image.open(f).convert("RGBA"); a = im.load(); w, h = im.size
        on = lambda x, y: 0 <= x < w and 0 <= y < h and a[x, y][3] > 100
        low = im.getbbox()[3] - 1
        cut = []
        for x in range(w):
            for y in range(low - 5, low + 1):
                if not on(x, y) or on(x, y - 1) is False:
                    continue
                run = 0
                while on(x, y + run) and not on(x - 1, y + run) and not on(x + 1, y + run):
                    run += 1
                if 1 <= run <= 2 and not on(x, y + run) and on(x, y - 1) and not (on(x - 1, y - 1) and on(x + 1, y - 1) and False):
                    # hangs: the row above is the boot's; nothing beside the run
                    if not on(x - 1, y) and not on(x + 1, y):
                        cut += [(x, y + i) for i in range(run)]
        for p in set(cut):
            a[p] = (0, 0, 0, 0)
        if cut:
            im.save(f)
            print(d.name, f.stem, sorted(set(cut)))
