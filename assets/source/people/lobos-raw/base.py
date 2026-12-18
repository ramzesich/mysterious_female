"""base.png: the set with him, his bottle (tries/base-1) and the free-standing blender (tries/base-2), the ground flat magenta again; her.png: her stand on it (64 x 96)."""
from pathlib import Path
import json
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent; G = (230, 0, 230); R = H.parents[3]
a, b, s = (np.array(Image.open(f).convert("RGB")) for f in (H / "tries/base-1.png", H / "tries/base-2.png", H / "set.png"))
o = a.copy(); o[:, 52:] = b[:, 52:]
c = o.astype(int); o[(c[..., 0] > 170) & (c[..., 2] > 170) & (c[..., 1] < 70)] = G
o[82:] = s[82:]                                                             # (the counter: the game's own)
Image.fromarray(o).save(H / "base.png")
sh = Image.open(R / "assets/sprites/her.png").convert("RGBA"); m = json.load(open(R / "assets/sprites/her.json"))
i = m["anims"]["stand"][0] if "stand" in m.get("anims", {}) else 0; n = sh.width // 84
h = Image.new("RGBA", (96, 96), (*G, 255)); h.alpha_composite(sh.crop((i % n * 84, i // n * 84, i % n * 84 + 84, i // n * 84 + 84)), (6, 8)); h.convert("RGB").save(H / "her.png")
