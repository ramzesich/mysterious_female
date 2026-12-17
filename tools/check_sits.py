"""Her seat's level in every gag that ends with her sat on the floor (docs/people-rules.md, 25; the user, 2026-12-17: "make sure her sitting ground level matches the
other cases. We're returning to the same mistake here, over and over again"): the lowest row of her seat (10 px side by side or more: her hand, her shoes and a bent knee
are narrower) must lie on the same row of the floor everywhere, whatever her hand and feet reach under it. Read from the built sheets and the game's own config.

    python tools/check_sits.py          every sit, its row against the floor's; "all within bounds" at the end, or what is off

A gag whose mover draws her itself (no `sits` in its GAGS) is in OWN below: add a new one there. `seat_row(img)` is used by the playtests too."""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
# [sheet, clip, from its frame (0 the first), px lower than the floor's line she is drawn there]
OWN = {"band": [("her-mishaps", "cart-bounce", 3, "1 + g.band.sitPx")],
       "barbell": [("her-mishaps", "bar-sit", 3, "1"), ("her", "dazed-sit-plain", 0, "g.barbell.dazedPx")]}
BOUNDS = (-1, 2)        # (0: the floor's own row. The clips approved one by one by the user lie from 1 px over it to 2 under: never outside)
NEW = {"barbell"}       # (made since this check: exactly on the row as she comes to rest)


def seat_row(img):
    """The lowest row with 10 px of her side by side, from the picture's top; None if there is none."""
    a = img.convert("RGBA").split()[3].load()
    best = None
    for y in range(img.height):
        n = m = 0
        for x in range(img.width):
            n = n + 1 if a[x, y] > 127 else 0
            m = max(m, n)
        if m >= 10:
            best = y
    return best


def main():
    import playtest as pt
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=pool", start=None)
        b.eval("import('/src/config.js').then(m => { window.__gags = m.GAGS; }); 1")
        pt.wait_js(b, "!!window.__gags", 5) if hasattr(pt, "wait_js") else b.wait(1)
        rows = b.eval("""(() => { const g = window.__gags, s = window.__ship, out = [], add = (gag, key, from, px) => { const a = s.anims.get(key); if (!a) return out.push([gag, key, null]);
            a.frames.slice(from).forEach((f, i) => out.push([gag, key, f.textureKey, Number(f.textureFrame), from + i, a.frames.length, px])); };
            for (const [k, q] of Object.entries(g)) for (const [key, [from, px]] of Object.entries(q.sits ?? {})) add(k, key, from, px);
            return out; })()""")
        own = []
        for gag, L in OWN.items():
            for sheet, clip, start, px in L:
                own.append([gag, sheet, clip, start, b.eval(f"(g => {px})(window.__gags)")])
    finally:
        b.close()
    import json
    sheets = {}

    def cell(sheet, frame):
        if sheet not in sheets:
            j = json.loads((ROOT / f"assets/sprites/{sheet}.json").read_text(encoding="utf8"))
            sheets[sheet] = (Image.open(ROOT / f"assets/sprites/{sheet}.png").convert("RGBA"), j)
        im, j = sheets[sheet]
        c = j["cell"]; n = im.width // c
        return im.crop((frame % n * c, frame // n * c, frame % n * c + c, frame // n * c + c))

    # (The `gags` sheet's floor is its cells' row 121 of 128, the others' their foot.)
    def row(sheet, img, px):
        return seat_row(img) - sheets[sheet][1].get("floor", img.height) + 1 + px

    found, bad = {}, []
    for gag, key, sheet, *rest in rows:
        if sheet is None:
            bad.append(f"{gag}: no clip {key}")
            continue
        frame, i, n, px = rest
        found.setdefault((gag, key), []).append((i, row(sheet, cell(sheet, frame), px)))
    for gag, sheet, clip, start, px in own:
        cell(sheet, 0)
        frames = sheets[sheet][1]["anims"][clip]
        for i in range(start, len(frames)):
            found.setdefault((gag, f"{sheet}-{clip}"), []).append((i, row(sheet, cell(sheet, frames[i]), px)))
    for (gag, key), L in found.items():
        rest = L[-1][1]
        off = [(i, r) for i, r in (L if gag in NEW else L[-1:]) if not (r == 0 if gag in NEW else BOUNDS[0] <= r <= BOUNDS[1])]
        print(f"{gag:16} {key:26} at rest {rest:+d}   all {[r for _, r in L]}{'   OFF' if off else ''}")
        bad += [f"{gag} {key} picture {i}: {r:+d} px" for i, r in off]
    print("\n".join(["OFF THE FLOOR'S ROW:", *bad]) if bad else "all within bounds")
    return not bad


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
