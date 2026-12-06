"""Row H's three clips over the real spot (2026-12-06): each cut frame (`assets/source/things/hammock/clips/cut/`) laid
over the renderer's picture of the walkway's forward end without the hammock (h_tries.py's shot), the ceiling strap as
the game will draw it, the walkway's railing, its floor band and the hull's outer wall in front (`rail.png`). At 10
frames a second: her standing a beat, getting in, the reading held (her resting picture, DG), getting out. Into
docs/part-11-round-3/deck7/h-clips.gif (3x) and h-clips.png (every frame of `in` and `out`, 2x).

    python docs/part-11-round-3/deck7/h_clips_gif.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image, ImageDraw  # noqa: E402

import h_tries as H  # noqa: E402

OUT = Path(__file__).resolve().parent
CL = ROOT / "assets" / "source" / "things" / "hammock" / "clips"
CROP = (50, 50, 210, 146)


def main():
    bare, mag, _ = H.shots()
    place = bare.crop(CROP).convert("RGBA")
    setp = Image.open(CL / "set.png").convert("RGBA")
    rail = Image.open(CL / "rail.png")
    strap = Image.new("RGBA", place.size, (0, 0, 0, 0))
    cols = [x for x in range(setp.width) if setp.getpixel((x, 5))[:3] == (74, 84, 98)]
    for x in cols:
        for y in range(28):
            if setp.getpixel((x, y))[:3] == (74, 84, 98):
                strap.putpixel((x, y), (74, 84, 98, 255))
    def frame(p):
        t = place.copy()
        t.alpha_composite(Image.open(p).convert("RGBA"))
        t.paste(place, (0, 0), rail)
        t.alpha_composite(strap)                 # (the game's strap, over what the rail mask kept clear for it)
        return t.convert("RGB")
    clip = lambda n: [frame(p) for p in sorted((CL / "cut" / n).glob("*.png"), key=lambda q: int(q.stem))]  # noqa: E731
    cin, cout = clip("in"), clip("out")
    seq = [cin[0]] * 8 + cin + [cin[-1]] * 25 + cout + [cout[-1]] * 8
    Z = 3
    big = [f.resize((f.width * Z, f.height * Z), Image.NEAREST) for f in seq]
    big[0].save(OUT / "h-clips.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
    rows = [cin, cout]
    w, h = cin[0].size
    cols = max(len(r) for r in rows)
    sheet = Image.new("RGB", (cols * (w + 2), len(rows) * (h + 12)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for r, fr in enumerate(rows):
        for k, f in enumerate(fr):
            sheet.paste(f, (k * (w + 2), r * (h + 12)))
            d.text((k * (w + 2) + 2, r * (h + 12) + h), str(k), fill=(0, 0, 0))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(OUT / "h-clips.png")
    print(len(seq), "frames")


if __name__ == "__main__":
    main()
