"""Deck 8's lady with the bags (`amb_bagslady`, the atrium's gallery, her walk 84.2 to 90.4 m at 0.7 m/s, 1.8 s at each
end): the six checks of plan-the-rest §7f ("Those who stand in her way") in the running game, before she is made an
obstacle (the user, 2026-12-09: "Yes").

As deck 6's (`deck6_standing.py`): nothing of it in the data. She is replaced in the page by the game's own walking
line of one (`Queue` with `pair`, `hold` 1800, `bounce`: over her head she is clear when her feet are more than 42 px
up; run into, 10f; a load within 62 px or her cry, her back turned), and walked with real keys.

    python docs/part-11-round-3/deck8_bags_checks.py [still] [live] [near] [loads] [pic]
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import wait  # noqa: E402
from build_ship_map import FLOOR_ROW, TILE, exact_x, x_of  # noqa: E402

S, W = "window.__ship", "window.__ship.world"
D8 = FLOOR_ROW[8] * TILE
LINK = "?reset&play&at=party8"
A, Z = 84.2, 90.4


def m_of(x):
    return round((x - exact_x(0)) / 48, 2)


def fresh(b, doors=True):
    b.open(LINK, start=None)
    wait(1.0)
    if doors:
        b.eval(f"{S}.bulkheads.filter(d => Math.abs(d.floor - {D8}) < 8 && !d.lock).forEach(d => {{ d.held = new Set(['check']); {S}.setBulkheadOpen(d, true); }})")


def install(b):
    """Her stand-in: a walking line of one over her own walk, she out of `PEOPLE`."""
    b.eval(f"""(() => {{ const w = {W}, Q = w.movers.find(m => m.def && m.def.id === 'haz_gallery').constructor;
        w.people.byId['amb_bagslady'].gone = true;
        const q = new Q(w, {{ id: 'try_bags', x: {exact_x(A)}, x0: {exact_x(A)}, x1: {exact_x(Z)}, y: {D8}, v: 0.7,
                             who: ['bagslady'], pair: 24, hold: 1800, bounce: true, dy: 0 }});
        w.movers.push(q); w.people.refresh(); }})()""")
    wait(0.2)


LADY = f"{W}.people.byId['try_bags_1']"


def hold_at(b, m):
    """Her stand-in held still at m (facing forward), for the hop's own sweep."""
    q = f"{W}.movers.find(m => m.def && m.def.id === 'try_bags')"
    b.eval(f"(q => {{ q.waitUntil = 1e12; const p = q.people[0]; p.x = {x_of(m)}; p.sprite.setX({x_of(m)}); }})({q})")
    wait(0.1)


def main():
    what = sys.argv[1:] or ["still", "live", "near", "loads", "pic"]
    b = pt.Browser(stepped=True)
    try:
        if "still" in what:
            fresh(b)
            install(b)
            hold_at(b, 87.3)
            print("=== 1. a hop over her, held still at 87.3 m, hands free: every take-off")
            walk.sweep(b, 8, 87.3, lo=12, hi=76, step=4)
        if "live" in what:
            fresh(b)
            install(b)
            print("=== 1/3. a hop over her as she walks (wherever she is in her walk at the take-off)")
            walk.sweep(b, 8, 87.3, live=f"{LADY}.sprite.x", lo=20, hi=76, step=8)
            print("=== 3. run into her, no hop, both ways (what a bounce leaves)")
            for side in (-1, 1):
                b.wait_for(f"{S}.mode === 'play'", timeout=20)
                b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
                x = b.eval(f"{LADY}.sprite.x")
                b.eval(f"{S}.spawnAt({{x: {x + side * 200}, y: {D8}, route: 'inside'}})")
                wait(0.3)
                key = "left" if side > 0 else "right"
                b.key(key, True)
                t0 = b.now()
                hit = None
                while b.now() - t0 < 6:
                    b.advance(1 / 60)
                    s = pt.her(b)
                    if s["hit"]:
                        hit = s["hit"]
                        break
                b.key(key, False)
                b.wait_for(f"{S}.mode === 'play'", timeout=20)
                s = pt.her(b)
                print(f"      {'going aft' if side < 0 else 'going forward'}: {hit or 'no hit'}, then at {s['m']} m")
        if "near" in what:
            fresh(b, doors=False)
            lo, hi = exact_x(A - 2.5), exact_x(Z + 2.5)
            near = b.eval(f"""(() => {{ const s = {S}, w = s.world, out = [], y = {D8};
                const at = (o) => o && Math.abs((o.floor ?? o.y ?? y) - y) < 40;
                s.bulkheads.filter(d => Math.abs(d.floor - y) < 8 && d.x > {lo} && d.x < {hi}).forEach(d => out.push(['door across the deck', d.id, d.x, d.lock ? 'locked' : 'no lock']));
                (w.checkpoints ?? []).filter(c => Math.abs(c.y - y) < 40).forEach(c => out.push(['checkpoint', c.id ?? c.name, c.x, '']));
                (s.lifts ?? []).forEach(l => out.push(['lift', l.id ?? '', l.x, '']));
                w.movers.filter(m => m.def && typeof m.def.x0 === 'number' && Math.abs((m.def.y ?? 0) - y) < 8 && m.def.x1 > {lo} && m.def.x0 < {hi}).forEach(m => out.push(['mover', m.def.id, m.def.x0, m.def.x1]));
                w.movers.filter(m => m.def && typeof m.def.x === 'number' && Math.abs((m.def.y ?? 0) - y) < 8 && m.def.x > {lo} && m.def.x < {hi}).forEach(m => out.push(['mover', m.def.id, m.def.x, '']));
                Object.values(w.people.byId).filter(p => p.sprite && Math.abs(p.sprite.y - y) < 40 && p.sprite.x > {lo} && p.sprite.x < {hi}).forEach(p => out.push(['person', p.id, p.sprite.x, p.def?.layer ?? '']));
                (w.things ?? []).filter(t => Math.abs((t.y ?? 0) - y) < 40 && t.x > {lo} && t.x < {hi}).forEach(t => out.push(['E thing', t.id, t.x, '']));
                return out; }})()""")
            print(f"=== 2/3/5. within 2.5 m of her walk ({A - 2.5} to {Z + 2.5} m), deck 8:")
            for k, i, x, extra in near:
                print(f"      {k}: {i} at {m_of(x) if isinstance(x, (int, float)) else x} m {extra if not isinstance(extra, (int, float)) else 'to ' + str(m_of(extra)) + ' m'}")
            cps = b.eval(f"({S}.world.checkpoints ?? {S}.checkpoints ?? []).filter(c => Math.abs(c.y - {D8}) < 40).map(c => [c.id ?? c.name, c.x])")
            print("      deck 8's lamps:", [(i, m_of(x)) for i, x in cps] if cps else "none found by world.checkpoints")
        if "loads" in what:
            fresh(b)
            install(b)
            for side in (-1, 1):
                b.wait_for(f"{S}.mode === 'play'", timeout=20)
                b.eval(f"{S}.lastMishap = null; {S}.safeUntil = 0")
                x = b.eval(f"{LADY}.sprite.x")
                b.eval(f"{S}.spawnAt({{x: {x + side * 150}, y: {D8}, route: 'inside'}})")
                wait(0.3)
                b.eval(f"if (!{W}.carry) {W}.carryBox.take('pills')")
                wait(0.2)
                key = "left" if side > 0 else "right"
                b.key(key, True)
                t0, res, turned = b.now(), None, False
                while b.now() - t0 < 8:
                    b.advance(1 / 60)
                    s = pt.her(b)
                    turned = turned or b.eval(f"!!{LADY}.aside")
                    if s["hit"]:
                        res = "hit:" + s["hit"]
                        break
                    if (s["x"] - b.eval(f"{LADY}.sprite.x")) * side < -60:
                        res = f"past, {round(b.now() - t0, 1)} s"
                        break
                b.key(key, False)
                s = pt.her(b)
                print(f"=== 4. the pills past her, {'going aft' if side < 0 else 'going forward'}: {res or 'stopped at ' + str(s['m'])}"
                      f"{', the pills still hers' if s['carry'] == 'pills' else ', the pills LOST'}; her back turned: {turned}")
        if "pic" in what:
            from PIL import Image
            d = ROOT / "assets/source/people/bagslady"
            for n in ("stand", "back", "front"):
                im = Image.open(d / f"{n}.png").convert("RGBA")
                bb = im.getbbox()
                print(f"=== 6. {n}.png: {im.size}, drawn {bb}, {bb[3] - bb[1]} px tall")
            clips = sorted(p.name for p in d.iterdir() if p.is_dir())
            print("      her clips:", clips)
        print("errors:", b.errors[-3:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
