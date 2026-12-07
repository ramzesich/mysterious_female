"""Her epaulettes, navy, on her shoulders in every sheet of hers, and the stray pink pixels in her hair and on her blouse gone (the
user, 2026-12-07: "keep her epaulettes ... navy on all of her sprites"; "6 works well ... Only where relevant"; "the pink pixel cleanup
on her hair"). Pixel edits on the built sheets, kept by clip and frame in `assets/source/her/epaulettes/<sheet>.json`: [x, y, the colour
it was, the colour it is]. The builders call `apply(sheet)` as they save (a scene's, `scenes(path)`); an edit whose pixel is neither colour (its clip was made
again) is left out and named: place it again (that folder's README).

    python tools/epaulettes.py [sheet ...]
"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "assets" / "source" / "her" / "epaulettes"
SPRITES = ROOT / "assets" / "sprites"
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def edit(im, x, y, old, new):
    """One pixel: True if it is now `new`."""
    p = im.getpixel((x, y))
    if p[3] and p[:3] == rgb(new):
        return True
    if (not p[3] and old == "") or (p[3] and p[:3] == rgb(old or "000000")):
        im.putpixel((x, y), rgb(new) + (255,))
        return True
    return False


def apply(sheet):
    """The edits on a sheet of clips (assets/sprites/<sheet>.png and .json)."""
    path = DATA / f"{sheet}.json"
    if not path.exists():
        return
    meta = json.loads((SPRITES / f"{sheet}.json").read_text(encoding="utf-8"))
    im = Image.open(SPRITES / f"{sheet}.png").convert("RGBA")
    cell, cols = meta["cell"], meta.get("cols") or im.width // meta["cell"]
    done, lost = 0, []
    for clip, frames in json.loads(path.read_text(encoding="utf-8")).items():
        for k, edits in frames.items():
            idx = meta["anims"].get(clip)
            if not idx or int(k) >= len(idx):
                lost.append(f"{clip} {k}")
                continue
            i = idx[int(k)]
            ox, oy = i % cols * cell, i // cols * cell
            ok = [edit(im, ox + x, oy + y, old, new) for x, y, old, new in edits]
            done += sum(ok)
            if not all(ok):
                lost.append(f"{clip} {k} ({ok.count(False)} px)")
    im.save(SPRITES / f"{sheet}.png")
    print(f"epaulettes: {sheet}, {done} px" + (f"; NOT FOUND, place again: {', '.join(lost)}" if lost else ""))


def scenes(*paths):
    """The edits on the pictures of one scene each (`scenes.json`: a picture's path, its edits by its own pixels)."""
    for path, edits in json.loads((DATA / "scenes.json").read_text(encoding="utf-8")).items():
        if paths and path not in paths:
            continue
        im = Image.open(ROOT / path).convert("RGBA")
        ok = [edit(im, x, y, old, new) for x, y, old, new in edits]
        im.save(ROOT / path)
        print(f"epaulettes: {path}, {sum(ok)} px" + (f"; NOT FOUND, place again: {ok.count(False)} px" if not all(ok) else ""))


if __name__ == "__main__":
    names = sys.argv[1:] or sorted(p.stem for p in DATA.glob("*.json"))
    for name in names:
        scenes() if name == "scenes" else apply(name)
