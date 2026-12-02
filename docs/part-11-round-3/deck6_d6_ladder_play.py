"""The user's D6 as built (2026-12-02): the station's ladder folded up until the Deck card is used at its reader, the
reader on its column's middle. Shot in the running game with its own keys: she walks to the reader, its pulse, E (the
ladder comes down), ↑ (up she goes); every frame from the renderer, timed by the game's clock.

    python docs/part-11-round-3/deck6_d6_ladder_play.py
Into docs/part-11-round-3/deck6/d6-play-*.png and d6-play.gif.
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
K = 3


def crop(b, img, up=125):
    x, y = b.eval(f"""(() => {{ const s = {S}, c = s.cameras.main, v = c.worldView, L = {L};
        const k = c.zoom * 480 / c.width; return [(L.x - v.x) * k, (L.y0 - v.y) * k]; }})()""")
    box = (round(x - 110), round(y - up), round(x + 90), round(y + 25))
    return img.crop(box).resize(((box[2] - box[0]) * K, (box[3] - box[1]) * K), Image.NEAREST)


def reader_box(b):
    """Where the reader's middle is on the screen (game px), now."""
    x, y = b.eval(f"""(() => {{ const s = {S}, c = s.cameras.main, v = c.worldView, L = {L};
        const k = c.zoom * 480 / c.width; return [(L.x + 12 - v.x) * k, (L.y0 - 40 - v.y) * k]; }})()""")
    return round(x), round(y)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&cards=deck&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        g = b.eval(f"(L => ({{x: L.x, y0: L.y0, down: L.down}}))({L})")
        b.eval(f"{S}.spawnAt({{x: {g['x'] + 70}, y: {D6}, route: 'promenade'}}); {S}.scareContact = () => false")
        wait(1.5)
        b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setAlpha(1)")
        frames, times = [], []

        def grab(hold=None):
            img = walk.snap(b)
            frames.append(crop(b, img, 150))
            times.append(b.eval(f"{S}.time.now"))
            return img

        # She walks to the reader (← held), the pulse coming up as she is at it.
        b.key("left", True)
        while b.eval(f"{S}.player.x") > g["x"] + 12 + 17:      # (within E's reach of the reader, not over it)
            b.advance(2 / 60)
            grab()
        b.key("left", False)
        for _ in range(16):          # (its pulse: 1.6 s a round)
            b.advance(5 / 60)
            grab()
        at_reader = walk.snap(b)
        at_crop, at_box = crop(b, at_reader), reader_box(b)
        pulse = b.eval(f"{S}.highlight.state()")
        # (The reader alone, for its place on the column: her picture hidden for one shot.)
        b.eval(f"{S}.player.setAlpha(0)")
        alone = walk.snap(b)
        b.eval(f"{S}.player.setAlpha(1)")
        b.tap("e")
        for _ in range(10):
            b.advance(2 / 60)
            grab()
        down = walk.snap(b)
        down_crop = crop(b, down)
        # ↑ at its foot: up she goes.
        b.key("left", True)
        while b.eval(f"{S}.player.x") > g["x"] + 1:
            b.advance(2 / 60)
            grab()
        b.key("left", False)
        b.key("up", True)
        for _ in range(20):
            b.advance(2 / 60)
            grab()
        b.key("up", False)
        state = b.state()
        durs = [round(times[i + 1] - times[i]) for i in range(len(times) - 1)] + [1500]
        frames[0].save(OUT / "d6-play.gif", save_all=True, append_images=frames[1:], duration=durs, loop=0)
        # The reader on its column: before (the preview's shot) and now, enlarged round it.
        before = Image.open(OUT / "d6-ladder-now.png").convert("RGB")
        rx = None
        for name, img in (("before", before), ("now", at_reader)):
            img.save(OUT / f"d6-play-{name}.png") if name == "now" else None
        def round_reader(img, c):
            return img.crop((c[0] - 20, c[1] - 20, c[0] + 20, c[1] + 20)).resize((320, 320), Image.NEAREST)
        sheet = Image.new("RGB", (320 * 2 + 10, 344), (24, 24, 24))
        d = ImageDraw.Draw(sheet)
        for i, (label, img, c) in enumerate((("before: 2 px right of the column's middle", before, (208, 124)),
                                             ("now: on its middle", alone, at_box))):
            sheet.paste(round_reader(img, c), (i * 330, 24))
            d.text((i * 330 + 4, 6), label, fill=(255, 255, 255))
        sheet.save(OUT / "d6-play-reader.png")
        three = [at_crop, down_crop]
        w, h = three[0].size
        s2 = Image.new("RGB", (w * 2 + 10, h + 24), (24, 24, 24))
        d = ImageDraw.Draw(s2)
        for i, (p, label) in enumerate(zip(three, ("1 at the reader, folded (its pulse)", "2 E with the Deck card: let down"))):
            s2.paste(p, (i * (w + 10), 24))
            d.text((i * (w + 10) + 6, 6), label, fill=(255, 255, 255))
        s2.save(OUT / "d6-play-sheet.png")
        print("ladder", g, "after", b.eval(f"{L}.down"), "flag", "ladder_gate" in b.eval(f"{S}.save.flags"), "her", state,
              "frames", len(frames), "ms", durs[:5], "pulse", pulse)
        for y in range(at_box[1] - 6, at_box[1] + 8):
            print(y, "".join("#" if alone.getpixel((x, y)) not in [(72, 74, 119), (155, 171, 178)] else
                             ("|" if alone.getpixel((x, y)) == (155, 171, 178) else ".") for x in range(at_box[0] - 10, at_box[0] + 10)))
    finally:
        b.close()


if __name__ == "__main__":
    main()
