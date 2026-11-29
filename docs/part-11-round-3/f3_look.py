"""F3 (the user's play, 2026-11-29: "Remove the wash from her and make her an obstacle too"; of the other paper round's
steward, "Both of them"): deck 5's two paper stewards in the running game, in their colours, and what running into
one gives. Run from the repo's root:

    python docs/part-11-round-3/f3_look.py

Into docs/part-11-round-3/f3/: both.png (each at their round, the game's pixels three times), into-her.gif,
over-her.gif (50 ms a frame)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D5  # noqa: E402

OUT = Path(__file__).resolve().parent / "f3"
OUT.mkdir(exist_ok=True)
S = "window.__ship"
W, H, K = 260, 124, 3


def mover(mid):
    return f"{S}.world.movers.find(m => m.def?.id === '{mid}')"


def crop(b, cx):
    img = walk.snap(b)
    cam = walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
    x = max(0, min(480 - W, int(round(cx - cam[0])) - W // 2))
    y = int(round(D5 - cam[1])) - H + 16
    return img.crop((x, y, x + W, y + H)).resize((W * K, H * K), Image.NEAREST)


def clip(b, name, M, dx, keys, hop_at=None, secs=3.2):
    b.eval(f"(m => {{ m.x = (m.def.x0 + m.def.x1) / 2; m.dir = -1; m.next = 99; m.until = 0; for (const q of m.papers) q.img.setVisible(false); m.papers.length = 0; }})({M})")
    x = b.eval(f"{M}.x")
    b.teleport(x + dx, D5)
    b.wait(1.2)
    b.eval(f"{S}.lastMishap = null")
    frames, t, hopped = [], 0.0, False
    for k in keys:
        b.key(k, True)
    while t < secs:
        if hop_at is not None and not hopped and b.eval(f"{M}.x - {S}.player.x") <= hop_at:
            b.key("space", True)
            hopped = True
        frames.append(crop(b, x - 30))
        b.wait(0.05)
        t += 0.05
        if b.eval(f"!!{S}.lastMishap"):
            for k in keys:
                b.key(k, False)
    for k in list(keys) + ["space"]:
        b.key(k, False)
    frames[0].save(OUT / f"{name}.gif", save_all=True, append_images=frames[1:], duration=50, loop=0, disposal=2)
    print(name, b.eval(f"{S}.lastMishap?.id ?? null"), len(frames))
    b.wait(2.5)


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?play&at=deck5", start=None)
        b.wait(1.0)
        shots = []
        for mid in ("haz_papers_5b", "haz_papers_5"):
            M = mover(mid)
            x = b.eval(f"({M}.def.x0 + {M}.def.x1) / 2")
            b.eval(f"(m => {{ m.x = {x}; m.next = 99; }})({M})")
            b.teleport(x - 70, D5)
            b.wait(1.5)
            print(mid, b.eval(f"[{M}.p.inWay, {M}.p.washK ?? 0, {M}.x]"))
            shots.append(crop(b, b.eval(f"{M}.x") - 30))
        s = Image.new("RGB", (shots[0].width * 2 + 12, shots[0].height), (20, 20, 28))
        s.paste(shots[0], (0, 0))
        s.paste(shots[1], (shots[0].width + 12, 0))
        s.save(OUT / "both.png")
        clip(b, "into-her", mover("haz_papers_5b"), -120, ["right"])
        clip(b, "over-her", mover("haz_papers_5b"), -120, ["right"], hop_at=58, secs=1.8)
        print(b.errors[-3:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
