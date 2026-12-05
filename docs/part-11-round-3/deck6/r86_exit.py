"""Row 86: his way out of his corridor door in the running game, every 0.1 s from 4.8 s after she has left his cabin until
he is on his round, the corridor round his door, from the renderer's snapshot. -> r86-exit.png (3x), r86-exit.gif (3x)"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402
OUT = Path(__file__).resolve().parent
S = "window.__ship"
M = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_sleeper_6')"


def main():
    b = pt.Browser(stepped=True)
    frames = []
    try:
        b.open("?reset&play", start=None); wait(1.0)
        d = b.eval(f"(m => m.def)({M})")
        b.eval(f"{S}.spawnAt({{x: {d['roomX0'] + 22}, y: {D6}, route: '{d['room']}'}})"); b.advance(0.5, draw=False)
        b.eval(f"{S}.player.setFlipX(true)")
        b.key("e", True); b.advance(0.05, draw=False); b.key("e", False)
        for _ in range(300):
            if b.eval(f"(m => m.state)({M})") == "sleep": break
            b.advance(0.05, draw=False)
        b.eval(f"{S}.spawnAt({{x: {d['door'] - 150}, y: {D6}, route: 'inside'}})")
        b.advance(4.8, draw=False)
        b.eval(f"(() => {{ const s = {S}; s.cameras.main.stopFollow(); s.cameras.main.centerOn({d['door'] - 40}, {D6 - 60}); }})()")
        for i in range(36):
            b.advance(0.1, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            frames.append(img.crop((int(d['door'] - 120 - v[0]), int(D6 - 90 - v[1]), int(d['door'] + 40 - v[0]), int(D6 + 6 - v[1]))))
        print("errors:", b.eval("window.__errors || []"), b.eval(f"(m => m.state)({M})"))
    finally:
        b.close()
    big = [f.resize((f.width * 3, f.height * 3), Image.NEAREST) for f in frames]
    big[0].save(OUT / "r86-exit.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
    keep = frames[1:25:2]
    w, h = frames[0].size
    sheet = Image.new("RGB", (4 * (w + 4), 3 * (h + 4)), (255, 255, 255))
    for k, f in enumerate(keep):
        sheet.paste(f, ((k % 4) * (w + 4), (k // 4) * (h + 4)))
    sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(OUT / "r86-exit.png")


if __name__ == "__main__":
    main()
