"""The three characters' pictures from PixelLab: python get.py -> tries/<label>-<direction>.png"""
import io, urllib.request, zipfile
from pathlib import Path
H = Path(__file__).resolve().parent
for label, cid in (("tender", "22b1367e-fdb0-4c85-b0a5-fc56c2c081ce"),):
    r = urllib.request.Request(f"https://api.pixellab.ai/mcp/characters/{cid}/download", headers={"User-Agent": "Mozilla/5.0"})
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(r).read()))
    for n in z.namelist():
        if "/rotations/" in n and n.endswith(".png"):
            (H / "tries" / f"{label}-{n.rsplit('/', 1)[1]}").write_bytes(z.read(n))
