"""The deck's people by the way they were made, at one scale beside her: styles.png; and of each the share of near-black, how many colours, how many of them on the game's palette."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "tools"), str(R / "docs/part-11-round-3/deck12")]
import numpy as np
import teppan_rough as tr, teppan_preview as tp
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.truetype("arialbd.ttf", 20); her = Image.open(R / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84)); L, Q = tp.parts("left"), tp.parts("right")
rows = [("her, and the older cast", [her] + [tr.person(n) for n in ("seas_green", "seas_burgundy", "teppan_1", "teppan_4", "teppan_chef_a", "champs_man", "champs_woman")]),
        ("Cagney's couple; Le Bistro's lady", [tr.person("cagneys_lady"), tr.person("cagneys_gent"), tr.person("beehive")]), ("the Sushi Bar's three", [tr.person("sushi_tourist"), tr.person("sushi_master", -1).crop((0, 0, 80, 50)), tr.person("sushi_expert")]), ("Teppanyaki's six, new", [L[1], L[0], L[2], Q[1], Q[0], Q[2]])]
hexes = open(next((R / "assets/palette").glob("*.hex"))).read().split() if list((R / "assets/palette").glob("*.hex")) else []; pal = {tuple(int(h[-6:][i:i + 2], 16) for i in (0, 2, 4)) for h in hexes if len(h) >= 6 and all(c in "0123456789abcdefABCDEF" for c in h[-6:])}
o = Image.new("RGB", (1500, 4 * 310), (84, 88, 102)); d = ImageDraw.Draw(o)
for j, (t, S) in enumerate(rows):
    d.text((6, j * 310 + 4), t, "white", F); x = 10
    for q in S:
        q = q.crop(q.getbbox()); a = np.array(q); c = a[a[..., 3] > 0][:, :3].astype(int); u = np.unique(c, axis=0); print(f"{t[:22]:24s} near-black {np.mean(c.max(1) < 34):.0%}  colours {len(u):3d}  on the palette {np.mean([tuple(k) in pal for k in u]):.0%}")
        b = q.resize((q.width * 4, q.height * 4), 0); o.paste(b, (x, (j + 1) * 310 - 6 - b.height), b); x += b.width + 24
o.save(Path(__file__).with_name("styles.png"))
