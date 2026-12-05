"""Row 86: try 1's lying down cleaned (the user: "there's some grey pixel leftover line ... just clean it"): after
`upfix.py` (the duvet's ghosts on the wall out, his own colours), inside the bed (x 34 to 99, rows 62 on: the mattress's
top and below, in the set's px) every pixel that differs from the room by less than 90 goes (the generator's faint
repaint of the mattress; his outline is dark and stays); the last frame his pinned lying pose exactly (`r-lying.png`'s
figure); the mattress's top edge forward of him cleaned of light strands.    python bed/liefix.py   ->  rlie-1-fix/ (in place)"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import upfix as U  # noqa: E402

HERE = Path(__file__).resolve().parent
C = HERE.parent
room = np.array(Image.open(HERE / "room.png").convert("RGB")).astype(int)
lying = np.array(Image.open(HERE / "r-lying.png").convert("RGBA"))
for i in range(13):
    raw = np.array(Image.open(C / "raw/rlie-1" / f"{i}.png").convert("RGB")).astype(int)
    fr = np.array(Image.open(C / "rlie-1-fix" / f"{i}.png").convert("RGBA"))
    if i == 12:
        m = np.abs(lying[:, :, :3].astype(int) - room).sum(2) > 24
        fr = np.zeros_like(fr); fr[m] = lying[m]; fr[m, 3] = 255
    else:
        faint = np.abs(raw - room).sum(2) < 90
        box = np.zeros(faint.shape, bool); box[62:, 34:100] = True
        fr[faint & box] = 0
        # (On the mattress's top edge, rows 60 to 66: a light pixel with nothing of his in the 3 rows straight above it goes:
        # a loose strand along the edge in frame 6.)
        rgb = fr[:, :, :3].astype(int).sum(2)
        dark = (fr[:, :, 3] > 0) & (rgb < 250)
        held = (fr[57:60, :, 3] > 0).any(0)
        for y in range(60, 67):
            for x in range(34, 100):
                if fr[y, x, 3] and not dark[y, x] and not held[x]:
                    fr[y, x] = 0
    # (The bed's face, rows 66 on, x 34 to 81: nothing of his is ever there (he lies on top; his duvet hangs only off the
    # bed's right end, x 82 on). Frame 6 kept the generator's repainted mattress rim and base there, invisible on the
    # room's own until the game lowers him 3 px with his feet on the floor: a grey line across the bed, the user's.)
    fr[66:, 34:82] = 0
    if i == 6:
        # (Frame 6: the rest of that rim line, x 82 to 96, joined to his duvet hanging off the bed's end at x 97 on; only
        # in this frame, his legs and duvet hang over the bed's end there in frames 4 and 5. Light pixels only.)
        light = fr[66:, 82:97, :3].astype(int).sum(2) >= 250
        fr[66:, 82:97][light] = 0
        # (And the stub the user circled on the mattress's top edge under him, x 55 to 58, rows 61 to 64: light pixels.)
        stub = fr[61:65, 55:59, :3].astype(int).sum(2) >= 250
        fr[61:65, 55:59][stub] = 0
    # (The magenta bed shape's leftovers in the pinned pose: purple specks on his duvet's edge, out.)
    r, g, b = (fr[:, :, k].astype(int) for k in range(3))
    fr[(fr[:, :, 3] > 0) & (r > 90) & (b > 90) & (g < r - 40) & (g < b - 40)] = 0
    # (The ghost rule took white duvet that matched the cream wall: the holes inside his outline filled again from the
    # frame's own pixels, set to his colours.)
    if i < 12:
        solid = fr[:, :, 3] > 0
        holes = ndimage.binary_fill_holes(solid) & ~solid
        if holes.any():
            px = raw[holes]
            fr[holes, :3] = U.PAL[np.argmin(((px[:, None, :] - U.PAL[None, :, :]) ** 2).sum(2), axis=1)]
            fr[holes, 3] = 255
    Image.fromarray(fr).save(C / "rlie-1-fix" / f"{i}.png")
print("ok")
