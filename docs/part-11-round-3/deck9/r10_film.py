"""The honeymooners' scene played on its clock over the real place, before it is built (r10-film.gif, r10-film.png): every
picture a function of T (ms); the marks are the build's. No generations.

    python docs/part-11-round-3/deck9/r10_film.py"""
import base64
import io
import sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
OUT, RAW = Path(__file__).resolve().parent, ROOT / "assets/source/people/honeymoon-raw"
FW, FH = 220, 130


def ground():
    """The place with nobody in it, the floor's row, the view's left edge; the game's book 4."""
    import playtest as pt
    import walk
    S = "window.__ship"
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=gangway&did=photo", start=None)
        b.wait(0.6)
        b.teleport(6919, pt.floor_y(9))
        b.tap("right", 0.03)
        b.wait(1.0)
        withher = walk.snap(b).convert("RGBA")
        b.eval(f"{S}.player.setAlpha(0)")
        shot = walk.snap(b).convert("RGBA")
        vx, vy = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
        x = b.eval(f"{S}.player.x")
        data = b.eval(f"(() => {{ const t = {S}.textures.get('book-4').getSourceImage(); const c = document.createElement('canvas'); c.width = t.width; c.height = t.height; c.getContext('2d').drawImage(t, 0, 0); return c.toDataURL(); }})()")
        book = Image.open(io.BytesIO(base64.b64decode(data.split(",")[1]))).convert("RGBA")
    finally:
        b.close()
    fy = round(pt.floor_y(9) - vy)
    from PIL import ImageChops
    d = ImageChops.difference(withher.convert("RGB"), shot.convert("RGB")).convert("L").point(lambda a: 255 * (a > 20))
    print("her real sprite", d.getbbox(), "floor row", fy, "her x on the screen", x - vx, "book", book.size)
    return shot, fy, vx, book


shot, FY, VX, BOOK = ground()
C = {}


def clip(name, i):
    key = (name, i)
    if key not in C:
        C[key] = Image.open(RAW / "clips" / name / f"{i:02d}.png").convert("RGBA")
    return C[key]


def still(name):
    if name not in C:
        C[name] = Image.open(RAW / f"{name}.png").convert("RGBA")
    return C[name]


DOWN = 1                                    # the couple 1 px under the floor's row (the user); she on it, as her sheet stands
H = 6919                                    # her mark: the cameras of the two hands are one there
M = dict(offer=300, reach=650, take=1100, pose=1250, eye=1900, shot=3350, end=3900, back=4550, give=5500, book=5650,
         reach2=7300, got=7800, up=8650, carry=10150, wave=11600, walk=12400, shut=13050, over=14000)


def at(t0, ms, n, T):
    return min(n - 1, max(0, int((T - t0) // ms)))


def scene(T):
    im = shot.copy()

    def put(p, x, y=DOWN, crop=None, top=0):
        if crop:
            p = p.copy()
            p.paste((0, 0, 0, 0), (0, 0, p.width, max(0, top - (FY - 76 + y))))
            q = Image.new("RGBA", p.size)
            a, b = max(0, crop[0] - x), min(p.width, crop[1] - x)
            if b > a:
                q.paste(p.crop((a, 0, b, p.height)), (a, 0))
            p = q
        im.alpha_composite(p, (round(x - VX), FY - 76 + y))

    # The door: pushed open as he turns to it, shut behind them.
    if T >= M["carry"] + 700:
        k = 4 - at(M["carry"] + 700, 80, 5, T) if T < M["shut"] else at(M["shut"], 90, 5, T)
        d = still(f"door-swing-{k}-bg")
        if T < M["shut"] + 5 * 90:
            im.paste(d, (6972 - round(VX), FY - 74), d)
            edge = 6972 + (29, 24, 18, 12, 8)[k]
        else:
            edge = None
    else:
        edge = None
    # The couple.
    if T < M["pose"]:
        if T < M["offer"]:
            put(clip("b0", at(0, 150, 8, T)), 6960 - 48)
        elif T < M["take"]:
            put(clip("b1", at(M["offer"], 100, 9, T)), 6960 - 48)
        else:
            put(still("bride-offer-empty"), 6960 - 48)
        put(still("in-groom"), 6996 - 48)
    elif T < M["end"]:
        i = at(M["pose"], 100, 17, T)
        put(clip("p1", i) if i < 16 else clip("p2", int((T - M["pose"] - 1600) // 140) % 8), 6912)
    elif T < M["give"]:
        put(clip("p3", at(M["end"], 95, 17, T)), 6912)
    elif T < M["up"]:
        i = at(M["book"], 105, 21, T)
        p = clip("p4", i).copy()
        if T >= M["got"]:
            p = still("ends/p3b")
        else:
            px = p.load()
            mag = [(x, y) for y in range(80) for x in range(60) if px[x, y][3] and px[x, y][0] > 200 and px[x, y][2] > 200 and px[x, y][1] < 60]
            if mag:
                x1, y0 = max(m[0] for m in mag), min(m[1] for m in mag)
                y1 = max(m[1] for m in mag)
                for m in mag:
                    px[m] = (0, 0, 0, 0)
                q = Image.new("RGBA", p.size)
                q.alpha_composite(BOOK, (max(0, x1 + 1 - BOOK.width + 1), max(0, (y0 + y1 + 1 - BOOK.height) // 2)))
                q.alpha_composite(p)
                p = q
        put(p, 6912)
    elif T < M["carry"]:
        put(clip("p5", at(M["up"], 90, 17, T)), 6912)
    elif T < M["wave"]:
        put(clip("p6", at(M["carry"], 90, 17, T)), 6912)
    elif T < M["walk"]:
        put(clip("p7", at(M["wave"], 100, 9, T)), 6912)
    elif edge:
        put(clip("p7", at(M["walk"], 90, 9, T)), 6912, DOWN - min(1, round((T - M["walk"]) / 250)), (6976, edge), FY - 74 + 4)
        # (The leaf in front of them as it shuts.)
        if T >= M["shut"]:
            leaf = still(f"door-swing-{at(M['shut'], 90, 5, T)}-bg").crop((edge - 6972, 0, 36, 74))
            im.paste(leaf, (edge - round(VX), FY - 74), leaf)
    # She.
    her, hx = still("in-her"), H - 48
    if M["reach"] <= T < M["take"]:
        her = clip("h1", at(M["reach"], 90, 5, T))
    elif M["take"] <= T < M["eye"]:
        her = still("her-hold-2") if T < M["take"] + 250 else clip("h2", min(3, at(M["take"] + 250, 110, 4, T)))
    elif M["eye"] <= T < M["back"]:
        her = clip("h2", min(8, 3 + at(M["eye"], 110, 6, T)))
    elif M["back"] <= T < M["give"]:
        i = at(M["back"], 110, 5, T)
        her = clip("h3", i) if i < 4 else still("her-hold-2")
    elif M["give"] <= T < M["give"] + 700:
        her = clip("h1", 4 - at(M["give"] + 250, 90, 5, T))
    elif M["reach2"] <= T < M["got"]:
        her = clip("h1", at(M["reach2"], 90, 5, T))
    elif M["got"] <= T < M["got"] + 900:
        her = clip("h1", 4 - at(M["got"] + 300, 90, 5, T))
        k = min(1, max(0, (T - M["got"] - 300) / 360))
        bx, by = round(58 + (50 - 58) * k), round(30 + (33 - 30) * k)
        q = Image.new("RGBA", her.size)
        q.alpha_composite(BOOK, (bx, by))
        q.alpha_composite(her) if k < 0.5 else None
        if k >= 0.5:
            q = her.copy()
            q.alpha_composite(BOOK, (bx, by))
        her = q
    put(her, hx, 0)
    # The flash, off the camera itself, and the corridor lit by it.
    f = T - M["shot"]
    if 0 <= f < 260:
        cx, cy, d = round(H + 13 - VX), FY - 76 + 24, ImageDraw.Draw(im)
        r = 9 if f < 90 else 5 if f < 170 else 2
        for a, b in ((r, 0), (0, r), (r // 2, r // 2), (r // 2, -(r // 2))):
            d.line((cx - a, cy - b, cx + a, cy + b), fill=(255, 255, 240, 255))
        d.ellipse((cx - r // 3, cy - r // 3, cx + r // 3, cy + r // 3), fill=(255, 255, 255, 255))
        im = Image.blend(im, Image.new("RGBA", im.size, (255, 255, 255, 255)), 0.4 * (1 - f / 260))
    return im


if __name__ == "__main__":
    cx = round(6958 - VX)
    box = (cx - FW // 2, FY - 108, cx + FW // 2, FY - 108 + FH)
    fr = [scene(t).crop(box).convert("RGB") for t in range(0, M["over"], 50)]
    big = [f.resize((FW * 4, FH * 4), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for f in fr]
    big[0].save(OUT / "r10-film.gif", save_all=True, append_images=big[1:], duration=50, loop=0)
    marks = [0, 900, 1150, 1700, 2300, 3000, 3380, 3700, 4500, 5300, 5600, 6300, 7000, 7700, 7850, 8300, 9250, 10050, 10750, 11150, 11950, 12500, 13200, 13900]
    s = Image.new("RGB", (4 * FW * 2, 6 * FH * 2))
    for i, t in enumerate(marks):
        f = scene(t).crop(box).convert("RGB").resize((FW * 2, FH * 2), Image.NEAREST)
        ImageDraw.Draw(f).text((4, 2), f"{t / 1000:.2f} s", fill="red", font_size=14)
        s.paste(f, (i % 4 * FW * 2, i // 4 * FH * 2))
    s.save(OUT / "r10-film.png")
    z = Image.new("RGB", (4 * 480, 2 * 440))
    for i, (t, x) in enumerate(((1090, 6935), (1110, 6935), (7750, 6930), (7850, 6930), (11150, 6985), (11950, 6985), (12900, 6985), (13200, 6985))):
        q = round(x - VX)
        z.paste(scene(t).crop((q - 40, FY - 72, q + 40, FY + 1 + 1)).convert("RGB").resize((480, 444), Image.NEAREST).crop((0, 0, 480, 440)), (i % 4 * 480, i // 4 * 440))
    z.save(OUT / "r10-joins.png")
