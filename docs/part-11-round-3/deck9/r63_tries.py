import sys
sys.path.insert(0, "tools")
from PIL import Image, ImageDraw
from build_people import shrunk
T = "assets/source/people/capekid-raw/tries/"
her = Image.open("assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84))
king = shrunk(Image.open("assets/source/people/splash_king/stand.png").convert("RGBA"), 0.72, canvas=True)
figs = [("her", her), ("king", king)]
for n in "AB":
    for d in ("east", "north", "south"):
        figs.append((f"{n}-{d}", shrunk(Image.open(T + f"{n}-{d}.png").convert("RGBA"), 0.72, canvas=True)))
W = sum(f.width + 8 for _, f in figs) + 8
H = 96
im = Image.new("RGBA", (W, H), (236, 226, 208, 255))
x = 8
for name, f in figs:
    b = f.getbbox()
    im.alpha_composite(f, (x, H - 6 - b[3]))
    print(name, "height", b[3] - b[1])
    x += f.width + 8
ImageDraw.Draw(im).line((0, H - 6, W, H - 6), fill=(120, 100, 90, 255))
im = im.resize((W * 4, H * 4), Image.NEAREST)
im.save(sys.argv[1])
