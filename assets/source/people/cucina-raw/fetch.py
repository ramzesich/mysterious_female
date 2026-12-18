"""The clips' raw frames from PixelLab: python fetch.py <name> <job> <frames>, into tries/<name>/ (0 is the picture given)."""
import sys, urllib.request
from pathlib import Path
H = Path(__file__).resolve().parent
n, job, k = sys.argv[1], sys.argv[2], int(sys.argv[3]); (H / "tries" / n).mkdir(parents=True, exist_ok=True)
for i in range(k + 1):
    r = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{job}/download?index={i}", headers={"User-Agent": "Mozilla/5.0"})
    (H / "tries" / n / f"{i:02d}.png").write_bytes(urllib.request.urlopen(r).read())
