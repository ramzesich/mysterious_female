"""Deck 6's step (5) begins with the six checks of plan-the-rest §7f ("Those who stand in her way") for everyone
standing in her lane on deck 6, in the running game, before anyone is made an obstacle (the user, 2026-11-29: "that
will need the same checks ... we'll do the checks in accordance with their relevant steps").

As deck 5's try-out (`standing_proto.py`): nothing of it in the data. Each standing person is replaced in the page by
the game's own standing line of one (`Queue` with `stand` and `bounce`: over their head she is clear when her feet are
more than 42 px up; run into, 10f; a load within 62 px or her cry, their back turned), and walked with real keys.

Who stands in her lane on deck 6 (`tools/shoot_people.py`, 2026-12-01): the couple at the atrium's rail (84.3 and
85.2 m, from the lunch on), the DJ (121.3 m, behind his booth, the fog machine at its front), the Photo Studio's
photographer (135.5 m) and the model ship's guest (148.3 m). Not in it: the surfer (sat at his desk), the barmaid
(behind her bar; N2 makes her a walker), the theatre's audience (sat), the librarian (the story's).

    python docs/part-11-round-3/deck6_standing.py [single] [couple] [studio] [dj] [model] [loads] [near]
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, her, wait  # noqa: E402

S, W = "window.__ship", "window.__ship.world"
# id of the try-out: (the cast's figures, the people they stand in for)
WHO = {
    "couple": (["atriumwoman", "railman"], ["amb_couple_6_her", "amb_couple_6_him"]),
    "dj": (["dj"], ["amb_dj"]),
    "studio": (["studio"], ["amb_photog_2"]),
    "model": (["modelguest"], ["amb_model_ship"]),
}
LINK = "?reset&play&did=bb1,lunch,bb_lift"


def fresh(b, doors=True):
    """A new game from the lunch on. `doors`: deck 6's doors across the deck held open (a door she opens with E is its
    own matter: check 5), and deck 7's painting kept from meeting her through the floor (a fault of its own, reported)."""
    b.open(LINK, start=None)
    wait(1.0)
    b.eval(f"(m => {{ if (m) m.hitAt = 1e12; }})({W}.movers.find(m => m.constructor.name === 'GalleryPainting'))")
    if doors:
        b.eval(f"{S}.bulkheads.filter(d => Math.abs(d.floor - {D6}) < 8 && !d.lock).forEach(d => {{ d.held = new Set(['check']); {S}.setBulkheadOpen(d, true); }})")


def install(b, names, gone=()):
    """Each try-out a standing line where its people stand (their own x, px), they out of `PEOPLE`. Returns their xs."""
    xs = {}
    for n in names:
        who, orig = WHO[n]
        at = b.eval(f"[{', '.join(f'{W}.people.byId[{o!r}].sprite.x' for o in orig)}]")
        face = b.eval(f"{W}.people.byId[{orig[0]!r}].dir ?? 1")
        gaps = [round(x - at[0]) for x in at]
        b.eval(f"""(() => {{ const w = {W}, Q = w.movers.find(m => m.def && m.def.id === 'haz_gallery').constructor;
            {' '.join(f"w.people.byId[{o!r}].gone = true;" for o in orig)}
            const q = new Q(w, {{ id: 'try_{n}', x: {at[0]}, x0: {at[0]}, x1: {at[-1]} + 10, y: {D6}, v: 0, who: {who!r},
                                 stand: true, gaps: {gaps}, bounce: true, face: {face} }});
            w.movers.push(q); w.people.refresh(); }})()""")
        xs[n] = at
    for orig in gone:
        b.eval(f"(o => {{ if (o) o.gone = true; }})({W}.people.byId['{orig}']); {W}.people.refresh()")
    wait(0.2)
    return xs


def gallery_away(b):
    """The gallery's three out of the picture (for one person's own sweep)."""
    b.eval(f"(q => {{ q.people.forEach(p => {{ p.gone = true; }}); }})({W}.movers.find(m => m.def && m.def.id === 'haz_gallery')); {W}.people.refresh()")


def no_flash(b):
    b.eval(f"{W}.story.flashOf?.forEach(q => {{ q.at = {S}.time.now + 600000; }})")


def fog(b, phase):
    b.eval(f"(f => {{ f.phase = () => ['{phase}', 0.5]; }})({W}.movers.find(m => m.def && m.def.id === 'haz_fog'))")


def hops_two(b, x1, x2, side, a, c, flash=None):
    """Over two in a row (x1 met first, then x2; `side` -1 going aft, 1 going forward): a jump `a` px short of the first,
    then one `c` px short of the second, or the moment she is down if she lands nearer than that. `flash`: the studio's
    flash goes as she lands between them."""
    b.wait_for(f"{S}.mode === 'play'", timeout=20)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0; {S}.flinchUntil = 0")
    b.eval(f"{S}.spawnAt({{x: {x1 + side * (a + 110)}, y: {D6}, route: 'inside'}})")
    wait(0.3)
    no_flash(b)
    key = "left" if side > 0 else "right"
    b.key(key, True)
    stage, landed, t = 0, None, 0
    for i in range(700):
        b.advance(1 / 60)
        x, up, down, mode, hit = b.eval(f"(p => [p.x, {D6} - p.y, p.body.blocked.down || p.body.touching.down, {S}.mode, "
                                        f"{S}.lastMishap?.id ?? null])({S}.player)")
        if hit:
            break
        if stage == 0 and (x - (x1 + side * a)) * side <= 0:
            b.key("space", True); stage = 1; t = i
        elif stage in (1, 3) and i - t == 27:
            b.key("space", False)
        elif stage == 1 and i - t > 12 and down and up < 1:
            stage, landed = 2, x
            if flash:
                b.eval(f"{W}.story.flashOf.forEach(q => {{ q.at = {S}.time.now; }})")
        elif stage == 2 and mode == "play" and down and (x - (x2 + side * c)) * side <= 0:
            b.key("space", True); stage = 3; t = i
        elif stage == 3 and i - t > 12 and down and up < 1:
            break
        if stage == 2 and not flash:
            no_flash(b)
    b.key(key, False)
    b.key("space", False)
    wait(0.3)
    s = her(b)
    past = (s["x"] - x2) * side < -18
    res = ("hit:" + str(s["hit"])) if s["hit"] else ("past both" if past else f"stopped at {s['m']}")
    return res, landed and round((landed - 480) / 48, 2)


def pair_table(b, x1, x2, side, flash=None):
    good, rows = 0, []
    for a in range(36, 61, 6):
        row, landed = [], None
        for c in range(36, 61, 6):
            res, land = hops_two(b, x1, x2, side, a, c, flash)
            landed = landed or land
            row.append("ok " if res == "past both" else "HIT" if res.startswith("hit") else "stp")
            good += res == "past both"
        rows.append((a, landed, row))
    print("      first jump px short | lands at m | second jump 36 42 48 54 60 px short")
    for a, landed, row in rows:
        print(f"      {a:3} | {landed} | {'  '.join(row)}")
    print(f"      {good} of 25 pairs of take-offs get past both")


def walk_past(b, x, side, load, span=200):
    """With `load` in her hands she walks past a standing person at x (px) from 3 m off. What came of it."""
    b.wait_for(f"{S}.mode === 'play'", timeout=20)
    b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
    b.eval(f"{S}.spawnAt({{x: {x + side * 150}, y: {D6}, route: 'inside'}})")
    wait(0.3)
    b.eval(f"if (!{W}.carry) {W}.carryBox.take('{load}')")
    wait(0.2)
    key = "left" if side > 0 else "right"
    b.key(key, True)
    t0 = b.now()
    while b.now() - t0 < 6:
        b.advance(1 / 60)
        s = her(b)
        if s["hit"] or (s["x"] - x) * side < -span / 2:
            break
    b.key(key, False)
    s = her(b)
    return ("hit:" + s["hit"]) if s["hit"] else ("lost the " + load) if s["carry"] != load else \
        (f"past, {round(b.now() - t0, 1)} s" if (s["x"] - x) * side < -60 else f"stopped at {s['m']} m")


def main():
    what = sys.argv[1:] or ["single", "couple", "studio", "dj", "model", "loads", "near"]
    b = pt.Browser(stepped=True)
    try:
        if "single" in what:
            for n in ("studio", "model"):
                fresh(b)
                xs = install(b, [n])
                gallery_away(b)
                no_flash(b)
                print(f"=== 1. {n} alone ({(xs[n][0] - 480) / 48:.2f} m), hands free, nothing near: every take-off")
                walk.sweep(b, 6, (xs[n][0] - 480) / 48, lo=20, hi=76, step=4)
        if "couple" in what:
            fresh(b)
            xs = install(b, ["couple"])
            x1, x2 = xs["couple"]
            print(f"=== 1/2. the couple at the atrium's rail, {(x1 - 480) / 48:.2f} and {(x2 - 480) / 48:.2f} m ({x2 - x1:.0f} px apart): one hop at their middle")
            walk.sweep(b, 6, ((x1 + x2) / 2 - 480) / 48, lo=20, hi=96, step=4)
            for side, (p, q) in ((-1, (x1, x2)), (1, (x2, x1))):
                print(f"=== 2. the couple, two hops in a row, {'going aft' if side < 0 else 'going forward'}")
                pair_table(b, p, q, side)
        if "studio" in what:
            fresh(b)
            xs = install(b, ["studio"])
            x = xs["studio"][0]
            door = b.eval(f"(d => d ? [d.x, d.open] : null)({S}.bulkheads.find(d => Math.abs(d.x - {x}) < 60 && Math.abs(d.floor - {D6}) < 8))")
            print(f"=== 5. the photographer ({(x - 480) / 48:.2f} m): the door across the deck by him: {door and ((door[0] - 480) / 48, 'open' if door[1] else 'shut')}")
            print("=== 3. the studio's flash (132.45 to 134.75 m): going aft it catches her as she lands short of him, and she goes on")
            for k in (132.6, 133.2, 133.8, 134.4):
                b.wait_for(f"{S}.mode === 'play'", timeout=20)
                b.eval(f"{S}.lastMishap = null; {S}.spawnAt({{x: {k * 48 + 480}, y: {D6}, route: 'inside'}})")
                wait(0.3)
                b.eval(f"{W}.story.flashOf.forEach(q => {{ q.at = {S}.time.now; }})")
                wait(0.2)
                posed = b.eval(f"{S}.mode")
                b.wait_for(f"{S}.mode === 'play'", timeout=10)
                no_flash(b)
                gap = round(x - b.eval(f"{S}.player.x"))
                why = pt.walk_to(b, 6, (x - 480) / 48 + 1.2, hops=[(x - 480) / 48 - 48 / 48] if gap > 48 else [], limit=8)
                s = her(b)
                print(f"      flashed at {k} m ({posed} meanwhile), {gap} px short of him after it: "
                      + (f"hit:{s['hit']}" if s["hit"] else "past him" if s["x"] > x + 18 else f"stopped at {s['m']} ({why})"))
            print("=== 3. going forward over him, the flash as she lands")
            for off in (40, 52, 64, 76):
                b.wait_for(f"{S}.mode === 'play'", timeout=20)
                res, land = hops_two(b, x, x - 700, 1, off, 0, flash=True)
                print(f"      jump {off} px short: lands at {land} m; then {res if res.startswith('hit') else 'on her way (no hit)'}")
        if "studiodoor" in what:
            print("=== 5. the photographer out of the shut door at 136.0 m, going forward, as she meets it in play: at the "
                  "door's face E, then back k px from him for a run, then a jump 44 px short (or at once if nearer)")
            for k in (None, 60, 80, 100, 130):
                fresh(b, doors=False)
                xs = install(b, ["studio"])
                x = xs["studio"][0]
                b.eval(f"{S}.lastMishap = null; {S}.spawnAt({{x: {x + 200}, y: {D6}, route: 'inside'}})")
                wait(0.3)
                b.key("left", True)
                for _ in range(240):
                    b.advance(1 / 60)
                    if her(b)["door"]:
                        break
                b.key("left", False)
                wait(0.2)
                face = round(b.eval(f"{S}.player.x") - x)
                b.tap("e")
                wait(0.4)
                if k:
                    b.key("right", True)
                    for _ in range(240):
                        b.advance(1 / 60)
                        if b.eval(f"{S}.player.x") - x >= k:
                            break
                    b.key("right", False)
                    wait(0.3)
                opened = b.eval(f"{S}.bulkheads.find(d => d.id === 'part-door-6-136').open")
                b.key("left", True)
                for _ in range(240):
                    b.advance(1 / 60)
                    if b.eval(f"{S}.player.x") - x <= 44 or her(b)["hit"]:
                        break
                b.key("space", True)
                wait(0.45)
                b.key("space", False)
                wait(1.0)
                b.key("left", False)
                s = her(b)
                print(f"      stopped at the door {face} px aft of him; back to {k or face} px (door {'open' if opened else 'SHUT'}) -> "
                      + (f"hit:{s['hit']}" if s["hit"] else "past him" if s["x"] < x - 18 else f"stopped at {s['m']}"))
        if "studioaft" in what:
            print("=== 5. going aft over the photographer, the door at 136.0 m shut behind him (as in play): every take-off")
            fresh(b, doors=False)
            xs = install(b, ["studio"])
            for off in range(40, 77, 6):
                b.eval(f"{S}.bulkheads.filter(d => d.id === 'part-door-6-136').forEach(d => {S}.setBulkheadOpen(d, false))")
                res = walk.take_off(b, 6, xs["studio"][0], -1, off)
                s = her(b)
                print(f"      {off} px short: {res[0]}, at {s['m']} m, mode {s['mode']}, the door {s['door'] or 'not at her'}")
        if "dj" in what:
            fresh(b)
            xs = install(b, ["dj"])
            x = xs["dj"][0]
            mx = b.eval(f"{W}.movers.find(m => m.def && m.def.id === 'haz_fog').def.x")
            print(f"=== 2/3. the DJ ({(x - 480) / 48:.2f} m) behind his booth, the fog machine (a solid, {(mx - 480) / 48:.2f} m) at its front")
            for ph in ("calm", "on"):
                fog(b, ph)
                print(f"   the fog {ph}:")
                walk.sweep(b, 6, (x - 480) / 48, lo=20, hi=76, step=8)
            fog(b, "calm")
            print("=== 2. the machine and the DJ, two hops in a row")
            for side, (p, q) in ((-1, (mx, x)), (1, (x, mx))):
                print(f"   {'going aft' if side < 0 else 'going forward'}")
                pair_table(b, p, q, side)
        if "model" in what:
            fresh(b)
            xs = install(b, ["model"])
            x = xs["model"][0]
            print(f"=== 2. the model ship's guest ({(x - 480) / 48:.2f} m) with the gallery's three walking aft of him (150.3 m on)")
            walk.sweep(b, 6, (x - 480) / 48, lo=28, hi=76, step=8)
        if "loads" in what:
            fresh(b)
            xs = install(b, ["couple", "dj", "studio", "model"])
            for n in ("couple", "dj", "studio", "model"):
                for side in (-1, 1):
                    x = xs[n][0] if side < 0 else xs[n][-1]
                    print(f"=== 4. the pills past {n}, {'going aft' if side < 0 else 'going forward'}: {walk_past(b, x, side, 'pills')}")
        if "near" in what:
            fresh(b)
            for n, (who, orig) in WHO.items():
                x = b.eval(f"{W}.people.byId[{orig[0]!r}].sprite.x")
                near = b.eval(f"""(() => {{ const s = {S}, out = [];
                    s.bulkheads.filter(d => Math.abs(d.floor - {D6}) < 8 && Math.abs(d.x - {x}) < 120).forEach(d => out.push(['door across', d.id, d.x]));
                    (s.world.checkpoints ?? []).filter(c => Math.abs(c.y - {D6}) < 8 && Math.abs(c.x - {x}) < 120).forEach(c => out.push(['checkpoint', c.id, c.x]));
                    return out; }})()""")
                print(f"=== 5. within 2.5 m of {n} ({(x - 480) / 48:.2f} m): " + (", ".join(f"{k} {i} at {(xx - 480) / 48:.2f} m" for k, i, xx in near) or "no door or lamp"))
        print(b.errors[-3:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
