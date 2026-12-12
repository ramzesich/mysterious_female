"""Row 73's granny eating a tangerine in the running game, every state shown once: each bite frame with the fruit picture it
has then (whole, bitten once, twice), facing aft and forward; a crop round her hand and face at 8x, with the frame's index
and the fruit's offset from her (px ahead, px up): docs/part-11-round-3/deck9/r73-eat-frames-<dir>.png.

    python docs/part-11-round-3/deck9/r73_eat_frames.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
D9 = floor_y(9)
K = f"{S}.world.movers.find(m => m.def?.id === 'haz_scooter_9')"
Z = 8


def run(b, way):
    x = X(87.0)
    b.eval(f"{S}.spawnAt({{x: {x - way * 45}, y: {D9}, route: 'inside'}})")
    b.wait(0.6)
    b.eval(f"(q => {{ q.people[0].x = {x}; q.dir = {-way}; q.waitUntil = {S}.time.now + 60000; }})({K})")
    b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({x}, {D9 - 60}); }})()")
    b.eval(f"{S}.save.tangerines = 3; {S}.player.setFlipX({'false' if way > 0 else 'true'})")
    b.advance(0.2, draw=False)
    b.tap("f")
    shots, seen, t = [], set(), 0
    while t < 15:
        b.advance(1 / 60, draw=False)
        t += 1 / 60
        st = b.eval(f"(q => {{ const p = q.people[0], i = p.eatImg; return {{ eating: !!p.eating, f: p.sprite.anims.currentFrame?.index, "
                    f"fr: p.sprite.frame.name, x: p.x, y: p.sprite.y, dir: p.dir, img: i && i.visible ? [i.x, i.y, i.texture.key] : null }}; }})({K})")
        if not st["eating"] and seen:
            break
        if not st["eating"] or not st["img"]:
            continue
        key = (st["f"], st["img"][2])
        if key in seen:
            continue
        seen.add(key)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        cx = st["x"]
        box = (int(cx - 22 - v[0]), int(D9 - 62 - v[1]), int(cx + 22 - v[0]), int(D9 - 16 - v[1]))
        c = img.crop(box).resize(((box[2] - box[0]) * Z, (box[3] - box[1]) * Z), Image.NEAREST)
        d = ImageDraw.Draw(c)
        off = (round((st["img"][0] - st["x"]) * st["dir"]), round(st["y"] - st["img"][1]))
        d.rectangle([0, 0, 200, 14], fill=(0, 0, 0))
        d.text((3, 2), f"f{st['f'] - 1} {st['img'][2].replace('tangerine', 't')} {off}", fill=(255, 255, 0))
        shots.append(c)
    return shots


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=scooter9", start=None)
        b.wait(1.0)
        b.eval(f"{S}.reachCheckpoint('cp_9_arrive')")
        for way, name in ((1, "aft"), (-1, "fwd")):
            shots = run(b, way)
            per = 8
            rows = -(-len(shots) // per)
            w, h = shots[0].size
            sheet = Image.new("RGB", (per * (w + 6), rows * (h + 6)), (255, 255, 255))
            for i, s in enumerate(shots):
                sheet.paste(s, ((i % per) * (w + 6), (i // per) * (h + 6)))
            sheet.save(OUT / f"r73-eat-frames-{name}.png")
            print(name, len(shots))
            b.wait(2.0)
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
