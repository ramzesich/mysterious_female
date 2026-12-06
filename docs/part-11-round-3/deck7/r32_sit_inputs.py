"""Row 32's sitters, the inputs (2026-12-06): each one inpainted into the approved club chair (try B) at the game's
size, so the chair's pixels outside the mask come back exactly and the figure is drawn at the chair's scale. For each
seat: a 64 x 64 source (the chair on its bottom row, centred), the mask (inside the arms, from over the back down to
the floor), and a context 192 x 144 of Magnum's with the new furniture and her standing 1.6 m off, for scale.
Into assets/source/people/magnums-raw/inputs/.

    python docs/part-11-round-3/deck7/r32_sit_inputs.py"""
from PIL import Image

import r32_rough as r
import r32_tries as t
import r32_lamp as lp

OUT = r.ROOT / "assets/source/people/magnums-raw/inputs"
S = 64
SEATS = {"gentleman": (121.2, 0), "wife": (125.6, 0), "husband": (125.6, 1)}   # (table, 0 the forward chair, 1 the aft)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    chair = t.trim(Image.open(t.T / "chair-b.png").convert("RGBA"))
    table = t.trim(Image.open(t.T / "table-b.png").convert("RGBA"))
    lamp = Image.open(r.ROOT / "assets/source/ship/magnums-group/old-deco-lamp.png").convert("RGBA")
    f = t.bare()
    for m in (121.2, 125.6):
        t.group(f, m, chair, table, (None, None))
        f.alpha_composite(lamp, (r.x(m) - lamp.width // 2, r.FLOOR - table.height + lp.MID - lamp.height + 1))
    off = (table.width + chair.width) // 2 - 5
    for name, (m, side) in SEATS.items():
        im = chair if side == 0 else chair.transpose(Image.FLIP_LEFT_RIGHT)
        src = Image.new("RGBA", (S, S))
        src.alpha_composite(im, ((S - im.width) // 2, S - im.height))
        src.save(OUT / f"{name}-source.png")
        mask = Image.new("RGB", (S, S), (0, 0, 0))
        mask.paste((255, 255, 255), (18, 4, 46, 64))
        mask.save(OUT / f"{name}-mask.png")
        cx = r.x(m) + (off if side else -off)
        g = f.copy()
        her_x = cx + (77 if side == 0 else -77)
        g.alpha_composite(t.HER, (her_x - 42, r.FLOOR - 84 + 1))
        x0 = cx - 96
        ctx = g.crop((x0, 0, x0 + 192, 144))
        ctx.save(OUT / f"{name}-context.png")
        print(name, "box", (96 - S // 2, r.FLOOR - S, S, S))


if __name__ == "__main__":
    main()
