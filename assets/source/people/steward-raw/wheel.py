"""His clip `wheel` (he wheels the empty trolley off aft): frames 1 to 10 of `wheel-b/` (PixMiniMax, 16 frames, seed 2; one whole
stride, 11 is 1 again), cropped as `tug` is (80 px at x 20, y 40), the bare skin at his waist put back as his shirt. Printed: the
planted foot's slide a frame, his pace."""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "steward" / "wheel"; OUT.mkdir(exist_ok=True)
skin = lambda q: q[3] and q[0] > 120 and q[0] - q[2] > 45 and q[1] < q[0]
feet = []
for k in range(10):
    im = Image.open(HERE / f"wheel-b/{k + 1}.png").convert("RGBA").crop((20, 40, 100, 120)); n = 0
    for y in range(42, 56):
        for x in range(0, 34):
            if skin(im.getpixel((x, y))):
                im.putpixel((x, y), (207, 208, 208, 255) if im.getpixel((x, y - 1))[:3] != (45, 49, 66) and y < 50 else (40, 44, 62, 255)); n += 1
    im.save(OUT / f"{k}.png")
    feet.append((k, n, sorted({x for x in range(36) for y in (78, 79) if im.getpixel((x, y))[3]})))
for f in feet: print(*f)
s = Image.new("RGB", (400, 160), (236, 226, 204))
for k in range(10):
    im = Image.open(OUT / f"{k}.png"); s.paste(im, (k % 5 * 80, k // 5 * 80), im)
s.resize((1600, 640), Image.NEAREST).save(HERE / "wheel.png")
