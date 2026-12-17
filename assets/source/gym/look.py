"""look.py <zoom> <names...>: pictures of tries/ side by side on the mirror's colour (tries/look.png)."""
import sys
from pathlib import Path
from PIL import Image
T = Path(__file__).resolve().parent / "tries"; z = int(sys.argv[1]); L = [Image.open(T / f"{n}.png").convert("RGBA") for n in sys.argv[2:]]
o = Image.new("RGB", (sum(i.width * z + 10 for i in L), max(i.height for i in L) * z), (176, 196, 205)); x = 0
for n, i in zip(sys.argv[2:], L): print(n, i.size, i.getbbox()); g = i.resize((i.width * z, i.height * z), 0); o.paste(g, (x, 0), g); x += g.width + 10
o.save(T / "look.png")
