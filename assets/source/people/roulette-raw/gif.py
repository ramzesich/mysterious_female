"""The roulette's round in the casino at the game's pace (a preview): gif.py <folder with whole-empty.png>: the table close up, the table in its bay, ten frames enlarged."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from clips import CLIPS, CYCLE, OUT, H
sys.path.insert(0, str(H.parents[1] / "casino")); sys.path.append(str(H.parents[3] / "tools"))
from build_atrium import washed                                                     # noqa: E402
from build_casino import room                                                       # noqa: E402
from place import chair, piece                                                      # noqa: E402 (the casino's)
T = Path(sys.argv[1]); X0, F0 = 281 - 48, 128                   # (the table picture's first column in the room; the room's floor)
base = washed(room().convert("RGBA"), .2).convert("RGB"); ch = washed(chair("ivory"), .2); fl = ch.transpose(Image.FLIP_LEFT_RIGHT); t = np.array(piece("roulette-ivory", False, 23, 111)); t[:49, 30:56] = 0; t = washed(Image.fromarray(t), .2)
X0 = 281 + 48; base.paste(ch, (X0 + 6, F0 - 48), ch); base.paste(fl, (X0 + 104, F0 - 48), fl); base.paste(t, (X0, F0 - 88), t)
def shot(n, k): b = base.copy(); p = washed(Image.open(OUT / n / f"{k}.png"), .2); b.paste(p, (X0 + 6, F0 - 80), p); return b
seq = [(n, k, round(100 / CLIPS[n][1])) for n, r in CYCLE for _ in range(r) for k in range(len(CLIPS[n][0]))]
S = {(n, k): shot(n, k) for n, k, _ in seq}
for name, box, z in (("round-bay", (262, 0, 528, 128), 4), ("round-close", (X0 + 4, 44, X0 + 92, 128), 8)):
    G = [S[n, k].crop(box).resize(((box[2] - box[0]) * z, (box[3] - box[1]) * z), 0) for n, k, _ in seq]; G[0].save(T / f"{name}.gif", save_all=True, append_images=G[1:], duration=[d * 10 for *_, d in seq], loop=0, disposal=1); print(name, len(G), sum(d for *_, d in seq) / 100, "s")
pick = [("hold", 0), ("bet", 3), ("bet", 5), ("spin", 1), ("spin", 4), ("turn", 2), ("turn", 3), ("stop", 2), ("lose", 2), ("lose", 6), ("sad", 0), ("up", 2)]
o = Image.new("RGB", (4 * 480, 3 * 372)); d = ImageDraw.Draw(o)
for j, k in enumerate(pick): o.paste(S[k].crop((X0 + 8, 46, X0 + 88, 106)).resize((480, 360), 0), (j % 4 * 480, j // 4 * 372 + 12)); d.text((j % 4 * 480 + 2, j // 4 * 372), " ".join(map(str, k)), fill=(255, 214, 80))
o.save(T / "round-frames.png")
