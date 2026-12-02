"""Every necessary way and every delivery's way against the things of the fill (the Design session, 2026-12-02; reads
only): what stands on each leg as built, what the approved plan adds there, and what today's proposal adds there.
Run from the repo:  python docs/part-11-round-3/deck6-forward/routes.py"""
import json
import sys
import pathlib

ROOT = pathlib.Path.cwd()
sys.path.insert(0, str(ROOT / "tools"))
import check_corridors as C      # noqa: E402  (the ship as built)

PLAN = json.loads((ROOT / "docs" / "part-11-round-3" / "whole-ship-plan.json").read_text(encoding="utf-8"))
# Today's proposal with the user's answers (2026-12-02): 82 the couple one hop; both robots bounce her; 90 a plaque to
# read (a place, nothing in her way); deck 9's corridor a placeholder (nothing known yet).
TODAY = [
    (6, 115.35, 115.95, "80 the DJ's flight case (a hop)"),
    (6, 97.2, 101.2, "81 the Viking"),
    (6, 84.2, 85.4, "82 the couple at the rail, one hop"),
    (6, 72.9, 73.6, "L10 a checkpoint"),
    (6, 65.6, 70.9, "83 the rolling chair"),
    (6, 70.6, 72.6, "84 the toner"),
    (6, 59.4, 60.0, "85 the pillow (a hop)"),
    (6, 51.5, 58.0, "86 the sleepwalker"),
    (6, 40.9, 42.9, "87 the water pistol"),
    (6, 24.6, 46.0, "deck 6's robot, bouncing her (its lane to 46 m)"),
    (7, 110.9, 112.4, "88 the champagne cork"),
    (7, 83.0, 86.5, "89 at the plaques (forward wall)"),
    (7, 97.0, 100.5, "89 at the plaques (aft wall)"),
    (7, 89.2, 89.9, "90 a plaque to read close"),
    (7, 208.5, 216.5, "91 the ice-cream seller"),
    (7, 219.3, 219.9, "92 a dropped scoop"),
    (7, 228.1, 228.5, "93 the lighting man"),
    (9, 30.5, 50.0, "deck 9's robot, bouncing her; the placeholder"),
]
SM = C.SM
# (name, [(deck, from, to)], her load or "")
WAYS = [
    ("Region 1: her door to near-catch 1", [(3, 90.0, 95.6), (4, 95.6, 75.3), (5, 79.0, 250.6)], ""),
    ("The lunch, by the forward stairs", [(5, 249.4, 79.0), (4, 75.3, 65.6)], "lunch"),
    ("The lunch, by the midship stairs", [(5, 249.4, 107.0), (4, 103.3, 65.6)], "lunch"),
    ("The lunch, by the aft stairs", [(5, 249.4, 199.0), (4, 195.3, 65.6)], "lunch"),
    ("Region 2: the gangway to the midships trunk (deck 4, or deck 5)", [(4, 65.6, 125.2), (5, 79.0, 125.2)], ""),
    ("Region 2: deck 6 from the trunk to near-catch 2", [(6, 125.2, 195.0)], ""),
    ("Region 3: the theatre to near-catch 3", [(6, 195.0, 250.7)], ""),
    ("The pills: his cabin, the aft stairs, the aisle", [(4, 240.2, SM), (4, SM, 195.3), (5, 199.0, 195.3), (6, 195.3, 248.5)], "pills"),
    ("Region 4's way in, by the trunk's door in Bliss (deck 6)", [(6, 248.5, 118.17)], ""),
    ("Region 4's way in, by the trunk's door in Magnum's (deck 7)", [(6, 248.5, 195.3), (7, 199.0, 118.17)], ""),
    ("Region 4: deck 9 from the trunk to the linen room and the steward's cart", [(9, 118.17, 115.6), (9, 118.17, 186.0)], ""),
    ("Region 5: deck 8 from the shaft's drop to cabin 8206 and out", [(8, 66.2, 41.4), (8, 66.2, 82.0)], ""),
    ("Region 6: the forward stairs' lobbies up to deck 11", [(8, 74.0, 82.0), (9, 74.0, 82.0), (10, 74.0, 82.0), (11, 74.0, 82.0)], ""),
    ("Region 6: deck 11 from the forward lobby to the Great Outdoors", [(11, 79.0, 244.0)], ""),
    ("The kid's cone: the machine to the kid", [(11, 219.7, 146.0)], "cone"),
    ("The canister: the cold room to the machine", [(11, 185.4, 219.7)], "canister"),
    ("Region 8: deck 12 from the aft terrace to Champs", [(12, 220.0, 82.0)], ""),
    ("The cocktail, by the midship stairs", [(11, 155.4, 107.0), (12, 103.3, 128.5)], "cocktail"),
    ("The cocktail, by the aft stairs", [(11, 155.4, 199.0), (12, 195.3, 128.5)], "cocktail"),
    ("The coffee, by the aft stairs", [(11, 212.4, 199.0), (12, 195.3, 166.2)], "coffee"),
    ("The cake: Cagney's to the wedding planner", [(12, 167.8, 83.2)], "cake"),
    ("Region 9: deck 12's forward lobby and chapel; down the forward stairs", [(12, 82.0, 67.0), (11, 74.0, 82.0), (10, 74.0, 82.0)], ""),
    ("Region 9: deck 10 forward to the bridge and near-catch 6", [(10, 74.0, 25.0)], ""),
    ("The walk home with Bumbot: the mooring deck to cabin 8206", [(7, 0.5, 79.0), (8, 82.0, 41.4)], "Bumbot"),
    ("The vase (optional)", [(8, 193.0, 115.6)], "vase"),
    ("The tea (optional)", [(10, 113.2, 187.6)], "tea"),
    ("The pillows (optional)", [(9, 205.2, 243.6)], "pillows"),
]


def on(deck, a, b, lo, hi):
    return min(max(a, b), hi) - max(min(a, b), lo) > 0.05


total_today = 0
for name, legs, load in WAYS:
    built, planned, today = [], [], []
    for deck, a, b in legs:
        for t in C.things:
            if t.deck == deck and t.cls != "X" and on(deck, a, b, *t.span):
                built.append(t.id)
        for q in PLAN:
            if q["deck"] == deck and deck != 6 and not q.get("added"):
                lo, hi = q["body"][0] - q.get("pad", 0), q["body"][1] + q.get("pad", 0)
                if on(deck, a, b, lo, hi):
                    planned.append(q["id"])
        for d, lo, hi, what in TODAY:
            if d == deck and on(deck, a, b, lo, hi):
                today.append(what)
    total_today += len(today)
    print(f"{name}" + (f"  [with the {load}]" if load else ""))
    print("    legs: " + "; ".join(f"deck {d} {a:g} to {b:g}" for d, a, b in legs))
    print(f"    built on it: {len(set(built))}   the approved plan adds: {', '.join(dict.fromkeys(planned)) or 'nothing'}")
    print(f"    TODAY'S PROPOSAL ADDS: {', '.join(today) or 'nothing'}")
print()
print("today's rows met on any of these ways:", total_today)
