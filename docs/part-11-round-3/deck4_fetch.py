"""Deck 4's new figures, fetched as tries (nothing built from them until the user has seen them): each character's
east, south and north pictures and its animations' east frames into assets/source/people/tries-deck4/<name>/.

    python docs/part-11-round-3/deck4_fetch.py [name ...]

Then a sheet of them beside her at the game's size and enlarged: docs/part-11-round-3/deck4/figures.png."""
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/source/people/tries-deck4"
SHOW = Path(__file__).resolve().parent / "deck4"
# name: (character, the scale the cast will give it)
WHO = {
    "towel_steward": ("ee95ae4b-47ac-4d88-8fc5-535b0edc12dc", 1),
    "minibar": ("0183c554-e8e8-404e-9f93-72b90f961e1b", 1),
    "plumber": ("4173ea0d-6737-4b43-a045-b0b121bd7981", 1),
    "watch_late": ("67d43dad-77ff-465e-8b11-d0ca16493ab5", 1),
    "pj_boy": ("7b7e7932-fe78-4c83-9833-6e9b67223b90", 0.72),
    "pj_girl": ("85ca15ad-5618-40e5-9761-6a53efd02364", 0.72),
    "tourist": ("05cf58ce-22b8-4652-acbf-33d8882082c7", 1),
}


def fetch(name):
    cid = WHO[name][0]
    req = urllib.request.Request(f"https://api.pixellab.ai/mcp/characters/{cid}/download", headers={"User-Agent": "Mozilla/5.0"})
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(req, timeout=120).read()))
    out = OUT / name
    out.mkdir(parents=True, exist_ok=True)
    clips = {}
    for entry in z.namelist():
        parts = entry.split("/")
        if len(parts) == 3 and parts[1] == "rotations" and parts[2] in ("east.png", "south.png", "north.png", "west.png"):
            (out / parts[2]).write_bytes(z.read(entry))
        elif len(parts) == 5 and parts[1] == "animations" and parts[3] == "east":
            d = out / parts[2]
            d.mkdir(exist_ok=True)
            n = int(parts[4].split("_")[1].split(".")[0])
            (d / f"{n}.png").write_bytes(z.read(entry))
            clips[parts[2]] = max(clips.get(parts[2], 0), n + 1)
    return clips


def sheet(names):
    """Each beside her standing picture on one floor line, at the game's size and four times, its height in px."""
    her = Image.open(ROOT / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84))
    hb = her.getbbox()
    her = her.crop(hb)
    cells = []
    for n in names:
        im = Image.open(OUT / n / "east.png").convert("RGBA")
        bb = im.getbbox()
        im = im.crop(bb)
        k = WHO[n][1]
        if k != 1:
            im = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST)
        cells.append((n, im))
    W = 110
    s = Image.new("RGBA", (W * len(cells), 100), (236, 227, 207, 255))
    for i, (n, im) in enumerate(cells):
        s.alpha_composite(her, (i * W + 8, 90 - her.height))
        s.alpha_composite(im, (i * W + 50, 90 - im.height))
        print(f"{n:14s} {im.height} px tall, {im.width} wide (she {her.height})")
    SHOW.mkdir(exist_ok=True)
    s.resize((s.width * 4, s.height * 4), Image.NEAREST).save(SHOW / "figures.png")
    print(SHOW / "figures.png")


if __name__ == "__main__":
    names = sys.argv[1:] or list(WHO)
    for n in names:
        try:
            print(n, fetch(n))
        except Exception as e:
            print(n, "FAILED:", e)
    sheet([n for n in WHO if (OUT / n / "east.png").exists()])
