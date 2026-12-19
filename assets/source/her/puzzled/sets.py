"""Her puzzled look into a cup or a cone she has not filled (deck 11; the user, 2026-12-19: "let her just look quizzically into the empty (or half-full) cone/cup, and ditch it"): her carry's stand with each thing where she carries it, on green, 64 x 64, her middle column 26, her foot's row 62: set-cup.png, set-cone.png
(game-stub.png: the game's own picture of a cone half filled)."""
import json
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent; R = H.parents[3]; G = (0, 200, 60); MID, FOOT = 26, 62
def her(clip="carry-stand", k=0):
    q = json.loads((R / "assets/sprites/her.json").read_text()); f, n, c = q["anims"][clip][k], q["cols"], q["cell"]; return Image.open(R / "assets/sprites/her.png").convert("RGBA").crop((f % n * c, f // n * c, f % n * c + c, f // n * c + c))
def thing(name):
    if name == "cone": return Image.open(H / "game-stub.png").convert("RGBA")
    t = json.loads((R / "assets/sprites/things.json").read_text())["frames"]; t = (t if isinstance(t, dict) else {x["filename"]: x for x in t})["coffee-saucer"]["frame"]; return Image.open(R / "assets/sprites/things.png").convert("RGBA").crop((t["x"], t["y"], t["x"] + t["w"], t["y"] + t["h"]))
if __name__ == "__main__":
    for n in ("cup", "cone"):
        o = Image.new("RGBA", (64, 64), (*G, 255)); w = Image.new("RGBA", (150, 150)); w.alpha_composite(her(), (50 + MID - 42, 50 + FOOT - 84)); i = thing(n); w.alpha_composite(i, (50 + MID + 14 - i.width // 2, 50 + FOOT - 31 - i.height)); o.alpha_composite(w.crop((50, 50, 114, 114))); o.convert("RGB").save(H / f"set-{n}.png")
