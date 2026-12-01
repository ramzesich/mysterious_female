"""The six checks of deck 6's standing people, shown (the user, 2026-12-01: "Enumerate them on the screenshots and show
me"): each finding of `deck6_standing.py` in the game's full view at its game px, numbered as the report numbered them,
the person ringed and what the check found marked. Into %TEMP%/bumbusik-playtest/walk/deck6-standing-<n>.png and one
sheet, deck6-standing.png.

    python docs/part-11-round-3/deck6_standing_shots.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, D7, wait  # noqa: E402

S, W = "window.__ship", "window.__ship.world"
OUT = walk.OUT
Z = 2          # each shot enlarged twice, nearest
GOLD, RED = (255, 214, 64), (255, 72, 72)


def font(n):
    try:
        return ImageFont.truetype("arialbd.ttf", n)
    except OSError:
        return ImageFont.load_default()


def view(b):
    return walk.js(b, f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")


def shot(b, at_m, face):
    """She stands at `at_m` on deck 6 facing `face` (1 aft, -1 forward); the screen at game px and its view's corner."""
    b.eval(f"{S}.spawnAt({{x: {at_m * 48 + 480}, y: {D6}, route: 'inside'}}); {S}.player.setFlipX({str(face < 0).lower()})")
    wait(1.2)
    return walk.snap(b), view(b)


def mark(img, cam, boxes, number, title, lines):
    """Enlarged, each (x0, y0, x1, y1, colour, label) of world px ringed, the number and the words under it."""
    big = img.resize((img.width * Z, img.height * Z), Image.NEAREST)
    d = ImageDraw.Draw(big)
    for x0, y0, x1, y1, col, label in boxes:
        r = [(x0 - cam[0]) * Z, (y0 - cam[1]) * Z, (x1 - cam[0]) * Z, (y1 - cam[1]) * Z]
        d.rectangle(r, outline=col, width=3)
        if label:
            f = font(18)
            tw = d.textlength(label, font=f)
            tx, ty = max(4, min(r[0], big.width - tw - 8)), max(4, r[1] - 26)
            d.rectangle([tx - 4, ty - 2, tx + tw + 4, ty + 22], fill=(0, 0, 0))
            d.text((tx, ty), label, fill=col, font=f)
    f1, f2 = font(30), font(18)
    pad = 12 + 24 * len(lines) + 46
    out = Image.new("RGB", (big.width, big.height + pad), (20, 22, 34))
    out.paste(big, (0, 0))
    d = ImageDraw.Draw(out)
    d.rectangle([0, 0, 52, 46], fill=(0, 0, 0))
    d.text((12, 6), str(number), fill=GOLD, font=f1)
    d.text((12, big.height + 8), title, fill=GOLD, font=font(22))
    for i, line in enumerate(lines):
        d.text((12, big.height + 42 + 24 * i), line, fill=(230, 230, 230), font=f2)
    return out


def person_box(b, pid, col, label):
    x0, y0, x1, y1 = b.eval(f"(p => {{ const r = p.sprite.getBounds(); return [r.left, r.top, r.right, r.bottom]; }})({W}.people.byId['{pid}'])")
    return (x0 - 1, y0 - 1, x1 + 1, y1 + 1, col, label)


def door_box(b, did, label):
    x = b.eval(f"{S}.bulkheads.find(d => d.id === '{did}').x")
    return (x - 6, D6 - 74, x + 6, D6, RED, label)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    b = pt.Browser(stepped=True)
    sheets = []
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        b.eval(f"(m => {{ if (m) m.hitAt = 1e12; }})({W}.movers.find(m => m.constructor.name === 'GalleryPainting'))")

        img, cam = shot(b, 133.3, 1)
        fz = (132.45 * 48 + 480, D6 - 3, 134.75 * 48 + 480, D6 + 1, GOLD, "the flash's floor")
        sheets.append(mark(img, cam, [person_box(b, "amb_photog_2", GOLD, "1"),
                                      door_box(b, "part-door-6-136", "the door, 26 px"), fz],
                           1, "The Photo Studio's photographer, 135.5 m: FAIR",
                           ["A hop clears him from 40 to 76 px short, both ways, as anyone.",
                            "The flash freezes her 51 px or more short of him: she still clears him.",
                            "The glass door 26 px aft of him: coming forward she opens it 44 px from him and clears him;",
                            "going aft she lands between him and the shut door (tight), then opens it.",
                            "The pills: he turns his back, she walks past."]))

        img, cam = shot(b, 146.2, 1)
        g = b.eval(f"{W}.movers.find(m => m.def && m.def.id === 'haz_gallery').people.filter(p => !p.gone).map(p => p.id)")
        boxes = [person_box(b, "amb_model_ship", GOLD, "2 the guest"), door_box(b, "part-door-6-150", "door")]
        boxes += [person_box(b, pid, (120, 200, 255), "") for pid in g[:3] if pid]
        boxes.append((147.0 * 48 + 480, D6 - 3, 147.5 * 48 + 480, D6 + 1, (255, 140, 40), "N2 ends"))
        sheets.append(mark(img, cam, boxes, 2, "The model ship's guest, 148.3 m: FAIR",
                           ["A hop clears him from 40 to 76 px short, both ways.",
                            "Coming forward the gallery's browsers (blue) stand in her run-up: 33 moves them aside at a photo.",
                            "Going forward she lands where the barmaid's new walk ends (147.5 m): checked when N2 is built.",
                            "The pills: he turns his back."]))

        img, cam = shot(b, 87.4, -1)
        sheets.append(mark(img, cam, [person_box(b, "amb_couple_6_her", RED, "3"), person_box(b, "amb_couple_6_him", RED, "")],
                           3, "The couple at the atrium's rail, 84.3 and 85.2 m: A WALL AS THEY STAND",
                           ["44 px apart: one hop over both clears 1 take-off in 20.",
                            "Two hops only if the first lands exactly between them: 7 of 25 each way.",
                            "24 px apart, talking, they would be one hop, as the pairs built so. Yours to say.",
                            "The pills: they turn their backs."]))

        img, cam = shot(b, 117.0, 1)
        fog = b.eval(f"(f => {{ const r = f.machine.getBounds(); return [r.left, r.top, r.right, r.bottom]; }})({W}.movers.find(m => m.def && m.def.id === 'haz_fog'))")
        sheets.append(mark(img, cam, [person_box(b, "amb_dj", RED, "4 the DJ"), tuple(fog) + (GOLD, "fog machine")],
                           4, "The DJ, 121.3 m, behind his booth: ADVISED TO LEAVE AS HE IS",
                           ["The fog machine at his booth's front is already a hop.",
                            "Going aft, over the machine she lands on him: 0 of 25.",
                            "Going forward, with the fog on, a hop over him lands in the puff (17)."]))

        # 5. The painting through the floor: carried on deck 7 over her, she jumps on deck 6.
        b.eval(f"(m => {{ m.hitAt = 0; }})({W}.movers.find(m => m.constructor.name === 'GalleryPainting'))")
        pm = f"{W}.movers.find(m => m.constructor.name === 'GalleryPainting')"
        b.eval(f"{S}.spawnAt({{x: {140 * 48 + 480}, y: {D6}, route: 'inside'}})")
        wait(0.5)
        b.wait_for(f"{pm}.state === 'carry'", timeout=30)
        for _ in range(1200):
            b.advance(1 / 60)
            if abs(b.eval(f"{pm}.x - {S}.player.x")) < 30 and b.eval(f"{pm}.state") == "carry":
                break
        b.eval(f"{S}.lastMishap = null")
        b.key("space", True)
        frames = []
        for i in range(110):
            b.advance(1 / 60)
            if i in (14, 100):
                frames.append((walk.snap(b), view(b), b.eval(f"[{S}.lastMishap?.id ?? null, {pm}.x, {pm}.state]")))
        b.key("space", False)
        (a, cama, ha), (c, camc, hc) = frames
        both = Image.new("RGB", (a.width, a.height))
        both.paste(a)
        px = ha[1]
        sheets.append(mark(a, cama, [(px - 24, D7 - 60, px + 24, D7, RED, "the painting, deck 7 (closed over her)")],
                           5, "A fault in approved code: deck 7's painting hits her through the floor",
                           [f"She jumps on deck 6 at 140 m; the handlers carry the painting over her on deck 7 (hit: {ha[0] or hc[0]}).",
                            "Its test lets her be 100 px off its floor; deck 6 is 144 px under it, so a jump over 44 px",
                            "up plays the painting's gag 28. The fix: it meets her only on its own deck. Not mended."]))
        sheets.append(mark(c, camc, [], "5b", "the same jump: down on deck 6, the painting's gag played", [f"her mishap: {hc[0]}"]))

        for i, im in enumerate(sheets, 1):
            im.save(OUT / f"deck6-standing-{i}.png")
            print(OUT / f"deck6-standing-{i}.png")
        print(b.errors[-3:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
