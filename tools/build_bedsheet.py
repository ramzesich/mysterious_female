"""Deck 10's bedmaker shaking out a sheet in her doorway (part 11's fill, 10F; the Refinement session, 2026-12-12): every
approved frame of hers into one sheet, `assets/ship/bedsheet/bedsheet.png`, with `bedsheet.json`. Sources and their jobs:
assets/source/people/bedmaker-raw/sheet/README.md (run its `cut.py` and `gag/gag_cut.py` first when a clip changes).

Every frame is one cell of 256 x 112: the gag's canvas. The loop's and the startle's (192 wide) are laid at its column 64,
as the gag's were made. In every cell the doorway's middle is at column `door` (224) and the floor line at row `floor`
(98: her feet on row 99, 2 px under the people's own floor line, the user's). In their own colours (the sheet's whites go
green on the palette).

    python tools/build_bedsheet.py
"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "people" / "bedmaker-raw" / "sheet"
OUT = ROOT / "assets" / "ship" / "bedsheet"
sys.path.insert(0, str(SRC / "gag"))
from gag_cut import PLACES   # noqa: E402

W, H, COLS = 256, 112, 8
DOOR, FLOOR, LOOP_AT = 224, 98, 64


def frames(folder, first, last, at=0):
    out = []
    for i in range(first, last + 1):
        im = Image.open(folder / f"{i}.png").convert("RGBA")
        cell = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cell.alpha_composite(im, (at, 0))
        out.append(cell)
    return out


def ghost_middle(cell):
    """Where the ghost's head is in a gag frame: the middle of the sheet's topmost 12 rows forward of the bedmaker (columns
    under 186): her hidden sprite is kept under it, so that the word over her head goes with the ghost."""
    a = cell.load()
    rows = [y for y in range(H) if any(a[x, y][3] and min(a[x, y][:3]) > 170 for x in range(186))]
    if not rows:
        return None
    xs = [x for y in rows[:12] for x in range(186) if a[x, y][3] and min(a[x, y][:3]) > 170]
    return round(sum(xs) / len(xs))


def build():
    cells, anims = [], {}

    def add(name, pics):
        anims[name] = list(range(len(cells), len(cells) + len(pics)))
        cells.extend(pics)

    add("shake", frames(SRC / "clips" / "shake", 0, 23, LOOP_AT))
    add("startle", frames(SRC / "clips" / "startle", 1, 7, LOOP_AT))
    places = {}
    for P, (let_go, last) in PLACES.items():
        add(f"drape{P}", frames(SRC / "gag" / "clips" / f"drape-{P}", 1, 7))
        gag = frames(SRC / "gag" / "clips" / f"gag-{P}", 0, last)
        add(f"gag{P}", gag)
        places[str(P)] = {"dx": P - DOOR, "letGo": let_go, "last": last,
                          "ghost": [(ghost_middle(c) if ghost_middle(c) is not None else P) - DOOR for c in gag]}
    rows = (len(cells) + COLS - 1) // COLS
    sheet = Image.new("RGBA", (COLS * W, rows * H), (0, 0, 0, 0))
    for i, c in enumerate(cells):
        sheet.alpha_composite(c, ((i % COLS) * W, (i // COLS) * H))
    OUT.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT / "bedsheet.png")
    meta = {"w": W, "h": H, "door": DOOR, "floor": FLOOR, "anims": anims, "places": places}
    (OUT / "bedsheet.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(f"wrote {OUT / 'bedsheet.png'} ({len(cells)} frames, {sheet.size[0]} x {sheet.size[1]})")


if __name__ == "__main__":
    build()
