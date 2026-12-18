"""The newer people put on the game's palette by rule, their black outlines plum, nothing generated: styles-by-rule.png (as they are, above; by rule, below; she and two of the older cast at the left)."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "tools"), str(R / "docs/part-11-round-3/deck12")]
import numpy as np
import teppan_rough as tr, teppan_preview as tp
from palettize import palettize
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.truetype("arialbd.ttf", 20); PLUM = (46, 34, 47)
def ruled(q):
    """Near-black and dark greys to the cast's dark plums, then each colour to the palette's nearest."""
    a = np.array(q.convert("RGBA")); c = a[..., :3].astype(int); m = a[..., 3] > 0; k = m & (c.max(-1) < 46); a[k, :3] = PLUM; g = m & ~k & (c.max(-1) < 84) & (c.max(-1) - c.min(-1) < 16); a[g, :3] = (62, 53, 70); return palettize(Image.fromarray(a)).convert("RGBA")
if __name__ == "__main__":
    her = Image.open(R / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84)); L, Q = tp.parts("left"), tp.parts("right"); C = [her, tr.person("champs_a") if "champs_a" in tr.pj["people"] else her, tr.person("teppan_4")]
    new = [L[1], L[0], L[2], Q[1], Q[0], Q[2], tr.person("sushi_tourist"), tr.person("sushi_master", -1).crop((0, 0, 80, 50)), tr.person("sushi_expert")]; o = Image.new("RGB", (1900, 620), (84, 88, 102)); d = ImageDraw.Draw(o)
    for j, (t, f) in enumerate((("as they are now", lambda q: q), ("by rule: the game's palette, plum outlines (free)", ruled))):
        d.text((6, j * 310 + 4), t, "white", F); x = 10
        for i, q in enumerate(C + new):
            q = q if i < len(C) else f(q); q = q.crop(q.getbbox()); b = q.resize((round(q.width * 3.0), q.height * 3), 0); o.paste(b, (x, (j + 1) * 310 - 8 - b.height), b); x += b.width + (40 if i == len(C) - 1 else 12)
    o.crop((0, 0, min(1900, x + 10), 620)).save(Path(__file__).with_name("styles-by-rule.png")); print(x)
