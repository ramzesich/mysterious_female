"""Row 32, the waiter's gag from behind, a moving rough (2026-12-07; the user: "When we bounce him from behind, similar
gag, just without a tray on her head. The tray just continues its trajectory and end on the floor, like the glasses").
She runs into his back: her built bounce the other way, the tray on from his hand the way he walks, down on the floor
ahead of him with a small hop, the two glasses smashing either side of it; he scratches his head (try B). Into
r32-gag-behind.gif (2x) and r32-gag-behind.png (eight moments, 3x).

    python docs/part-11-round-3/deck7/r32_gag_behind.py"""
from PIL import Image, ImageDraw

import r32_gag_rough as g
import r32_rough as r
import r32_stops as s

REACH, LAND, HOP = 22, 0.62, 0.22
TRAY_AT, GLASS_AT = 56, {"red": (34, 70, (204, 33, 60)), "green": (80, 78, (129, 193, 104))}   # px ahead of his middle


def frame(base, t):
    f = base.copy()
    d = ImageDraw.Draw(f)
    u = t - g.T0
    hx = g.HX + min(0, u) * g.WALK_V
    px = g.HX - REACH - max(0, -u) * g.RUN_V
    w = g.WALK[int((u + 10) * 8) % 8] if u < 0 else g.EMPTY if u < 0.1 else g.scratching(u)
    f.alpha_composite(w, (round(hx) - 32, r.FLOOR - w.getbbox()[3] + 1))
    if u < 0:
        run = g.HERM["anims"]["run"]
        f.alpha_composite(g.cell(g.HER, g.HERM, run[int((u + 10) * 14) % len(run)], 84), (round(px) - 42, r.FLOOR - 84 + 1))
        return f
    ids = g.GM["anims"]["cart-bounce"]
    k = min(len(ids) - 1, int(u * 10))
    f.alpha_composite(g.cell(g.GAG, g.GM, ids[k], 112), (round(px) - 18 - 56, r.FLOOR - 112 + (2 if k >= 3 else 0)))
    start = (hx - 32 + (g.TRAYBOX[0] + g.TRAYBOX[2]) / 2, r.FLOOR - 61 + 19)
    flat = r.FLOOR - g.TRAY.height / 2 + 1
    if u < LAND:
        x, y = g.arc(start, (hx + TRAY_AT, flat), 76, u / LAND)
        im = g.TRAY.rotate(-360 * 1.5 * u / LAND, Image.NEAREST, expand=True)
    else:
        q = min(1.0, (u - LAND) / HOP)
        x, y, im = hx + TRAY_AT + 5 * q, flat - 16 * q * (1 - q), g.TRAY
    f.alpha_composite(im, (round(x - im.width / 2), round(y - im.height / 2)))
    for name, (dx, peak, col) in GLASS_AT.items():
        if u < g.SMASH:
            x, y = g.arc((start[0] + (4 if name == "green" else -3), start[1] - 4), (hx + dx, r.FLOOR - 3), peak, u / g.SMASH)
            im = g.GLASS[name].rotate(-90 * int(u / 0.11), Image.NEAREST, expand=True)
            f.alpha_composite(im, (round(x - im.width / 2), round(y - im.height / 2)))
        else:
            g.shards(f, round(hx + dx), u - g.SMASH, name)
    return f


def main():
    base = s.st.scene(None)
    clean = s.st.t.bare()
    x0 = r.x(123.4) - 42
    base.paste(clean.crop((x0, 66, x0 + 84, r.FLOOR + 6)), (x0, 66))
    s.sitters(base)
    s.tables(base)
    n = int((g.T0 + g.END) * g.FPS)
    fr = [frame(base, i / g.FPS) for i in range(n)]
    big = [f.crop((r.x(120.2), 24, r.x(127.0), r.FLOOR + 7)).convert("RGB") for f in fr]
    big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in big]
    big[0].save(r.HERE / "r32-gag-behind.gif", save_all=True, append_images=big[1:], duration=50, loop=0)
    picks = [g.T0 - 0.2, g.T0, g.T0 + 0.15, g.T0 + 0.3, g.T0 + 0.5, g.T0 + 0.6, g.T0 + 0.75, g.T0 + 1.6]
    ims = [fr[int(t * g.FPS + 0.01)].crop((r.x(121.4), 30, r.x(124.6), r.FLOOR + 7)).convert("RGB") for t in picks]
    w, h = ims[0].size
    sh = Image.new("RGB", (4 * (w * 3 + 6), 2 * (h * 3 + 6)), (255, 255, 255))
    for i, im in enumerate(ims):
        sh.paste(im.resize((w * 3, h * 3), Image.NEAREST), ((i % 4) * (w * 3 + 6), (i // 4) * (h * 3 + 6)))
    sh.save(r.HERE / "r32-gag-behind.png")


if __name__ == "__main__":
    main()
