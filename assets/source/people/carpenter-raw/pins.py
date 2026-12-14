"""The loop's three pinned pictures on green, the steps drawn as they are: pin-pleased, pin-catch, pin-hold.png (the poses cut off their own steps first)."""
from pathlib import Path
from PIL import Image, ImageDraw
from steps import steps
R = Path(__file__).resolve().parent


def cut(im):
    """Him and the panel off the steps: what is not a step's own colour (or the white the generator filled under them)."""
    im = im.convert("RGBA"); st = steps(); out = im.copy()
    for y in range(96):
        for x in range(96):
            r, g, b, a = im.getpixel((x, y)); s = st.getpixel((x, y))
            stepish = min(abs(r - q[0]) + abs(g - q[1]) + abs(b - q[2]) for q in ((0x0b, 0x5e, 0x65), (0xd8, 0xcd, 0xb8), (255, 255, 255))) < 60
            near = any(0 <= x + i < 96 and 0 <= y + j < 96 and st.getpixel((x + i, y + j))[3] for i in (-1, 0, 1) for j in (-1, 0, 1))
            if y > 50 and (stepish and x < 60 or s[3] and abs(r - s[0]) + abs(g - s[1]) + abs(b - s[2]) < 60): out.putpixel((x, y), (0, 0, 0, 0))
    return out


def clean(k):
    im = Image.open(R / f"step-{k}.png").convert("RGBA")
    if k == "hold":      # the panel's old edge beside his hand
        for y in range(96):
            for x in range(39, 42):
                r, g, b, a = im.getpixel((x, y))
                if not (35 <= y <= 43): im.putpixel((x, y), (0, 0, 0, 0))
    if k == "catch": ImageDraw.Draw(im).rectangle((15, 5, 37, 26), fill=(0, 0, 0, 0)) if False else [im.putpixel((x, y), (0, 0, 0, 0)) for x in range(15, 39) for y in range(5, 28) if not (x > 23 and y > 23)]
    return cut(im)


pan = Image.open(R / "panel-rough.png").convert("RGBA")
def pin(k):
    im = Image.new("RGBA", (96, 96), (0, 177, 64, 255)); im.alpha_composite(steps()); fig = clean(k)
    if k != "catch":
        for y in range(96):
            for x in range(42, 96):
                fig.putpixel((x, y), (0, 0, 0, 0))
        im.alpha_composite(pan, (42, 18))
    im.alpha_composite(fig); return im
if __name__ == "__main__":
    for k in ("pleased", "catch", "hold"): pin(k).convert("RGB").save(R / f"pin-{k}.png")
