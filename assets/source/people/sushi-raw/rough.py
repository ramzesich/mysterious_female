"""The Sushi Bar's three new people (deck 12; the user, 2026-12-18: "The sushi chef and the two eaters have to be redone. They have to get proper animation loops"; "Three new people": an old master; a beginner, a big tourist whose sushi slips
from his chopsticks, and an expert, a slim woman in black beside a tower of plates): the rough PixelLab redraws. The room's own counter, case and stools on green, the old figures as the poses. 192 x 128, room px = x + 96, the floor its foot: rough.png"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageOps
H = Path(__file__).resolve().parent; R = H.parents[3]; sys.path.insert(0, str(R / "tools"))
import build_sushi as bs
GREEN = (0, 200, 60, 255); X0 = 96
pj = json.load(open(R / "assets/sprites/people.json")); C = pj["cell"]; sheets = [Image.open(R / f"assets/sprites/people-{i}.png").convert("RGBA") for i in range(len(pj["sheets"]))]; per = pj["cols"] * pj["rows"]
def cell(i): s, k = divmod(i, per); x, y = k % pj["cols"] * C, k // pj["cols"] * C; return sheets[s].crop((x, y, x + C, y + C))
def stand(n, face=1): q = cell(pj["people"][n]["stand"]); return q if face > 0 else ImageOps.mirror(q)
def big(q, k): b = q.crop(q.getbbox()); b = b.resize((round(b.width * k), round(b.height * k)), Image.LANCZOS); b.putalpha(b.getchannel("A").point(lambda v: 255 if v > 120 else 0)); return b
def rough():
    room = bs.room(); c = Image.new("RGBA", (192, 128), GREEN); d = ImageDraw.Draw(c); r = Image.fromarray(room).convert("RGBA")
    def stool(x0, x1):                                                  # the room's own stool, off its wall
        a = room[92:128, x0:x1].astype(int); y = (a[..., 0] > 150) & (a[..., 2] < 130); a2 = np.zeros(a.shape[:2] + (4,), np.uint8); a2[..., :3] = a; a2[..., 3] = np.where(y, 255, 0); c.alpha_composite(Image.fromarray(a2), (x0 - X0, 92))
    stool(108, 128); stool(259, 279)
    for x in (112, 126, 261, 275): d.rectangle((x - X0, 106, x - X0 + 1, 127), fill=(36, 38, 48, 255))
    # the chef behind the counter, 10 px up: the old one's bust, no knife; his hands before his chest with one piece of sushi
    q = stand("sushi_chef", -1); a = np.array(q); a[:, :32] = 0; q = Image.fromarray(a); c.alpha_composite(q, (192 - X0 - C // 2, 128 - 10 - C))
    x, y = 192 - X0, 128 - 48; d.rectangle((x - 13, y - 3, x - 3, y + 1), fill=(232, 168, 134, 255)); d.rectangle((x - 17, y - 5, x - 12, y - 1), fill=(240, 182, 148, 255)); d.rectangle((x - 17, y - 8, x - 12, y - 7), fill=(240, 130, 84, 255)); d.rectangle((x - 17, y - 6, x - 12, y - 5), fill=(250, 248, 240, 255))
    for b in ((159, 88, 226, 98), (128, 98, 256, 128)): c.alpha_composite(r.crop(b), (b[0] - X0, b[1]))
    # the tourist: the old left diner's pose, bigger; a plate of sushi before him, a piece in his chopsticks
    t = big(stand("sushi_teal"), 1.12); q = np.array(t).astype(int); m = (q[..., 1] > q[..., 0] + 25) & (q[..., 2] > q[..., 0] + 25); q[m, :3] = (232, 120, 60); t = Image.fromarray(q.astype(np.uint8)); c.alpha_composite(t, (106 - X0, 127 - t.height))
    x, y = 106 - X0, 127 - t.height; d.ellipse((x + 2, y + 15, x + 20, y + 36), fill=(232, 120, 60, 255)); d.rectangle((x + 4, y + 2, x + 15, y + 5), fill=(236, 220, 180, 255)); d.rectangle((x + 1, y + 6, x + 19, y + 7), fill=(206, 184, 140, 255))   # (his belly, a sun hat)
    d.rectangle((134 - X0, 96, 150 - X0, 97), fill=(236, 238, 240, 255)); [d.rectangle((k - X0, 92, k + 3 - X0, 95), fill=col) for k, col in ((140, (240, 130, 84, 255)), (145, (206, 72, 60, 255)))]
    # the expert: the old lady's pose; the tower of empty plates by her
    w = big(stand("sushi_green", -1), 1.04); c.alpha_composite(w, (280 - X0 - w.width, 127 - w.height))
    for k in range(9): d.rectangle((231 - X0 + k % 2, 96 - k * 2, 244 - X0 + k % 2, 97 - k * 2), fill=((232, 236, 240, 255), (92, 120, 168, 255), (206, 72, 60, 255))[k % 3]); d.rectangle((231 - X0 + k % 2, 97 - k * 2, 244 - X0 + k % 2, 97 - k * 2), fill=(150, 158, 170, 255))
    return c
if __name__ == "__main__": im = rough(); im.save(H / "rough.png"); im.resize((1152, 768), 0).save(H / "tries/rough-big.png")
