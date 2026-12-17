"""The clips' first and last pictures: `in_strain_a` her run's frame 1 in the mishaps' 112 px cell (her floor on row 110), `in_strain_b` the bounce's first frame."""
import json
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent; R = H.parents[2]; T = H / "tries"
m = json.load(open(R / "assets/sprites/her-mishaps.json", encoding="utf8")); s = Image.open(R / "assets/sprites/her-mishaps.png").convert("RGBA"); C = m["cell"]
h = json.load(open(R / "assets/sprites/her.json", encoding="utf8")); hs = Image.open(R / "assets/sprites/her.png").convert("RGBA"); n = hs.width // 84
f = h.get("anims", h)["run"][1]; a = Image.new("RGBA", (C, C)); a.alpha_composite(hs.crop((f % n * 84, f // n * 84, f % n * 84 + 84, f // n * 84 + 84)), (28, 26)); a.save(T / "in_strain_a.png")
f = m["anims"]["cart-bounce"][0]; s.crop((f % m["cols"] * C, f // m["cols"] * C, f % m["cols"] * C + C, f // m["cols"] * C + C)).save(T / "in_strain_b.png")
