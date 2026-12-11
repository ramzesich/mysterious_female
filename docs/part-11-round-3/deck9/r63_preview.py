"""Row 63's towel-cape kid previewed on his own spot: deck 9 aft, 232 to 242 m from the renderer (she out of sight), each
clip's frames shrunk as the people's build shrinks them (0.72, by the canvas, on the palette) and stood on the floor 1 px
lower, as walkers are; a strip per clip (3x) and a GIF each, into docs/part-11-round-3/deck9/r63-*.

    python docs/part-11-round-3/deck9/r63_preview.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from build_people import shrunk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
RAW = ROOT / "assets/source/people/capekid-raw/raw"
S = "window.__ship"
D9 = floor_y(9)
A0, Z0 = 232.0, 242.0
CLIPS = [  # name, frames, where (m), frames a second, mirrored
    ("walk", [RAW / f"walk1/{i}.png" for i in range(8)], 237.6, 8, False),
    ("listen", [RAW / f"listen1/{i}.png" for i in range(8)], 235.6, 4, False),
    ("bite", [RAW / f"bite1/{i}.png" for i in range(8)], 238.2, 3.3, False),
    ("spin", [RAW / f"spin2-clean/{i}.png" for i in range(13)] + [RAW / "spin2-clean/12.png"] * 6, 237.6, 12, False),
]
Z = 3


def background():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None)
        b.wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {X(229)}, y: {D9}, route: 'inside'}})")
        b.wait(1.0)
        b.eval(f"{S}.player.setAlpha(0)")
        L, R = int(X(A0)), int(X(Z0))
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({(L + R) // 2}, {D9 - 72}); }})()")
        b.advance(0.5, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        print("errors:", b.eval("window.__errors || []"))
        return img, v
    finally:
        b.close()


def main():
    img, (vx, vy) = background()
    strips = []
    for name, files, m, fps, flip in CLIPS:
        cx = int(X(m))
        box = (cx - 64 - int(vx), D9 - 74 - int(vy), cx + 64 - int(vx), D9 + 6 - int(vy))
        bg = img.crop(box).convert("RGBA")
        frames = []
        for f in files:
            fr = shrunk(Image.open(f).convert("RGBA"), 0.72, canvas=True)
            if flip:
                fr = fr.transpose(Image.FLIP_LEFT_RIGHT)
            t = bg.copy()
            # (his canvas's middle column on his spot, its bottom row 1 px under the floor)
            t.alpha_composite(fr, (64 - fr.width // 2, 74 + 1 - fr.height + 1))
            frames.append(t.resize((t.width * Z, t.height * Z), Image.NEAREST))
        n = len(files) if name != "spin" else 13
        row = Image.new("RGB", (frames[0].width * n, frames[0].height))
        for i in range(n):
            row.paste(frames[i].convert("RGB"), (i * frames[0].width, 0))
        row.save(OUT / f"r63-{name}.png")
        frames[0].save(OUT / f"r63-{name}.gif", save_all=True, append_images=frames[1:], duration=int(1000 / fps), loop=0)
        strips.append(row)
        print(name, row.size)


if __name__ == "__main__":
    main()
