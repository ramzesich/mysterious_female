"""The user's own edit of his frames at the machine, `at-machine-by-hand.png` (never written by a tool): 26 cells of
37 x 63 in a row (the filling's 10, then the eating's 16), magenta empty, each cut from the 128 px canvas at BOX. Read
back into clip/machine/NN.png on the canvas, at the same place."""
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).parent
BOX = (53, 62, 90, 125)
W, H = BOX[2] - BOX[0], BOX[3] - BOX[1]

if __name__ == "__main__":
    sheet = np.asarray(Image.open(HERE / "at-machine-by-hand.png").convert("RGBA")).copy()
    empty = (sheet[..., 0] == 255) & (sheet[..., 1] == 0) & (sheet[..., 2] == 255)
    sheet[empty] = 0
    out = HERE / "clip" / "machine"
    out.mkdir(parents=True, exist_ok=True)
    for k in range(sheet.shape[1] // W):
        c = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        c.paste(Image.fromarray(sheet[:, k * W:(k + 1) * W]), BOX[:2])
        c.save(out / f"{k:02d}.png")
