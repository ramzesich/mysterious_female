"""The boat walkway's tarp and its gag (plan-the-rest §7f, row 78 made over as BW; the user, 2026-12-06): deck chairs
stacked under an olive-khaki canvas tarp, one corner loose, lying on the deck at rest; a gust lifts it, it flaps out
forward at her head's height and settles again; run into while it is out, it wraps her head (CB). Every picture was
approved in the chat (`assets/source/things/tarp/README.md` has the jobs).

- `assets/ship/tarp/round.png` (256 x 80 frames, the floor the bottom row, the stack from x 100): the corner lying
  (`lie`), its lift (2 to 8 of `lift-b`), its flutter (1 to 8, a loop), its settle (1 to 5 of `settle-b`), and the stack
  with no corner (`bare`, while the corner is on her). In its own colours, unwashed (a hazard).
- `assets/ship/tarp/gag.png` (256 x 96 frames, the floor the bottom row, the tarp's canvas at (64, 16)): her caught in
  each phase of her run (`wrap0`, `wrap2`, `wrap4`, `wrap6`, 17 frames each, the first her own run frame with the
  world's flutter-1 at her face, the last the same for all four) and the pull-off (`off`, 16, ending on her own
  standing frame and the round's lying corner): she and the canvas only (the stack is the world's). Each pixel set to
  the nearest of her built sheet's colours and the round's, so she is her sheet's and the canvas the world's.
- `assets/ship/tarp/tarp.json`: the frames' numbers, each round frame's reach (the flap's forward-most column, the
  canvas's x) and where she stands in the gag (her middle, the gag canvas's x).

    python tools/build_tarp.py
"""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "source" / "things" / "tarp"
OUT = ROOT / "assets" / "ship" / "tarp"
W, H, GW, GH, COLS = 256, 80, 256, 96, 8
JOIN = 103                      # the stack's front: forward of it, the corner
WRAPS = {0: "wrap0-b", 2: "wrap2-b", 4: "wrap-a", 6: "wrap6-a"}
HER_AT = 7 + 42                 # her cell's middle in the gag canvas at the hit (gag/start.py: her cell's left 7)
HER_END = 19 + 42               # ... and as she stands at its end (gag/start.py's end-stand: her cell's left 19)


def pack(frames, w, h):
    rows = (len(frames) + COLS - 1) // COLS
    sheet = Image.new("RGBA", (w * min(COLS, len(frames)), h * rows), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, ((i % COLS) * w, (i // COLS) * h))
    return sheet


def reach(f):
    """The flap's forward-most column (forward of the stack), or None when it lies on the deck."""
    box = f.crop((0, 0, JOIN - 2, f.height)).getbbox()
    return box[0] if box else None


def colours(img):
    return {p[:3] for p in img.getdata() if p[3]}


def snap(img, pal):
    pal = list(pal)
    cache = {}
    out = img.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if not a:
                continue
            c = (r, g, b)
            if c not in cache:
                cache[c] = min(pal, key=lambda q: (q[0] - r) ** 2 + (q[1] - g) ** 2 + (q[2] - b) ** 2)
            px[x, y] = cache[c] + (255,)
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fr = lambda n: Image.open(SRC / "frames" / f"{n}.png").convert("RGBA")  # noqa: E731
    names = ["lift-b-0"] + [f"lift-b-{i}" for i in range(2, 9)] + [f"flutter-{i}" for i in range(1, 9)] \
        + [f"settle-b-{i}" for i in range(1, 6)]
    round_ = [fr(n) for n in names] + [Image.open(SRC / "board-bare.png").convert("RGBA")]
    for f in round_:
        assert f.size == (W, H)
    pack(round_, W, H).save(OUT / "round.png")
    meta = {
        "w": W, "h": H, "gw": GW, "gh": GH, "join": JOIN, "gagLeft": -64,
        "lie": 0, "lift": list(range(1, 8)), "flutter": list(range(8, 16)), "settle": list(range(16, 21)), "bare": 21,
        "reach": [reach(f) for f in round_],
    }
    # The gag, set to her sheet's colours and the round's.
    her = Image.open(ROOT / "assets" / "sprites" / "her.png").convert("RGBA")
    pal = colours(her)
    for f in round_:
        pal |= colours(f)
    gag, idx = [], {}
    for phase, clip in WRAPS.items():
        idx[f"wrap{phase}"] = list(range(len(gag), len(gag) + 17))
        gag += [snap(Image.open(SRC / "gag" / "frames" / f"{clip}-{i}.png").convert("RGBA"), pal) for i in range(17)]
    idx["off"] = list(range(len(gag), len(gag) + 16))
    gag += [snap(Image.open(SRC / "gag" / "frames" / f"off-b-{i}.png").convert("RGBA"), pal) for i in range(1, 17)]
    for f in gag:
        assert f.size == (GW, GH)
    pack(gag, GW, GH).save(OUT / "gag.png")
    meta.update(gag=idx, herAt=HER_AT, herEnd=HER_END)
    (OUT / "tarp.json").write_text(json.dumps(meta, indent=1), encoding="utf8")
    print("round", len(round_), "gag", len(gag), "reach", meta["reach"])


if __name__ == "__main__":
    main()
    import epaulettes                      # (her navy epaulettes: tools/epaulettes.py)
    epaulettes.scenes("assets/ship/tarp/gag.png")
