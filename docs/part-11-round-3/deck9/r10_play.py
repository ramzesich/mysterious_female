"""The honeymooners' scene in the running game, real keys (r10-play-<case>.gif and .png): E from forward of them, from aft,
between them; frames compared with the preview's clock; the cover closed with a key.

    python docs/part-11-round-3/deck9/r10_play.py [case ...]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402
OUT = Path(__file__).resolve().parent
S = "window.__ship"
want = sys.argv[1:] or ["fwd", "aft", "between"]
b = pt.Browser(stepped=True, closeups=True)
try:
    for name, m, key in (("fwd", 133.9, "right"), ("aft", 136.9, "left"), ("between", 135.4, "left")):
        if name not in want:
            continue
        b.open("?reset&play&at=gangway&did=housekeeping", start=None)
        b.wait(0.6)
        b.teleport(X(m), floor_y(9))
        b.tap(key, 0.03)
        b.wait(1.0)
        fr, T, closed, over = [walk.snap(b)], [None], False, None
        b.tap("e")
        for i in range(260):
            b.advance(0.1 - 1 / 60, draw=False)
            fr.append(walk.snap(b))
            t = b.eval(f"{S}.world.story.wed?.T ?? null")
            T.append(t)
            if b.eval(f"!!{S}.viewing") and not closed and i > 30:
                cover = len(fr)
                b.advance(0.6, draw=False)
                fr.append(walk.snap(b)); T.append(t)
                b.tap("e")
                closed = True
            if closed and t is None:
                break
        cx, cy = (70, 45)
        box = (110, 50, 370, 180)
        big = [f.crop(box).resize((780, 390), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for f in fr]
        big[0].save(OUT / f"r10-play-{name}.gif", save_all=True, append_images=big[1:], duration=100, loop=0)
        n = len(fr)
        pick = [round(i * (n - 1) / 23) for i in range(24)]
        s = Image.new("RGB", (4 * 480, 6 * 270))
        for k, i in enumerate(pick):
            f = fr[i].copy()
            ImageDraw.Draw(f).text((4, 2), f"{i / 10:.1f} T {round(T[i]) if T[i] is not None else '-'}", fill="red")
            s.paste(f, (k % 4 * 480, k // 4 * 270))
        s.save(OUT / f"r10-play-{name}.png")
        marks = [-1, 250, 950, 1150, 2500, 3400, 4600, 5400, 5700, 7000, 7700, 7900, 8460, 9700, 11250, 12000, 12800, 13200]
        z = Image.new("RGB", (6 * 320, 3 * 296))
        for k, m in enumerate(marks):
            i = 0 if m < 0 else min((j for j in range(n) if T[j] is not None), key=lambda j: abs(T[j] - m))
            z.paste(fr[i].crop((232, 92, 352, 203)).resize((320, 296), Image.NEAREST), (k % 6 * 320, k // 6 * 296))
        z.save(OUT / f"r10-play-{name}-close.png")
        print(name, n / 10, "s", "cover closed", closed, "flag", b.eval(f"{S}.save.flags.includes('photo')"), "book", b.eval(f"{S}.save.books['4']"),
              "mode", b.eval(f"{S}.mode"), "her", b.eval(f"[{S}.player.x, {S}.player.visible]"), "errors", b.eval("window.__errors || []"))
finally:
    b.close()
