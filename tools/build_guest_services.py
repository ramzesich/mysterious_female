"""Guest Services (deck 5's atrium; the user, 2026-12-14): the letter left for her at the desk. `src/world/guestservices.js` plays it.

    python tools/build_guest_services.py

From `assets/source/guest-services/` (its README has the jobs) into `assets/ship/guest-services/`:
- `give.png` + `guest.json`: the receptionist ducking under the counter and coming up with a plain envelope, held out (13
  frames of 128 x 96, frame 0 her standing picture, the last the envelope held out), and one more, her hand empty. Each
  frame only her own pixels over the counter's top: what differs from the bare counter, the green out. It is laid over the
  counter by the counter's own place (`at`: the canvas's top left from the counter's, px).
- `tap.png`: Bumbusik tapping the desk microphone (13 frames of 96 x 96, facing aft; the game mirrors them), cut from their
  green set by what differs from it bare, in her own sheet's colours.
- `envelope.png`: the envelope alone, whole, for the moment it is in Bumbusik's hand.
- `letter-en.png`, `letter-ua.png`: the open letter, one of each language, its text set in the books' lettering from
  `letter-en.txt` and `letter-ua.txt` (one line of the file a line of the letter, an empty one a gap). **The texts are the
  user's own.** The sheet is made taller than it was generated, for its twelve lines (`TALLER`).
- `letter-husband-en.png`, `-ua.png`: her husband's letter, the first she is given (the user's own text, 2026-12-18), from
  `letter-husband-en.txt` and `-ua.txt` in the same way, its three parts each in a third of the folded sheet, a red heart for ♥.
- `letter-vase.png`: a drawing (the user, 2026-12-18), the same in both languages: a child's birthday drawing, `letter-vase.png` there as
  it is (made from the user's photo by `vase/make.py` there).
- `letter-sunset.png`: another (the same day), the same in both languages: a note on an opened envelope, by `sunset/make.py`.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

import pixelzone

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "assets" / "source" / "guest-services", ROOT / "assets" / "ship" / "guest-services"
GREEN = (0, 200, 60)
CELL = (128, 96)
COUNTER_AT = (14, 36)           # the counter's top left in the set
TOP, FOOT = 20, 48              # the rows she shows in: over the counter's top
SKIN = (0xfd, 0xcb, 0xb0)
ENVELOPE = (73, 41, 82, 47)     # the envelope in the last frame
INK, LEFT, FIRST, LEADING, LINES, WIDE = "#3e3546", 18, 24, 12, 12, 206
# The sheet made 11 px taller than it was generated, for its twelve lines (the user, 2026-12-14): at each row, so many of the
# rows over it once more, in a plain stretch, so that both folds fall between the paragraphs.
TALLER = ((140, 7), (45, 4))
HEART = (".XX.XX.", "XoXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X...")


def own(im, bare):
    """Her own pixels in a frame: what differs from the bare counter, the ground out."""
    f = np.array(im.convert("RGB")).astype(int)
    d = np.abs(f - bare).sum(2) > 60
    d &= ~((f[..., 1] > 130) & (f[..., 1] > f[..., 0] * 1.35) & (f[..., 1] > f[..., 2] * 1.35))
    d[FOOT:] = False
    d[:TOP] = False
    d[:, :36] = False
    out = np.zeros((CELL[1], CELL[0], 4), np.uint8)
    out[d] = np.c_[f[d], np.full(d.sum(), 255)].astype(np.uint8)
    # (The generator's pale yellow flecks on her face, frames 1, 8 and 9: her skin.)
    for y in range(TOP, FOOT):
        for x in range(36, 68):
            r, g, b, a = (int(v) for v in out[y, x])
            if a and r > 225 and g > 215 and 120 < b < 205:
                out[y, x, :3] = SKIN
    return Image.fromarray(out)


def give():
    set0 = Image.new("RGBA", CELL, GREEN + (255,))
    set0.alpha_composite(Image.open(SRC / "counter-with-card.png").convert("RGBA"), COUNTER_AT)
    bare = np.array(set0.convert("RGB")).astype(int)
    frames = [own(Image.open(SRC / "give" / f"{i}.png"), bare) for i in range(11)]
    e = Image.open(SRC / "give" / "end.png").convert("RGBA").crop(ENVELOPE)
    for y in (1, 2, 3):                     # (under her fingers)
        e.putpixel((0, y), (0xf3, 0xec, 0xdd, 255))
    e.putpixel((0, 0), (0xc4, 0xb1, 0x96, 255))
    e.save(OUT / "envelope.png")
    # (The clip was made with a card holder standing behind the envelope, taken off the counter since (the user, 2026-12-14): in
    # the two frames of the envelope coming up in front of it, what is left of both goes and the envelope is laid in whole.)
    for n, x, y, keep in ((9, 66, 44, 66), (10, 70, 41, 70)):
        f = frames[n]
        for yy in range(38, FOOT):
            for xx in range(58, 96):
                r, g, b, al = f.getpixel((xx, yy))
                if xx >= keep or (al and min(r, g, b) > 150 and max(r, g, b) - min(r, g, b) < 60):
                    f.putpixel((xx, yy), (0, 0, 0, 0))
        f.alpha_composite(e.crop((0, 0, e.width, min(e.height, FOOT - y))), (x, y))
    end = own(Image.open(SRC / "give" / "end.png"), bare)
    for x in range(72, 77):                 # (a shadow's few px left under her hand)
        end.putpixel((x, 47), (0, 0, 0, 0))
    empty = end.copy()
    empty.paste((0, 0, 0, 0), (73, 38, 90, 50))
    frames += [end, empty]
    sheet = Image.new("RGBA", (CELL[0] * len(frames), CELL[1]))
    for i, f in enumerate(frames):
        sheet.paste(f, (i * CELL[0], 0))
    sheet.save(OUT / "give.png")
    (OUT / "guest.json").write_text(json.dumps({"cell": CELL, "frames": len(frames), "at": [-COUNTER_AT[0], -COUNTER_AT[1]],
                                                "held": len(frames) - 2, "empty": len(frames) - 1}, indent=1) + "\n", encoding="utf8")


def tap():
    sheet = np.array(Image.open(ROOT / "assets/sprites/her.png").convert("RGBA"))[:420].reshape(-1, 4)
    hers = np.unique(sheet[sheet[:, 3] == 255][:, :3], axis=0).astype(int)
    bare = np.array(Image.open(SRC / "mic" / "set-bare.png").convert("RGB")).astype(int)
    out = Image.new("RGBA", (96 * 13, 96))
    for i in range(13):
        f = np.array(Image.open(SRC / "mic" / "tap" / f"{i}.png").convert("RGB")).astype(int)
        d = np.abs(f - bare).sum(2) > 70
        d &= ~((f[..., 1] > 130) & (f[..., 1] > f[..., 0] * 1.35) & (f[..., 1] > f[..., 2] * 1.35))
        d[:, 62:] = False
        a = np.zeros((96, 96, 4), np.uint8)
        px = f[d]
        near = hers[np.abs(px[:, None] - hers[None]).sum(2).argmin(1)]
        a[d] = np.c_[near, np.full(len(px), 255)].astype(np.uint8)
        out.paste(Image.fromarray(a), (i * 96, 0))
    out.save(OUT / "tap.png")


def paper():
    p = np.array(Image.open(SRC / "paper.png").convert("RGBA"))
    for y, n in TALLER:
        p = np.concatenate([p[:y], p[y - n:y], p[y:]])
    return Image.fromarray(p)


def husbands():
    """Her husband's letter: the greeting over the upper fold, the signature under the lower one (a line lower in Ukrainian,
    whose middle has a line more, the sheet as tall: 12 plain rows put in over that fold and taken out under it)."""
    for lang in ("en", "ua"):
        p = paper()
        if lang == "ua":
            a = np.array(p)
            p = Image.fromarray(np.concatenate([a[:92], a[80:92], a[92:132], a[144:]]))
        for i, line in enumerate((SRC / f"letter-husband-{lang}.txt").read_text(encoding="utf8").rstrip("\n").split("\n")):
            y = 50 + i * LEADING
            if line == "♥":
                for j, row in enumerate(HEART):
                    for k, v in enumerate(row):
                        if v != ".":
                            p.putpixel((LEFT + k, y + 4 + j), (232, 59, 59, 255) if v == "X" else (251, 185, 180, 255))
            elif line:
                assert pixelzone.mask(line).width <= WIDE, f"letter-husband-{lang}.txt: too long a line: {line}"
                pixelzone.text(p, (LEFT, y), line, INK)
        p.save(OUT / f"letter-husband-{lang}.png")


def letters():
    for lang in ("en", "ua"):
        lines = (SRC / f"letter-{lang}.txt").read_text(encoding="utf8").rstrip("\n").split("\n")
        assert len(lines) <= LINES, f"letter-{lang}.txt: {len(lines)} lines, {LINES} fit"
        p = paper()
        for i, line in enumerate(lines):
            assert pixelzone.mask(line).width <= WIDE if line else True, f"letter-{lang}.txt: too long a line: {line}"
            if line:
                pixelzone.text(p, (LEFT, FIRST + i * LEADING), line, INK)
        p.save(OUT / f"letter-{lang}.png")
    for name in ("vase", "sunset"):
        Image.open(SRC / f"letter-{name}.png").save(OUT / f"letter-{name}.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    give()
    tap()
    letters()
    husbands()
    print("wrote", OUT.relative_to(ROOT), sorted(p.name for p in OUT.iterdir()))
