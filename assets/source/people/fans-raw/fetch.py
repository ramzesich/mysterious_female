"""One job's pictures: python fetch.py <job> <folder in tries> <frames after the first>  (a dropped connection is tried again)"""
import sys, time, urllib.request
from pathlib import Path
job, name, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
D = Path(__file__).resolve().parent / "tries" / name; D.mkdir(parents=True, exist_ok=True)
for i in range(n + 1):
    r = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{job}/download?index={i}", headers={"User-Agent": "Mozilla/5.0"})
    for k in range(5):
        try:
            (D / f"{i}.png").write_bytes(urllib.request.urlopen(r, timeout=20).read()); break
        except OSError:
            if k == 4: raise
            time.sleep(2)
