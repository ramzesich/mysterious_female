"""The measure's walks against the ship's whole floor (the Design session, 2026-12-02; reads only): how deck 6's
forward 105 m was found to lie in no walk of tools/check_corridors.py (plan-the-rest 7f, "Deck 6 forward of the trunk").

For each deck inside and each outside row: the floor the measure's walks cover, the floor no walk covers, and over the
WHOLE floor the things in her way (as built, and with the plan's file) with every free stretch over 13 m.
Run from the repo:  python docs/part-11-round-3/deck6-forward/walks_against_floor.py [--plan docs/part-11-round-3/whole-ship-plan.json] [--things]
"""
import sys
import pathlib

ROOT = pathlib.Path.cwd()
sys.path.insert(0, str(ROOT / "tools"))
import check_corridors as C      # noqa: E402  (reads --plan from sys.argv itself)
import ship_layout as L          # noqa: E402

PLAN = "--plan" in sys.argv


def union(spans):
    out = []
    for a, b in sorted(spans):
        if out and a <= out[-1][1] + 1e-6:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def minus(ext, spans):
    out, cur = [], ext[0]
    for a, b in union(spans):
        a, b = max(a, ext[0]), min(b, ext[1])
        if b <= a:
            continue
        if a - cur > 0.01:
            out.append((cur, a))
        cur = max(cur, b)
    if ext[1] - cur > 0.01:
        out.append((cur, ext[1]))
    return out


# The floor of each place: inside, the layout's extent; outside, what the walks themselves use.
EXT = {d: L.EXTENT[d] for d in L.PLAYABLE}
EXT[3] = L.CREW_DECK["span"]
OUT_EXT = {"6 out": (100, 231), "7 out": (100, 231), "8 out": (73.3, 245.2), "9 out": (65.5, 242.7), "10 out": (62.9, 240.0)}

legs = {}
for name, state, ls, load in C.WALKS:
    for deck, a, b in ls:
        legs.setdefault(deck, []).append((min(a, b), max(a, b), name))

print("=== 1. The floor no walk of the measure covers ===")
total_unc = 0.0
for deck in sorted(EXT, reverse=True):
    ext = EXT[deck]
    cov = [(a, b) for a, b, _ in legs.get(deck, [])]
    unc = minus(ext, cov)
    n = sum(b - a for a, b in unc)
    total_unc += n
    print(f"deck {deck:>2} inside  {ext[0]:6.1f}-{ext[1]:6.1f} ({ext[1] - ext[0]:5.1f} m)  walked: "
          + ", ".join(f"{a:.1f}-{b:.1f}" for a, b in union(cov)) + f"   NOT WALKED ({n:.1f} m): "
          + (", ".join(f"{a:.1f}-{b:.1f} ({b - a:.1f})" for a, b in unc) or "-"))
print(f"   inside floor in no walk: {total_unc:.0f} m of {sum(b - a for a, b in EXT.values()):.0f} m")

print()
print("=== 2. Each deck's whole floor: what is in her way, and every free stretch over 13 m ===")
print("    (H can hit her, S in her way with no hit, X a near-catch's floor; a mover's whole lane counts as one span)")


def conds(t):
    return " ".join(x for x in (t.after and f"after {t.after}", t.until and f"until {t.until}") if x)


for deck in sorted(EXT, reverse=True):
    ext = EXT[deck]
    ts = sorted((t for t in C.things if t.deck == deck), key=lambda t: t.span)
    print(f"\n--- deck {deck} inside, {ext[0]:.1f} to {ext[1]:.1f} m: {sum(1 for t in ts if t.cls == 'H')} can hit, "
          f"{sum(1 for t in ts if t.cls == 'S')} in her way")
    free = minus(ext, [t.span for t in ts])
    for a, b in free:
        if b - a > 13:
            # the places in that stretch (E, doors, checkpoints, stairs) and the rewards, the idle people
            pl = sorted((p.m, p.what) for p in C.places if p.deck == deck and a <= p.m <= b)
            pts = sorted((x, cls, i) for d, x, cls, i, cond in C.points if d == deck and a <= x <= b)
            print(f"   FREE {a:6.1f}-{b:6.1f}  {b - a:5.1f} m   places: {len(pl)}  rewards: {sum(1 for p in pts if p[1] == 'R')}"
                  f"  idle people: {sum(1 for p in pts if p[1] == 'F')}")
    if "--things" in sys.argv:
        for t in ts:
            print(f"      {t.cls} {t.span[0]:6.1f}-{t.span[1]:6.1f} {t.id:24} {t.what}  {conds(t)}")
