"""The clips' other pictures: planner-stand.png (her stand on the green), planner-hands.png (planner-carry.png with its tray taken out: her hands empty, up)."""
from pathlib import Path
import numpy as np
from PIL import Image
import sets as S
H = Path(__file__).resolve().parent
p = Image.new("RGBA", (96, 84), S.GREEN); p.alpha_composite(S.fr(S.W["planner"]["stand"]), (0, 2)); p.save(H / "planner-stand.png")
a = np.array(Image.open(H / "planner-carry.png").convert("RGBA")); c = a[..., :3].astype(int)
mag = (c[..., 0] - c[..., 1] > 110) & (c[..., 2] - c[..., 1] > 110); ys, xs = np.nonzero(mag); print("tray", xs.min(), xs.max(), ys.min(), ys.max())
a[mag] = a[2, 2]; Image.fromarray(a).save(H / "planner-hands.png")
