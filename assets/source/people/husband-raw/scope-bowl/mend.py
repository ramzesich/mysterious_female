"""The eat clip's legs held still: the generator drew his checked trousers afresh each frame (the checks boiled), and
his feet are planted, so rows LEGS and down are c1's own (the clip's first frame) in every frame. cut/e7 to clip/eat."""
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).parent
LEGS = 105

if __name__ == "__main__":
    out = HERE / "clip" / "eat"
    out.mkdir(parents=True, exist_ok=True)
    first = np.asarray(Image.open(HERE / "cut" / "e7" / "00.png").convert("RGBA")).copy()
    for f in sorted((HERE / "cut" / "e7").glob("*.png")):
        a = np.asarray(Image.open(f).convert("RGBA")).copy()
        a[LEGS:] = first[LEGS:]
        Image.fromarray(a).save(out / f.name)
