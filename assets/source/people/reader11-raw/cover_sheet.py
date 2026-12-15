"""The six frames of her closing the cover for the user's own touches in Paint (2026-12-15: "Open the frames 2-7 for me in Paint, 1x"): the recording's 2 to 7
are the clip tab-3's 5 to 10. One row at the game's size, magenta empty, the chair and the table the game's own (what equals them is read back as theirs).
Writes cover-sheet.png (as built) and, only if it is not there, cover-by-hand.png: THE USER'S, never written again."""
import shutil
from pathlib import Path
from PIL import Image, ImageDraw
from cut import compose
HERE = Path(__file__).resolve().parent
FRAMES, BOX, TOP = [5, 6, 7, 8, 9, 10], (46, 34, 106, 94), 14      # (a cell: 60 x 60 of the clip's 132 x 104)
CELL = (BOX[2] - BOX[0] + 2, BOX[3] - BOX[1])


def sheet():
    W = Image.new("RGB", (CELL[0] * len(FRAMES) - 2, TOP + CELL[1]), (255, 255, 255))
    d = ImageDraw.Draw(W)
    d.fontmode = "1"
    for i, f in enumerate(FRAMES):
        her = Image.open(HERE / f"clips/tab-3/{f:02d}.png").convert("RGBA")
        W.paste(compose(her, 0, (255, 0, 255, 255)).convert("RGB").crop(BOX), (i * CELL[0], TOP))
        d.text((i * CELL[0] + 2, 1), str(i + 2), fill=(0, 0, 0))
    return W


if __name__ == "__main__":
    sheet().save(HERE / "cover-sheet.png")
    if not (HERE / "cover-by-hand.png").exists():
        shutil.copy(HERE / "cover-sheet.png", HERE / "cover-by-hand.png")
