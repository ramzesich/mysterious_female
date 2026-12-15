"""Downloads her clips, a folder a job (gen/<name>/NN.png), and lays each out as a strip: python fetch.py [name ...]"""
import os
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent / "gen"
JOBS = {  # name: (job, frames)
    "rise-f1": ("74676794-662e-4878-9c73-730ac66285bf", 32), "rise-f2": ("6db79ed4-11df-4d5c-873d-bb60410586b8", 32),
    "rise-w1": ("0b15c3e7-d636-4fb4-b999-b51c2fc9ddb2", 32), "rise-w2": ("63c0c035-fa4c-4360-9c0f-19705df065a5", 32),
    "tab-1": ("0a157c01-dba1-40f9-83f4-e553b2e1e538", 32), "tab-3": ("5e387eff-f0c5-4b30-a41c-560f70bb6501", 32),
    "tab-7": ("6852a827-4735-4e78-b432-83c98b70d6ce", 32),
    "look-1": ("38308276-fed5-4736-9d3a-8d271e481964", 12), "back-1": ("80167e5f-8ade-4ddd-b462-762131fb70af", 12),
    "drop-1": ("26034174-05ec-4f61-a2f4-5eca3e974bf0", 12), "drop-3": ("9cd18ac1-ce5c-4983-b4dc-58d6927abcf5", 12),
    "catch-1": ("4c3090d4-41e2-438d-bdf3-071f981383f1", 12), "catch-3": ("7e002cac-802d-4e82-87f1-db4796b1266f", 12),
    "bite-1": ("092166c4-4fd4-446c-b86d-bdbba34711ba", 12), "bite-3": ("ae058ad4-db2c-451a-a098-3c2a81a00af9", 12),
    "lower-1": ("039edf5b-3def-4fb0-9f4b-3d8148689f7d", 4),
}


def get(name, i):
    r = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{JOBS[name][0]}/download?index={i}", headers={"User-Agent": "Mozilla/5.0"})
    (HERE / name / f"{i:02d}.png").write_bytes(urllib.request.urlopen(r).read())


def strip(name, box=(34, 8, 118, 96), k=3, cols=8, folder=None):
    fs = sorted((folder or HERE / name).glob("*.png"))
    w, h = (box[2] - box[0]) * k, (box[3] - box[1]) * k
    W = Image.new("RGB", (cols * (w + 2), -(-len(fs) // cols) * (h + 2)))
    d = ImageDraw.Draw(W)
    for i, f in enumerate(fs):
        x, y = i % cols * (w + 2), i // cols * (h + 2)
        W.paste(Image.open(f).convert("RGB").crop(box).resize((w, h), 0), (x, y))
        d.text((x + 3, y + 2), f.stem, fill="black")
    out = Path(os.environ["LOCALAPPDATA"]) / f"Temp/bumbusik-fill/buffet/strip-{name}.png"
    W.save(out)
    print(out, W.size)


if __name__ == "__main__":
    for name in sys.argv[1:] or JOBS:
        (HERE / name).mkdir(parents=True, exist_ok=True)
        with ThreadPoolExecutor(6) as ex:
            list(ex.map(lambda i: get(name, i), range(JOBS[name][1] + 1)))
        strip(name)
