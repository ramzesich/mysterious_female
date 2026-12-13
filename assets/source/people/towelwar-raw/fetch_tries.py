"""The towel war's tries (deck 11, VS, VV; the user, 2026-12-13): each pro character's eight rotations into tries/<name>-<direction>.png,
and a sheet of them beside her (tries/sheet.png, 6x, the floor's line and a ruler of the head's row).

    python assets/source/people/towelwar-raw/fetch_tries.py"""
import io
import json
import urllib.request
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
T = {"diva-A": "3ee6c0b4-f058-41bf-a31c-4410e60aa84c", "diva-B": "e346b347-6c2e-4f83-af5d-e0dfc9c0540e",
     "sporty-A": "cbf65c93-48c0-494a-af19-61daa62fc2b0", "sporty-B": "836aa743-ab8a-4c1d-89a1-efce6475bd5c"}
for n, i in T.items():
    if (HERE / f"tries/{n}-east.png").exists():
        continue
    r = urllib.request.Request(f"https://api.pixellab.ai/mcp/characters/{i}/download", headers={"User-Agent": "Mozilla/5.0"})
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(r, timeout=120).read()))
    for e in z.namelist():
        p = e.split("/")
        if len(p) == 3 and p[1] == "rotations":
            (HERE / f"tries/{n}-{p[2]}").write_bytes(z.read(e))
LET = {"diva-A": "VX", "diva-B": "VY", "sporty-A": "VZ", "sporty-B": "WA"}
from PIL import ImageFont
FONT = ImageFont.truetype("arialbd.ttf", 34)
H = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA")
hd = json.loads((ROOT / "assets/sprites/her.json").read_text("utf8"))
i, n, c = hd["anims"]["stand"][0], hd["cols"], hd["cell"]
her = H.crop((i % n * c, i // n * c, i % n * c + c, i // n * c + c))
her = her.crop(her.getbbox())
Z, ROW = 6, 66
cols = [("her", her)] + [(k, None) for k in T]
W = 70
sheet = Image.new("RGB", (W * 5 * Z, (ROW + 4) * Z + 64 * 3 + 40), (120, 170, 205))
d = ImageDraw.Draw(sheet)
for j, (k, im) in enumerate(cols):
    if im is None:
        im = Image.open(HERE / f"tries/{k}-{'east' if 'diva' in k else 'west'}.png").convert("RGBA")
        im = im.crop(im.getbbox())
    b = im.resize((im.width * Z, im.height * Z), Image.NEAREST)
    sheet.paste(b, (j * W * Z + (W * Z - b.width) // 2, ROW * Z - b.height), b)
    d.text((j * W * Z + 8, ROW * Z + 6), f"{k}  {im.width} x {im.height} px", fill=(20, 20, 40))
    if k in T:
        d.text((j * W * Z + 12, 10), LET[k], fill=(20, 20, 40), font=FONT)
        for q, r in enumerate(("south", "north")):
            s = Image.open(HERE / f"tries/{k}-{r}.png").convert("RGBA")
            s = s.resize((s.width * 3, s.height * 3), Image.NEAREST)
            sheet.paste(s, (j * W * Z + 10 + q * 200, ROW * Z + 30), s)
d.line([(0, ROW * Z), (sheet.width, ROW * Z)], fill=(60, 60, 90), width=2)
sheet.save(HERE / "tries/sheet.png")
print(sheet.size)
