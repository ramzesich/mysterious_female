"""Her clips: the raw frames off the green, on her own colours, loose specks gone, the standing frames on the floor (row 104), into clean/<clip>/NN.png; tries/strip.png.
python clips.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from colours import own
import face
H = Path(__file__).resolve().parent; FOOT = 105
# (clip: the take and its frames in order; `air`: the frames, by their place in the clip, whose feet are off the floor.)
CLIPS = {
    "watch": ([("watch", i) for i in range(16)], set()),
    "leap": ([("leap", i) for i in range(17)], {5, 6, 7, 8, 9, 10}),
    "cheer": ([("cheer", i) for i in range(12)], {2, 3, 4, 5, 7, 8, 9, 10, 11}),
    "turn": ([("back", i) for i in range(1, 13)], set()),
    "pointr": ([("slowpoint-r", i) for i in (14, 13, 12, 5, 12, 5, 12, 5, 5, 12, 13, 14, 16)], set()),
    "pointl": ([("slowpoint-l", i) for i in (1, 2, 13, 5, 6, 8, 10, 11, 8, 13, 14, 15, 16)], set()),
    "batr": ([("slowbat-r", i) for i in (1, 2, 3, 4, 5, 6, 8, 10, 11, 12, 13, 14, 16)], set()),
    "batl": ([("slowbat-l", i) for i in (1, 2, 3, 4, 5, 6, 8, 11, 12, 13, 14, 15, 16)], set()),
}
# (The frames where she faces us, shouting: her face set from face.py.)
FACES = {'leap': range(9, 17), 'cheer': range(12), 'turn': [0], 'pointr': [12], 'pointl': [0, 1, 10, 11, 12], 'batr': [12], 'batl': [0, 10, 11, 12]}
def largest(m, log):
    px = m.load(); seen = set(); parts = []
    for y in range(m.height):
        for x in range(m.width):
            if px[x, y][3] and (x, y) not in seen:
                st, part = [(x, y)], []; seen.add((x, y))
                while st:
                    a, b = st.pop(); part.append((a, b))
                    for u in (-1, 0, 1):
                        for v in (-1, 0, 1):
                            q = (a + u, b + v)
                            if 0 <= q[0] < m.width and 0 <= q[1] < m.height and px[q][3] and q not in seen: seen.add(q); st.append(q)
                parts.append(part)
    for part in sorted(parts, key=len)[:-1]:
        log.append(f"{len(part)} px apart at {part[0]}")
        for q in part: px[q] = (0, 0, 0, 0)
    return m
if __name__ == "__main__":
    S, f = 2, ImageFont.load_default(15); rows = []
    for c, (fr, air) in CLIPS.items():
        d = H / "clean" / c; d.mkdir(parents=True, exist_ok=True); [q.unlink() for q in d.glob("*.png")]; row = []
        for k, (take, i) in enumerate(fr):
            log = []; m = largest(own(Image.open(H / "raw" / take / f"{i:02d}.png")), log); b = m.getbbox()
            if k not in air and b[3] != FOOT: log.append(f"moved {FOOT - b[3]}"); n = Image.new("RGBA", m.size); n.paste(m, (0, FOOT - b[3])); m = n
            if b[0] == 0 or b[2] == m.width or b[1] == 0: log.append(f"touches the edge {b}")
            if k in FACES.get(c, ()): m, at = face.mend(m, cap_too=c == 'leap' and k in (11, 13)); log.append(f'face {at}')
            if log: print(c, k, f"({take} {i})", log)
            m.save(d / f"{k:02d}.png"); row.append(m)
        print(c, "feet", [FOOT - m.getbbox()[3] for m in row]); rows.append((c, row))
    n = max(len(r) for _, r in rows); o = Image.new("RGB", (n * 96 * S, len(rows) * 112 * S), (233, 223, 204)); g = ImageDraw.Draw(o)
    for j, (c, r) in enumerate(rows):
        for k, m in enumerate(r): o.paste(m.resize((96 * S, 112 * S), 0), (k * 96 * S, j * 112 * S), m.resize((96 * S, 112 * S), 0)); g.text((k * 96 * S + 4, j * 112 * S + 2), f"{c} {k}", fill=(150, 0, 0), font=f)
        g.line((0, (j * 112 + 105) * S, o.width, (j * 112 + 105) * S), fill=(120, 100, 90))
    o.save(H / "tries/strip.png"); print(o.size)
