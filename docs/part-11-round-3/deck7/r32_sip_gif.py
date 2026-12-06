"""Row 32's sitters sipping in place (2026-12-06): the furniture as approved, each sitter's sip loop
(assets/source/people/magnums-raw/sip/<name>/0..7) at 6 frames a second, then 4 to 6 s on the picture, each on a
clock of their own. 12 s at 10 frames a second, 2x. Into r32-sip.gif.

    python docs/part-11-round-3/deck7/r32_sip_gif.py"""
from PIL import Image

import r32_rough as r
import r32_sit_tries as st

SIP = r.ROOT / "assets/source/people/magnums-raw/sip"
FPS, CLOCK = 6, {"gentleman": (0.5, 5.5), "wife": (2.6, 4.2), "husband": (4.4, 6.0)}   # (first sip at, then every)


def main():
    base = st.scene(None)          # (the chairs empty: each frame lays its sitter)
    table = st.t.trim(Image.open(st.t.T / "table-b.png").convert("RGBA"))
    chair = st.t.trim(Image.open(st.t.T / "chair-b.png").convert("RGBA"))
    off = (table.width + chair.width) // 2 - 5
    lamp = Image.open(r.ROOT / "assets/source/ship/magnums-group/old-deco-lamp.png").convert("RGBA")
    frames = []
    for k in range(120):
        t = k / 10
        f = base.copy()
        for name, (m, side) in st.SEATS.items():
            t0, every = CLOCK[name]
            i = 0
            if t >= t0:
                i = int(((t - t0) % every) * FPS)
                i = i if i < 8 else 0
            im = Image.open(SIP / name / f"{i}.png").convert("RGBA")
            cx = r.x(m) + (off if side else -off)
            f.alpha_composite(im, (cx - 32, r.FLOOR - 64))
        for m in (121.2, 125.6):
            f.alpha_composite(table, (r.x(m) - table.width // 2, r.FLOOR - table.height))
            f.alpha_composite(lamp, (r.x(m) - lamp.width // 2, r.FLOOR - table.height + 4 - lamp.height + 1))
        c = f.crop((r.x(119.0), 30, r.x(128.0), r.FLOOR + 6)).convert("RGB")
        frames.append(c.resize((c.width * 2, c.height * 2), Image.NEAREST))
    frames[0].save(r.HERE / "r32-sip.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
    # (Three stills mid-sip, one per sitter, for the chat: a GIF merges repeated frames.)
    picks = [frames[k] for k in (11, 32, 50)]
    w, h = picks[0].size
    sheet = Image.new("RGB", (w, h * 3))
    for i, im in enumerate(picks):
        sheet.paste(im, (0, i * h))
    sheet.save(r.HERE / "r32-sip-stills.png")
    print(len(frames))


if __name__ == "__main__":
    main()
