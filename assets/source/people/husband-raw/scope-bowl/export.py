"""His three clips at the soft-serve machine into his people folder (`assets/source/people/husband/`), as the people
build reads them (`i.png`): `bowl-fill` (the filling, 10), `bowl-eat` (the scoop, the bite, the smile, 16), both on
the 128 px canvas the scene was made on (the spout at its column 61); `bowl-walk` (8, a stride on the spot, on 96 px:
its column c stands where the 128 px canvas's c + 40 does). From clip/final (the user's edit read back, the moustache
out)."""
from pathlib import Path
import shutil

HERE = Path(__file__).parent
DEST = HERE.parent.parent / "husband"

if __name__ == "__main__":
    parts = {"bowl-fill": [HERE / "clip" / "final" / "machine" / f"{i:02d}.png" for i in range(10)],
             "bowl-eat": [HERE / "clip" / "final" / "machine" / f"{i:02d}.png" for i in range(10, 26)],
             "bowl-walk": [HERE / "clip" / "final" / "walk" / f"{i:02d}.png" for i in range(8)]}
    for clip, files in parts.items():
        out = DEST / clip
        if out.exists():
            shutil.rmtree(out)
        out.mkdir()
        for i, f in enumerate(files):
            shutil.copy(f, out / f"{i}.png")
