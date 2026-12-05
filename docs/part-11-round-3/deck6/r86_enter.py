"""Row 86: his way into his cabin in the running game, frame by frame (every 0.1 s from E at the clock to asleep), the
cabin's view, from the renderer's snapshot. -> r86-enter.png (2x), r86-enter.gif (2x)"""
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
        for i in range(80):
            b.advance(0.1, draw=False)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            frames.append(img.crop((int(d['roomX0'] - v[0]), int(D6 - 128 - v[1]), int(d['roomX0'] + 240 - v[0]), int(D6 + 8 - v[1]))))
            st = b.eval(f"(m => m.state)({M})")
            if st == "sleep" and i > 5:
                frames += [frames[-1]] * 5
                break
        print("errors:", b.eval("window.__errors || []"), len(frames))
    finally:
        b.close()
    big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in frames]
    big[0].save(OUT / "r86-enter.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
    keep = frames[::max(1, len(frames) // 12)][:12]
    w, h = frames[0].size
    sheet = Image.new("RGB", (4 * (w + 4), 3 * (h + 4)), (255, 255, 255))
    for k, f in enumerate(keep):
        sheet.paste(f, ((k % 4) * (w + 4), (k // 4) * (h + 4)))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(OUT / "r86-enter.png")


if __name__ == "__main__":
    main()
