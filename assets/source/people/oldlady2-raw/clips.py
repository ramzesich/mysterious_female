"""A clip's frames (jobs in JOBS) into raw/<name>/<nn>.png and all laid out, raw/<name>.png, numbered from 0.   python clips.py [name ...]"""
import io, sys, urllib.request, zipfile
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent
JOBS = {"read-s1": "9551ae16-bc55-481f-b5f2-af276103eedc", "look-s1": "7b40a16f-96eb-4096-9a02-6f582b44f550", "take-s1": "a71b8932-1c10-470a-bbce-489029b494ff",
        "sip-s1": "eec4ab0e-665c-4b9b-8a0e-965ed2f42f0f", "doze-s1": "2d9dd1a3-f8b4-4edf-b4c4-aba248e0ba61",
        "give-s1": "fde101cd-ce1c-4cca-a716-628136e2fcc1", "nod-s1": "5e9b0625-a02b-4aa7-91af-bf8f1e7b1063", "upread-s1": "bf6d57ca-5308-4419-b39e-e631a814a767",
        "upread-s2": "e7ed2d23-156f-4558-93b6-67f6466a3d72", "updoze-s1": "dbe347b9-8579-4171-89bd-e0cf44347bce", "look-s2": "a39bd8da-01b2-466e-ad50-14b88eb01099",
        "look-s3": "05473f70-e2cb-4ca9-bbff-1f034859dea0", "look-s4": "d4621970-4fde-40c2-8ede-a4f160be9ec4"}
CHAR = "9a6bdec5-f194-4d47-b9e1-e2880e4febe2"


def url(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()


def sheet(d, cols=4, Z=4):
    fs = [Image.open(p).convert("RGBA") for p in sorted(d.glob("*.png"))]
    w, h = fs[0].width * Z, fs[0].height * Z
    s = Image.new("RGB", (cols * (w + 4), -(-len(fs) // cols) * (h + 4)), (120, 170, 205)); g = ImageDraw.Draw(s)
    for k, f in enumerate(fs):
        x, y = k % cols * (w + 4), k // cols * (h + 4); b = f.resize((w, h), 0); s.paste(b, (x, y), b); g.text((x + 4, y + 2), str(k), fill=(255, 255, 255))
    s.save(d.parent / f"{d.name}.png"); print(d.name, len(fs), fs[0].size, s.size)


if __name__ == "__main__":
    for n in sys.argv[1:] or JOBS:
        d = H / "raw" / n
        if n == "char":
            z = zipfile.ZipFile(io.BytesIO(url(f"https://api.pixellab.ai/mcp/characters/{CHAR}/download")))
            for e in z.namelist():
                p = e.split("/")
                if "animations" in p and e.endswith(".png"):
                    q = H / "raw" / ("walk-" + p[p.index("animations") + 1]); q.mkdir(parents=True, exist_ok=True); (q / p[-1][-6:]).write_bytes(z.read(e))
            for q in (H / "raw").glob("walk-*/"): sheet(q)
            continue
        if not d.exists():
            d.mkdir(parents=True)
            for i in range(60):
                try: data = url(f"https://api.pixellab.ai/mcp/images/{JOBS[n]}/download?index={i}")
                except Exception: break
                (d / f"{i:02d}.png").write_bytes(data)
        sheet(d)
