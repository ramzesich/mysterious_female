"""Deck 6's fill as built: the hop over each new thing she can hop, swept (docs/people-rules.md G; the method's table):
take-offs from 12 to 76 px short, both ways, hands free; the stool and the cup held still in their lanes' middles.
    python docs/part-11-round-3/deck6_fill_hops.py [name ...]"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import wait  # noqa: E402

S, W = "window.__ship", "window.__ship.world"
THINGS = {"basket": 128.30, "books": 175.64, "photographer": 135.45, "modelguest": 148.3, "stool": None, "cup": None}


def main():
    names = sys.argv[1:] or list(THINGS)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        # (The assistant held at her far bookcase, the books' sweep about the pile alone.)
        b.eval(f"(q => {{ if (q) q.update = () => {{}}; }})({W}.movers.find(m => m.def && m.def.id === 'haz_assistant_6'))")
        for n in names:
            m = THINGS[n]
            if m is None:
                rid = {"stool": "haz_stool_6", "cup": "haz_cup_6"}[n]
                r = f"{W}.movers.find(m => m.def && m.def.id === '{rid}')"
                x = b.eval(f"(m => {{ m.parked = true; m.x = m.mid; m.sprite.setX(m.mid).setAngle(0); return m.mid; }})({r})")
                m = (x - 480) / 48
            print(n, m)
            walk.sweep(b, 6, m, lo=12, hi=76, step=8)
        print("errors:", b.errors[-3:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
