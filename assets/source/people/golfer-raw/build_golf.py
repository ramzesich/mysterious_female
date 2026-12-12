"""The golfer's ball and cup for the game, in their own colours (the palette greens a paper's greys), into assets/ship/golf/:
ball.png (ball.py's, 7 px, PP), cup-mouth.png and cup-body.png (cup4, cropped to its drawing, cut at its blue band: the
mouth under the ball, the body over it, so the ball rolls into the opening and is gone behind the wall), cup.json (the band's
column).

    python assets/source/people/golfer-raw/build_golf.py"""
from pathlib import Path
import json
import shutil
from PIL import Image
import numpy as np

R = Path(__file__).resolve().parent
O = R.parents[3] / "assets/ship/golf"
O.mkdir(parents=True, exist_ok=True)
shutil.copy(R / "ball.png", O / "ball.png")
cup = Image.open(R / "cup/cup4.png").convert("RGBA")
cup = cup.crop(cup.getbbox())
a = np.array(cup)
band = int(np.where((a[:, :, 2].astype(int) > a[:, :, 0].astype(int) + 60) & (a[:, :, 3] > 0))[1].min())
m, b = a.copy(), a.copy()
m[:, band:] = 0
b[:, :band] = 0
Image.fromarray(m).save(O / "cup-mouth.png")
Image.fromarray(b).save(O / "cup-body.png")
(O / "cup.json").write_text(json.dumps({"band": band, "w": cup.width, "h": cup.height}) + "\n")
print("cup", cup.size, "band", band)
