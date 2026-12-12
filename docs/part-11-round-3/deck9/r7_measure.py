"""Item 7: the officer's measuring on her spot (deck 9, the door at 56.25 m, its forward frame): standing with the tape
measure, the bend (`tape-held/hook/0-3`), the hook, the bent backward walk (`tape-held/0-7` in their own order, each
frame moved as far as her planted shoe goes, `STEP`; 1 px lower than her sheet) with the tape drawn by rule from the door's frame to the case's front, a hold, the let-go (the
hooked end flying back to her in three frames of 50 ms), and her straightening (the bend backward). Over the bare corridor
(r7-bare-wide.png), each frame on its own lowest row: r7-measure.gif, r7-measure-sheet.png.

    python docs/part-11-round-3/deck9/r7_measure.py"""
import json
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
H = ROOT / "assets/source/people/officer_9-raw/tape-held"
view, low, _, _ = json.loads((OUT / "r7-bare.json").read_text())
# The whole 3 m runs past r7-bare.png's left edge: the wider shot (r7_bare_wide.py), its view 120 px further forward.
bare = Image.open(OUT / "r7-bare-wide.png").convert("RGB")
SHIFT = view[0] - json.loads((OUT / "r7-bare-wide.json").read_text())[0]
FLOOR = low                       # the officer's lowest row in the game
FRAME = 155 + SHIFT               # the door's forward frame, its outline column
HOOK = 158 + SHIFT                # the tab, on the frame's face (the user's mark, 2026-12-12)
hook = [Image.open(H / "hook" / f"{i}.png").convert("RGBA") for i in range(4)]
hmk = json.loads((H / "hook" / "marks.json").read_text())
walk = [Image.open(H / f"{i}.png").convert("RGBA") for i in range(8)]
wmk = json.loads((H / "marks.json").read_text())
# How far she goes from each frame of the walk to the next: her shoes' floor rows matched frame to frame, the planted
# shoe kept still (15 px a round of eight; the generator's second step is uneven, 0 and -1 at its end).
STEP = [-2, -3, -2, -2, -2, -3, 0, -1]
LIT, BODY, TICK = (244, 212, 64), (204, 160, 44), (74, 58, 22)
STEEL, STEEL_LIT, STEEL_DARK = (150, 154, 160), (206, 210, 216), (70, 72, 80)


def tape_(d, x0, hook, y):
    """The blade from the case's front (x0) to its hooked end (hook): 2 px, a lit edge over a darker one, a tick every
    3 px from the hooked end and a long one every 12; the tab on the end, 2 x 4, steel."""
    if hook > x0:
        d.line((x0, y, hook - 1, y), fill=LIT)
        d.line((x0, y + 1, hook - 1, y + 1), fill=BODY)
        for k, x in enumerate(range(hook - 3, x0 - 1, -3)):
            d.point((x, y), fill=TICK)
            if k % 4 == 3:
                d.point((x, y + 1), fill=TICK)
    d.rectangle((hook, y - 1, hook + 1, y + 2), fill=STEEL)
    d.line((hook + 1, y - 1, hook + 1, y + 2), fill=STEEL_LIT)
    d.point((hook, y + 2), fill=STEEL_DARK)


def lowest(im):
    return im.getbbox()[3] - 1


# Her place: the walk's first frame with the case's front 1 px short of the door's frame.
BX = FRAME - 1 - wmk[0]["exit"][0]
seq = []                          # (picture, its marks' exit, x offset, tape from-x or None)
# Her walk between the doors: the standard walk of her state (`tape-walk-3`, the user: "Why can't we generate a normal
# walk, like any other approved NPC has?"; `tape-held/walk3`, its 88 px canvas set in 96 by the middles), in to her
# place at the door: two rounds, each frame moved as far as her planted shoe goes (its marks' step), 70 ms a frame.
wk = [Image.open(H / "walk3" / f"{i}.png").convert("RGBA") for i in range(8)]
WSTEP = json.loads((H / "walk3" / "marks.json").read_text())["step"]
WALKIN = 16
wpos = -sum(WSTEP) * 2
for k in range(WALKIN):
    seq.append((wk[k % 8], None, wpos, None))
    wpos += WSTEP[k % 8]
for _ in range(6): seq.append((hook[0], None, 0, None))
for i in (1, 2, 3): seq.append((hook[i], None, 0, None))
seq.append((walk[0], wmk[0]["exit"], 0, None))
for _ in range(3): seq.append((walk[0], wmk[0]["exit"], 0, HOOK))        # the tab on the frame
pos = 0.0
k = 0
while pos > -144:                                                        # the whole 3 m (RR, the user)
    k += 1
    i = k % 8                                                            # in its own order: a step back
    pos += STEP[(i - 1) % 8]                                             # as far as her planted shoe moves
    seq.append((walk[i], wmk[i]["exit"], round(pos), HOOK))
for _ in range(8): seq.append((walk[0], wmk[0]["exit"], round(pos), HOOK))
end = BX + round(pos) + wmk[0]["exit"][0]
LETGO = len(seq)
for k in range(1, 4):                                                    # the let-go: the end flies back, 3 frames of 50 ms
    seq.append((walk[0], wmk[0]["exit"], round(pos), round(HOOK + (end - HOOK) * k / 3)))  # (the user: "must be faster")
for i in (3, 2, 1):
    seq.append((hook[i], None, round(pos), None))
for _ in range(8): seq.append((hook[0], None, round(pos), None))

frames = []
for pic, ex, dx, tape in seq:  # noqa
    im = bare.copy()
    x = BX + dx
    y = FLOOR - (lowest(pic) if pic in wk else 78) + 1   # the walk's frames each on its own lowest row; the rest on 78;
                                  # 1 px lower than the officer's sheet (the user, 2026-12-12)
    im.paste(pic, (x, y), pic)
    if tape is not None and ex is not None:
        tape_(ImageDraw.Draw(im), x + ex[0], tape, y + ex[1])
    c = im.crop((FRAME - 225, FLOOR - 90, FRAME + 40, FLOOR + 8))
    frames.append(c.resize((c.width * 3, c.height * 3), Image.NEAREST))
dur = [70 if n < WALKIN else 50 if LETGO <= n < LETGO + 3 else 100 for n in range(len(frames))]
frames[0].save(OUT / "r7-measure.gif", save_all=True, append_images=frames[1:], duration=dur, loop=0)
pick = [0, 12, WALKIN + 7, WALKIN + 9, WALKIN + 30, len(seq) - 24, len(seq) - 16, len(seq) - 14, len(seq) - 12, len(seq) - 1]
w, h = frames[0].size
sheet = Image.new("RGB", (5 * (w // 2 + 4), 2 * (h // 2 + 4)), (20, 20, 28))
for k, i in enumerate(pick):
    sheet.paste(frames[i].resize((w // 2, h // 2), Image.NEAREST), ((k % 5) * (w // 2 + 4), (k // 5) * (h // 2 + 4)))
sheet.save(OUT / "r7-measure-sheet.png")
print(len(frames), "frames")
