"""Row 32: the waiter's round in place (2026-12-06), for the chat: walk try A (clips/walk-a, frames 1 to 8 a loop) at 8
frames a second and 0.85 m/s (about 5 px a frame by his planted foot), serve try D's frames 0 to 4 (the glass taken
and brought down in front of him, out of sight), held 0.6 s, then its end (his hand back at his side, one glass gone),
held 1.4 s. Forward table, walk aft, aft table, walk forward. The sitters sipping as approved. 2x, 10 frames a second.
Into r32-waiter.gif and r32-waiter-stills.png.

    python docs/part-11-round-3/deck7/r32_waiter_gif.py"""
from PIL import Image

import r32_rough as r
import r32_sit_tries as st
import r32_sip_gif as sg

W = r.ROOT / "assets/source/people/magnums-raw/waiter/clips"
WALK = [Image.open(W / "walk-a" / f"{i}.png").convert("RGBA") for i in range(1, 9)]
SERVE = [Image.open(W.parent / "serve" / f"{i}.png").convert("RGBA") for i in range(6)]     # (waiter/serve.py: try D mended)
V, FPS = 0.85, 8
ASIDE = 5                          # px aft of each table's middle: his tray clear of the sitters' heads (FU, the user, 2026-12-07)
T_WALK = (125.6 - 121.2) / V
SERVE_S = 5 / FPS + 0.6 + 1.4
LOOP = 2 * (SERVE_S + T_WALK)


def serve(t):
    if t < 5 / FPS:
        return SERVE[int(t * FPS)]
    return SERVE[4] if t < 5 / FPS + 0.6 else SERVE[5]


def waiter(t):
    t %= LOOP
    if t < SERVE_S:
        return 121.2, serve(t), False
    t -= SERVE_S
    if t < T_WALK:
        return 121.2 + V * t, WALK[int(t * FPS) % 8], False
    t -= T_WALK
    if t < SERVE_S:
        return 125.6, serve(t), False
    t -= SERVE_S
    return 125.6 - V * t, WALK[int(t * FPS) % 8].transpose(Image.FLIP_LEFT_RIGHT), True


def main():
    base = st.scene(None)
    table = st.t.trim(Image.open(st.t.T / "table-b.png").convert("RGBA"))
    chair = st.t.trim(Image.open(st.t.T / "chair-b.png").convert("RGBA"))
    off = (table.width + chair.width) // 2 - 5
    lamp = Image.open(r.ROOT / "assets/source/ship/magnums-group/old-deco-lamp.png").convert("RGBA")
    frames = []
    for k in range(int(LOOP * 10)):
        t = k / 10
        f = base.copy()
        for name, (m, side) in st.SEATS.items():
            t0, every = sg.CLOCK[name]
            i = 0
            if t >= t0:
                i = int(((t - t0) % every) * sg.FPS)
                i = i if i < 8 else 0
            f.alpha_composite(Image.open(sg.SIP / name / f"{i}.png").convert("RGBA"), (r.x(m) + (off if side else -off) - 32, r.FLOOR - 64))
        for m in (121.2, 125.6):
            f.alpha_composite(table, (r.x(m) - table.width // 2, r.FLOOR - table.height))
            f.alpha_composite(lamp, (r.x(m) - lamp.width // 2, r.FLOOR - table.height + 4 - lamp.height + 1))
        m, im, _ = waiter(t)
        bb = im.getbbox()
        f.alpha_composite(im, (r.x(m) - 32 + ASIDE, r.FLOOR - bb[3] + 1))     # (walkers 1 px lower than their sheet)
        c = f.crop((r.x(119.0), 30, r.x(128.0), r.FLOOR + 6)).convert("RGB")
        frames.append(c.resize((c.width * 2, c.height * 2), Image.NEAREST))
    frames[0].save(r.HERE / "r32-waiter.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
    picks = [frames[int(x * 10)] for x in (0.4, 1.0, SERVE_S + T_WALK / 2, SERVE_S + T_WALK + 2.5)]
    w, h = picks[0].size
    sheet = Image.new("RGB", (w, h * 4))
    for i, im in enumerate(picks):
        sheet.paste(im, (0, i * h))
    sheet.save(r.HERE / "r32-waiter-stills.png")
    print(len(frames), round(LOOP, 1))


if __name__ == "__main__":
    main()
