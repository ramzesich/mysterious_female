"""M2 (plan-the-rest §7f): `loads.pills` waits for the rolling cup to come at her. Run with the cup at every place of its
round (the fill method's part 7, row 48): the whole scenario as written, the cup's phase set to k * 30 degrees as she
sets off along deck 6.

    python docs/part-11-round-3/deck6/m2_pills_phases.py [k ...]      (k 0 to 11; all by default)
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402

CUP = "window.__ship.world.movers.find(m => m.def && m.def.id === 'haz_cup_6')"


def main():
    ks = [int(a) for a in sys.argv[1:]] or list(range(12))
    plain = pt.walk_to
    for k in ks:
        b = pt.Browser(stepped=True)
        try:
            def walk_to(b_, deck, m, *a, **kw):
                if deck == 6:
                    b_.eval(f"(c => {{ c.phase = {k * math.pi / 6}; }})({CUP})")
                return plain(b_, deck, m, *a, **kw)
            pt.walk_to = walk_to
            ok = pt.scenario_loads__pills(b)
            print(f"the cup at {k * 30:3d} deg: {'PASS' if ok else 'FAIL'}", flush=True)
        finally:
            pt.walk_to = plain
            b.close()


if __name__ == "__main__":
    main()
