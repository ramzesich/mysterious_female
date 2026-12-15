"""Downloads the couple's clips, a folder a job (gen/<name>/NN.png), and lays each out as a strip: python fetch.py [name ...]"""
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
    "give-1": ("a605d085-ecb4-422e-ab96-9f45a08ac8dc", 32), "give-3": ("892583ed-a653-4e1a-9922-e547bd65fef3", 32),
    "give-5": ("a89b0e4e-0055-4eef-bfa9-b4c2819b378b", 32), "give-7": ("b9c0fff4-fe7b-44cb-9be1-50aee51d8c53", 32),
    "down-1": ("fdd5e1a1-4f88-4875-9006-055c03a41270", 28), "down-3": ("6d67fd12-ea4f-4efd-9f8e-2a1f472c80d4", 28), "down-5": ("384833fc-10cd-4783-8b2d-c0a10f416b48", 28),
    "down-2": ("31f0688f-4309-4882-b1ba-dd7e9e781f8d", 28), "down-4": ("0a7171f6-2f26-4abe-adb3-bd8c91eafe42", 28), "down-6": ("3b6900a6-bf0d-4570-8327-3fd2035aabf2", 28),
    "down-8": ("6f23aa05-ed5b-4021-a0c6-88ced457d3b8", 28),
    "slip-1": ("e1d06b93-cb64-4128-8b7b-a44744da9512", 24), "slip-2": ("ac4c4dec-85d5-4010-9ce9-b0b5abcda5f6", 24), "slip-3": ("7dd26524-9a8e-4e3a-816c-25bd62ac2489", 24),
    "slip-4": ("68797b1e-447a-4103-a1e8-2cefc3e8d692", 24),
    "calm-1": ("cf3675dd-04cc-471a-a5e7-2ce1bc47365c", 16), "calm-2": ("fb3476f4-75e8-4a7a-abb3-68d6e13c9e47", 16),
    # (the laugh again from down-8's frame 5, her near hand at her mouth: the user, "either a wrong hand, or at the wrong side of her mouth")
    "laugh-1": ("7131afb8-0fa7-4f86-b8ed-101e02613fc6", 20), "laugh-2": ("c2f0e438-9163-44f8-93d3-d0a6fd9dfd25", 20), "laugh-3": ("9faa8092-bec5-46fe-bdee-e097337eb739", 20),
    "laugh-4": ("c77f16e3-0c69-4670-a893-131f8ee61040", 20),
}


def get(name, i):
    r = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{JOBS[name][0]}/download?index={i}", headers={"User-Agent": "Mozilla/5.0"})
    (HERE / name / f"{i:02d}.png").write_bytes(urllib.request.urlopen(r).read())


def strip(name, box=(24, 16, 120, 96), k=3, cols=6, folder=None, step=1):
    fs = sorted((folder or HERE / name).glob("*.png"))[::step]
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
        strip(name, step=2)
