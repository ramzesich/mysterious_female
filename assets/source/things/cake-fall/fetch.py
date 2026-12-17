"""Fetches jobs: python fetch.py <name> <job> [frames]."""
import sys, urllib.request, json
from pathlib import Path
H = Path(__file__).resolve().parent; (H / "tries").mkdir(exist_ok=True)
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
n, j = sys.argv[1:3]; k = int(sys.argv[3]) if len(sys.argv) > 3 else 0
if not k: (H / "tries" / f"{n}.png").write_bytes(get(f"https://api.pixellab.ai/mcp/images/{j}/download"))
else:
    d = H / "tries" / n; d.mkdir(exist_ok=True)
    for i in range(k): (d / f"{i:02d}.png").write_bytes(get(f"https://api.pixellab.ai/mcp/images/{j}/download?index={i}"))
