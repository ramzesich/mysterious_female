"""The clips cleaned into `clips/`. The trainer's (112 x 104, his middle column 56, soles on row 100): the green and magenta barbell taken out of every frame and the one clean
barbell (`poses.barbell`) drawn where it was, behind his fists; `bar.json` the bar's height over the floor in every frame. Hers (64 x 96): the green bar out, its row kept."""
import json
from pathlib import Path
from PIL import Image, ImageDraw
import poses
H = Path(__file__).resolve().parent; T = H / "tries"; OUT = H / "clips"; SOLES = 100; BARS = ((176, 178, 190, 255), (128, 128, 142, 255), (46, 34, 47, 255))
def green(p): return p[3] and p[1] > 120 and p[1] - p[0] > 60 and p[1] - p[2] > 40
def mag(p): return p[3] and p[0] > 110 and p[2] > 110 and p[0] - p[1] > 70 and p[2] - p[1] > 70
def skin(p): return p[3] and p[0] > 110 and p[0] - p[2] > 30 and not mag(p)
def row(im):
    p = im.load(); c = [sum(1 for x in range(im.width) if green(p[x, y])) for y in range(im.height)]; best = max(range(1, im.height - 1), key=lambda y: c[y - 1] + c[y] + c[y + 1]); return best - 1
def fist(im):
    """The raised fist of the one-handed hold, drawn as a box by the redraw: its fingers."""
    p = im.load(); L = [(48 + x, 14 + y) for x in range(10) for y in range(9)]
    xs = [x for x, y in L if skin(p[x, y])]; x0, x1 = min(xs), max(xs); INK, SH = (46, 34, 47, 255), (166, 92, 62, 255)
    for x in range(x0, x1 + 1):
        for y in (17, 18, 19):
            if skin(p[x, y]) and (x - x0) % 2 == 1: p[x, y] = SH
    for q in ((x0 - 1, 14), (x1 + 1, 14)): p[q] = (0, 0, 0, 0)
def man(src, fist_from=None):
    im = Image.open(src).convert("RGBA"); p = im.load(); y0 = row(im); plates = poses.barbell()
    for x in range(im.width):
        for y in range(im.height):
            q = p[x, y]
            if green(q) or mag(q) or q[3] < 128 or ((x < 20 or x > 88) and y0 - 13 < y < y0 + 15 and not skin(q)): p[x, y] = (0, 0, 0, 0)
    o = Image.new("RGBA", im.size); b = Image.new("RGBA", im.size); b.paste(plates.crop((0, 0, 112, 40)), (0, y0 - poses.BAR)); o.alpha_composite(im)
    # the bar goes before his body and behind his fists: drawn over all but the skin that was over the green
    bp, op = b.load(), o.load()
    for x in range(im.width):
        for y in range(im.height):
            if bp[x, y][3] and not (op[x, y][3] and skin(op[x, y])): op[x, y] = bp[x, y]
    if fist_from: fist(o)
    return o, SOLES + 1 - y0 - 2
NAVY = (50, 51, 83, 255)
def her(src, down=0):
    """Her frame without the green bar, but between her fists, where the game's own bar goes over her; `down`: the bar moved that much to her hands."""
    im = Image.open(src).convert("RGBA"); p = im.load(); has = any(green(p[x, y]) for x in range(64) for y in range(96)); y0 = row(im) if has else None
    body = [[False] * 64 for _ in range(96)]
    for y in range(96):
        for x in range(64):
            q = p[x, y]
            if green(q): p[x, y] = (0, 255, 0, 255)
            elif q[3] < 128: p[x, y] = (0, 0, 0, 0)
            elif abs(q[0] - 60) < 9 and abs(q[1] - 61) < 9 and 70 < q[2] < 105: p[x, y] = NAVY            # (the skirt's tone, two in the clips)
    if not has: return im, None
    for x in range(64):                                                                                    # the green out: what is over and under it carried through where she is
        a, b = p[x, y0 - 1], p[x, y0 + 3]
        for y in range(y0 - 1, y0 + 4):
            if green(p[x, y]): p[x, y] = (a if y < y0 + 2 else b) if a[3] and b[3] else (0, 0, 0, 0)
    for y in range(3, 93):                                                                                 # specks on the skirt
        for x in range(3, 61):
            q = p[x, y]
            if q[3] and not skin(q) and sum(q[:3]) > 250 and sum(1 for u in range(-2, 3) for v in range(-2, 3) if p[x + u, y + v] == NAVY or sum(abs(m - n) for m, n in zip(p[x + u, y + v], NAVY)) < 24) >= 13: p[x, y] = NAVY
    white = lambda q: q[3] and not skin(q) and sum(q[:3]) > 400
    for x, y in [(x, y) for y in range(3, 93) for x in range(3, 61) if white(p[x, y]) and sum(1 for u in (-1, 0, 1) for v in (-1, 0, 1) if white(p[x + u, y + v])) <= 2 and sum(1 for u in range(-2, 3) for v in range(1, 4) if p[x + u, min(95, y + v)] == NAVY or sum(abs(m - n) for m, n in zip(p[x + u, min(95, y + v)], NAVY)) < 24) >= 5]: p[x, y] = NAVY if p[x - 1, y][3] and p[x + 1, y][3] else (0, 0, 0, 0)
    y0 += down; xs = [x for x in range(64) if any(skin(p[x, y]) for y in range(y0 - 1, y0 + 4))]; a, b = min(xs), max(xs)
    for x in range(a + 2, b - 1):
        for k in range(3):
            if not (skin(p[x, y0 + k]) and (x < a + 8 or x > b - 8)): p[x, y0 + k] = BARS[k]
    return im, y0
def lower(im, y0, n):
    """Her hands and the bar `n` px lower, her upper arms that much longer: for a height of his bar between two of her pictures."""
    o = im.copy(); p, q = im.load(), o.load(); a, b = y0 - 2, y0 + 12
    for x in range(64):
        if abs(x - 32) < 9: continue
        for y in range(b + n - 1, a - 1, -1):
            q[x, y] = p[x, y - n] if y >= a + n else p[x, a - 1]
    dark = lambda c: c[3] and sum(c[:3]) < 160
    for x in range(24, 41):                                             # her elbows before her waist
        for y in range(y0 + 3, y0 + 12):
            near = any(skin(p[x + u, y + v]) for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if (skin(p[x, y]) or dark(p[x, y]) and near) and abs(x - 32) >= 5: q[x, y + n] = p[x, y]
    for x in range(64):                                                 # the bar before her, what it hid carried through from over it
        if p[x, y0] == BARS[0] and abs(x - 32) < 9:
            for k in range(3): q[x, y0 + k] = p[x, y0 - 1]
            for k in range(3): q[x, y0 + n + k] = BARS[k]
    return o, y0 + n
def hair(im):
    """Reds the generator left in her hair."""
    p = im.load(); top = im.getbbox()[1]
    for y in range(top + 1, top + 12):
        for x in range(1, 63):
            q = p[x, y]
            if q[3] and q[0] > 150 and q[1] < 115 and q[0] - q[1] > 85: p[x, y] = (46, 34, 47, 255)
    return im
def seated(im):
    """Sat down: her seat (the lowest row with 10 px side by side) on canvas row 89, the row it has in every approved sit: drawn with her standing soles (row 90) 1 px under the
    floor's line, it is then on the line's own row. Her hand and shoes reach under it. `tools/check_sits.py` measures the same in the built sheets."""
    p = im.load(); row = max(y for y in range(96) if max(len(r) for r in "".join("#" if p[x, y][3] else " " for x in range(64)).split(" ")) >= 10)
    o = Image.new("RGBA", im.size); o.paste(im, (0, 89 - row)); return o
if __name__ == "__main__":
    bars = {}
    for n, name, frames in (("lift-1", "lift", range(13)), ("strain-1", "hold", range(8)), ("shift-1", "shift", range(5)), ("eat-1", "bite", range(8))):
        (OUT / name).mkdir(parents=True, exist_ok=True); bars[name] = []
        for i in frames:
            im, h = man(T / n / f"{i}.png", name == "bite" or name == "shift" and i >= 2); im.save(OUT / name / f"{i}.png"); bars[name].append(h)
    (OUT / "bar.json").write_text(json.dumps(bars) + "\n"); print(bars)
    out = []
    for name, L in (("up", [("raise-1", 0, 2), ("raise-1", 3, 2), ("raise-1", 4, 0, 4), ("raise-1", 4, 0), ("raise-1", 5, 0), ("raise-1", 6, 0), ("raise-1", 7, 0)]), ("kick", [("kick-1", i, 0) for i in (0, 1, 2, 1, 0, 7, 6, 7)]), ("sit", [("sit-1", i, 0) for i in (3, 4, 5, 6, 7, 8)])):
        (OUT / f"her-{name}").mkdir(exist_ok=True); bars[f"her-{name}"] = []
        for k, (n, i, dn, *low) in enumerate(L):
            im, y0 = her(T / n / f"{i}.png", dn)
            im, y0 = lower(im, y0, low[0]) if low else (hair(im) if name == "sit" else im, y0)
            im = seated(im) if name == "sit" and k >= 3 else im; im.save(OUT / f"her-{name}" / f"{k}.png"); soles = im.getbbox()[3] - 1
            bars[f"her-{name}"].append([91 - (y0 + 2), soles - 90] if y0 is not None else None)
    (OUT / "bar.json").write_text(json.dumps(bars) + "\n"); print({k: v for k, v in bars.items() if "her" in k})
