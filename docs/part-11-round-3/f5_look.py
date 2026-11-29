"""F5 (the user's play, 2026-11-29: "Why Bumbot is seen there on the funnel's horn, when he is supposed to be munching
in the kitchen? Is he placed everywhere at once?"): every picture of Bumbot the game shows at five points of the story,
read from the running game. Run from the repo's root:

    python docs/part-11-round-3/f5_look.py

Prints the list (before the mend: seven places at the start; after it, one at each point)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402

S = "window.__ship"
CATS = f"""(() => {{ const out = []; const walk = (o) => {{ if (o.list) for (const c of o.list) walk(c);
   if (o.texture && o.texture.key === 'bumbot' && o.visible) out.push([Math.round((o.x - 480) / 4.8) / 10, Math.round((416 + 12 * 144 - o.y) / 144 * 10) / 10, o.anims?.currentAnim?.key]); }};
   for (const o of {S}.children.list) walk(o); return out; }})()"""
WHERE = {"bumbot-eat": "the galley's pass (near-catch 1)", "bumbot-asleep": "the Library's trolley (2)", "bumbot-sit": "the glass lift",
         "bumbot-sat": "the funnel's horn", "bumbot-fish": "the pool (5)"}


def main():
    for name, q in (("start", "?reset&play"), ("after-1", "?reset&play&did=bb1"), ("after-2", "?reset&play&did=bb1,bb_lift,bb2"),
                    ("after-5", "?reset&play&did=bb1,bb_lift,bb2,bb3,bb4,bb5"), ("after-horn", "?reset&play&did=bb1,bb_lift,bb2,bb3,bb4,bb5,horn")):
        b = pt.Browser(stepped=True)
        try:
            b.open(q, start=None)
            b.wait(1.5)
            rows = sorted(b.eval(CATS), key=lambda r: -r[1])
            print(f"{name}: " + ("; ".join(f"deck {r[1]:.0f}, {r[0]} m ({WHERE.get(r[2], r[2])})" for r in rows) or "nowhere"))
        finally:
            b.close()


if __name__ == "__main__":
    main()
