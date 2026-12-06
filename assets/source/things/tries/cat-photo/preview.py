"""The cat photo's clips over the game's own shot of the gallery (the renderer's snapshot halved, `spot.png`, at the
game's px), washed 35% as the gallery's photos are: his frames cut out of each raw frame (what differs from the photo's
row bands, his largest piece: the generator's specks in the sea left out), laid on `empty.png` and cut at the photo's
inside edge; she stands under it with her back to us (her sheet's `back`) and turns to us and shrugs at the end.
Writes `%TEMP%/bumbusik-npc/cat21/`: `clip-<yawn>-<leave>.gif` (the whole round, 4x) and `clips-cut.png` (every cut
frame of the four clips in the frame, 8x)."""
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).parent
R = HERE.parents[4]
T = Path(os.environ.get("LOCALAPPDATA", ".")) / "Temp/bumbusik-npc/cat21"
WALL = np.array((0xE9, 0xDF, 0xCC), float)
EMPTY = Image.open(HERE / "empty.png").convert("RGBA")
FRAME = Image.open(HERE / "photo.png").convert("RGBA")
BANDS = [EMPTY.getpixel((0, y)) for y in range(EMPTY.height)] + [EMPTY.getpixel((0, EMPTY.height - 1))]


def wash(im, k=0.35):
    p = np.array(im).astype(float)
    p[:, :, :3] += (WALL - p[:, :, :3]) * k
    return Image.fromarray(p.round().astype("uint8"))


def cut(raw, specks=False):
    """His pixels alone: those that differ from their row's band, his largest piece."""
    a = np.array(raw.convert("RGBA"))
    band = np.array([BANDS[min(y, len(BANDS) - 1)] for y in range(a.shape[0])])[:, None, :]
    diff = np.abs(a[:, :, :3].astype(int) - band[:, :, :3].astype(int)).sum(2) > 24
    # (In his walk out light pixels are the generator's specks in the sea, never his: he is dark. His yawn keeps its
    # white teeth.)
    rgb = a[:, :, :3].astype(int)
    if specks:
        diff &= (rgb.max(2) < 0x90) | (rgb[:, :, 0] > rgb[:, :, 1] + 40)
    lab, n = ndimage.label(diff, structure=np.ones((3, 3)))
    out = np.zeros_like(a)
    if n:
        sizes = ndimage.sum(diff, lab, range(1, n + 1))
        keep = lab == (1 + int(np.argmax(sizes)))
        out[keep] = a[keep]
    return Image.fromarray(out)


def clip(name):
    d = HERE / f"raw-{name}"
    return [cut(Image.open(d / f"{i}.png"), name.startswith("leave")) for i in range(len(os.listdir(d)))]


def photo(cat):
    inside = EMPTY.copy()
    inside.alpha_composite(cat.crop((0, 0, 20, 19)))
    im = FRAME.copy()
    im.paste(inside, (3, 3))
    return wash(im)


def her(frame):
    sheet = Image.open(R / "assets/sprites/her.png").convert("RGBA")
    c, cols = 84, 48
    return sheet.crop(((frame % cols) * c, (frame // cols) * c, (frame % cols + 1) * c, (frame // cols + 1) * c))


def main():
    T.mkdir(parents=True, exist_ok=True)
    spot = Image.open(HERE / "spot.png").convert("RGBA")
    x0, y0 = 342, 65                     # the photo's top left in the shot
    floor = 162                          # the floor's first row in the shot (her picture's foot on it: `PLAYER.sink`)
    base = spot.copy()
    base.paste(Image.new("RGBA", (26, 28), tuple(np.array(spot)[y0 - 4, x0 - 2])), (x0, y0 - 3))
    sit = clip("yawn-s11")[0]
    clips = {n: clip(n) for n in ("yawn-s11", "yawn-s27", "leave-s11", "leave-s27")}
    # Every cut frame in its frame, 8x.
    S = 8
    sheet = Image.new("RGBA", (13 * (26 * S + 6), 4 * (25 * S + 20)), (255, 255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for r, (n, fs) in enumerate(clips.items()):
        d.text((2, r * (25 * S + 20) + 2), n, fill=(0, 0, 0))
        for i, f in enumerate(fs):
            p = photo(f)
            sheet.alpha_composite(p.resize((26 * S, 25 * S), Image.NEAREST), (i * (26 * S + 6), r * (25 * S + 20) + 16))
    sheet.save(T / "clips-cut.png")
    back, shrug = her(127), [her(i) for i in range(525, 533)]
    mid = x0 + 13
    for yawn in ("yawn-s11", "yawn-s27"):
        for leave in ("leave-s11", "leave-s27"):
            seq = [(sit, back, 600)] + [(f, back, 100) for f in clips[yawn][1:]] + [(sit, back, 300)] \
                + [(f, back, 100) for f in clips[leave][1:]] + [(None, back, 500)] + [(None, s, 100) for s in shrug] + [(None, shrug[-1], 1200)]
            frames, durs = [], []
            for cat, h, ms in seq:
                im = base.copy()
                im.alpha_composite(photo(cat if cat is not None else Image.new("RGBA", (20, 20))), (x0, y0))
                im.alpha_composite(h, (mid - 42, floor - 84 + 1))
                frames.append(im.crop((mid - 70, y0 - 25, mid + 70, floor + 6)).resize((560, (floor + 6 - y0 + 25) * 4), Image.NEAREST))
                durs.append(ms)
            frames[0].save(T / f"clip-{yawn[5:]}-{leave[6:]}.gif", save_all=True, append_images=frames[1:], duration=durs, loop=0)
    print(T)


if __name__ == "__main__":
    main()
