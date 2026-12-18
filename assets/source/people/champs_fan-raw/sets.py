"""Her approved pictures (../champs_b) on the clips' canvas, 96 x 112, feet's lowest row 104 (python sets.py): sets/<view>.png on transparency, sets/<view>-green.png on green.
Her cheer (cheer.png, colours.py) the same once it is there."""
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent; W, T, FOOT = 96, 112, 105; GREEN = (0, 200, 60, 255)
def put(im):
    im = im.convert("RGBA"); b = im.getchannel("A").point(lambda v: 255 if v > 127 else 0).getbbox(); c = im.crop(b); return c
for v in ("back", "front"):
    im = Image.open(H.parent / "champs_b" / f"{v}.png").convert("RGBA"); b = im.getbbox(); o = Image.new("RGBA", (W, T))
    o.paste(im.crop((0, 0, 64, b[3])), (16, FOOT - b[3])); o.save(H / "sets" / f"{v}.png"); g = Image.new("RGBA", (W, T), GREEN); g.alpha_composite(o); g.save(H / "sets" / f"{v}-green.png"); print(v, b, o.getbbox())
if (H / "cheer.png").exists():
    g = Image.new("RGBA", (W, T), GREEN); g.alpha_composite(Image.open(H / "cheer.png").convert("RGBA")); g.save(H / "sets" / "cheer-green.png")
