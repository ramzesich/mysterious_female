"""Her playing at the Spinnaker's piano (deck 12; the secrets' refinement 10, the user, 2026-12-05: "she plays by hitting
the keys. No need for the keys' animation, but the placing and the overall look should fit"): one PixMiniMax clip from her
stand at the keys back to it (try k1, made on a green copy of the game's own picture of the place with the chosen piano
in it: `assets/source/ship/spinnaker-piano/`, its README has the jobs), cut out by colour (`cut.py` there), the stray
skin on her sleeve and the pink on her arms mended (`mend.py` there: the user, "Clear the pinkish pixels she gets at her
arms right under the sleeve"), each off colour set to the nearest of her sheet's; her first and last frames are her own
stand, untouched. Into `assets/ship/piano/play.png` (cells of 128 in one row of 17) with `play.json`: where the cell
stands from where she plays (`dx`) and the floor (`dy`), the frames a second of her raise and lowering, and the frames
she strikes the keys in (`play`), one to a note. Played by `piano()` in src/world/bow.js."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "source" / "ship" / "spinnaker-piano"
OUT = ROOT / "assets" / "ship" / "piano"
sys.path.insert(0, str(SRC))
from cut import cut  # noqa: E402
from mend import mend, unpink  # noqa: E402

CELL, N, FPS = 128, 17, 8
# (Her hands at the keys from frame 2 to 14: the game moves the clip one frame a note there, so that her strikes go at
# the music's pace, the user, 2026-12-05: "this doesn't match the music"; her raise and her lowering at FPS.)
PLAY = (2, 14)
# (The box the clip was made in: her middle on its column 22, the floor on its row 112: make_start.py.)
DX, DY = -22, -112


def main():
    a = np.asarray(Image.open(ROOT / "assets" / "sprites" / "her.png").convert("RGBA"))
    hc = np.array(sorted(set(map(tuple, a[a[..., 3] > 0][:, :3].tolist()))))
    sheet = Image.new("RGBA", (CELL * N, CELL))
    for i in range(N):
        f = np.asarray(cut(SRC / "raw" / "k1" / f"{i:02d}.png")).copy()
        if 0 < i < N - 1:
            f = unpink(mend(f)[0])[0].copy()
        on = f[..., 3] > 0
        px = f[on][:, :3].astype(int)
        f[on, :3] = hc[np.abs(px[:, None, :] - hc[None, :, :]).sum(2).argmin(1)]
        sheet.paste(Image.fromarray(f), (i * CELL, 0))
    OUT.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT / "play.png")
    (OUT / "play.json").write_text(json.dumps({"cell": CELL, "n": N, "fps": FPS, "play": PLAY, "dx": DX, "dy": DY}), encoding="utf8")
    print(f"wrote {OUT / 'play.png'} ({N} frames)")


if __name__ == "__main__":
    main()
    import epaulettes                      # (her navy epaulettes: tools/epaulettes.py)
    epaulettes.scenes("assets/ship/piano/play.png")
