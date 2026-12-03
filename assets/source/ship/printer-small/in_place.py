"""The small printer's tries in the Internet Cafe (2026-12-03): the game's own picture of the place (renderer snapshot,
the old printer hidden), the bare desk at 71.65 m with each try on its top, put on the palette and washed 20% as the
cafe's props are (`palettize`, `muted` of the art build), the fern at 72.25 m. 3x, into in-place.png."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import build_ship_art as A  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from palettize import palettize  # noqa: E402
from playtest import D6, exact_x, wait  # noqa: E402

S = "window.__ship"
DESK_M, FERN_M = 71.65, 72.25
TRIES = [3, 4, 5, 6]


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {exact_x(76.5)}, y: {D6}, route: 'inside'}}); {S}.scareContact = () => false")
        wait(1.5)
        b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setVelocityX(0); {S}.player.setFlipX(true)")
        found = b.eval(f"""(() => {{ const l = {S}.worldLayer.list.concat({S}.children.list);
            const pr = l.filter(o => o.frame && /^printer/.test(o.frame.name) && Math.abs(o.x - {exact_x(71.6)}) < 30);
            const fe = l.filter(o => o.frame && /^fern/.test(o.frame.name) && Math.abs(o.x - {exact_x(72.2)}) < 30);
            const dk = l.filter(o => o.frame && /^cafe-desk/.test(o.frame.name) && Math.abs(o.x - {exact_x(70.15)}) < 30);
            pr.forEach(o => o.setVisible(false)); fe.forEach(o => o.x = {exact_x(FERN_M)});
            return dk.map(o => [o.frame.name, o.x, o.y, o.originX, o.originY, o.width, o.height]); }})()""")
        print("desk", found)
        b.eval(f"{S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({exact_x(69.5)}, {D6 - 60})")
        wait(0.3)
        b.advance(1 / 60, draw=True)
        b.advance(1 / 60, draw=True)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        shot = walk.snap(b).convert("RGBA")
    finally:
        b.close()
    name, dx, dy, ox, oy, w, h = found[0]
    desk = Image.open(HERE.parent / "cafe-desk-bare" / "frame_0.png").convert("RGBA").crop((9, 3, 39, 48))   # (the desk's frame as built: 30 x 45)
    left = round(exact_x(DESK_M) - ox * w - v[0])
    top = round(dy - oy * h - v[1])
    rows = []
    for i in TRIES:
        t = Image.open(HERE / "tries" / f"try{i}.png").convert("RGBA")
        t = t.crop(t.getbbox())
        piece = desk.copy()
        piece.alpha_composite(t, (15 - t.width // 2, 17 - t.height))
        piece = A.muted(palettize(piece), A.MUTE_W20)
        img = shot.copy()
        img.alpha_composite(piece, (left, top))
        rows.append((f"try {i}", img))
    sx, fy = exact_x(DESK_M) - v[0], D6 - v[1]
    box = (int(sx - 230), int(fy - 90), int(sx + 80), int(fy + 6))
    Z, cw, ch = 3, box[2] - box[0], box[3] - box[1]
    out = Image.new("RGB", (cw * Z, len(rows) * (ch * Z + 16)), (255, 255, 255))
    d = ImageDraw.Draw(out)
    for k, (label, img) in enumerate(rows):
        out.paste(img.crop(box).convert("RGB").resize((cw * Z, ch * Z), Image.NEAREST), (0, k * (ch * Z + 16) + 14))
        d.text((4, k * (ch * Z + 16) + 1), label, fill=(0, 0, 0))
    out.save(HERE / "in-place.png")


if __name__ == "__main__":
    main()
