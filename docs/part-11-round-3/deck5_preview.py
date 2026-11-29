"""Deck 5's preview (part 11's third round, the method's step 5): the walk's strip with every planned thing stood in its
place, nothing of it built. Run from the repo's root:  python docs/part-11-round-3/deck5_preview.py
Pictures into docs/part-11-round-3/ (the strip, and the three other choices as short strips)."""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import exact_x, floor_y  # noqa: E402

HERE = Path(__file__).resolve().parent
TRIES, PEOPLE = ROOT / "assets/source/things/tries/deck5", ROOT / "assets/source/people/tries-deck5"
TMP = Path(tempfile.mkdtemp(prefix="deck5-preview-"))
S = "window.__ship"
D5 = floor_y(5)


def cut(path, name, flip=False, scale=None, cell=None):
    """A picture trimmed to what is drawn (its feet on its bottom row), turned to face forward if asked."""
    im = Image.open(path).convert("RGBA")
    if cell is not None:
        im = im.crop(((cell % 24) * 80, (cell // 24) * 80, (cell % 24) * 80 + 80, (cell // 24) * 80 + 80))
    im = im.crop(im.getbbox())
    if scale:
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.NEAREST)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    out = TMP / f"{name}.png"
    im.save(out)
    return out


sheet = json.loads((ROOT / "assets/sprites/people.json").read_text())["people"]
atlas = json.loads((ROOT / "assets/ship/ship.json").read_text())["frames"]
f = atlas["wine-barrel-w20"]["frame"]
Image.open(ROOT / "assets/ship/ship.png").crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"])).save(TMP / "barrel.png")
PIC = {
    "bag-a": cut(TRIES / "bag-a.png", "bag-a"), "bag-b": cut(TRIES / "bag-b.png", "bag-b"),
    "wine": cut(TRIES / "wine-a.png", "wine"), "car": cut(TRIES / "car-a.png", "car"),
    "waiter": cut(TRIES / "cucina-waiter-a.png", "waiter"), "barrel": TMP / "barrel.png",
    "her6": cut(ROOT / "assets/sprites/people.png", "her6", cell=sheet["atriumwoman"]["stand"]),
    "him6": cut(ROOT / "assets/sprites/people.png", "him6", flip=True, cell=sheet["railman"]["stand"]),
    "boy": cut(PEOPLE / "rc_boy-east.png", "boy", scale=0.72),
}
for k in "abc":
    PIC[f"line-{k}"] = cut(PEOPLE / f"line_{k}-east.png", f"line-{k}", flip=True)       # (toward the desk, forward)
    PIC[f"line-{k}-back"] = cut(PEOPLE / f"line_{k}-north.png", f"line-{k}-back")


def clear(b):
    b.eval("(window.__previews || []).forEach(o => o.destroy()); window.__previews = [];")


def by_rule(b):
    """What the game will draw by rule, as it draws its like today: the trunk's lamp lit, the flash's glow as its
    tell, the wet strip as the pool deck's puddle."""
    b.eval(f"""(() => {{ const s = {S}, D = s.DEPTH, keep = o => {{ s.world.add([o]); (window.__previews ??= []).push(o); return o; }};
        const c = s.checkpoints.find(c => c.lamp);
        keep(s.add.image({exact_x(125.2)}, {D5} - 92, s.textures.exists('lamp-on') ? 'lamp-on' : c.lamp.texture.key).setOrigin(c.lamp.originX, c.lamp.originY).setDepth(c.lamp.depth));
        const g = keep(s.add.graphics().setDepth(D.props + 0.05));
        g.fillStyle(0xfff1c9, 0.25).fillRect({exact_x(88.4)}, {D5} - 120, {exact_x(90.2) - exact_x(88.4)}, 120);
        const x0 = {exact_x(103.7)}, x1 = {exact_x(105.3)}, y = {D5};
        for (let x = x0 + 2; x < x1 - 2; x++) {{
            const u = (x - (x0 + x1) / 2) / ((x1 - x0) / 2), h = Math.round(2.6 * Math.sqrt(1 - u * u) + 0.3 * Math.sin(x * 0.7));
            g.fillStyle(0x4d9be6, 1).fillRect(x, y + 2 - h, 1, 2 * h);
            g.fillStyle(0x8fd3ff, 1).fillRect(x, y + 3 - h, 1, Math.max(1, 2 * h - 2));
            g.fillStyle(0x4d65b4, 1).fillRect(x, y + 1 + h, 1, 1);
        }}
        g.fillStyle(0xffffff, 1).fillRect(x0 + 14, y + 1, 6, 1).fillRect(x0 + 40, y + 2, 9, 1).fillRect(x0 + 58, y + 1, 4, 1);
    }})()""")


def barrel(b, shown):
    b.eval(f"{S}.world.scene.children.list.concat({S}.worldLayer.list).filter(o => o.frame && /^wine-barrel/.test(String(o.frame.name)) && Math.abs(o.x - {exact_x(157.65)}) < 30)"
           f".forEach(o => o.setVisible({str(shown).lower()}))")


def stand(b, items):
    for name, m in items:
        walk.add_picture(b, PIC[name], 5, m, key=f"preview:{name}:{m}")


MAIN = [("bag-a", 84.6), ("her6", 94.0), ("him6", 96.6), ("line-a", 116.2), ("line-b", 119.1), ("line-c", 122.0),
        ("boy", 129.3), ("car", 131.0), ("wine", 148.2), ("barrel", 153.7), ("waiter", 157.35)]

b = pt.Browser(stepped=True)
try:
    b.open("?reset&play", start=None)
    b.wait(1.0)
    b.eval(f"{S}.player.setAlpha(0)")
    walk.OUT.mkdir(parents=True, exist_ok=True)

    def shoot(name, m0, m1, label):
        raw = walk.panorama(b, 5, m0, m1)
        walk.rows_of(raw, m0, label=label).save(HERE / f"{name}.png")
        raw.save(walk.OUT / f"{name}-strip.png")
        print(HERE / f"{name}.png")

    barrel(b, False)
    by_rule(b)
    stand(b, MAIN)
    shoot("deck5-preview", 80, 164, "deck 5, 80 to 164 m, with the nine planned things (a mock-up: nothing is built)")
    # The other choices, each as a short strip.
    clear(b)
    by_rule(b)
    stand(b, [("bag-b", 87.1)])
    shoot("deck5-choice-bag", 82, 92, "the bag's other place and look: the tan holdall between the pastry case and the photographer")
    clear(b)
    stand(b, [("line-a-back", 116.4), ("line-b-back", 118.4), ("line-c", 120.2)])
    shoot("deck5-choice-line", 112, 124, "the line's other way: one at each poster, their backs to us, the third looking on")
    clear(b)
    stand(b, [("waiter", 157.35)])
    shoot("deck5-choice-barrel", 151, 163, "La Cucina with the barrel gone")
    if b.errors:
        print("errors:", b.errors[-3:])
finally:
    b.close()
