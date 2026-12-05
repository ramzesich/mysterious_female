"""The barman's cork clips (row 88): PixMiniMax jobs downloaded frame by frame into raw/<clip>-<try>/NN.png."""
import sys, time, urllib.request
from pathlib import Path
JOBS = {
    "fetch-a": "14496504-9912-4a2c-8ba5-3ff4f6f403ec", "fetch-b": "f852ad97-ca13-4a39-81eb-57390e204243",
    "shake-a": "e1d667d7-5256-49a8-9760-9bdb28aa337e", "shake-b": "2177c894-5188-4995-9f5d-b02b49f21d3f",
    "pop-a": "f434544b-9279-4135-85d6-7f9545fcaec4", "pop-b": "77e67823-70bb-41dc-a335-b927dfc01cda",
    "away-a": "4dd81ebf-0047-4f12-a526-59d863d03b02", "away-b": "b6feb758-57ef-4d22-bf51-ee6d1e81e1ad",
}
HERE = Path(__file__).parent
for name, job in JOBS.items():
    out = HERE / "raw" / name
    out.mkdir(parents=True, exist_ok=True)
    for i in range(9):
        req = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{job}/download?index={i}", headers={"User-Agent": "bumbusik-build"})
        (out / f"{i:02d}.png").write_bytes(urllib.request.urlopen(req).read())
    print(name, "ok")
