"""The printer desk and the fern spaced evenly (2026-12-03, the user: "Try 6, and move both the printer table and the
plant to the left, with equal spacing between the four of them (the PC table, the printer table, the plant, the
checkpoint)"): the aft PC desk ends at x 3862, the crew door begins at 3962.5; the printer desk (30 px) and the fern
(26 px) between with gaps of 15, 15 and 14.5 px: the desk at 71.083 m, the fern at 71.979 m. Try 6 on the desk, on the
palette and washed 20%. The second row: the cafe's office chair where the technician's (83) would stand at the printer,
26 px forward of the desk's middle, as the girl's stands to hers. Then "Ok, move the printer table and the plant a bit to
the right": both 9 px aft, so that his chair stands clear of the PC desk (the desk at 71.271 m, gaps 24 px to the PC
desk; the fern at 72.0625 m, 10 and 10.5 px to the desk and the door). 3x, into layout.png."""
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
DESK_M, FERN_M = 73 + (3901 - 3984) / 48, 73 + (3939 - 3984) / 48
TRIES = [6]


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
        rows.append((f"try {i}: desk {DESK_M:.3f} m, fern {FERN_M} m (gaps 24, 10, 10.5 px)", img))
        chair = A.muted(palettize(Image.open(HERE.parent / "office-chair-side" / "frame_0.png").convert("RGBA")), A.MUTE_W20)
        chair = chair.crop(chair.getbbox())
        img2 = img.copy()
        img2.alpha_composite(chair, (round(exact_x(DESK_M) - 26 - chair.width / 2 - v[0]), round(D6 - chair.height - v[1])))
        rows.append(("with the technician's chair at the printer (83): 26 px forward of the desk's middle", img2))
    sx, fy = exact_x(DESK_M) - v[0], D6 - v[1]
    box = (int(sx - 190), int(fy - 90), int(sx + 110), int(fy + 6))
    Z, cw, ch = 3, box[2] - box[0], box[3] - box[1]
    out = Image.new("RGB", (cw * Z, len(rows) * (ch * Z + 16)), (255, 255, 255))
    d = ImageDraw.Draw(out)
    for k, (label, img) in enumerate(rows):
        out.paste(img.crop(box).convert("RGB").resize((cw * Z, ch * Z), Image.NEAREST), (0, k * (ch * Z + 16) + 14))
        d.text((4, k * (ch * Z + 16) + 1), label, fill=(0, 0, 0))
    out.save(HERE / "layout.png")


if __name__ == "__main__":
    main()
