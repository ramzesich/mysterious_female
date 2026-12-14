"""Her book dressed as its real cover (assets/source/people/oldlady2-raw/cover8.py): every frame with the book, enlarged -> %TEMP%/book8-*.png"""
import sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw
R = Path(__file__).resolve().parents[3]; H = R / "assets/source/people/oldlady2-raw"; sys.path.insert(0, str(H))
from cover8 import dressed
T = Path(tempfile.gettempdir())
def sheet(name, clips, Z=7, cols=7):
    L = [(c, int(p.stem), Image.open(p).convert("RGBA")) for c in clips for p in sorted((H / "clean" / c).glob("*.png"))]
    L = [(c, k, dressed(i, c, k)) for c, k, i in L if c != "upread" or k < 7]
    if name == "c": L = L[::2]
    W, HT = 40, 34; o = Image.new("RGBA", (cols * (W * Z + 4), -(-len(L) // cols) * (HT * Z + 4)), (120, 170, 205, 255)); d = ImageDraw.Draw(o)
    for n, (c, k, i) in enumerate(L):
        at = (50, 34) if i.width > 100 else (32, 22)
        x, y = n % cols * (W * Z + 4), n // cols * (HT * Z + 4)
        o.alpha_composite(i.crop((*at, at[0] + W, at[1] + HT)).resize((W * Z, HT * Z), 0), (x, y)); d.text((x + 4, y + 2), f"{c} {k}", fill=(0, 0, 0))
    o.save(T / f"book8-{name}.png")
sheet("a", ["read", "look", "take"]); sheet("b", ["give", "upread"]); sheet("c", ["sip", "back"])
