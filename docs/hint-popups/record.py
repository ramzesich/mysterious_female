"""The blocking hints in the game (2026-12-06): near-catch 1 played from her first step at it to "D to dash" on its
plate (the user: "make sure, it doesn't show too early"), Esc, then aft to the bowl's tangerines: her first, its flight
to the HUD's count, "F to throw" on its plate. The canvas exactly every 0.1 s of game time (the renderer's snapshot),
into a GIF at that pace and a sheet; the moments in the log. Into docs/hint-popups/."""
import base64
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
STEP = 0.1


def snap(b):
    b.eval("window.__snap = null; window.__game.renderer.snapshot(img => { window.__snap = img.src; })")
    b.advance(1 / 60, draw=True)
    return Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",")[1]))).convert("RGB")


def main():
    b = pt.Browser(stepped=True)
    b.open("?play&at=pass5")
    b.eval("window.__skipHints = false")
    js = lambda t: b.eval(f"(() => {{ return {t}; }})()")
    frames, log, marks = [], [], {}
    t0 = None

    def state():
        return js(f"[{S}.mode, {S}.world.hintShown || null, {S}.flying || 0, {S}.save.tangerines]")

    def rec(until, limit, keys=()):
        nonlocal t0
        for k in keys:
            b.key(k, True)
        last = None
        end = pt.now() + limit
        while pt.now() < end:
            st = state()
            t0 = t0 if t0 is not None else pt.now()
            tag = (st[0], st[1], st[2] > 0, st[3])
            if tag != last:
                marks.setdefault((st[0], st[1] is not None, st[2] > 0, st[3]), len(frames))
                log.append(f"{pt.now() - t0:5.1f} s  mode {st[0]}, plate {st[1]!r}, in flight {st[2]}, tangerines {st[3]}")
                last = tag
            frames.append(snap(b))
            if until(st):
                break
            pt.wait(STEP)
        for k in keys:
            b.key(k, False)

    b.key("right", True)
    while js(f"{S}.mode") == "play":
        pt.wait(0.05)
    b.key("right", False)
    rec(lambda st: st[1] is not None, 12)
    rec(lambda st: False, 1.0)
    b.tap("escape")
    log.append(f"{pt.now() - t0:5.1f} s  Esc")
    rec(lambda st: st[3] > 0, 6, keys=("left",))
    rec(lambda st: st[1] is not None, 6)
    rec(lambda st: False, 1.0)
    b.tap("escape")
    rec(lambda st: False, 0.5)
    frames[0].save(OUT / "record.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
    # The sheet: the frame where she is hers again, the dash's plate, the tangerine in flight, the throw's plate (each the
    # first frame of that state; the GIF merges repeated frames, so its numbering is not this).
    # (A plate 3 frames on: its fade in runs on Phaser's own clock, the wall's, and this recording is slower than that.)
    pick = [(marks.get(("play", False, False, 0)), "the scene over, she is hers"), (marks.get(("scripted", True, False, 0)) + 3, "0.6 s on: D to dash"),
            (marks.get(("play", False, True, 1)), "her first tangerine flying to the count"), (marks.get(("scripted", True, False, 1)) + 3, "landed, 0.6 s on: F to throw")]
    sheet = Image.new("RGB", (960, 580), "white")
    d = ImageDraw.Draw(sheet)
    for i, (n, label) in enumerate(pick):
        x, y = (i % 2) * 480, (i // 2) * 290
        sheet.paste(frames[n].resize((480, 270), Image.NEAREST), (x, y))
        d.text((x + 4, y + 273), label, fill="black")
    sheet.save(OUT / "record-sheet.png")
    (OUT / "record.txt").write_text("\n".join(log) + "\n", encoding="utf8")
    print("\n".join(log))
    print(len(frames), "frames; errors:", b.errors)


if __name__ == "__main__":
    main()
