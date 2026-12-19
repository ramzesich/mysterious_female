"""Deck 4's gangway lobby (60 to 74 m) made again after the user's photo of the real one (the user, 2026-12-19: 4A): the cream enamelled panels and the low ceiling, the heavy side door in them, shut at sea, the
live sky through its two portholes. Its back as one picture, 672 x 128, washed 20%, into assets/ship/gangway/ with gangway.json (src/world/roompicture.js), as Tradewinds' (tools/build_tradewinds.py).
What stands before it (the officer's desk, the bag scanner, its trays, the banner) into assets/source/ship/gw-<name>/ for tools/build_ship_art.py. All from assets/source/gangway/ (cut.py; its README has the jobs).

    python tools/build_gangway.py, then tools/build_ship_art.py and tools/build_ship_map.py"""
import json
import sys
from pathlib import Path

from build_atrium import washed

ROOT = Path(__file__).resolve().parent.parent
OUT, WASH = ROOT / "assets/ship/gangway", 0.20
sys.path.insert(0, str(ROOT / "assets/source/gangway"))
import cut                                                                          # noqa: E402

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    washed(cut.room(), WASH).save(OUT / "room.png")
    json.dump(dict(width=cut.W, height=cut.H, wash=WASH, panes=cut.panes()), open(OUT / "gangway.json", "w"))
    for name, (im, x) in cut.pieces().items():
        d = ROOT / f"assets/source/ship/gw-{name}"
        d.mkdir(exist_ok=True)
        im.save(d / "frame_0.png")
        print(name, im.size, "its middle", x + im.width / 2, "px from 60 m")
    print("wrote assets/ship/gangway/room.png, gangway.json")
