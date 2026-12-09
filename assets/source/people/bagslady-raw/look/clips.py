"""Her three clips with the bags (the user, 2026-12-09), into `bagslady/` for tools/build_people.py, on her standing
picture's canvas (64 x 64: the 96 px work canvas less 8 px on the left, as `stand-96.png` was padded), each frame set
so her back heel stays on her stand's column (the end pose stands 5 px further back than her stand: the clip slid her
feet otherwise):
  bagsdown   the bags set down, her stand (mended) to the approved end (`raw/down-b` 1-7, `end-2-clean.png`)
  bagslook   the nod over them (`clip/look-*`, by look_rule.py)
  bagssearch her hand into the red bag and out (`raw/search-a` 1-7, `end-2-clean.png`)
The pick-up is `bagsdown` played backwards (src/world/hazards.js `bagging`)."""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
OUT = HERE.parent.parent / "bagslady"
STAND = Image.open(HERE / "stand-96.png").convert("RGBA")
END = Image.open(HERE / "end-2-clean.png").convert("RGBA")


def heel(f):
    y = f.getbbox()[3] - 1
    return min(x for x in range(f.width) if f.getpixel((x, y))[3]), y


HX, HY = heel(STAND)


def placed(f):
    hx, hy = heel(f)
    out = Image.new("RGBA", f.size)
    out.alpha_composite(f, (HX - hx, HY - hy))
    return out.crop((8, 0, 72, 64))


CLIPS = {
    "bagsdown": [STAND] + [Image.open(HERE / f"raw/down-b/{i}.png").convert("RGBA") for i in range(1, 8)] + [END],
    "bagslook": [Image.open(HERE / f"clip/look-{i}.png").convert("RGBA") for i in range(4)],
    "bagssearch": [Image.open(HERE / f"raw/search-a/{i}.png").convert("RGBA") for i in range(1, 8)] + [END],
}

if __name__ == "__main__":
    for name, frames in CLIPS.items():
        d = OUT / name
        d.mkdir(exist_ok=True)
        for old in d.glob("*.png"):
            old.unlink()
        for i, f in enumerate(frames):
            placed(f).save(d / f"{i}.png")
        print(name, len(frames))
    s = Image.open(OUT / "stand.png").convert("RGBA")
    print("stand == bagsdown/0:", list(s.getdata()) == list(Image.open(OUT / "bagsdown/0.png").convert("RGBA").getdata()))
