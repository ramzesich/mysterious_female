"""The sauna's benches as the game shows them, bare and with the massage's guest sat on one: bench-now.png (and the bare place, bench-base.png, for the new ones)"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
OUT = Path(__file__).resolve().parent
S, X, F = "window.__ship", pt.exact_x, pt.floor_y(11)
W = f"{S}.world"


def view(b):
    b.eval(f"(() => {{ const c = {S}.cameras.main; c.stopFollow(); c.centerOn({X(50.3)}, {F - 52}); {S}.player.setAlpha(0); }})()"); b.advance(0.05, draw=False)
    return walk.snap(b).convert("RGB")


def sit(b):
    """E at the guest's table: he goes behind it, she goes to the sauna and sits."""
    M, G = f"{W}.people.byId.amb_masseur", f"{W}.people.byId.amb_massage_guest"
    b.teleport(X(45.45), F); n = 0
    while not b.eval(f"{M}.behind") and n < 60: b.wait(0.5); n += 1
    b.wait(0.5); b.tap("e"); n = 0
    while b.eval(f"{G}.sprite.anims.currentAnim?.key") != "people-massage_guest-sit" and n < 200: b.wait(0.1); n += 1
    b.wait(1.6)
    return b.eval(f"[{G}.x, {G}.sprite.x, {G}.sprite.y, {G}.sprite.depth, {G}.sprite.frame.name, {G}.sprite.anims.currentFrame?.index, {G}.sprite.anims.isPlaying]")


if __name__ == "__main__":
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=all", start=None); b.wait(1)
        b.teleport(X(50.0), F); b.wait(0.6)
        print(b.eval(f"{S}.worldLayer.list.filter(o => /^sauna-bench/.test(o.frame?.name ?? '')).map(o => [o.frame.name, o.x, o.y, o.depth])"))
        a = view(b); v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        b.eval(f"{S}.worldLayer.list.forEach(o => {{ if (/^sauna-bench/.test(o.frame?.name ?? '')) o.setVisible(false); }})"); view(b).save(OUT / "bench-base.png")
        b.eval(f"{S}.worldLayer.list.forEach(o => {{ if (/^sauna-bench/.test(o.frame?.name ?? '')) o.setVisible(true); }})")
        print("sat", sit(b)); c = view(b); print(v, b.eval("window.__errors || []"))
        o = Image.new("RGB", (1320, 964)); fy = round(F - v[1])
        for k, p in enumerate((a, c)): o.paste(p.crop((130, fy - 84, 350, fy - 4 + 0)).resize((1320, 480), 0), (0, k * 484))
        o.save(OUT / "bench-now.png"); c.save(OUT / "bench-sat.png")
    finally:
        b.close()
