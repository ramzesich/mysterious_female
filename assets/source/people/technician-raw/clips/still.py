"""His typing held still but for the hands (the user, 2026-12-03: "When he's typing, his chair's legs have moving
pixels. That shouldn't happen"): every frame is frame 0 but for the box round his forearms and hands, which is the
frame's own. And a clip's last frame set to the pinned picture exactly (the generator's own differs by a few px).

    python still.py type-3                    the hands' box only
    python still.py --end turn-5 start-fwd-v2.png
"""
import sys
from pathlib import Path
from PIL import Image

import cut

HERE = Path(__file__).resolve().parent
HANDS = (32, 25, 46, 38)        # (x0, y0, x1, y1): his forearms and hands as they move (the frames' differences)


def hands_only(clip):
    d = HERE / clip
    f0 = Image.open(d / "0.png").convert("RGBA")
    for f in sorted(d.glob("*.png"), key=lambda p: int(p.stem))[1:]:
        im = f0.copy()
        im.paste(Image.open(f).convert("RGBA").crop(HANDS), HANDS[:2])
        im.save(f)


if __name__ == "__main__":
    if sys.argv[1] == "--end":
        d = HERE / sys.argv[2]
        last = max(int(p.stem) for p in d.glob("*.png"))
        cut.cut(Image.open(HERE / sys.argv[3])).save(d / f"{last}.png")
    else:
        hands_only(sys.argv[1])
