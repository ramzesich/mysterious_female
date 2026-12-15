"""Downloads his clips (gen/<name>/NN.png) and lays each out as a strip in %TEMP%: python fetch.py [name ...]"""
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent / "gen"
JOBS = {  # name: (job, frames)
    "calm-1": ("b4b6d365-219c-4adb-87c2-fb257a9c57a9", 16),
    "sneeze-1": ("a18b032e-530a-45f5-816d-cfe72dd370fe", 24), "sneeze-2": ("13b87178-431a-4ace-9ac0-555c62f42c7d", 24),
    "fresh-1": ("9fc87f6b-f630-4741-8133-252ef88ea4fd", 24), "fresh-2": ("6946180d-92fb-4f20-be25-c34aac2c765f", 24),
}


def get(name, i):
    for k in range(60):
        try:
            r = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{JOBS[name][0]}/download?index={i}", headers={"User-Agent": "Mozilla/5.0"})
            (HERE / name / f"{i:02d}.png").write_bytes(urllib.request.urlopen(r).read()); return
        except urllib.error.HTTPError as e:
            if e.code != 423:
                raise
            time.sleep(8)


def strip(name, box=(20, 10, 84, 92), k=4, cols=7):
    fs = sorted((HERE / name).glob("*.png")); w, h = (box[2] - box[0]) * k, (box[3] - box[1]) * k
    W = Image.new("RGB", (cols * (w + 2), -(-len(fs) // cols) * (h + 2))); d = ImageDraw.Draw(W)
    for i, f in enumerate(fs):
        x, y = i % cols * (w + 2), i // cols * (h + 2)
        W.paste(Image.open(f).convert("RGB").crop(box).resize((w, h), 0), (x, y)); d.text((x + 3, y + 2), f.stem, fill="black")
    out = Path(os.environ["LOCALAPPDATA"]) / f"Temp/bumbusik-fill/buffet/sz-{name}.png"; W.save(out); print(out, W.size)


if __name__ == "__main__":
    for n in sys.argv[1:] or JOBS:
        (HERE / n).mkdir(exist_ok=True)
        if len(list((HERE / n).glob("*.png"))) <= JOBS[n][1]:
            get(n, 0)
            with ThreadPoolExecutor(4) as ex:
                list(ex.map(lambda i: get(n, i), range(1, JOBS[n][1] + 1)))
        strip(n)
