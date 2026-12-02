"""Deck 6's fill as built (part 11's third round, step 5; the preview approved 2026-12-02): each new thing recorded in the
running game at game px (the renderer's snapshot), a GIF a place, 2x, for the self-check and for the user, beside the
approved preview's GIFs (docs/part-11-round-3/deck6/p-*.gif). She stands out of the shot on its deck (inside 6 m
forward of it, the view held on deck 6; outside 9 m aft), and nothing can hit her (`scareContact` emptied).

    python docs/part-11-round-3/deck6_fill_check.py [name ...]
Into docs/part-11-round-3/deck6/b-<name>.gif (and a still of its first frame, b-<name>.png).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

OUT = Path(__file__).resolve().parent / "deck6"
S, W = "window.__ship", "window.__ship.world"
X = lambda m: m * 48 + 480  # noqa: E731

# name: (route, the shot's middle m, frames, s a frame)
PLACES = {
    "shop": ("inside", 127.4, 1, 0.1),
    "studio": ("inside", 136.0, 30, 0.14),
    "gallery": ("inside", 154.9, 90, 0.1),
    "dust": ("inside", 163.0, 70, 0.1),
    "stool": ("inside", 171.0, 50, 0.1),
    "assistant": ("inside", 177.4, 80, 0.1),
    "usher": ("inside", 216.1, 190, 0.1),
    "cup": ("inside", 222.75, 50, 0.1),
    "popcorn2": ("inside", 232.5, 60, 0.1),
    "binoculars": ("promenade", 103.0, 1, 0.1),
    "deckhand": ("promenade", 151.5, 40, 0.1),
    "reader": ("promenade", 173.5, 75, 0.1),
    "walkers": ("promenade", 199.0, 120, 0.1),
}


def record(b, name):
    route, m, n, dt = PLACES[name]
    if route == "inside":
        b.eval(f"{S}.spawnAt({{x: {X(m - 6)}, y: {D6}, route: 'inside'}})")
    else:
        b.eval(f"{S}.spawnAt({{x: {X(m + 9)}, y: {D6}, route: 'promenade'}})")
    wait(0.8)
    b.eval(f"(() => {{ const s = {S}, c = s.cameras.main; {'s.viewOverride = 6;' if route == 'inside' else ''} c.stopFollow(); "
           f"c.centerOn({X(m)}, {D6 - 70}); s.player.setAlpha(0); }})()")
    wait(1.0)
    frames = []
    for i in range(n):
        b.advance(dt, draw=False)
        frames.append(walk.snap(b))
    big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in frames]
    big[0].save(OUT / f"b-{name}.png")
    if n > 1:
        big[0].save(OUT / f"b-{name}.gif", save_all=True, append_images=big[1:], duration=int(dt * 1000), loop=0)
    print(name, OUT / f"b-{name}.{'gif' if n > 1 else 'png'}")
    b.eval(f"(() => {{ const s = {S}; s.viewOverride = null; s.player.setAlpha(1); s.cameras.main.startFollow(s.player); }})()")


def main():
    names = sys.argv[1:] or list(PLACES)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        # (Nothing meets her while she waits out of the shot: deck 5's car met her under the shop.)
        b.eval(f"{S}.scareContact = () => false")
        for name in names:
            record(b, name)
        print("errors:", b.errors[-5:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
