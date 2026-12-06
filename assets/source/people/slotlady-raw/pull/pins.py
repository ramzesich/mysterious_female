"""The sets and pins of her clips, from the game's own shot of the spot (`spot.png`: the renderer's snapshot halved, deck
7 at 166.8 m, the pair's top left at 282, 103) with the pair drawn by the jackpot's pieces as the game will draw this
machine: `set-bare.png` (the lever at rest), `set-down.png` (the lever 14 px down), `set-start.png` (her on the stool,
`stand-small.png`: `back-unstooled.png` shrunk by the people's build, 0.8); `set-nolever.png` and the pins of the
pull's two clips on it (the game draws its own knob by her fist), her pixels from each approved pose laid over it (cut
by what differs from the set it was made on, the largest piece, its holes filled)."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
HERE = Path(__file__).parent
A = HERE.parents[3] / "ship" / "jackpot"


def frame(name, key):
    j = json.load(open(A / f"{name}.json"))
    fr = j["frames"] if isinstance(j["frames"], dict) else {f["filename"]: f for f in j["frames"]}
    f = fr[key]["frame"]
    return Image.open(A / f"{name}.png").convert("RGBA").crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))


def lady(pose, on):
    p = np.array(Image.open(HERE / pose).convert("RGBA")).astype(int)
    s = np.array(Image.open(HERE / on).convert("RGBA")).astype(int)
    d = np.abs(p[:, :, :3] - s[:, :, :3]).sum(axis=2) > 40
    z = np.zeros_like(d); z[0:52, 30:86] = True; d &= z
    lab, n = ndimage.label(d)
    sizes = ndimage.sum(d, lab, range(1, n + 1))
    keep = ndimage.binary_fill_holes(lab == 1 + int(np.argmax(sizes)))
    out = np.zeros_like(p); out[keep] = p[keep]; out[keep, 3] = 255
    return Image.fromarray(out.astype(np.uint8))


if __name__ == "__main__":
    M = json.load(open(A / "jackpot.json"))
    g = Image.open(HERE / "spot.png").convert("RGBA")
    X0, Y0 = 282, 103
    CROP = (X0 - 20, Y0 - 3, X0 + 76, Y0 + 61)
    g.alpha_composite(frame("pair", "pair-lt"), (X0, Y0))
    g.alpha_composite(frame("reels", "own-lt"), (X0 + M["reels"][0], Y0 + M["reels"][1]))
    nolever = g.crop(CROP)
    nolever.save(HERE / "set-nolever.png")
    start = Image.open(HERE / "stand-small.png").convert("RGBA")
    pos = json.load(open(HERE / "set.json"))["pos"]
    for name, d in (("set-bare", 0), ("set-down", 14)):
        s = g.copy(); s.alpha_composite(frame("lever", f"{d}-lt"), (X0, Y0)); s.crop(CROP).save(HERE / f"{name}.png")
        if d == 0:
            s.alpha_composite(start, tuple(pos)); s.crop(CROP).save(HERE / "set-start.png")
    st = nolever.copy(); st.alpha_composite(start, (pos[0] - (X0 - 20), pos[1] - (Y0 - 3)))
    st.save(HERE / "pin-start.png")
    for name, pose, on in (("top", "peak-clean.png", "set-bare.png"), ("bottom", "down-s11.png", "set-down.png")):
        im = nolever.copy(); im.alpha_composite(lady(pose, on))
        # (the generator's own lever under her fist taken out: from (72, 23) at the top, (66, 36) at the bottom)
        x0, y0 = {"top": (72, 23), "bottom": (66, 36)}[name]
        a = np.array(im); a[y0:52, x0:86] = np.array(nolever)[y0:52, x0:86]
        Image.fromarray(a).save(HERE / f"pin-{name}.png")
