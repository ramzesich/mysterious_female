"""Row 89's tries at a glance: stand, the two holding poses (6x), and each walk's frames (5x) on a grey ground with
the floor line, into plaquewoman-raw/tries.png. Prints each frame's lowest row and height."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PEOPLE = HERE.parent
G = (150, 150, 160)


def low(im):
    a = im.getchannel("A")
    bb = a.getbbox()
    return bb


rows = []
for who in ("plaquewoman", "plaqueman"):
    raw = PEOPLE / f"{who}-raw"
    still = [Image.open(PEOPLE / who / "stand.png").convert("RGBA")] + [Image.open(raw / f"hold-{n}.png").convert("RGBA") for n in (1, 2)]
    walk = [Image.open(raw / "walk" / f"{i:02d}.png").convert("RGBA") for i in range(9)]
    print(who, "stills", [low(i) for i in still])
    print(who, "walk", [low(i) for i in walk])
    rows.append((still, 6))
    rows.append((walk, 4))
W = max(len(r) * 64 * z + 8 * len(r) for r, z in rows)
H = sum(64 * z + 8 for _, z in rows)
out = Image.new("RGB", (W, H), (255, 255, 255))
d = ImageDraw.Draw(out)
y = 0
for r, z in rows:
    x = 0
    for im in r:
        bg = Image.new("RGBA", (64, 64), G + (255,))
        bg.alpha_composite(im)
        big = bg.resize((64 * z, 64 * z), Image.NEAREST)
        out.paste(big, (x, y))
        d.line((x, y + 63 * z + z - 1, x + 64 * z, y + 63 * z + z - 1), fill=(255, 0, 0))
        x += 64 * z + 8
    y += 64 * z + 8
out.save(HERE / "tries.png")
print(HERE / "tries.png")
