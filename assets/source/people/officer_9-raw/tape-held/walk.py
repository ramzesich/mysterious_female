"""The officer's walk between the doors (her state's `tape-walk-2`, east: the skeleton's walk with her hands held where
they rest, the case at her waist, the board at her side), the generator's small case swapped for the measuring's 5 x 5
one in her fist (`hook.py`'s rule), and her step measured by her planted shoe frame to frame (`STEP`). Writes
`tape-held/walk/<i>.png` and `tape-held/walk/marks.json`.

    python assets/source/people/officer_9-raw/tape-held/walk.py"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from hook import kind, fist, place  # (hook.py writes its own frames again on import: the same)

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "tape-state" / "Tape_measure_C" / "animations" / "tape-walk-2" / "east"
OUT = HERE / "walk"
OUT.mkdir(exist_ok=True)
frames, marks = [], []
for i in range(8):
    im = np.asarray(Image.open(SRC / f"frame_{i:03d}.png").convert("RGBA")).copy()
    front, low = fist(im)
    for y in range(low - 5, low + 2):
        for x in range(front - 1, front + 5):
            if kind(im[y, x]) != "s":
                im[y, x] = 0
    # What is left of the generator's case over her fingers: its yellows and its dark olive (b under 50, g over 0.6 r).
    for y in range(low - 9, low + 3):
        for x in range(front - 4, front + 6):
            r, g, b, a = (int(v) for v in im[y, x])
            if a and (kind(im[y, x]) == "Y" or (b < 50 and 60 <= r <= 130 and g > 0.6 * r)):
                im[y, x] = 0
    # What is left of the generator's case round the top of her fist, by its colours (measured 2026-12-12): its tan
    # shading (219,163,90), its browns (168,113,62), (193,134,65), (145,93,53) and its dark olives (56,34,24), (45,37,13), (33,17,11);
    # her skin's shades keep a blue over 55, her outline is under 20 a channel.
    for y in range(low - 9, low - 2):
        for x in range(front - 4, front + 7):
            r, g, b, a = (int(v) for v in im[y, x])
            if a and ((r > 200 and 140 < g < 185 and b < 110) or (r > g > b and 25 <= r <= 180 and b < 60)
                      or (r > g > b and b < 70 and 0.6 < g / r < 0.8)):
                im[y, x] = 0
    # Then whatever is left loose, not joined to her figure.
    from scipy import ndimage
    lab, n = ndimage.label(im[..., 3] > 0, structure=np.ones((3, 3)))
    sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    im[(lab > 0) & (lab != 1 + int(np.argmax(sizes)))] = 0
    marks.append({"frame": i, "fist": [front, low], "exit": place(im, front, low)})
    frames.append(im)
# All frames on one floor row (the lowest of most of them).
rows = [int(np.nonzero(f[..., 3])[0].max()) for f in frames]
print("lowest rows", rows)
# Her step: the planted shoe's floor rows matched from each frame to the next.
dark = [((f[..., 3] > 0) & (f[..., 0] < 60) & (f[..., 1] < 60) & (f[..., 2] < 80))[74:79] for f in frames]
step = []
for i in range(8):
    j, best = (i + 1) % 8, None
    for dx in range(-1, 6):
        sh = np.zeros_like(dark[j])
        if dx >= 0: sh[:, dx:] = dark[j][:, :dark[j].shape[1] - dx]
        else: sh[:, :dx] = dark[j][:, -dx:]
        ov = int((sh & dark[i]).sum())
        if best is None or ov > best[1]: best = (dx, ov)
    step.append(best[0])
print("step", step, "a round", sum(step))
for i, f in enumerate(frames):
    Image.fromarray(f).save(OUT / f"{i}.png")
(OUT / "marks.json").write_text(json.dumps({"frames": marks, "step": step, "rows": rows}, indent=1) + "\n", encoding="utf8")
