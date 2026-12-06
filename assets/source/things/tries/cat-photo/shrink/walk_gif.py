"""His approved game walk (16 frames) shrunk frame by frame to the photo's cat, both ways of `test.py`, each frame cut
from one fixed box round the whole clip (so his feet keep one line and nothing jitters from the shrink), walked slowly
to the right across the washed photo and out past its inner edge. A GIF, the two ways side by side, 8x."""
from pathlib import Path
import importlib.util

from PIL import Image, ImageDraw

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("t", HERE / "test.py"); t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
pv = t.pv
FPS, SPEED = 10, 9            # his clip's frames a second; px a second in the photo (his game pace shrunk, a stroll)


def main():
    raw = [Image.open(t.B / f"clips/walk/{i}.png").convert("RGBA") for i in range(16)]
    box = raw[0].getbbox()
    for f in raw[1:]:
        b = f.getbbox(); box = (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    k = 36 / 15
    ways = {name: [fn(f.crop(box), k) for f in raw] for name, fn in (("majority", t.majority), ("box", t.box))}
    S, frames = 8, []
    n = int((20 + 18) / SPEED * FPS) + 6
    for i in range(n):
        x = 1 + round(i * SPEED / FPS)
        row = Image.new("RGBA", (2 * (26 * S + 20), 25 * S + 20), (255, 255, 255, 255))
        d = ImageDraw.Draw(row)
        for j, (name, fs) in enumerate(ways.items()):
            f = fs[i % 16]
            c = Image.new("RGBA", (20, 20))
            c.alpha_composite(f, (x, 17 - f.height)) if x < 20 else None
            p = pv.photo(c).resize((26 * S, 25 * S), Image.NEAREST)
            row.alpha_composite(p, (j * (26 * S + 20), 18))
            d.text((j * (26 * S + 20) + 4, 3), name, fill=(0, 0, 0))
        frames.append(row)
    frames[0].save(Path(pv.T) / "shrink-walk.gif", save_all=True, append_images=frames[1:], duration=1000 // FPS, loop=0)
    print(len(frames), "frames")


if __name__ == "__main__":
    main()
