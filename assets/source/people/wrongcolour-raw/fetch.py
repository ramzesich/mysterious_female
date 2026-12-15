"""Downloads their clips (gen/<name>/NN.png) and lays each out as a strip in %TEMP%: python fetch.py [name ...]"""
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
    "scroll-1": ("e5c14963-3ea4-4f54-ba14-cdf3ae8212c1", 16), "mirror-1": ("5130e154-e7bd-46ca-8a60-225db98aeb2a", 24),
    "pour-1": ("6ada4ce7-14b8-4f6d-b2cd-c7c2f56945cd", 32), "pour-2": ("ff700c21-af1e-4ffe-8285-e9ada56ef68b", 32), "pour-3": ("a56c0c4e-7ebb-492e-a075-8a6a7b216734", 32),
    # (her head-shake again, she alone, 72 x 72: still/start-cut.png's columns 12 to 83 from row 20)
    "no-1": ("8bb19b7e-6431-480f-becb-b47a63fab33f", 24), "no-2": ("a28c893d-a5a6-48f1-bc95-9164ded0aeb6", 24),
    "gape-1": ("2af48b87-890f-4fbf-99eb-e5810aec362c", 32), "gape-2": ("fc8d9438-ed6d-47ab-b691-bc4fe7bfe06c", 32),
    "proud-1": ("828ad1d3-2acc-4e30-9478-8a3e2fc91979", 40), "proud-2": ("8de82940-3db7-4fdd-8cf6-8acff958acc9", 40),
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


def strip(name, box=(26, 14, 106, 92), k=3, cols=7):
    fs = sorted((HERE / name).glob("*.png")); w, h = (box[2] - box[0]) * k, (box[3] - box[1]) * k
    W = Image.new("RGB", (cols * (w + 2), -(-len(fs) // cols) * (h + 2))); d = ImageDraw.Draw(W)
    for i, f in enumerate(fs):
        x, y = i % cols * (w + 2), i // cols * (h + 2)
        W.paste(Image.open(f).convert("RGB").crop(box).resize((w, h), 0), (x, y)); d.text((x + 3, y + 2), f.stem, fill="black")
    out = Path(os.environ["LOCALAPPDATA"]) / f"Temp/bumbusik-fill/buffet/st-{name}.png"; W.save(out); print(out, W.size)


if __name__ == "__main__":
    for n in sys.argv[1:] or JOBS:
        (HERE / n).mkdir(exist_ok=True)
        if len(list((HERE / n).glob("*.png"))) <= JOBS[n][1]:
            get(n, 0)
            with ThreadPoolExecutor(4) as ex:
                list(ex.map(lambda i: get(n, i), range(1, JOBS[n][1] + 1)))
        strip(n, (10, 8, 62, 72), 4) if n.startswith('no') else strip(n)
