"""Her pull played over the game's own picture of the spot (the renderer's snapshot halved), the game's knob where her
fist has it (`GRIP`), as the game will play it: a GIF and a strip for the review."""
import json, os, sys
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).parent
A = HERE.parents[3] / "ship" / "jackpot"
T = Path(os.environ.get("TEMP", ".")) / "bumbusik-playtest" / "slotlady"


def frame(name, key):
    j = json.load(open(A / f"{name}.json"))
    fr = j["frames"] if isinstance(j["frames"], dict) else {f["filename"]: f for f in j["frames"]}
    f = fr[key]["frame"]
    return Image.open(A / f"{name}.png").convert("RGBA").crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))


# (clip, frame, knob px under its rest, ms)
SEQ = ([("reach", i, 0, 70) for i in (0, 1, 2, 3, 5, 8)] + [("reach", 8, 0, 120)]
       + [("down", i, d, 80) for i, d in ((1, 5), (2, 10), (3, 12), (4, 12))]
       + [("back", i, d, 90) for i, d in ((0, 12), (1, 6), (2, 0), (3, 0), (4, 0), (5, 0), (6, 0), (7, 0), (8, 0))]
       + [("reach", 0, 0, 600)])
if __name__ == "__main__":
    M = json.load(open(A / "jackpot.json"))
    g = Image.open(HERE / "spot.png").convert("RGBA")
    T.mkdir(parents=True, exist_ok=True)
    X0, Y0 = 282, 103
    base = g.copy()
    base.alpha_composite(frame("pair", "pair-lt"), (X0, Y0))
    base.alpha_composite(frame("reels", "own-lt"), (X0 + M["reels"][0], Y0 + M["reels"][1]))
    cx, cy = X0 - 20, Y0 - 3
    out = []
    for clip, i, d, ms in SEQ:
        im = base.copy()
        im.alpha_composite(frame("lever", f"{d}-lt"), (X0, Y0))
        im.alpha_composite(Image.open(HERE / clip / f"{i}.png").convert("RGBA"), (cx, cy))
        out.append((im.crop((180, 70, 420, 175)), ms))
    big = [o.resize((o.width * 4, o.height * 4), Image.NEAREST) for o, _ in out]
    big[0].save(T / "pull.gif", save_all=True, append_images=big[1:], duration=[ms for _, ms in out], loop=0)
    sm = [o.crop((90, 20, 170, 100)).resize((240, 240), Image.NEAREST) for o, _ in out]
    strip = Image.new("RGBA", (240 * 10, 250 * ((len(sm) + 9) // 10)), (255, 255, 255, 255))
    for k, s in enumerate(sm):
        strip.alpha_composite(s, ((k % 10) * 240, (k // 10) * 250))
    strip.save(T / "pull-strip.png")
    print(len(out), "frames,", sum(ms for _, ms in out), "ms")
