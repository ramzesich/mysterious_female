"""The chosen pair's first clips for review (2026-12-03): each one's walk (skeleton-v3 "walking", east) frame by frame,
and the holding pose for the eating clip beside the standing picture, on one floor line at the game's px.

    python clips_sheet.py        (from this folder)
Into clips-sheet.png (4x) and walk-woman.gif, walk-man.gif (4x, 8 a second).
"""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def trim_floor(im):
    """The picture cut to its columns' box and set so its lowest row is the floor."""
    b = im.getbbox()
    return im.crop((b[0], b[1], b[2], b[3])), b


rows = []
for who in ("woman-b", "man-b"):
    walk = sorted((HERE / who / "char" / "Idle" / "animations" / "walk" / "east").glob("*.png"))
    frames = [Image.open(f).convert("RGBA") for f in walk]
    stand = Image.open(HERE / who / "east.png").convert("RGBA")
    hold = Image.open(HERE / "hold" / f"{who}-1.png").convert("RGBA")
    rows.append((who, [stand, hold] + frames))
    # The walk as a GIF, each frame on its own floor (as the people's build sets them).
    gif = []
    for f in frames:
        c = Image.new("RGBA", f.size, (146, 182, 214, 255))
        t, b = trim_floor(f)
        c.alpha_composite(t, (b[0], f.height - 2 - t.height))
        gif.append(c.convert("RGB").resize((f.width * 4, f.height * 4), Image.NEAREST))
    gif[0].save(HERE / f"walk-{who.split('-')[0]}.gif", save_all=True, append_images=gif[1:], duration=125, loop=0)

H = 70
W = max(sum(f.width + 4 for f in fs) for _, fs in rows) + 8
out = Image.new("RGBA", (W, (H + 6) * len(rows)), (146, 182, 214, 255))
d = ImageDraw.Draw(out)
for r, (who, fs) in enumerate(rows):
    x, floor = 4, r * (H + 6) + H
    for f in fs:
        t, b = trim_floor(f)
        out.alpha_composite(t, (x + b[0] - 8 if f.width > 64 else x + b[0], floor - t.height))
        x += (f.width if f.width <= 64 else f.width - 16) + 4
    d.line([(0, floor), (W, floor)], fill=(255, 255, 0, 120))
out.resize((out.width * 4, out.height * 4), Image.NEAREST).save(HERE / "clips-sheet.png")
print([(w, [f.size for f in fs]) for w, fs in rows])
