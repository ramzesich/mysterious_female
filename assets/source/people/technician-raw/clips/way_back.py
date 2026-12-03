"""His way back from the printer to his desk (row 83, the user, 2026-12-03: "Let him just sit there for a moment, and
then roll back"), from approved frames only:
  push-aft/  the push mirrored about the chair's column (he faces aft, rolls forward back first): canvas 88 wide, the
             chair's middle at x 42, the aft base (his facing-aft pictures' own) in every frame; the game moves him by
             -DX during the push, as `push_fix.py`'s DX;
  lift/      his hands from his knees to the keys at his desk: his still (`start-aft-v3.png`) with the arms of knees-1's
             frames 4 to 0 (the lowering backwards), the hand in the forearm's tone: frame 0 is `knees-aft.png`, the
             last his typing still. Played 8 px short of his desk, his knees still clear of it; then the game slides him
             in.

    python way_back.py        (from this folder)
"""
from pathlib import Path
from PIL import Image

import cut
import hand_tone

HERE = Path(__file__).resolve().parent
W, MID = 88, 42
ARMS = (24, 26, 47, 40)
BASE = (12, 57, 46, 64)

if __name__ == "__main__":
    aft = cut.cut(Image.open(HERE / "knees-aft.png"))
    base = aft.crop(BASE)
    (HERE / "push-aft").mkdir(exist_ok=True)
    for f in sorted((HERE / "push").glob("*.png"), key=lambda p: int(p.stem)):
        src = Image.open(f).convert("RGBA")
        out = Image.new("RGBA", (W, 64))
        sp, op = src.load(), out.load()
        for y in range(64):
            for x in range(src.width):
                nx = 2 * MID - x
                if 0 <= nx < W and sp[x, y][3]:
                    op[nx, y] = sp[x, y]
        bx = BASE[0] + (MID - 26)
        out.paste(Image.new("RGBA", base.size), (bx, BASE[1]))
        out.alpha_composite(base, (bx, BASE[1]))
        out.save(HERE / "push-aft" / f.name)
    (HERE / "lift").mkdir(exist_ok=True)
    still = hand_tone.toned(cut.cut(Image.open(HERE / "start-aft-v3.png")))
    for k, i in enumerate((4, 3, 2, 1, 0)):
        im = still.copy()
        if i:
            im.paste(cut.cut(Image.open(HERE / "raw" / "knees-1" / f"{i}.png")).crop(ARMS), ARMS[:2])
        hand_tone.toned(im).save(HERE / "lift" / f"{k}.png")
    print("push-aft:", len(list((HERE / "push-aft").glob("*.png"))), "lift: 5")
