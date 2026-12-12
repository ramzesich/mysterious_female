"""The officer's bent backward walk (her character's state "Tape measure C", animation `tape-back`, east) with the yellow
tape measure put in her near hand by rule (the user, 2026-12-12: "Take the bottom row ... Add the tape yourself, but
place it correctly in terms of layering"). The case is drawn by rule in the state's own case colours; in each
frame it goes where her near fist is (her lowest skin pixels in front of her knees), over her legs and under her
fingers: the hand (skin, and the outline touching it) drawn again over it. Writes `tape-held/<i>.png` and
`tape-held/marks.json` (each frame's tape exit: the case's front edge, its middle row).

    python assets/source/people/officer_9-raw/tape-held/hold.py"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ST = HERE.parent / "tape-state" / "Tape_measure_C"


def kind(p):
    r, g, b, a = (int(v) for v in p)
    if a == 0: return "."
    if r > 200 and g > 170 and b < 100: return "Y"
    if r < 60 and g < 60 and b < 70: return "#"
    if r > 150 and g > 90 and b < 150 and r > b + 30: return "s"
    return "o"


# The case, 5 x 5, drawn by rule in the state's own case colours (its yellows, its dark side, its outline): the state's
# own is five yellow pixels in a noisy outline and does not read in a fist (the first try, 2026-12-12).
O, L, M, D = (16, 8, 5, 255), (249, 234, 57, 255), (242, 218, 58, 255), (81, 66, 20, 255)
_ = (0, 0, 0, 0)
case = np.array([[_, O, O, O, _],
                 [O, L, L, M, O],
                 [O, L, M, M, O],
                 [O, D, D, D, O],
                 [_, O, O, O, _]], dtype=np.uint8)
CH, CW = case.shape[:2]
# One height for the case in every frame (her fist's lowest row is 62, or 63 in frames 3 and 4): the tape stays level.
CASE_Y = 59

marks = []
for i in range(8):
    im = np.asarray(Image.open(ST / "animations" / "tape-back" / "east" / f"frame_{i:03d}.png").convert("RGBA")).copy()
    # Frames 6 and 7: 2 or 3 px of her lifted heel one row under the floor (row 79; the rest stand on 78): taken up into
    # the shoe, so every frame stands on one row and the tape stays level (the user: "It should not go up and down").
    for x in np.nonzero(im[79, :, 3])[0]:
        im[78, x] = im[79, x]
        im[79, x] = 0
    # Her near fist: the lowest skin pixels in the box in front of her knees.
    skin = [(y, x) for y in range(50, 72) for x in range(52, 72) if kind(im[y, x]) == "s"]
    low = max(y for y, _ in skin)
    front = max(x for y, x in skin if y >= low - 2)
    hand = np.zeros(im.shape[:2], bool)
    for y in range(low - 5, low + 3):
        for x in range(front - 6, front + 3):
            k = kind(im[y, x])
            if k == "s":
                hand[y, x] = True
            elif k == "#" and any(kind(im[y + dy, x + dx]) == "s" for dy in (-1, 0, 1) for dx in (-1, 0, 1)):
                hand[y, x] = True
    # Its back column under her fingers, the rest forward of her fist; its middle on the fist's middle row.
    cx, cy = front - 1, CASE_Y
    out = im.copy()
    for y in range(CH):
        for x in range(CW):
            if case[y, x, 3] and not hand[cy + y, cx + x]:
                out[cy + y, cx + x] = case[y, x]
    Image.fromarray(out).save(HERE / f"{i}.png")
    marks.append({"frame": i, "fist": [int(front), int(low)], "case": [int(cx), int(cy), CW, CH],
                  "exit": [int(cx + CW), int(cy + CH // 2)]})
(HERE / "marks.json").write_text(json.dumps(marks, indent=1) + "\n", encoding="utf8")
print(json.dumps(marks))
