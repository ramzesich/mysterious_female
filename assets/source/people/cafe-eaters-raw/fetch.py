"""Downloads the eaters' clips, a folder a job: python fetch.py [name]"""
import sys
import urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent / "gen"
JOBS = {"boy1": "b8e57cfa-45d5-4460-a1f2-33206305cfaa", "boy2": "9ac75a3d-85dc-412c-b41c-541a382a4ba9", "boy11": "65ff36a1-8f14-4667-9bc0-ead32472aa59",
        "boy12": "135aac66-0194-477c-85d0-9a61e439a0b6", "boy13": "3f69439d-8750-4726-acb1-6d343320254e",
        "man1": "745a0be2-19cf-428a-b7a5-e81a7b453c15", "man2": "9261b9bf-9506-4823-9b75-dc3f14c02238"}
for name, job in JOBS.items():
    if len(sys.argv) > 1 and name not in sys.argv[1:]:
        continue
    (HERE / name).mkdir(parents=True, exist_ok=True)
    for i in range(17):
        r = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{job}/download?index={i}", headers={"User-Agent": "Mozilla/5.0"})
        (HERE / name / f"{i:02d}.png").write_bytes(urllib.request.urlopen(r).read())
