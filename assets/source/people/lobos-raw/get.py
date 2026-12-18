"""python get.py <out> <job> [index]: one picture of a job into tries/; python get.py sheet <out> <name...>: those side by side, 6 times."""
import sys, urllib.request
from pathlib import Path
from PIL import Image
T = Path(__file__).resolve().parent / "tries"
if sys.argv[1] == "sheet":
    L = [Image.open(T / f"{n}.png").convert("RGB") for n in sys.argv[3:]]; o = Image.new("RGB", (sum(i.width for i in L) * 6, L[0].height * 6))
    x = 0
    for i in L: o.paste(i.resize((i.width * 6, i.height * 6), 0), (x, 0)); x += i.width * 6
    o.save(T / f"{sys.argv[2]}.png")
else:
    i = sys.argv[3] if len(sys.argv) > 3 else 0
    r = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{sys.argv[2]}/download?index={i}", headers={"User-Agent": "Mozilla/5.0"}); (T / f"{sys.argv[1]}.png").write_bytes(urllib.request.urlopen(r).read())
