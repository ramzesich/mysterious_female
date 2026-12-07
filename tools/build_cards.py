"""The casino's playing cards (row 50, the angry poker player, 2026-12-07; src/world/cards.js): drawn by rule, 7 x 9 px in a
dark outline (bigger than life, so that they are seen), into assets/ship/cards.png, cells of 9 x 11: a card turning over, ten
frames from its face round to its back and on, with a red pip (0 to 9) and a black one (10 to 19); lying on the floor face up
(20) and face down (21), on the cell's bottom rows. With cards.json: `parts`, where her head, chest, skirt and legs are in
every frame a card can be stuck to her in (the user, 2026-12-07: "Make the card stick where it hit her"), by sheet and frame,
in the cell's px: her head from heads.json (in her groping the middle of the magenta panel the clip was made with,
assets/source/her-mishaps/card-face/cut.py), the rest by her colours. Run after tools/build_heads.py. `--look` saves the
parts marked on the frames into %TEMP%.

    python tools/build_cards.py"""
import json
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "ship"
INK, WHITE, RED, BLUE, PALE = (46, 34, 47, 255), (255, 255, 255, 255), (174, 35, 52, 255), (77, 155, 230, 255), (143, 211, 255, 255)
W, H = 9, 11
TURN = [("face", 7), ("face", 5), ("face", 2), ("back", 2), ("back", 5), ("back", 7), ("back", 5), ("back", 2), ("face", 2), ("face", 5)]


def card(side, w, pip):
    im = Image.new("RGBA", (w + 2, H), INK)
    im.paste(WHITE if side == "face" else BLUE, (1, 1, w + 1, H - 1))
    for x, y in ((0, 0), (w + 1, 0), (0, H - 1), (w + 1, H - 1)):
        im.putpixel((x, y), (0, 0, 0, 0))
    m = (w + 1) // 2
    if side == "face":
        if w == 7:
            for dx, dy in ((0, -2), (-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (0, 1)):
                im.putpixel((m + dx, 5 + dy), pip)
            im.putpixel((1, 1), pip)
            im.putpixel((7, 9), pip)
        elif w == 5:
            for dy in (-1, 0, 1):
                im.putpixel((m, 5 + dy), pip)
    elif w >= 5:
        for y in range(2, 9, 2):
            for x in range(2 + (y // 2) % 2, w, 2):
                im.putpixel((x, y), PALE)
    return im


BLOUSE, SKIRT, SKIN = {(255, 255, 255), (155, 171, 178), (199, 220, 208)}, {(50, 51, 83), (72, 74, 119)}, {(253, 203, 176), (252, 167, 144), (246, 129, 129)}
SHEETS = {"her": (84, ["stand", "idle-tap", "idle-look", "run", "rise", "apex", "fall", "walk", "slip", "throw", "toss", "airtoss", "crawl", "tripfall", "dazed-lie", "dazed-sit-plain"]),
          "her-mishaps": (112, ["card-grope"]), "gags": (128, ["jog-bowled"])}


def mean(ps):
    return [round(sum(p[i] for p in ps) / len(ps), 1) for i in (0, 1)] if ps else None


def parts():
    heads = json.loads((ROOT / "assets/sprites/heads.json").read_text(encoding="utf8"))
    panel = json.loads((ROOT / "assets/source/her-mishaps/card-face/done-b/card.json").read_text(encoding="utf8"))[1:]
    out, look = {}, []
    for sheet, (c, clips) in SHEETS.items():
        m = json.loads((ROOT / f"assets/sprites/{sheet}.json").read_text(encoding="utf8"))
        im = Image.open(ROOT / f"assets/sprites/{sheet}.png").convert("RGBA")
        cols = im.width // c
        for clip in clips:
            for k, i in enumerate(m["anims"][clip]):
                f = im.crop((i % cols * c, i // cols * c, i % cols * c + c, i // cols * c + c))
                px = [(x, y, f.getpixel((x, y))[:3]) for y in range(c) for x in range(c) if f.getpixel((x, y))[3]]
                # (The groping's frames: 96 px, their column 48 on the cell's middle, their row 91 its bottom.)
                h = [panel[k][0] + 0.5 - 48 + 56, panel[k][1] + 0.5 - 91 + 112] if clip == "card-grope" else (heads[sheet].get(clip) or [None] * 99)[k]
                if not h:
                    continue
                hx, hy = h[:2]
                far = lambda p, n: (p[0] - hx) ** 2 + (p[1] - hy) ** 2 > n * n  # noqa: E731
                skirt = mean([p for p in px if p[2] in SKIRT and far(p, 11)])
                chest = mean([p for p in px if p[2] in BLOUSE and far(p, 7) and not far(p, 26)])
                if not skirt or not chest:
                    continue
                d = ((skirt[0] - hx) ** 2 + (skirt[1] - hy) ** 2) ** 0.5
                lies = abs(skirt[1] - hy) < 14
                legs = mean([p for p in px if p[2] in SKIN and far(p, d + 1) and (p[0] < skirt[0] if lies else p[1] > skirt[1] - 4 and (p[0] > skirt[0] - 2 or p[1] > skirt[1] + 8))])
                q = dict(head=[round(hx, 1), round(hy, 1)], chest=chest, skirt=skirt, legs=legs or skirt)
                out.setdefault(sheet, {})[i] = q
                look.append((f, q))
    return out, look


def main():
    cells = [card(s, w, pip) for pip in (RED, INK) for s, w in TURN]
    for colour in (WHITE, BLUE):
        im = Image.new("RGBA", (W, H))
        im.paste(INK, (0, H - 2, W, H))
        im.paste(colour, (1, H - 2, W - 1, H - 1))
        cells.append(im)
    sheet = Image.new("RGBA", (W * len(cells), H))
    for i, im in enumerate(cells):
        sheet.alpha_composite(im, (i * W + (W - im.width) // 2, 0))
    sheet.save(OUT / "cards.png")
    table, look = parts()
    (OUT / "cards.json").write_text(json.dumps(dict(turn=len(TURN), lying=2 * len(TURN), parts=table)), encoding="utf8")
    if "--look" in sys.argv:
        z = Image.new("RGB", (14 * 130, (len(look) + 13) // 14 * 130), (95, 30, 40))
        for n, (f, q) in enumerate(look):
            f = f.copy()
            for name, col in (("head", (255, 255, 0, 255)), ("chest", (255, 0, 255, 255)), ("skirt", (0, 255, 0, 255)), ("legs", (0, 255, 255, 255))):
                x, y = (round(v) for v in q[name])
                f.paste(col, (x - 1, y - 1, x + 2, y + 2))
            z.paste(f, (n % 14 * 130 + 64 - f.width // 2, n // 14 * 130 + 128 - f.height), f)
        z.save(Path(tempfile.gettempdir()) / "cards-parts.png")
    print(sheet.size)


if __name__ == "__main__":
    main()
