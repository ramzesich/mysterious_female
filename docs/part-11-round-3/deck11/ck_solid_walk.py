"""With the old lady solid (ck_solid.py's block, in the test only), walked with real keys: can anything get past her before the horn; can she get
to the far side and back; the loads' ways; after the horn."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ck_walk import *  # noqa: E402,F403
from ck_solid import SOLID  # noqa: E402
L = 128.5


def get_past(w):
    """Every jump, every dash-jump, from both sides, in gusts and lulls."""
    b = w.b
    for way, start, offs in (("right", 122.5, (126.7, 126.4, 126.1, 125.8, 125.5, 125.2, 124.9)), ("left", 134.4, (130.3, 130.6, 130.9, 131.2, 131.5, 131.8, 132.1))):
        sg, past, far = (1 if way == "right" else -1), [], 0
        for dash in (False, True):
            for o in offs:
                at(w, 12, start, way)
                b.eval(f"{S}.save.tangerines = 20")
                b.key(way, True)
                j = False
                for i in range(170):
                    s = w.st()
                    if not j and (m(s["x"]) - o) * sg >= 0:
                        if dash:
                            b.tap("d")
                        b.key("space", True)
                        j = True
                    b.advance(1 / 60, draw=False)
                    if s["y"] > 430 or (m(s["x"]) - L) * sg > 1.1:
                        break
                b.key("space", False)
                b.key(way, False)
                s = w.st()
                if (m(s["x"]) - L) * sg > 1.0:
                    past.append((o, dash, m(s["x"]), s["y"]))
        print("  from", way, ":", 2 * len(offs), "tries, past her:", past or "none", flush=True)


def round_to_the_far_side(w):
    """From the engineer's side: down over the second pool, forward along deck 11, up the midship stairs, to her other side; on into Champs."""
    at(w, 12, 131.5, "left")
    w.go("right", 136.0, secs=5, e=False)
    w.b.hold("down", 0.6); w.b.wait(1.0)
    w.note(w.st(), "in the second pool")
    w.b.hold("left", 2.6); w.b.hold(["left", "space"], 0.7); w.b.wait(0.4)
    w.note(w.st(), "out of it")
    w.go("left", 131.6, secs=6)
    w.go("left", 120.3, secs=10)                            # (the first pool, drained: its tank)
    w.note(w.st(), "the first pool's tank")
    w.b.hold(["left", "space"], 0.7); w.b.hold("left", 0.2)
    w.note(w.st(), "out of the tank")
    w.b.wait(5.0)                                           # (the towel war's ladies may have bounced her: back at her lamp)


def by_the_towel_war(w):
    """From the first pool's forward rim past the two ladies, in her dash, to the midship stairs."""
    w.b.eval(f"{S}.save.tangerines = 20")
    at(w, 11, 118.6, "left")
    w.go("left", 110.6, dashes=(118.4,), secs=8)
    w.note(w.st(), "past the towel war")


def far_side(w):
    at(w, 11, 110.6, "left")
    w.go("left", 107.1, secs=8)
    w.b.hold("up", 3.6)
    w.note(w.st(), "up the midship stairs")
    w.go("right", 110.9, secs=9)
    w.go("right", 127.4, secs=15, e=False)
    w.note(w.st(), "at her other side")
    w.shot("solid-other-side")
    w.b.hold("down", 0.6); w.b.wait(1.0)
    w.note(w.st(), "the down key there")
    w.go("right", 130.6, secs=6, e=False)
    w.b.hold(["right", "space"], 0.7); w.b.wait(0.3)
    w.note(w.st(), "back aft on deck 11")
    at(w, 12, 111.0, "left")
    w.go("left", 84.5, secs=20)
    w.b.wait(0.6)
    w.note(w.st(), "by the wedding planner")
    print("   flags", w.b.eval(f"{S}.save.flags.slice(-3).join()"))


def cake_early(w):
    """The cake before the horn: asked for, carried forward, stopped at her; the long way by the lifts."""
    w.b.eval(f"{W}.story.P.setFlag('cake_asked')")
    at(w, 12, 133.0, "left", "cake")
    r = w.go("left", 126.0, secs=6, e=False)
    print("   the cake at her:", r)
    print("   lifts:", w.b.eval(f"JSON.stringify({S}.lifts.filter(l => l.floors.some(f => f.deck === 12)).map(l => [Math.round(l.x / 48 - 10), l.floors.map(f => f.deck).join()]))"))


def loads_by_deck_10(w):
    """A load's way round her by deck 10's hallway: from the aft lobby forward to the midship lift, and from there to her far side."""
    for load in ("cake", "cocktail"):
        at(w, 10, 198.0, "left", load)
        print("  ", load, w.go("left", 108.0, secs=70, stop_on_loss=True), flush=True)
        at(w, 12, 108.0, "right", load)
        print("  ", load, "deck 12, the midship lift to", w.go("right", 127.4, secs=15, e=True, stop_on_loss=True), flush=True)


def after_the_horn(w):
    """The horn's flag: the way is free, with the cake too, both ways."""
    w.b.eval(f"{W}.story.P.setFlag('horn')"); w.b.wait(3)
    w.b.eval(f"{W}.refresh()")
    at(w, 12, 133.0, "left", "cake")
    print("   the cake:", w.go("left", 124.0, secs=8, e=False, stop_on_loss=True))
    w.b.eval(f"{W}.carryBox.drop()")
    at(w, 12, 124.0, "right")
    print("   back:", w.go("right", 133.0, secs=8, e=False))


b = begin()
try:
    w = region8(b)
    print("block", b.eval(SOLID))
    for leg in (get_past, round_to_the_far_side, by_the_towel_war, far_side, cake_early, loads_by_deck_10, after_the_horn):
        print("==", leg.__name__, flush=True)
        leg(w)
    print(b.eval("window.__errors || []"))
finally:
    b.close()
