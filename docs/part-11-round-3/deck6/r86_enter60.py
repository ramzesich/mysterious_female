"""Row 86: the moment he comes into his cabin at the game's own 60 frames a second, every frame from 3 before he leaves
the corridor to 20 after, the cabin's door round him, from the renderer's snapshot. -> r86-enter60.png (3x)"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402
OUT = Path(__file__).resolve().parent
S = "window.__ship"
M = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_sleeper_6')"


def main():
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?reset&play", start=None); wait(1.0)
        d = b.eval(f"(m => m.def)({M})")
        b.eval(f"{S}.spawnAt({{x: {d['roomX0'] + 22}, y: {D6}, route: '{d['room']}'}})"); b.advance(0.5, draw=False)
        b.key("e", True); b.advance(0.05, draw=False); b.key("e", False)
        # (Close to his door, then frame by frame.)
        for _ in range(600):
            st = b.eval(f"(m => [m.state, m.b])({M})")
            if st[0] == "enter" or (st[0] == "home" and abs(st[1] - d["door"]) < 6):
                break
            b.advance(1 / 60, draw=False)
        for i in range(24):
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            st = b.eval(f"(m => m.state + ' ' + Math.round(m.b - m.def.roomX0))({M})")
            shots.append((img.crop((int(d['roomX0'] + 140 - v[0]), int(D6 - 90 - v[1]), int(d['roomX0'] + 240 - v[0]), int(D6 + 4 - v[1]))), st))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    w, h = shots[0][0].size
    sheet = Image.new("RGB", (8 * (w * 3 + 4), 3 * (h * 3 + 14)), (255, 255, 255))
    dd = ImageDraw.Draw(sheet)
    for k, (im, st) in enumerate(shots):
        x, y = (k % 8) * (w * 3 + 4), (k // 8) * (h * 3 + 14)
        sheet.paste(im.resize((w * 3, h * 3), Image.NEAREST), (x, y))
        dd.text((x + 2, y + h * 3 + 1), f"{k}: {st}", fill=(0, 0, 0))
    sheet.save(OUT / "r86-enter60.png")


if __name__ == "__main__":
    main()
