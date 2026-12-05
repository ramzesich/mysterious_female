"""Deck 11's giant chess pieces (the secrets' refinement 14, the user, 2026-12-05: "Remove all the chess pieces, and let's
generate 6 chess pieces, 3 whites and 3 blacks. We'll place them on rows 1, 2, 3, 5, 7, 8"): one generated row of six
(`assets/source/ship/chess/tries/row1.png`, the user's try 1 of four; its README has the jobs), in its own colours, cut
piece by piece (each its own piece of pixels, left to right) into `assets/ship/chess/<name>.png`. Placed by the ship
scene's `drawChess` on the board's squares (`CHESS.pieces` in src/config.js); the black pawn is the one she pushes
(`chess-pawn`, src/world/lido.js). And the white king's fall, flat behind the knight once she has pushed the pawn (the
user: "As soon as the move is done, the white king falls flat (behind the knight), and then the chime plays"): one
PixMiniMax clip from the game's king, unchanged, to the same king lying on its side (`fall/first.png`, `fall/last.png`;
the user's try 1 of two, `fall/raw/f1/`), its nine frames in one row into `king-fall.png`, with `king-fall.json`: the
cell, the frames, where the standing king's left column and foot row are in the cell, and his width. Frame 0 is the king as he
stands; the game shows the king only from this sheet."""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "source" / "ship" / "chess" / "tries" / "row1.png"
OUT = ROOT / "assets" / "ship" / "chess"
NAMES = ["rook-w", "knight-w", "king-w", "pawn-b", "queen-b", "rook-b"]
FALL = ROOT / "assets" / "source" / "ship" / "chess" / "fall"
# (In the fall's cell of 64 the standing king's left column and the row under his foot: `fall/first.png`.)
CELL, N, LEFT, FOOT = 64, 9, 40, 56


def main():
    src = Image.open(SRC).convert("RGBA")
    a = np.asarray(src)
    lab, n = ndimage.label(a[..., 3] > 0, np.ones((3, 3)))
    objs = sorted(((sl, k) for k, sl in enumerate(ndimage.find_objects(lab), 1)), key=lambda o: o[0][1].start)
    assert len(objs) == len(NAMES), f"{len(objs)} pieces, not {len(NAMES)}"
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (sl, k) in zip(NAMES, objs):
        piece = a[sl].copy()
        piece[lab[sl] != k] = 0
        Image.fromarray(piece).save(OUT / f"{name}.png")
        print(f"{name}: {piece.shape[1]} x {piece.shape[0]}")
    # The fall: its first frame is the king as cut above, px for px.
    first = np.asarray(Image.open(FALL / "raw" / "f1" / "00.png").convert("RGBA"))
    king = np.asarray(Image.open(OUT / "king-w.png").convert("RGBA"))
    assert (first[FOOT - king.shape[0]:FOOT, LEFT:LEFT + king.shape[1]] == king).all(), "the fall's first frame is not the king"
    sheet = Image.new("RGBA", (CELL * N, CELL))
    for i in range(N):
        sheet.paste(Image.open(FALL / "raw" / "f1" / f"{i:02d}.png").convert("RGBA"), (i * CELL, 0))
    sheet.save(OUT / "king-fall.png")
    (OUT / "king-fall.json").write_text(json.dumps({"cell": CELL, "n": N, "left": LEFT, "foot": FOOT, "width": king.shape[1]}), encoding="utf8")
    print(f"king-fall: {N} frames")


if __name__ == "__main__":
    main()
