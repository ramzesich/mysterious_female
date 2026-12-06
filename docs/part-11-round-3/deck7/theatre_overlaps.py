"""The theatre's overlaps (2026-12-06): tools/check_overlaps.py's rules with her on the Stardust balcony and in the
stalls, so that what is drawn only while she is near (the stage tech, his ladder, the lamp) is counted too.

    python docs/part-11-round-3/deck7/theatre_overlaps.py"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import check_overlaps as C  # noqa: E402
import playtest as P  # noqa: E402
from playtest import D6, D7, exact_x as X  # noqa: E402

S = "window.__ship"
SPOTS = [(7, D7, m) for m in (206.0, 214.0, 222.0, 226.0, 230.0, 238.0, 246.0)] + \
        [(6, D6, m) for m in (206.0, 214.0, 222.0, 230.0, 238.0)]


def main():
    b = P.Browser(stepped=True)
    rows, near = [], set()
    try:
        b.open("?reset&play", start=None)
        b.wait(1.0)
        for deck, y, m in SPOTS:
            b.eval(f"{S}.spawnAt({{x: {X(m)}, y: {y}, route: 'inside'}})")
            b.wait(1.0)
            objs = json.loads(b.eval(C.DUMP))
            for o in objs:
                if o["k"] == "stagetech":
                    near.add((o["f"], o["x"], o["y"]))
            for row in C.audit(objs):
                if 200 <= row[2] <= 252 and row[:5] not in {r[:5] for r in rows}:
                    rows.append(row)
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    print("stage tech pictures seen:", sorted(near))
    for rule, deck, m, na, nb, w, h, *_ in rows:
        print(f"{rule:17} deck {deck:2} {m:6.1f} m  {na}  x  {nb}  ({w}x{h} px)")
    print(len(rows), "overlaps")


if __name__ == "__main__":
    main()
