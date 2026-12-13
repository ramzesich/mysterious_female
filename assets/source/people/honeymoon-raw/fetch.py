"""One finished picture job to a file: python fetch.py <job id> <name>.png [<job id> <name>.png ...]"""
import sys
import urllib.request
from pathlib import Path
for job, name in zip(sys.argv[1::2], sys.argv[2::2]):
    q = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{job}/download", headers={"User-Agent": "Mozilla/5.0"})
    (Path(__file__).resolve().parent / name).write_bytes(urllib.request.urlopen(q).read())
