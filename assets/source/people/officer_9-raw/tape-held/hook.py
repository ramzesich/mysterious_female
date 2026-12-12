"""The officer's bend down to the door (the first four frames of her state's `tape-hook`, east: from standing to half
bent; the backward walk's first frame finishes it, `hold.py`), mended by rule: the grey strip the generator drew from
her hand taken out (grey pixels under her fist and forward of it), the state's own small case cleared from her standing
frame, and the same 5 x 5 case as in the walk put in her fist, her fingers over its back column. Writes
`tape-held/hook/<i>.png` and `tape-held/hook/marks.json`.

    python assets/source/people/officer_9-raw/tape-held/hook.py"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "tape-state" / "Tape_measure_C" / "animations" / "tape-hook" / "east"
OUT = HERE / "hook"
OUT.mkdir(exist_ok=True)


def kind(p):
    r, g, b, a = (int(v) for v in p)
    if a == 0: return "."
    if r > 200 and g > 170 and b < 100: return "Y"
    if r < 60 and g < 60 and b < 70: return "#"
    if r > 150 and g > 90 and b < 150 and r > b + 30: return "s"
    if abs(r - g) < 20 and abs(g - b) < 25 and r > 100: return "g"
    return "o"


O, L, M, D = (16, 8, 5, 255), (249, 234, 57, 255), (242, 218, 58, 255), (81, 66, 20, 255)
_ = (0, 0, 0, 0)
CASE = np.array([[_, O, O, O, _], [O, L, L, M, O], [O, L, M, M, O], [O, D, D, D, O], [_, O, O, O, _]], dtype=np.uint8)


def fist(im):
    skin = [(y, x) for y in range(40, 76) for x in range(48, 76) if kind(im[y, x]) == "s"]
    low = max(y for y, _ in skin)
    return max(x for y, x in skin if y >= low - 2), low


def place(im, front, low):
    hand = np.zeros(im.shape[:2], bool)
    for y in range(low - 5, low + 3):
        for x in range(front - 6, front + 3):
            k = kind(im[y, x])
            if k == "s" or (k == "#" and any(kind(im[y + dy, x + dx]) == "s" for dy in (-1, 0, 1) for dx in (-1, 0, 1))):
                hand[y, x] = True
    cx, cy = front - 1, low - 1 - 2
    for y in range(5):
        for x in range(5):
            if CASE[y, x, 3] and not hand[cy + y, cx + x]:
                im[cy + y, cx + x] = CASE[y, x]
    return [cx + 5, cy + 2]


marks = []
for i in range(4):
    im = np.asarray(Image.open(SRC / f"frame_{i:03d}.png").convert("RGBA")).copy()
    front, low = fist(im)
    if i == 0:
        # The state's own case, round and forward of her fist: all but her skin cleared.
        for y in range(low - 5, low + 2):
            for x in range(front - 1, front + 5):
                if kind(im[y, x]) != "s":
                    im[y, x] = 0
    # The strip (frames 2 and 3 only; 0 and 1 have none, and their board hangs there): its grey pixels under her fist,
    # then whatever is left loose, not joined to her.
    if i >= 2:
        for y in range(low + 1, 80):
            for x in range(front - 4, 80):
                if kind(im[y, x]) in "gw":
                    im[y, x] = 0
        from scipy import ndimage
        lab, n = ndimage.label(im[..., 3] > 0, structure=np.ones((3, 3)))
        sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        im[(lab > 0) & (lab != 1 + int(np.argmax(sizes)))] = 0
    marks.append({"frame": i, "fist": [front, low], "exit": place(im, front, low)})
    Image.fromarray(im).save(OUT / f"{i}.png")
(OUT / "marks.json").write_text(json.dumps(marks, indent=1) + "\n", encoding="utf8")
print(json.dumps(marks))
