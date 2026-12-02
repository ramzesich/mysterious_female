"""The user's D8 as built (2026-12-02): the gift shop's dress rack waded through at half her speed as deck 4's racks are,
its dresses swaying as she pushes through, the photographer 12 px past its end facing his studio. Shot in the running
game: the rack alone (against the map's piece it was, `d8-after.png`), and her run aft from the till through the rack into
the photographer (his bounce, 10f), every frame timed by the game's clock.

    python docs/part-11-round-3/deck6_d8_wade.py
Into docs/part-11-round-3/deck6/d8-wade.gif, d8-wade-strip.png, d8-rack-place.png.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageChops, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

OUT = Path(__file__).resolve().parent / "deck6"
S = "window.__ship"


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        # The rack alone, the camera as in d8-after.png (the map's piece then): its place to the px.
        b.eval(f"window.__sc = {S}.scareContact; {S}.spawnAt({{x: {round(129.6 * 48 + 480)}, y: {D6}, route: 'inside'}}); {S}.scareContact = () => false")
        wait(2.0)
        b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setAlpha(0)")
        now = walk.snap(b).convert("RGB")
        was = Image.open(OUT / "d8-after.png").convert("RGB")
        box = (255, 110, 325, 165)       # (the rack's part of the screen, 6720 to 6778 at a view from 6461)
        d = ImageChops.difference(was.crop(box), now.crop(box)).convert("L").point(lambda v: 255 if v > 8 else 0)
        rows = sorted({y for y in range(d.height) for x in range(d.width) if d.getpixel((x, y))})
        print("the rack against the map's piece: differing rows", [box[1] + y for y in rows])
        k = 6
        sheet = Image.new("RGB", ((box[2] - box[0]) * k * 2 + 10, (box[3] - box[1]) * k + 20), (24, 24, 24))
        dd = ImageDraw.Draw(sheet)
        for i, (im, label) in enumerate(((was, "the map's piece (behind her)"), (now, "the wade's (in front of her)"))):
            sheet.paste(im.crop(box).resize(((box[2] - box[0]) * k, (box[3] - box[1]) * k), Image.NEAREST), (i * ((box[2] - box[0]) * k + 10), 20))
            dd.text((i * ((box[2] - box[0]) * k + 10) + 4, 4), label, fill=(255, 255, 255))
        sheet.save(OUT / "d8-rack-place.png")
        # Her run aft from the till through the rack into the photographer.
        # (Her hits on again for the run: the still above had them off.)
        b.eval(f"{S}.scareContact = window.__sc; {S}.spawnAt({{x: {round(129.0 * 48 + 480)}, y: {D6}, route: 'inside'}})")
        wait(2.0)
        b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setAlpha(1)")
        frames, times = [], []
        b.key("right", True)
        for _ in range(40):
            b.advance(2 / 60)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            x0, y0 = round(6640 - v[0]), round(D6 - 80 - v[1])
            frames.append(walk.snap(b).crop((x0, y0, x0 + 230, y0 + 90)).resize((690, 270), Image.NEAREST))
            times.append(b.eval(f"{S}.time.now"))
        b.key("right", False)
        for _ in range(30):
            b.advance(2 / 60)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            x0, y0 = round(6640 - v[0]), round(D6 - 80 - v[1])
            frames.append(walk.snap(b).crop((x0, y0, x0 + 230, y0 + 90)).resize((690, 270), Image.NEAREST))
            times.append(b.eval(f"{S}.time.now"))
        durs = [round(times[i + 1] - times[i]) for i in range(len(times) - 1)] + [1200]
        frames[0].save(OUT / "d8-wade.gif", save_all=True, append_images=frames[1:], duration=durs, loop=0)
        sel = frames[2:38:3]
        strip = Image.new("RGB", (4 * 350, 3 * 140), (24, 24, 24))
        for i, f in enumerate(sel):
            strip.paste(f.resize((345, 135), Image.NEAREST), ((i % 4) * 350, (i // 4) * 140))
        strip.save(OUT / "d8-wade-strip.png")
        print("frames", len(frames), "ms", durs[:4], "hit", b.eval(f"JSON.stringify({S}.lastMishap ?? null)"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
