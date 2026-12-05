"""M1 (plan-the-rest §7f, "Deck 6 forward of the trunk"): deck 7's tag kids hit her through the floor on deck 6, and
the rest of its kind. Jumps on the spot along a floor under a thing of the deck above, every half metre, twice over,
and lists whatever hit her; then the tag met on its own deck, to see it still plays.

    python docs/part-11-round-3/deck6/m1_floor_probe.py [name ...]
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt                         # noqa: E402
from playtest import exact_x, floor_y, wait  # noqa: E402

S = "window.__ship"
LUNCH = "?reset&play&did=bb1,lunch,bb_lift"
FLOORS = {  # name: deck jumped on, from, to (m), link, what is above
    "tag": (6, 40.0, 46.5, LUNCH, "deck 7's tag kids (41.3 to 44.6 m)"),
    "papers": (4, 25.5, 43.0, "?reset&play", "deck 5's paperboy's round (26 to 42 m)"),
    "papers_b": (4, 57.0, 72.5, "?reset&play", "deck 5's paperwoman's round (57.5 to 72 m)"),
    "wet": (10, 150.0, 154.0, "?reset&play&cards=all", "deck 11's wet patch and its chair (150.9 to 152.9 m)"),
    # (Row 81, 2026-12-02: the Photo Studio's Viking on deck 6, tried from deck 5 as every new thing is.)
    "viking": (5, 95.0, 101.5, LUNCH, "deck 6's Viking (his walk 95.6 to 100.9 m)"),
    # (Row 82, 2026-12-03: the couple at deck 6's atrium rail, in her way while they talk.)
    "couple": (5, 83.0, 86.0, LUNCH, "deck 6's rail couple (84.3 and 84.7 m)"),
    # (Row 83, 2026-12-03: the Internet Cafe's technician rolling between his desk and the printer's.)
    "tech": (5, 64.5, 71.5, "?reset&play", "deck 6's cafe technician (his chair 65.0 to 70.6 m)"),
    # (Rows 85 and 86, 2026-12-05: deck 6's sleepwalker on his round and his pillows.)
    "sleep": (5, 54.5, 63.5, "?reset&play", "deck 6's sleepwalker (his round 55.4 to 62.65 m)"),
    # (Row 88, 2026-12-05: Magnum's champagne cork on deck 7, its region open by `cork7`.)
    "cork": (6, 108.0, 115.0, "?play&at=cork7", "deck 7's champagne cork (111.2 to 115.0 m; Bliss's fog machine from 115.6 m is deck 6's own)"),
    # (Row 89, 2026-12-05: the two walking the plaque walls on deck 7.)
    "plaques": (6, 82.5, 101.0, "?play&at=atrium", "deck 7's two at the plaques (83.35 to 85.39 m, 97.75 to 99.79 m)"),
}


def jump_at(b, deck, m):
    fy = floor_y(deck)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; {S}.flinchUntil = 0")
    b.eval(f"{S}.spawnAt({{x: {exact_x(m)}, y: {fy}, route: 'inside'}})")
    wait(0.25)
    b.eval(f"{S}.lastMishap = null")
    b.key("space", True)
    hit = None
    for i in range(80):
        if i == 27:
            b.key("space", False)
        b.advance(1 / 60)
        hit = b.eval(f"{S}.lastMishap ? ({S}.lastMishap.id ?? {S}.lastMishap.name ?? JSON.stringify({S}.lastMishap).slice(0, 80)) : null")
        if hit:
            break
    b.key("space", False)
    if hit:
        # (A hit in the air plays its gag on her landing: her mode is still play until then. 2026-12-05.)
        end = pt.now() + 1.5
        while pt.now() < end and b.eval(f"{S}.mode") == "play":
            wait(0.05)
        end = pt.now() + 12
        while pt.now() < end and b.eval(f"{S}.mode") != "play":
            wait(0.2)
        wait(2.4)
    return hit


def tag_on_its_deck(b):
    """She stands in the kids' lane on deck 7 and waits: their laps must bring them into her (27)."""
    b.open(LUNCH, start=None)
    wait(1.0)
    b.eval(f"{S}.spawnAt({{x: {exact_x(43.0)}, y: {floor_y(7)}, route: 'inside'}}); {S}.lastMishap = null")
    wait(0.5)
    b.eval(f"{S}.lastMishap = null")
    end = pt.now() + 20
    hit = None
    while pt.now() < end and not hit:
        wait(0.2)
        hit = b.eval(f"{S}.lastMishap ? ({S}.lastMishap.id ?? {S}.lastMishap.name) : null")
    return hit


def main():
    names = sys.argv[1:] or list(FLOORS)
    b = pt.Browser(stepped=True)
    try:
        for name in names:
            deck, m0, m1, link, what = FLOORS[name]
            b.open(link, start=None)
            wait(1.0)
            b.eval("window.__noRespawnGrace = true")
            found, n = {}, 0
            for rnd in range(2):
                m = m0 + 0.25 * rnd
                while m <= m1:
                    h = jump_at(b, deck, m)
                    n += 1
                    if h:
                        found.setdefault(str(h), []).append(round(m, 2))
                    m += 0.5
            print(f"deck {deck} under {what}: {n} jumps; "
                  + ("nothing hit her" if not found else "; ".join(f"HIT {k} at {v} m" for k, v in found.items())))
        if "tag" in names:
            print("the tag on deck 7, she standing in its lane:", tag_on_its_deck(b) or "NOTHING in 20 s")
        if b.errors:
            print("errors:", b.errors[-3:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
