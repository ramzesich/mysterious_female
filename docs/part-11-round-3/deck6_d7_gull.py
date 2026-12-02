"""The user's D7 (2026-12-02): the gull sitting on the promenade's rail at the deckhand's water (150.5 m) moved to where
they stood in their shot 7 (135.0 m, between the life ring and crew door 138). Shot in the running game: the new spot
as the user saw it, the water without the gull, and her walk up to it (it flies up and settles again), every frame
timed by the game's clock.

    python docs/part-11-round-3/deck6_d7_gull.py
Into docs/part-11-round-3/deck6/d7-*.png and d7-walk.gif.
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
G = f"{S}.world.movers.find(m => m.def?.id === 'gull_prom_1')"


def x_of(m):
    return round(m * 48 + 480)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        print("gull", b.eval(f"(g => g && [g.def.x, g.def.y, g.rise])({G})"))
        shots = []
        # Her where the user stood, 3 m forward of it first (the gull sits until she is near), then the water.
        for m, flip in ((132.0, False), (151.5, True)):
            b.eval(f"{S}.spawnAt({{x: {x_of(m)}, y: {D6}, route: 'promenade'}}); {S}.scareContact = () => false")
            wait(2.5)
            b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setAlpha(1).setFlipX({str(flip).lower()})")
            shots.append(walk.snap(b))
        sheet = Image.new("RGB", (480 * 2 + 10, 270 + 22), (24, 24, 24))
        d = ImageDraw.Draw(sheet)
        for i, (im, label) in enumerate(zip(shots, ("the gull at 135.0 m (she 3 m forward of it)", "the deckhand's water, 150.5 m: no gull"))):
            sheet.paste(im, (i * 490, 22))
            d.text((i * 490 + 4, 5), label, fill=(255, 255, 255))
        sheet.save(OUT / "d7-sheet.png")
        # Her walk aft up to it and past: it flies up as she comes, settles once she has gone on.
        b.eval(f"{S}.spawnAt({{x: {x_of(130.5)}, y: {D6}, route: 'promenade'}})")
        wait(2.5)
        b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setAlpha(1)")
        frames, times = [], []
        b.key("right", True)
        while b.eval(f"{S}.player.x") < x_of(138.5):
            b.advance(2 / 60)
            frames.append(walk.snap(b).crop((60, 40, 420, 230)))
            times.append(b.eval(f"{S}.time.now"))
        b.key("right", False)
        for _ in range(70):
            b.advance(2 / 60)
            frames.append(walk.snap(b).crop((60, 40, 420, 230)))
            times.append(b.eval(f"{S}.time.now"))
        rise = b.eval(f"{G}.rise")
        frames = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in frames]
        durs = [round(times[i + 1] - times[i]) for i in range(len(times) - 1)] + [1200]
        frames[0].save(OUT / "d7-walk.gif", save_all=True, append_images=frames[1:], duration=durs, loop=0)
        print("frames", len(frames), "ms", durs[:4], "rise at the end", rise)
    finally:
        b.close()


if __name__ == "__main__":
    main()
