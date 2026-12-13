"""Fetches a clip's frames (jobs in CLIPS) into raw/<name>/<nn>.png and lays them all out, raw/<name>.png, 3x, numbered from 0.

    python assets/source/people/towelwar-raw/clips.py [name ...]"""
import io
import sys
import urllib.request
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
CLIPS = {"tug1": "e704d3ff-57d7-443f-9b2d-a7d0b0b1c332", "tug2": "7ca8f6b2-949e-427d-ac6d-5392c68a0cce",
         "fly1": "6fe0c476-5ed3-453a-9c9e-7360e1a9c862", "fly2": "20c86402-d5bf-4bed-85b6-8ac16d99d3e9"}


def get(job, i):
    r = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{job}/download?index={i}", headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(r, timeout=120).read()


for n in sys.argv[1:] or CLIPS:
    d = HERE / "raw" / n
    if not d.exists():
        d.mkdir(parents=True)
        for i in range(99):
            try:
                data = get(CLIPS[n], i)
            except Exception as e:
                print(n, i, "frames", e)
                break
            (d / f"{i:02d}.png").write_bytes(data)
    fs = [Image.open(p).convert("RGBA") for p in sorted(d.glob("*.png"))]
    Z, cols = 3, 3
    W, H = fs[0].width * Z, fs[0].height * Z
    s = Image.new("RGB", (cols * (W + 4), -(-len(fs) // cols) * (H + 4)), (120, 170, 205))
    g = ImageDraw.Draw(s)
    for k, f in enumerate(fs):
        b = f.resize((W, H), Image.NEAREST)
        x, y = k % cols * (W + 4), k // cols * (H + 4)
        s.paste(b, (x, y), b)
        g.text((x + 4, y + 2), str(k), fill=(20, 20, 40))
        g.line([(x, y + 94 * Z), (x + W, y + 94 * Z)], fill=(80, 90, 120))
    s.save(HERE / "raw" / f"{n}.png")
    print(n, len(fs), fs[0].size)
