"""The Internet Cafe's girl (deck 6; the user, 2026-12-18: "the girl has to have an animation loop"): her one picture as the people's sheet
had it (at the game's size, on the palette), `still.png`, and the same on green, 64 x 64, her lowest row 60: `start.png`, what her clips are made from."""
import json, sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from build_people import people_sheet
m = json.loads((ROOT / "assets/sprites/people.json").read_text(encoding="utf8")); n = m["people"]["surfer_braids"]["stand"]; c, k = m["cell"], m["cols"]
f = people_sheet().crop((n % k * c, n // k * c, n % k * c + c, n // k * c + c)); print(f.getbbox())
f.save(HERE / "still.png")
b = f.getbbox(); g = Image.new("RGBA", (64, 64), (0, 177, 64, 255)); p = f.crop(b); g.alpha_composite(p, ((64 - p.width) // 2, 61 - p.height)); g.convert("RGB").save(HERE / "start.png"); print(p.size, (64 - p.width) // 2, 61 - p.height)
