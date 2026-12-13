"""The officer's two pictures cleaned (the user, 2026-12-13: "fix that black pixel sticking out of his elbow on both pictures"):
what was left of the far elbow that held the rolled paper, three px behind his near arm, taken out of `bare-1` (cap on) and
`capoff-2` (bald, his cap in his hand: 10BA); then both on one 112 x 112 canvas (30 px more over him for the cap's flight,
his feet's last row 108), the start and the end of every clip."""
from pathlib import Path
from PIL import Image

T = Path(__file__).parent / "tries"
for src, name in (("bare-1", "on"), ("capoff-2", "off")):
    im = Image.open(T / f"{src}.png").convert("RGBA")
    for at in ((32, 50), (33, 50), (33, 51)):
        im.putpixel(at, (0, 0, 0, 0))
    im.save(T / f"{name}-80.png")
    big = Image.new("RGBA", (112, 112))
    big.paste(im, (8, 30))
    big.save(T / f"{name}.png")

# His salute (`salute-pose-2`): the white of the generator's ground caught between his arm and his face, cleared.
im = Image.open(T / "salute-pose-2.png").convert("RGBA")
for y in range(27, 35):
    for x in range(44, 48):
        p = im.getpixel((x, y))
        if min(p[:3]) > 160:
            im.putpixel((x, y), (0, 0, 0, 0))
big = Image.new("RGBA", (112, 112))
big.paste(im, (8, 30))
big.save(T / "salute.png")
