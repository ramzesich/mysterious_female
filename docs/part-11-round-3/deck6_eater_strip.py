"""Deck 6's inside strip with the people who will eat hidden (the photographer, the model ship's guest, the gallery's
three), so that their eating clips can be previewed where they stand (deck6_preview.py). Into the test folder's walk/
deck6-noeaters-strip.png.    python docs/part-11-round-3/deck6_eater_strip.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402

WHO = ["studio", "modelguest", "gallery_a", "gallery_b", "gallery_e"]
HIDE = ("{ const W = window.__ship.world; for (const p of W.people.list) if (%s.includes(p.who)) "
        "for (const o of [p.sprite, ...(p.items || [])]) { o.setAlpha(0); o.setVisible(false); o.update = () => {}; } "
        "for (const o of window.__ship.children.list) if (o.hlOf && %s.includes(o.hlOf.who)) o.setAlpha(0); }") % (WHO, WHO)


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        b.wait(1.0)
        b.eval(HIDE.replace("'", '"'))
        b.eval("window.__ship.player.setAlpha(0)")
        raw = walk.panorama(b, 6, 117, 250)
        raw.save(walk.OUT / "deck6-noeaters-strip.png")
        print(walk.OUT / "deck6-noeaters-strip.png")
    finally:
        b.close()


if __name__ == "__main__":
    main()
