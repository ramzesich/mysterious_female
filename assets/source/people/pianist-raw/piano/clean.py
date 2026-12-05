"""Magnum's pianist's playing loop (the user, 2026-12-05: "Generate a normally looking pianist with the piano, from the
side, playing"; E chosen of four): every frame is `still.png`, with only his arms and hands taken from the clip
`raw/play-b/` where it changed them (more than 60 in the three channels together, inside his arms' box: x 4 to 30,
rows 24 to 44). The generator shifts colours a little all over and turned his head in a frame, so the piano, the bench
and his head and body stay the still's own pixels. Into `clean/0..7.png` (8 is 0 again).
"""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
BOX = (4, 24, 30, 44)
still = Image.open(HERE / "still.png").convert("RGBA")
out = HERE / "clean"
out.mkdir(exist_ok=True)
for i in range(8):
    f = Image.open(HERE / "raw" / "play-b" / f"{i:02d}.png").convert("RGBA")
    im = still.copy()
    for y in range(BOX[1], BOX[3] + 1):
        for x in range(BOX[0], BOX[2] + 1):
            a, b = f.getpixel((x, y)), still.getpixel((x, y))
            if sum(abs(p - q) for p, q in zip(a, b)) > 60:
                im.putpixel((x, y), a)
    im.save(out / f"{i}.png")
