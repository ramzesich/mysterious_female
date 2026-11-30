"""Deck 4's fill, the preview's pictures (nothing in the game): each new thing as one picture stood on the floor at its
metre by tools/walk.py strip --add. People at the cast's scale, turned the way they face there; a cabin door open for
whoever stands in it (the door's own frame, its leaf gone, the room dark as the swinging doors' is)."""
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
T = ROOT / "assets/source/people/tries-deck4"
OUT = Path(__file__).parent / "add"
ship = Image.open(ROOT / "assets/ship/ship.png").convert("RGBA")
door = ship.crop((0, 200, 34, 274))
DARK = (0x2E, 0x22, 0x2F, 255)


def fig(path, k=1, flip=False):
    im = Image.open(path).convert("RGBA")
    im = im.crop(im.getbbox())
    if k != 1:
        im = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


def doorway(who):
    """The door's frame with the doorway dark, and whoever stands in it, cut to the opening (28 x 70 from its foot)."""
    d = door.copy()
    for y in range(4, 74):
        for x in range(3, 31):
            d.putpixel((x, y), DARK)
    w = who.crop((max(0, (who.width - 28) // 2), 0, max(0, (who.width - 28) // 2) + min(28, who.width), who.height))
    d.alpha_composite(w, ((34 - w.width) // 2, 74 - w.height))
    return d


def save(name, im):
    im.save(OUT / f"{name}.png")


save("tourist", fig(T / "tourist/walk-map/1.png"))
save("minibar", fig(T / "minibar/walk/1.png"))
save("rail", fig(ROOT / "assets/source/things/tries/deck4/garment-rail.png"))
save("boy", doorway(fig(T / "pj_boy/east.png", 0.72)))
save("girl", doorway(fig(T / "pj_girl/east.png", 0.72, flip=True)))
save("towels", fig(T / "towel_steward/walk-mended/1.png"))
save("plumber", fig(T / "plumber/east.png"))
save("officer", doorway(fig(T / "watch_late/east-halfdressed.png", flip=True)))
save("board", fig(ROOT / "assets/source/things/tries/deck4/skateboard/a-red.png"))
# The pipe, its valve and the open panel: the redraw where the rough differs from the place, cut to its box.
P = ROOT / "assets/source/things/tries/deck4/pipe"
base, rough, red = (Image.open(P / n).convert("RGBA") for n in ("canvas.png", "rough.png", "redraw-1.png"))
piece = Image.new("RGBA", base.size)
bp, rp, dp, pp = base.load(), rough.load(), red.load(), piece.load()
for y in range(base.height):
    for x in range(base.width):
        if sum(abs(a - b) for a, b in zip(bp[x, y][:3], rp[x, y][:3])) > 30:
            pp[x, y] = dp[x, y]
bb = piece.getbbox()
print("pipe piece box in the canvas", bb, "its left at", round(186.5 + bb[0] / 48, 2), "m, its middle", round(186.5 + (bb[0] + bb[2]) / 96, 2))
piece = piece.crop((bb[0], bb[1], bb[2], 139))
piece.save(P / "piece.png")
save("pipe", piece)
