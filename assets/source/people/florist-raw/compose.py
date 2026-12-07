"""The florist's inputs: her side view with the bouquet set in front of her, on 96 x 80 (her middle column 40, her feet's lowest
row 77), for the edit into her carrying it. python compose.py"""
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent
(H / "inputs").mkdir(exist_ok=True)
E, B = Image.open(H / "east.png").convert("RGBA"), Image.open(H / "bouquet-a.png").convert("RGBA")
o = Image.new("RGBA", (96, 80))
o.alpha_composite(E, (40 - 32, 77 - 61))
o.alpha_composite(B, (37, 8))
o.save(H / "inputs/carry.png")
o.resize((768, 640), 0).save(H / "inputs/carry-8x.png")
