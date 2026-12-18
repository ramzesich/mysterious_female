"""Los Lobos' bartender and his blender (deck 12, the user, 2026-12-18: 12AT, "A blender with no lid"; src/world/blender.js) into assets/ship/blender/:
  him.png    he behind his counter with the blender, rows 0 to 82 of his canvas (the counter's top under them), washed 20% as the room is
  juice.png  the drink in the air and on the floor, in front of Bumbusik, in full colour
  her.png    her gag: caught by it from her stand or a quarter of her run, then dripping (her middle at column 48, a run's start at 36; her feet's row 91)
  glass.png  the glass of tangerine juice he leaves on the counter, washed
  blender.json  each clip's frames, the sheets' cells
From the cleaned clips of assets/source/people/lobos-raw/ (clips.py; its README has the jobs). python tools/build_blender.py"""
import json
from pathlib import Path
from PIL import Image
from build_atrium import washed

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT, WASH = ROOT / "assets/source/people/lobos-raw/clean", ROOT / "assets/ship/blender", 0.20
X0, HIM = 4, (84, 82)                                           # (his canvas' columns 4 to 87)
JUG = (68, 60, 84, 77)                                          # (the jug, shaken while the motor runs)


def load(name):
    return [Image.open(f).convert("RGBA") for f in sorted((SRC / name).glob("*.png"))]


def shaken(m, d):
    o, q = m.copy(), m.crop(JUG)
    o.paste((0, 0, 0, 0), JUG)
    o.paste(q, (JUG[0] + d, JUG[1]))
    return o


def sheet(clips, size, crop, cols, path):
    frames, meta = [], {}
    for name, L in clips:
        meta[name] = list(range(len(frames), len(frames) + len(L)))
        frames += L
    w, h = size
    im = Image.new("RGBA", (w * cols, h * -(-len(frames) // cols)))
    for i, m in enumerate(frames):
        im.paste(m.crop(crop), (i % cols * w, i // cols * h))
    im.save(path)
    return meta


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    him = {n: load(f"him-{n}") for n in ("toss", "press", "wet", "fumble", "hold", "squeeze", "nod")}
    w0, w1 = him["wet"][:2]
    him["judder"] = [shaken(w0, -1), shaken(w1, 1), shaken(w0, 1), shaken(w1, -1)]
    clips = [(n, [washed(m, WASH) for m in L]) for n, L in him.items()]
    meta = {"him": sheet(clips, HIM, (X0, 0, X0 + HIM[0], HIM[1]), 12, OUT / "him.png"), "x0": X0, "cell": list(HIM), "floor": 124}
    meta["juice"] = sheet([("wet", load("juice-wet"))], (128, 128), (0, 0, 128, 128), 7, OUT / "juice.png")
    her = {n: load(f"her-g-{n}") for n in ("stand", "run1", "run3", "run5", "run7", "drip")}
    for n in her:
        if n.startswith("run"):
            her[n].pop(1)                                       # (the drink on her head a frame sooner)
    meta["her"] = sheet(list(her.items()), (96, 96), (0, 0, 96, 96), 8, OUT / "her.png")
    meta.update(herX=48, herRun=36, herFloor=92)
    # The glass he leaves: what the clip's last picture with it has at its place.
    g = him["nod"][2].crop((54, 73, 61, 82))
    washed(g, WASH).save(OUT / "glass.png")
    meta["glass"] = [54, 73]
    (OUT / "blender.json").write_text(json.dumps(meta), encoding="utf8")
    print({k: len(v) for k, v in meta["him"].items()}, {k: len(v) for k, v in meta["her"].items()}, Image.open(OUT / "him.png").size, Image.open(OUT / "her.png").size)


if __name__ == "__main__":
    main()
