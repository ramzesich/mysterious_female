"""Fetch a clip job's frames into clips/<name>/NN.png: python clips.py <job id> <name> <frames> [...]"""
import sys
import urllib.request
from pathlib import Path
A = sys.argv[1:]
for job, name, n in zip(A[::3], A[1::3], A[2::3]):
    d = Path(__file__).resolve().parent / "clips" / name
    d.mkdir(parents=True, exist_ok=True)
    for i in range(int(n) + 1):
        q = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{job}/download?index={i}", headers={"User-Agent": "Mozilla/5.0"})
        (d / f"{i:02d}.png").write_bytes(urllib.request.urlopen(q).read())
