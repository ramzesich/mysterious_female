"""The three characters' pictures from PixelLab: python get.py -> tries/<label>-<direction>.png"""
import io, urllib.request, zipfile
from pathlib import Path
H = Path(__file__).resolve().parent
for label, cid in (("12AB", "4029c566-8781-422d-8ebe-b57f0d3efebf"), ("12AC", "d5214258-fcc1-496c-9a14-443168e72359"), ("12AD", "8ab23a8f-5f0f-4125-b5ea-093a5e517b1e")):
    r = urllib.request.Request(f"https://api.pixellab.ai/mcp/characters/{cid}/download", headers={"User-Agent": "Mozilla/5.0"})
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(r).read()))
    for n in z.namelist():
        if "/rotations/" in n and n.endswith(".png"):
            (H / "tries" / f"{label}-{n.rsplit('/', 1)[1]}").write_bytes(z.read(n))
