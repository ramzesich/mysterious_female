import sys, json
from pathlib import Path
R = Path(r"C:\Users\ramze\Development\mysterious_female-fill-ship")
sys.path.insert(0, str(R / "tools"))
from PIL import Image
import build_people as bp
atlas = Image.open(R / "assets/ship/ship.png").convert("RGBA")
d = json.loads((R / "assets/ship/ship.json").read_text(encoding="utf8"))
fr = d["frames"]
def piece(n):
    f = fr[n]["frame"] if isinstance(fr, dict) else next(x for x in fr if x["filename"] == n)["frame"]
    return atlas.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))
for n in ("office-chair-side", "office-chair-arm", "cafe-desk-under"):
    print(n, piece(n).size)
RAISE = 2      # (his hands this many px higher, onto the keyboard: the user, "His hands are inside his table")


def raised(cell, ox=6, oy=24):
    """His forearm turned up about the elbow (canvas x 33), the hands RAISE px higher from x 38 on, its underside
    outlined where it leaves his lap. In canvas px: the cell's (x + ox, y + oy)."""
    src = cell.copy()
    out = cell.copy()
    sp, op = src.load(), out.load()
    moved = {}
    for x in range(34, 45):
        k = min(RAISE, x - 33)
        for y in range(29, 35):
            c = sp[x + ox, y + oy]
            if c[3]:
                moved[(x, y - k)] = c
                op[x + ox, y + oy] = (0, 0, 0, 0)
    for (x, y), c in moved.items():
        op[x + ox, y + oy] = c
    dark = (0x2e, 0x22, 0x2f, 255)
    for x in range(34, 45):
        ys = [y for (mx, y) in moved if mx == x]
        if ys:
            low = max(ys)
            if sum(op[x + ox, low + oy][:3]) > 200 and not op[x + ox, low + 1 + oy][3]:
                op[x + ox, low + 1 + oy] = dark
    return out


def man(name, raise_hands=True):
    img = bp.shrunk(bp.palettize(Image.open(R / f"assets/source/people/technician-raw/seated/{name}.png").convert("RGBA")), 0.8)
    cell = bp.cell_of(img, bp.lowest_row(img), False)
    return raised(cell) if raise_hands else cell
# A 64 x 64 canvas, the floor on row 60, the chair's middle at x 26 (the game's 3702 -> 26).
def compose(chair="office-chair-side", arm="office-chair-arm", bg=(0, 0, 0, 0), fig="s1"):
    W, FL, CX = 64, 60, 26
    c = Image.new("RGBA", (W, W), bg)
    ch, a, m = piece(chair), piece(arm), man(fig)
    c.alpha_composite(ch, (CX - ch.width // 2, FL - ch.height))
    # The figure: middle at chair + 8, feet 4 px over the floor (origin 0.5, 1 on an 80 cell).
    c.alpha_composite(m, (CX + 8 - 40, FL - 4 - 80 + 0)) if False else None
    big = Image.new("RGBA", (W + 80, W + 80), (0, 0, 0, 0)); big.alpha_composite(c, (40, 80))
    big.alpha_composite(m, (40 + CX + 8 - 40, 80 + FL - 4 - 80))
    big.alpha_composite(a, (40 + CX + 2 - a.width // 2, 80 + FL - 19 - a.height))
    return big.crop((40, 80, 40 + W, 80 + W))
if __name__ == "__main__":
    HERE = Path(__file__).resolve().parent / "clips"
    out = compose(bg=(0, 255, 0, 255))
    out.save(Path(r"C:\Users\ramze\AppData\Local\Temp") / "r83_start_green.png")
    print(out.getbbox())
