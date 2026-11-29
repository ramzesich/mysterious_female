"""The user, 2026-11-29: "I wanted to turn them into an obstacle [the photographer and one of his two] ... the cleaning
lady, the greeting person at the restaurant, and basically all who were standing there. Just let's check that this
change still doesn't break the routes with loads, or at all."

A try-out in the running game, nothing of it in the data: each of deck 5's standing people is replaced in the page by a
standing line of one who bounces her (the game's own `Queue` with `stand` and `bounce`: over their head she is clear,
with a load near they turn their back), and the routes are walked with real keys. Run from the repo's root:

    python docs/part-11-round-3/standing_proto.py [single] [pocket] [cleaner] [boy] [lunch]
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D5, HOP, ONTO, carrying, exact_x, flight_feet, her, stairs_to, wait, wait_flag, wait_js, walk_to, go  # noqa: E402

S, W = "window.__ship", "window.__ship.world"
# (id of the try-out, the cast's figure, metres, the person it stands in for)
WHO = {
    "photographer": ("photographer", 87.9, "blk_photographer"),
    "him": ("gentleman", 90.4, "amb_poser_him"),
    "her": ("lady", 91.2, "amb_poser_her"),
    "cleaner": ("cleaner", 106.1, "blk_cleaner"),
    "boy": ("rc_boy", 129.3, "amb_rc_boy"),
    "host": ("maitre", 205.3, "amb_host"),
}


def install(b, names, gone=()):
    for n in names:
        who, m, orig = WHO[n]
        b.eval(f"""(() => {{ const s = {S}, w = s.world, Q = w.movers.find(m => m.def && m.def.id === 'haz_line_5').constructor;
            const o = w.people.byId['{orig}']; if (o) o.gone = true;
            const q = new Q(w, {{ id: 'try_{n}', x: {exact_x(m)}, x0: {exact_x(m)}, x1: {exact_x(m)} + 10, y: {D5}, v: 0, who: ['{who}'], stand: true,
                                 gaps: [0], bounce: true, face: o ? o.dir : 1 }});
            w.movers.push(q); w.people.refresh(); }})()""")
    for orig in gone:
        b.eval(f"(o => {{ if (o) o.gone = true; }})({W}.people.byId['{orig}']); {W}.people.refresh()")
    wait(0.2)


def no_flash(b):
    b.eval(f"{W}.story.flashOf?.forEach(q => {{ q.at = {S}.time.now + 600000; }})")


def fresh(b, link="?reset&play&at=atrium-floor"):
    b.open(link, start=None)
    wait(1.0)


def run_pair(b, x1, x2, a, c, flash=False):
    """Going aft over two standing people at x1 and x2 (px): a jump `a` px short of the first, then one `c` px short of
    the second, or the moment she is down if she lands nearer than that. `flash`: the photographer's flash goes as she
    lands between them (her pose, a second), and she goes on from a standstill."""
    b.wait_for(f"{S}.mode === 'play'", timeout=20)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; {S}.flinchUntil = 0")
    b.eval(f"{S}.spawnAt({{x: {x1 - a - 110}, y: {D5}, route: 'inside'}})")
    wait(0.3)
    no_flash(b)
    b.key("right", True)
    stage, landed, posed = 0, None, False
    for i in range(600):
        b.advance(1 / 60)
        s = b.eval(f"(p => [p.x, {D5} - p.y, p.body.blocked.down || p.body.touching.down, {S}.mode, {S}.lastMishap?.id ?? null])({S}.player)")
        x, up, down, mode, hit = s
        if hit:
            break
        if stage == 0 and x >= x1 - a:
            b.key("space", True); stage = 1; t = i
        elif stage == 1 and i - t == 27:
            b.key("space", False)
        elif stage == 1 and i - t > 12 and down and up < 1:
            stage, landed = 2, x
            b.key("space", False)
            if flash and not posed:
                posed = True
                b.eval(f"{W}.story.flashOf.forEach(q => {{ q.at = {S}.time.now; }})")
        if stage == 2 and mode == "play" and down and x >= x2 - c:
            b.key("space", True); stage = 3; t = i
        elif stage == 3 and i - t == 27:
            b.key("space", False)
        elif stage == 3 and i - t > 12 and down and up < 1:
            break
        if stage == 2:
            no_flash(b) if not flash else None
    b.key("right", False)
    b.key("space", False)
    wait(0.3)
    s = her(b)
    return ("hit:" + str(s["hit"])) if s["hit"] else ("past both" if s["x"] > x2 + 18 else f"stopped at {s['m']}"), landed and round((landed - 480) / 48, 2)


def main():
    what = sys.argv[1:] or ["single", "pocket", "cleaner", "boy", "lunch"]
    b = pt.Browser(stepped=True)
    try:
        if "single" in what:
            print("=== one standing person, hands free (the host's place, nothing near): every take-off")
            fresh(b)
            install(b, ["host"])
            walk.sweep(b, 5, 205.3, lo=20, hi=76, step=4)
        if "pocket" in what:
            for second in ("him", "her"):
                fresh(b)
                install(b, ["photographer", second], gone=["amb_poser_him", "amb_poser_her"])
                x1, x2 = exact_x(87.9), exact_x(WHO[second][1])
                for flash in (False, True):
                    print(f"=== the photographer (87.9 m) and the one he photographs at {WHO[second][1]} m, going aft, hands free"
                          + (", the flash catching her between them" if flash else ", no flash"))
                    good = 0
                    rows = []
                    for a in range(36, 61, 6):
                        row = []
                        for c in range(36, 61, 6):
                            res, landed = run_pair(b, x1, x2, a, c, flash)
                            row.append("ok " if res == "past both" else "HIT" if res.startswith("hit") else "stp")
                            good += res == "past both"
                        rows.append((a, landed, row))
                    print("      first jump px short | lands at | second jump 36 42 48 54 60 px short")
                    for a, landed, row in rows:
                        print(f"      {a:3} | {landed} | {'  '.join(row)}")
                    print(f"      {good} of 25 pairs of take-offs get past both")
        if "cleaner" in what:
            fresh(b)
            install(b, ["cleaner"])
            mop = f"{W}.movers.find(m => m.def && m.def.id === 'haz_mop_5')"
            for phase in ("dry", "wet"):
                b.eval(f"(q => {{ q.phase = () => ['{phase}', 0.3]; q.state = '{phase}'; }})({mop})")
                print(f"=== the cleaner (106.1 m), her floor {phase} (103.7 to 105.3 m), hands free")
                walk.sweep(b, 5, 106.1, lo=28, hi=64, step=6)
        if "boy" in what:
            fresh(b)
            install(b, ["boy"])
            car = f"{W}.movers.find(m => m.def && m.def.id === 'haz_car_5')"
            print("=== the boy (129.3 m) in his car's run (127.6 to 132.0 m), going aft from the trunk's door, hands free")
            for rule, cond in (("at once", "true"),
                               ("when the car is aft of him, going aft", f"(c => c.x > {exact_x(130.3)} && c.way > 0)({car})"),
                               ("when the car has just passed her, going forward", f"(c => c.x < {exact_x(127.9)} && c.way < 0)({car})")):
                res = []
                for k in range(8):
                    b.wait_for(f"{S}.mode === 'play'", timeout=20)
                    b.eval(f"{S}.lastMishap = null; {S}.spawnAt({{x: {exact_x(126.0)}, y: {D5}, route: 'inside'}})")
                    wait(0.3 + 0.37 * k)
                    wait_js(b, cond, 12)
                    why = walk_to(b, 5, 133.5, hops=[129.3 - 48 / 48], live_hops=[(f"{car}.x", 44)], limit=20)
                    res.append(why or "past")
                print(f"      she sets off {rule}: {sum(r == 'past' for r in res)} of 8 get past; the rest: {sorted(set(r.split(' at')[0] for r in res if r != 'past'))}")
        if "lunch" in what:
            print("=== the lunch from the pass forward along deck 5 to the forward stairs, every one of them standing in her way")
            b.open("?reset&play", start=None)
            wait(0.8)
            go(b, 5, 244)
            b.hold("right", 1.6)
            wait_flag(b, "bb1")
            walk_to(b, 5, 249.1)
            b.tap("e")
            wait(0.4)
            install(b, ["host", "boy", "cleaner", "photographer", "him"], gone=["amb_poser_her"])
            plates = sorted(b.eval(f"{W}.movers.filter(m => m.def && /^haz_trays_5/.test(m.def.id)).map(m => m.def.x)"), reverse=True)
            _, (hx, hy) = flight_feet("stairs-forward-4-5")
            mv = lambda mid: f"{W}.movers.find(m => m.def && m.def.id === '{mid}')"
            solid = lambda sid: (b.eval(f"{W}.solids.find(t => t.id === '{sid}').zone.x") - 480) / 48
            fl, car, mop = mv("haz_flare_5"), mv("haz_car_5"), mv("haz_mop_5")
            lull = f"(f => f.phase({S}.time.now)[0] === 'calm' && {S}.time.now < f.coolUntil - 2000)({fl})"
            coming = f"(c => c.way > 0 && {S}.time.now >= c.haltUntil && c.x > {exact_x(128.6)} && c.x < {exact_x(130.6)})({car})"
            dry = f"(q => q.state === 'dry' && q.phase({S}.time.now)[1] < 0.7)({mop})"
            why = walk_to(b, 5, (hx + 4 - 480) / 48, limit=240, excuse=["haz_waiter"],
                          hops=[(x - 480) / 48 + HOP for x in plates] + [solid("haz_wine_5") + ONTO, solid("haz_bag_5") + ONTO],
                          waits=[(160.9, lull, 20), (132.9, coming, 20), (106.9, dry, 12)], live_hops=[(f"{car}.x", 44)])
            print("      ", repr(why) or "''", "carrying", carrying(b), "at", her(b)["m"], "m")
        print(b.errors[-3:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
