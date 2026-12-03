"""Her probe of the water with her toe, at a pool's rim, without the Gdańsk winter swimmers' badge (the user, 2026-12-03:
"Without it, she probes the water with her leg and goes: Brrrr"): PixMiniMax's clip on a green copy of deck 11's
forward pool rim (`set.png`: the game's own floor, rim tiles and water from the floor line down, green above), from her
stand (`start.png`, her built sheet's frame 0) to her shiver's first frame (`end.png`), try s27, frames 0 to 15 (the
game goes on into her `shiver` from there, so the join is the shiver's own pixels).

Her: above the floor line (canvas row 100) whatever is not the green; under it, what differs from the set inside the
toe's box; then only the largest piece (the generator's splash specks at the toe go: the game draws its own ring).
Set down on the floor by the user's word: frames 1 to 12 one px (her planted foot stood a px up), 13 two, 14 and 15
one ("When she stands on her toes, move her 1 px down"; "These two frames: 1 px down").

Each frame is her 84 px cell's columns, 92 rows tall: the 84 of the cell and 8 under the floor for the toe in the
water. `tools/build_sprites.py` sets row 91 on the cell's bottom (`probe`), so her feet stand 8 rows up in the cell;
the game draws the clip 8 px lower while it plays (`PROBE.under` in src/config.js).

    python assets/source/her/pool-probe/cut.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
TRY = "s27"
FLOOR = 100                                     # the floor line's row in the set
TOE = (100, 110, 98, 120)                       # rows, columns under the floor where her toe may be
DOWN = {**{i: 1 for i in range(1, 13)}, 13: 2, 14: 1, 15: 1}
UNDER = 8


def main():
    setp = np.array(Image.open(HERE / "set.png").convert("RGBA")).astype(int)
    cx, cy = json.load(open(HERE / "place.json"))["cell_at"]
    out = HERE / "probe"
    out.mkdir(exist_ok=True)
    for i in range(16):
        a = np.array(Image.open(HERE / "tries" / f"probe-{TRY}-{i}.png").convert("RGBA")).astype(int)
        her = (a[..., 1] - np.maximum(a[..., 0], a[..., 2])) <= 60
        her[FLOOR:] = False
        y0, y1, x0, x1 = TOE
        zone = np.zeros_like(her)
        zone[y0:y1, x0:x1] = True
        her |= (np.abs(a[..., :3] - setp[..., :3]).sum(2) > 40) & zone
        lab, n = ndimage.label(her, structure=np.ones((3, 3)))
        keep = lab == 1 + int(np.argmax(ndimage.sum(her, lab, range(1, n + 1))))
        px = np.zeros_like(a)
        px[keep] = a[keep]
        px[keep, 3] = 255
        im = Image.fromarray(px.astype("uint8"))
        frame = Image.new("RGBA", (84, 84 + UNDER), (0, 0, 0, 0))
        frame.paste(im.crop((cx, cy, cx + 84, cy + 84 + UNDER)), (0, DOWN.get(i, 0)))
        frame.save(out / f"{i}.png")
    print("wrote", out, "16 frames")


if __name__ == "__main__":
    main()
