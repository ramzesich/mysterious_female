"""The sets her clips are made on: 132 x 104, green, the floor on row 92, the table's middle at x 84, the chair's at 64 (20 px farther forward once
pushed back). The chair a flat magenta shape and the table a flat yellow one (cyan at first: her tablet's screen is), so that a clip moves only her and cut.py finds the chair's place in
every frame; the game draws its own. `set-flat.png` so, `set-wood.png` with the furniture as it is."""
from pathlib import Path
from PIL import Image
from rough import piece
HERE = Path(__file__).resolve().parent
W, H, FLOOR, TABLE, CHAIR = 132, 104, 92, 84, 64
GREEN, MAGENTA, YELLOW = (0, 177, 64, 255), (255, 0, 255, 255), (255, 255, 0, 255)


def flat(im, colour):
    out = Image.new("RGBA", im.size)
    out.paste(Image.new("RGBA", im.size, colour), (0, 0), im.split()[3].point(lambda a: 255 if a > 127 else 0))
    return out


def furniture(im, chair=CHAIR, wood=False):
    for n, x, c in (("patio-chair", chair, MAGENTA), ("patio-table", TABLE, YELLOW)):
        p = piece(n)
        im.alpha_composite(p if wood else flat(p, c), (x - p.width // 2, FLOOR - p.height))


def scene(her, chair=CHAIR, wood=False):
    im = Image.new("RGBA", (W, H), GREEN)
    furniture(im, chair, wood)
    if her:
        im.alpha_composite(her, (CHAIR - 52, FLOOR - 72))   # (her still's canvas: the chair at 52, the floor on 72)
    return im


if __name__ == "__main__":
    her = Image.open(HERE / "still/tablet-B.png").convert("RGBA")
    for wood in (False, True):
        scene(her, wood=wood).convert("RGB").save(HERE / f"set-{'wood' if wood else 'flat'}.png")
    # (the starts and ends of her other clips, from the approved tab-3: its frame, the chair where it has it)
    import json
    places = json.load(open(HERE / "clips/tab-3/chair.json"))
    (HERE / "starts").mkdir(exist_ok=True)
    for f in (0, 20, 29):
        im = Image.new("RGBA", (W, H), GREEN)
        furniture(im, CHAIR + places[f])
        im.alpha_composite(Image.open(HERE / f"clips/tab-3/{f:02d}.png").convert("RGBA"))
        im.convert("RGB").save(HERE / f"starts/f{f}.png")
