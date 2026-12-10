"""His walk facing right (the user, 2026-12-10: of four walks only seed 5 facing left was fine, "All the rest look bad"): made of
two approved parts, as the conga's walk was. From the waist up, his east exactly (the left half of `east-west-by-hand.png`, the
user's), moved each frame as the walk moves its ring; from the waist down (under the ring: his trunks and legs), the approved
walk facing left (`clips/stride-l-5`) mirrored. The mirrored west still lies on east exactly (the ring at 15-53, rows 7-43),
so the walk's ring's shift is the upper body's; his near forearm over the ring is the walk's own (`ARM`). Writes `clips/walk-r/0..8.png` (8 is 0)."""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
pink = lambda c: c[3] and c[0] > 150 and c[2] > 90 and c[1] < 110
RING = (15, 7, 43)              # east's ring: its left column, top row, bottom row
ARM = (23, 33, 30)              # his near forearm over the ring, east's columns (from, to) and first row: the walk's own,
                                # so that it meets the hand the walk hangs under the ring (east's ends 2 px higher)


def east():
    im = Image.open(HERE / "east-west-by-hand.png").convert("RGB")
    px = im.load()
    o = Image.new("RGBA", (64, 64))
    for y in range(64):
        for x in range(64):
            if px[x, y] != (255, 0, 255):
                o.putpixel((x, y), px[x, y] + (255,))
    return o


def ring(im):
    px = im.load()
    pts = [(x, y) for y in range(64) for x in range(64) if pink(px[x, y])]
    return min(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def main():
    E = east()
    out = HERE / "clips" / "walk-r"
    out.mkdir(exist_ok=True)
    for i in range(9):
        f = Image.open(HERE / "clips" / "stride-l-5" / f"{i}.png").convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT)
        x0, y0, y1 = ring(f)
        dx, dy = x0 - RING[0], y0 - RING[1]
        im = Image.new("RGBA", (64, 64))
        up = Image.new("RGBA", (64, 64))
        up.paste(E.crop((0, 0, 64, RING[2] + 1)), (dx, dy))
        im.alpha_composite(up)
        low = f.crop((0, y1 + 1, 64, 64))
        im.alpha_composite(low, (0, y1 + 1))
        arm = f.crop((ARM[0] + dx, ARM[2] + dy, ARM[1] + dx, y1 + 1))
        im.paste(arm, (ARM[0] + dx, ARM[2] + dy))
        im.save(out / f"{i}.png")
        print(i, "shift", dx, dy, "legs from row", y1 + 1)


if __name__ == "__main__":
    main()
