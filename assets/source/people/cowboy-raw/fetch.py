"""Download PixMiniMax clips: python fetch.py <folder> <job> <frames> ...; each frame into <folder>/<i>.png (0 the input)."""
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
a = sys.argv[1:]
for folder, job, n in zip(a[::3], a[1::3], a[2::3]):
    out = ROOT / folder
    out.mkdir(parents=True, exist_ok=True)
    for i in range(int(n) + 1):
        r = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{job}/download?index={i}", headers={"User-Agent": "Mozilla/5.0"})
        (out / f"{i}.png").write_bytes(urllib.request.urlopen(r, timeout=60).read())
    print(folder, n)
