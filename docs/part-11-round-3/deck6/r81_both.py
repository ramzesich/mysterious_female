"""Row 81, the Viking: every clip of his in both directions side by side on his spot (the user, 2026-12-02: "What about
the animations facing the other direction?"), facing forward (left, his own forward clips) and aft (right).

    python docs/part-11-round-3/deck6/r81_both.py
Into r81-both.gif (2x, 50 frames a second). Uses r81_preview.py's picture of the spot and its helpers.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image, ImageDraw  # noqa: E402

import r81_preview as R  # noqa: E402

T = 50
WALK_FPS, SLIDE, SLIDE_W = 8, 4.25, 6.5
SPEED = SLIDE * WALK_FPS
WALK_FPS_W = SPEED / SLIDE_W


def main():
    bg = Image.open(R.BG).convert("RGBA")
    vx, vy, d6 = (float(t) for t in (R.OUT / "r81-bg.txt").read_text().split())
    fy = round(d6 - vy)
    X = lambda m: round(m * 48 + 480 - vx)
    F = {n: R.frames(n) for n in ("walk", "walk-w", "start", "start-w", "stop", "stop-w", "guard-a", "guard-wa",
                                  "catch-a", "catch-wa", "catch-b", "catch-wb", "chop", "chop-w", "lift", "lift-w",
                                  "lower", "lower-w", "turn-e", "turn-w")}
    F["walk"], F["walk-w"] = F["walk"][:8], F["walk-w"][:8]
    F["lift"] = F["lift"][3:]
    cut, whole = R.pic(R.CUT), R.pic(R.FRUIT)
    cut_w = cut.transpose(Image.FLIP_LEFT_RIGHT)
    out = []

    def put(f, im, x):
        f.alpha_composite(im, (x - 48, fy - 94))

    def fruit(f, im, x, west, stuck_from=None):
        bx, by = R.blade(im if stuck_from is None else stuck_from, west)
        if west:
            f.alpha_composite(cut_w, (x - 48 + bx - 5, fy - 94 + by - 5))
        else:
            f.alpha_composite(cut, (x - 48 + bx - 4, fy - 94 + by - 5))

    def scene(text, secs, draw):
        for i in range(round(secs * T)):
            f = bg.copy()
            draw(f, i / T)
            d = ImageDraw.Draw(f)
            b = d.textbbox((4, 4), text)
            d.rectangle((b[0] - 2, b[1] - 1, b[2] + 2, b[3] + 1), fill=(20, 20, 28))
            d.text((4, 4), text, fill=(255, 255, 0))
            for x, t in ((X(96.7), "forward"), (X(99.6), "aft")):
                b = d.textbbox((x - 16, fy + 6), t)
                d.text((x - 16, fy + 6), t, fill=(60, 60, 80))
            out.append(f)

    def clip(name, t, fps):
        ims = F[name]
        return ims[min(len(ims) - 1, int(t * fps))]

    WX, EX = X(97.2), X(99.2)          # where each stands; walking, each walks away from the middle

    scene("his walk, both ways (2 loops)", 2.0, lambda f, t: (
        put(f, F["walk-w"][int(t * WALK_FPS_W) % 8], round(WX - t * SPEED)),
        put(f, F["walk"][int(t * WALK_FPS) % 8], round(EX + t * SPEED))))
    scene("he stops ... and starts off again", 1.4, lambda f, t: (
        put(f, clip("stop-w", t, 8) if t < 0.7 else clip("start-w", t - 0.7, 8), WX),
        put(f, clip("stop", t, 8) if t < 0.7 else clip("start", t - 0.7, 8), EX)))
    scene("the turn to us, both ways", 1.6, lambda f, t: (
        put(f, clip("turn-w", t, 6) if t < 0.8 else F["turn-w"][max(0, 4 - int((t - 0.8) * 6))], WX),
        put(f, clip("turn-e", t, 6) if t < 0.8 else F["turn-e"][max(0, 4 - int((t - 0.8) * 6))], EX)))
    scene("his shield up (she runs into his front)", 1.6, lambda f, t: (
        put(f, clip("guard-wa", t, 12) if t < 1.2 else F["guard-wa"][max(0, 4 - int((t - 1.2) * 12))], WX),
        put(f, clip("guard-a", t, 12) if t < 1.2 else F["guard-a"][max(0, 4 - int((t - 1.2) * 12))], EX)))

    def catch(name, lower):
        def draw(f, t):
            for n, x, west in ((name.replace("catch-", "catch-w"), WX, True), (name, EX, False)):
                low = "lower-w" if west else "lower"
                if t < 0.35:
                    im = clip(n, t, 12)
                    put(f, im, x)
                elif t < 1.6:
                    im = F[n][-1]
                    put(f, im, x)
                    fruit(f, im, x, west)
                else:
                    put(f, clip(low, t - 1.6, 10), x)
        return draw
    scene("thrown at him: the catch from one stride ...", 2.1, catch("catch-a", True))
    scene("... and from the other", 2.1, catch("catch-b", True))

    def chop(f, t):
        for c, l, lo, x, west in (("chop-w", "lift-w", "lower-w", WX, True), ("chop", "lift", "lower", EX, False)):
            n_c, n_l = len(F[c]) / 10, len(F[l]) / 10
            land = 6 if west else 5
            if t < n_c:
                k = min(len(F[c]) - 1, int(t * 10))
                put(f, F[c][k], x)
                bx, by = R.blade(F[c][-1], west)
                if k < land:
                    f.alpha_composite(whole, (x - 48 + bx - 5, fy - 10))
                else:
                    fruit(f, F[c][-1], x, west, stuck_from=F[c][-1])
            elif t < n_c + n_l:
                im = clip(l, t - n_c, 10)
                put(f, im, x)
                fruit(f, im, x, west)
            elif t < n_c + n_l + 1.0:
                im = F[l][-1]
                put(f, im, x)
                fruit(f, im, x, west)
            else:
                put(f, clip(lo, t - n_c - n_l - 1.0, 10), x)
    scene("rolling to his feet: the chop, the lift, the look", 3.4, chop)

    big = [f.convert("RGB").resize((960, 540), Image.NEAREST) for f in out]
    big[0].save(R.OUT / "r81-both.gif", save_all=True, append_images=big[1:], duration=1000 // T, loop=0)
    print(len(out), "frames")


if __name__ == "__main__":
    main()
