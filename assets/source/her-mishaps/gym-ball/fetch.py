"""python fetch.py <job> <name> [frames]: a job's picture (or its frames 0..n) into tries/."""
import sys, time, urllib.request, urllib.error
from pathlib import Path
T = Path(__file__).resolve().parent / "tries"
def get(u):
    for _ in range(20):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 423: raise
            time.sleep(5)
job, name, n = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None; u = f"https://api.pixellab.ai/mcp/images/{job}/download"
if n is None: (T / f"{name}.png").write_bytes(get(u))
else:
    (T / name).mkdir(exist_ok=True)
    for i in range(n + 1): (T / name / f"{i:02d}.png").write_bytes(get(f"{u}?index={i}"))
