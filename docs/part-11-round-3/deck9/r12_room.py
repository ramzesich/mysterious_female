"""The cleaned cabin's counter with her clock on it and its picture (the user, 2026-12-13): the choices laid into the game's own
view of the room (r12-counters.png UW, UX, UY; r12-pictures.png UZ, VA, VB)."""
import json
import sys
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
OUT, RAW = Path(__file__).resolve().parent, ROOT / "assets/source/ship/redeco/cleanup-counter"
JOBS = {"counter-uw": "b4824495-75a5-4f38-8192-f1f970596804", "counter-ux": "7fb93018-e938-4eea-8bf3-95dc994b3dd0",
        "counter-uy": "7db53530-2168-4e80-b938-efe9660afc9f", "picture-uz": "26732703-920e-4d50-b100-74daa5139687",
        "picture-va": "9b5af5f0-159a-4da2-b8b3-0775fdd26c14", "picture-vb": "79fbcad0-84ab-4b14-a28f-7667a36c71ac",
        "picture-vc": "b9c58077-050d-4df8-94cc-68120696bfd8", "picture-vd": "9d6c5c51-fe14-4bf2-979f-a18ba8e78f5e",
        "picture-ve": "59969837-790d-4fbf-a76a-9b2969a76ffb"}
for n, j in JOBS.items():
    if not (RAW / f"{n}.png").exists():
        q = urllib.request.Request(f"https://api.pixellab.ai/mcp/images/{j}/download", headers={"User-Agent": "Mozilla/5.0"})
        (RAW / f"{n}.png").write_bytes(urllib.request.urlopen(q).read())


def view():
    import playtest as pt
    import walk
    S = "window.__ship"
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=gangway&did=photo", start=None)
        b.wait(0.6)
        b.eval(f"{S}.world.movers.find(m => m.def?.id === 'haz_vacuum_9').update = () => {{}}")
        b.teleport(7189, pt.floor_y(9), "cleanup")
        b.wait(0.5)
        b.key("right", True); b.wait(0.45); b.key("right", False); b.wait(0.8)
        b.eval(f"{S}.world.things.filter(t => t.id === 'keep_bookmark').forEach(t => t.items.forEach(i => i.setAlpha(0)))")
        b.wait(0.2)
        im = walk.snap(b).convert("RGBA")
        vx, vy = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
        # (The player stands in the corridor's place: the room's picture from world 7130, its floor row 128 on 848.)
        return im, round(7130 - vx), round(848 - 128 - vy)
    finally:
        b.close()


if __name__ == "__main__":
    shot, rx, ry = view()
    shot.save(OUT / "r12-view.png")
    print("room at", rx, ry)
    t = json.loads((ROOT / "assets/sprites/things.json").read_text(encoding="utf8"))["frames"]["bookmark-book"]["frame"]
    clock = Image.open(ROOT / "assets/sprites/things.png").convert("RGBA").crop((t["x"], t["y"], t["x"] + t["w"], t["y"] + t["h"]))
    old = Image.open(RAW / "in-left.png").convert("RGB")

    def top(p):
        """The counter's top row and middle, by what differs from the wall."""
        pts = [(x, y) for y in range(p.height - 8) for x in range(44) if sum(abs(a - b) for a, b in zip(p.getpixel((x, y))[:3], old.getpixel((x, y)))) > 90]
        y0 = min(y for _, y in pts if sum(1 for _, q in pts if q == y) > 15)
        xs = [x for x, y in pts if y == y0 + 1]
        return y0, min(xs), max(xs), pts

    def look(label, left=None, pic=None, box=None):
        im = shot.copy()
        if left:
            p = Image.open(RAW / f"{left}.png").convert("RGBA")
            y0, a, b, pts = top(p)
            print(left, "top", 48 + y0, "from", a, "to", b, "height", 128 - 48 - y0)
            # (Cut out by what differs from the bare wall in its box, set down on the floor as the bed is, washed as the room's
            # furniture; the dock and its halo out of the wall and the skirting, but the dock itself under UX.)
            bare = shot.crop((rx, ry + 48, rx + 44, ry + 136))
            keep = bare.crop((22, 72, 39, 80))
            for y in range(64, 80):
                for x in range(16, 44):
                    bare.putpixel((x, y), bare.getpixel((2 + x % 6, y)))
            dock = left == "counter-ux"
            if dock:
                bare.paste(keep, (12, 72))
            im.paste(bare, (rx, ry + 48))
            box_ = (a - 3, y0 - 5, b + 4, 80)
            cut = Image.new("RGBA", (44, 88))
            for y in range(box_[1], box_[3]):
                for x in range(max(0, box_[0]), box_[2]):
                    c = p.getpixel((x, y))[:3]
                    if dock and y > 66 and 21 < x < 38 and not (c[0] > 150 and c[2] < 90):
                        continue
                    if sum(abs(i - j) for i, j in zip(c, old.getpixel((x, y)))) > (90 if dock or y > 73 else 22):
                        if y > 73 and c[2] > 120:
                            continue
                        cut.putpixel((x, y), tuple(round(i * 0.7 + w * 0.3) for i, w in zip(c, (233, 222, 200))) + (255,))
            down = 79 - cut.getbbox()[3]
            im.alpha_composite(cut, (rx, ry + 48 + down))
            if dock:
                pass
            y1 = cut.getbbox()[1] + down
            im.alpha_composite(clock, (rx + (a + b) // 2 - 5, ry + 48 + y1 - clock.height))
        if pic:
            p = Image.open(RAW / f"{pic}.png").convert("RGBA")
            im.paste(p.crop((14, 18, 50, 44)), (rx + 120, ry + 34))
        im = im.crop(box).convert("RGB")
        k = 4
        im = im.resize((im.width * k, im.height * k), Image.NEAREST)
        ImageDraw.Draw(im).text((8, 4), label, fill="red", font_size=30)
        return im
    for name, rows, box in (("r12-counters", [("UW", "counter-uw", None), ("UX", "counter-ux", None), ("UY", "counter-uy", None)], (rx, ry + 30, rx + 150, ry + 140)),
                            ("r12-pictures", [("UZ", None, "picture-uz"), ("VA", None, "picture-va"), ("VB", None, "picture-vb")], (rx + 72, ry + 20, rx + 222, ry + 130)),
                            ("r12-dali", [("VC", "counter-uy", "picture-vc"), ("VD", "counter-uy", "picture-vd"), ("VE", "counter-uy", "picture-ve")], (rx, ry + 20, rx + 170, ry + 140))):
        ims = [look(l, a, p, box) for l, a, p in rows]
        s = Image.new("RGB", (sum(i.width for i in ims) + 20, ims[0].height), "white")
        x = 0
        for i in ims:
            s.paste(i, (x, 0)); x += i.width + 10
        s.save(OUT / f"{name}.png")
    z = Image.new("RGB", (3 * 40 * 12, 30 * 12), "white")
    for i, n in enumerate(("picture-vc", "picture-vd", "picture-ve")):
        z.paste(Image.open(RAW / f"{n}.png").convert("RGB").crop((13, 17, 52, 46)).resize((39 * 12, 29 * 12), Image.NEAREST), (i * 480, 0))
    z.save(OUT / "r12-dali-close.png")
