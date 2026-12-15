"""A clip over the game's chair, table and tangerine, enlarged, for checking: python sheet_view.py name [frames]"""
import json, os, sys
from pathlib import Path
from PIL import Image, ImageDraw
from cut import compose
from fruit import tangerine
HERE = Path(__file__).resolve().parent
name = sys.argv[1]
o = HERE / "clips" / name
fs = sorted(o.glob("*.png"))
ch = json.load(open(o / "chair.json"))
fr = json.load(open(o / "fruit.json")) if (o / "fruit.json").exists() else [None] * len(fs)
k, box, cols = 6, (34, 10, 96, 94), 5
W = Image.new("RGB", (cols * ((box[2] - box[0]) * k + 4), -(-len(fs) // cols) * ((box[3] - box[1]) * k + 4)))
d = ImageDraw.Draw(W)
for i, f in enumerate(fs):
    her = Image.new("RGBA", (132, 104))
    if fr[i]:
        her.alpha_composite(tangerine(), tuple(fr[i]))
    her.alpha_composite(Image.open(f).convert("RGBA"))
    im = compose(her, ch[i]).convert("RGB").crop(box).resize(((box[2] - box[0]) * k, (box[3] - box[1]) * k), 0)
    x, y = i % cols * (im.width + 4), i // cols * (im.height + 4)
    W.paste(im, (x, y)); d.text((x + 4, y + 3), f.stem, fill="black")
W.save(os.environ["LOCALAPPDATA"] + f"/Temp/bumbusik-fill/buffet/v-{name}.png"); print(W.size)
