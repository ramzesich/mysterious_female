"""The mojito's tray (the user, 2026-12-14: "We need to generate a proper tray for the mojito"): the tries inpainted into the vase's stand (`set.png`,
the tray-vase way), each tray what differs from it: tries/<n>.png, tries/<n>-cut.png, tries/sheet.png."""
import urllib.request
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent
JOBS = {"1": "32e24a50-cdb3-4a7c-9618-998face82a24", "2": "8d3790a2-e075-430a-9135-1233d0b1bb47", "3": "5e55165e-6371-49a1-8682-ba0100ac6a61", "4": "5e86f4a8-2719-4dab-b5d2-8841ea3a23c4"}
base = np.array(Image.open(H / "set.png").convert("RGB")).astype(int)
s = Image.new("RGB", (4 * 330, 2 * 130), (120, 170, 205))
for i, (n, j) in enumerate(JOBS.items()):
    p = H / "tries" / f"{n}.png"
    if not p.exists():
        p.write_bytes(urllib.request.urlopen(urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{j}/download", headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read())
    a = np.array(Image.open(p).convert("RGBA")); d = np.abs(a[..., :3].astype(int) - base).sum(-1) > 24
    d[:33] = d[40:] = False
    a[~d] = 0; c = Image.fromarray(a); c = c.crop(c.getbbox()); c.save(H / "tries" / f"{n}-cut.png"); print(n, c.size)
    s.paste(Image.open(p).convert("RGB").crop((16, 29, 48, 41)).resize((320, 120), 0), (i * 330, 0)); b = c.resize((c.width * 10, c.height * 10), 0); s.paste(b, (i * 330 + 20, 140), b)
s.save(H / "tries/sheet.png")
