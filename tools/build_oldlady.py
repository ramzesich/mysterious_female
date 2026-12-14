"""Deck 12's old lady on the ship's lounger (made again from scratch, the user, 2026-12-14: 11S, 11W; src/world/oldlady.js): her cleaned clips
(assets/source/people/oldlady2-raw/, its README) into assets/ship/oldlady/lady.png, cells of 132 x 96 (the lounger's middle at column 66, its floor
under row 91), in her own colours as approved, and lady.json: each clip's frames; and the mojito (full, empty) and her book (shut, lying).

    python assets/source/people/oldlady2-raw/clean.py     (the clips made clean, after a change to them)
    python tools/build_oldlady.py"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets/source/people/oldlady2-raw"
OUT = ROOT / "assets/ship/oldlady"
W, H, COLS, FLOOR = 132, 96, 10, 92          # (FLOOR: the first row under the floor's line)
CLIPS = ["read", "look", "take", "sip", "sip2", "back", "give", "nod", "doze", "upread", "updoze", "hurry"]


def main():
    sys.path.insert(0, str(SRC))
    from clean import emptied
    from cover8 import LYING, SHUT, art, dressed
    from poses import glass
    OUT.mkdir(parents=True, exist_ok=True)
    cells, anims = [], {}
    for c in CLIPS:
        anims[c] = []
        for k, p in enumerate(sorted((SRC / "clean" / c).glob("*.png"))):
            im = dressed(Image.open(p).convert("RGBA"), c, k)      # (her book in the eighth's real cover)
            cell = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            if im.size == (W, H):
                at = (0, 0)
            elif c == "hurry":                # (each step set on its lowest pixel)
                at = ((W - im.width) // 2, FLOOR - im.getbbox()[3])
            else:                             # (on the lounger: 96 x 72, its feet on the bottom row)
                at = ((W - im.width) // 2, FLOOR - im.height)
            cell.paste(im, at)
            anims[c].append(len(cells))
            cells.append(cell)
    sheet = Image.new("RGBA", (COLS * W, -(-len(cells) // COLS) * H), (0, 0, 0, 0))
    for i, cell in enumerate(cells):
        sheet.paste(cell, (i % COLS * W, i // COLS * H))
    sheet.save(OUT / "lady.png")
    (OUT / "lady.json").write_text(json.dumps({"w": W, "h": H, "floor": FLOOR, "anims": anims}), encoding="utf-8")
    glass().save(OUT / "mojito.png")
    emptied(glass()).save(OUT / "mojito-empty.png")
    # (Her mojito's tray, the user's 11Z of four: assets/source/things/tray-mojito/, its README.)
    Image.open(ROOT / "assets/source/things/tray-mojito/sized/1.png").save(OUT / "tray.png")
    art(SHUT).save(OUT / "book.png")
    art(LYING).save(OUT / "book-lying.png")
    print(f"wrote assets/ship/oldlady/: {len(cells)} frames, {sheet.size}", {c: len(a) for c, a in anims.items()})


if __name__ == "__main__":
    main()
