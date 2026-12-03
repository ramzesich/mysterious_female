"""His push off and glide (row 83, 2026-12-03), from push-1 (PixMiniMax `b3cc39da-…`, from `knees-fwd.png`): the
generator rolled the chair aft inside the picture as his feet pushed (his feet stay planted), 0 to 22 px by the
backrest's edge; each frame is set back on the chair (the game moves him by `DX` during the push, so his feet stay on
the floor), on a canvas 16 px wider on the left for his straightened legs (the chair's middle at x 42), the base frame
0's in every frame. Frames 5 to 8 are the glide; frame 6 is held while he glides.

    python push_fix.py        (from this folder)
Into push/0..8.png; DX printed.
"""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
DX = [0, 3, 9, 15, 18, 21, 22, 22, 21]
PAD, W = 16, 80
BASE = (12, 57, 46, 64)

if __name__ == "__main__":
    (HERE / "push").mkdir(exist_ok=True)
    f0 = Image.open(HERE / "push-1" / "0.png").convert("RGBA")
    base = f0.crop(BASE)
    for i, dx in enumerate(DX):
        f = Image.open(HERE / "push-1" / f"{i}.png").convert("RGBA")
        out = Image.new("RGBA", (W, 64))
        out.alpha_composite(f, (PAD - dx, 0)) if PAD - dx >= 0 else out.alpha_composite(f.crop((dx - PAD, 0, 64, 64)), (0, 0))
        out.paste(Image.new("RGBA", base.size), (BASE[0] + PAD, BASE[1]))
        out.alpha_composite(base, (BASE[0] + PAD, BASE[1]))
        out.save(HERE / "push" / f"{i}.png")
    print("DX", DX)
