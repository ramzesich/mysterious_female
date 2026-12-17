"""The wedding cake's tray (the user, 2026-12-17: "But also give it a nice tray, as we did for other things"): the tries inpainted under the cake (`set.png`), each cut by what differs from
the set, the cake itself left out: tries/<n>.png, tries/<n>-cut.png."""
import urllib.request
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent
JOBS = {"12R": "4cb00ac8-5063-489c-9487-4880c9f6d808", "12S": "5aba2c27-66f2-4f23-98a2-87dfc8d93c7c", "12T": "4cbbc9d5-4ffd-4228-bed9-20e70819c676", "12U": "0bab92ac-ca6f-42d6-a137-310a5c5b5ec8"}
base = np.array(Image.open(H / "set.png").convert("RGB")).astype(int)
s = Image.new("RGB", (4 * 400, 400), (120, 170, 205))
for i, (n, j) in enumerate(JOBS.items()):
    p = H / "tries" / f"{n}.png"
    if not p.exists():
        p.write_bytes(urllib.request.urlopen(urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{j}/download", headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read())
    a = np.array(Image.open(p).convert("RGBA")); sky = np.abs(a[..., :3].astype(int) - np.array([96, 160, 208])).sum(-1) < 60
    d = ~sky; d[:33] = d[40:] = False; d[:, :14] = d[:, 50:] = False
    a[~d] = 0; c = Image.fromarray(a); c = c.crop(c.getbbox()); c.save(H / "tries" / f"{n}-cut.png"); print(n, c.size)
    for y in range(c.height): print("   ", "".join("." if c.getpixel((x, y))[3] == 0 else "%x" % (sum(c.getpixel((x, y))[:3]) // 48) for x in range(c.width)))
    s.paste(Image.open(p).convert("RGB").crop((12, 22, 52, 42)).resize((390, 195), 0), (i * 400, 0)); b = c.resize((c.width * 10, c.height * 10), 0); s.paste(b, (i * 400 + 10, 220), b)
s.save(H / "tries/sheet.png")
