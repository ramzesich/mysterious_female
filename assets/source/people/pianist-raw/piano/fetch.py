"""The pianist's playing clips (PixMiniMax from `still.png`, pinned to it as their end) into raw/<name>/00..08.png."""
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
JOBS = {"play-a": "4e5eba62-9db2-4230-99c2-3b9595c7b8da", "play-b": "21861a9e-a0d8-42e2-831d-02fe4a6282ce"}
for name, job in JOBS.items():
    out = HERE / "raw" / name
    out.mkdir(parents=True, exist_ok=True)
    for i in range(9):
        req = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{job}/download?index={i}", headers={"User-Agent": "bumbusik-build"})
        (out / f"{i:02d}.png").write_bytes(urllib.request.urlopen(req).read())
