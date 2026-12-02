"""The user's D6 (2026-12-02): the lifeboat station's ladder up from the promenade (125 m), its card reader beside it.
"Let the ladder be retracted upward. When we have the card and we use the card reader for the first time (either up or
E), the ladder comes down and stays like that."

A preview in the running game, nothing in the game changed: the ladder as it is now; the same ladder folded by the aft
ladder's own rule (`drawLadder` with a latch, `LADDER.fold`: its lower part folded up behind the upper); its let-down by
the game's own slide (`updateLadders`, `LADDER.slideMs`), shot frame by frame, timed by the game's clock.

    python docs/part-11-round-3/deck6_d6_ladder_preview.py
Into docs/part-11-round-3/deck6/d6-ladder-*.png and d6-ladder-slide.gif.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

OUT = Path(__file__).resolve().parent / "deck6"
S = "window.__ship"
L = f"{S}.world.ladders.find(L => L.id === 'gate')"
K = 3   # the crops enlarged


def crop(img, b):
    """The ladder's part of the screen, 200 x 150 game px round its foot, enlarged."""
    x, y = b.eval(f"""(() => {{ const s = {S}, c = s.cameras.main, v = c.worldView, L = {L};
        const k = c.zoom * 480 / c.width; return [(L.x - v.x) * k, (L.y0 - v.y) * k]; }})()""")
    box = (round(x - 110), round(y - 125), round(x + 90), round(y + 25))
    return img.crop(box).resize(((box[2] - box[0]) * K, (box[3] - box[1]) * K), Image.NEAREST)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        g = b.eval(f"(L => ({{x: L.x, y0: L.y0, y1: L.y1}}))({L})")
        # Her where the user stood in their shot: a little aft of the reader, facing it.
        b.eval(f"{S}.spawnAt({{x: {g['x'] + 46}, y: {D6}, route: 'promenade'}}); {S}.scareContact = () => false")
        wait(1.5)
        b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setAlpha(1).setFlipX(true)")
        now = walk.snap(b)
        b.eval(f"(L => {{ L.latch = 'preview'; L.down = 0; {S}.world.drawLadder(L.gfx, L, 0); }})({L})")
        folded = walk.snap(b)
        # The let-down, as the game slides it.
        b.eval(f"(L => {{ L.sliding = {S}.time.now; }})({L})")
        frames, times = [], []
        t0 = b.eval(f"{S}.time.now")
        for _ in range(16):
            b.advance(2 / 60)                   # (with the snap's own frame: 3 frames, 50 ms, a GIF's whole 5 cs)
            frames.append(crop(walk.snap(b), b))
            times.append(b.eval(f"{S}.time.now") - t0)
        down = walk.snap(b)
        for name, img in (("now", now), ("folded", folded), ("down", down)):
            img.save(OUT / f"d6-ladder-{name}.png")
        # Side by side: now | folded | let down.
        parts = [crop(now, b), crop(folded, b), crop(down, b)]
        w, h = parts[0].size
        sheet = Image.new("RGB", (w * 3 + 20, h + 24), (24, 24, 24))
        d = ImageDraw.Draw(sheet)
        for i, (p, label) in enumerate(zip(parts, ("1 now", "2 folded up (until the card)", "3 let down, for good"))):
            sheet.paste(p, (i * (w + 10), 24))
            d.text((i * (w + 10) + 6, 6), label, fill=(255, 255, 255))
        sheet.save(OUT / "d6-ladder-sheet.png")
        # The GIF timed by the game's clock (each frame held as long as the game held it), then a pause on the end.
        durs = [1000] + [round(times[i + 1] - times[i]) for i in range(len(times) - 1)] + [1200]
        frames.insert(0, crop(folded, b))
        frames[0].save(OUT / "d6-ladder-slide.gif", save_all=True, append_images=frames[1:], duration=durs, loop=0)
        print("ladder", g, "frames", len(frames), "ms", [round(t) for t in times[:8]], "slideMs", b.eval("280"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
