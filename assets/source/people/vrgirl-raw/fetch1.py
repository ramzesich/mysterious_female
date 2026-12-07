"""Download single pictures: python fetch1.py <name> <job> ...; each into tries/<name>.png."""
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
a = sys.argv[1:]
for name, job in zip(a[::2], a[1::2]):
    r = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{job}/download", headers={"User-Agent": "Mozilla/5.0"})
    (HERE / "tries" / f"{name}.png").write_bytes(urllib.request.urlopen(r, timeout=60).read())
    print(name)
