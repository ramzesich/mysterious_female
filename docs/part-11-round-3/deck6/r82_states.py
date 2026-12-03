"""Row 82, the couple's two states as the user gave them (2026-12-03), from the renderer snapshot at the game's px:
talking face to face a little closer (in her way, full colour), and turned out to us at the same places (washed a little
less than today, drawn in front of her, she passing behind them). Today's two PEOPLE sprites moved by hand in the page;
nothing in the repo changes.

    python docs/part-11-round-3/deck6/r82_states.py [gap px, default 20]
Into docs/part-11-round-3/deck6/r82-states.png (4x): talking | out at today's wash | at 0.75 of it | at 0.6 of it.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, exact_x, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
W = f"{S}.world"


def snap(b, cx):
    b.eval(f"{S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({cx}, {D6 - 60})")
    for _ in range(3):
        b.advance(1 / 60, draw=True)
    v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
    return walk.snap(b).convert("RGB"), v


def main():
    gap = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    x = exact_x(84.3)
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {x + 80}, y: {D6}, route: 'inside'}}); {S}.scareContact = () => false")
        wait(1.5)
        base = b.eval(f"(() => {{ const P = {W}.people, a = P.byId['amb_couple_6_her']; a.washAt = null;"
                      f" return {S}.highlight.figureLevel(a).k; }})()")
        shots = []
        for state, f in (("talk", 0), ("out", 1), ("out", 0.75), ("out", 0.6)):
            her_x = x + 70 if state == "talk" else x + gap / 2 + 2
            b.eval(f"""(() => {{ const s = {S}, P = {W}.people, D = s.DEPTH;
                s.player.body.reset({her_x}, s.player.body.y + s.player.body.height / 2 - 0);
                s.player.setX({her_x}); s.player.setVelocityX(0); s.player.setFlipX({str(state == 'talk').lower()});
                [['amb_couple_6_her', {x}, 1], ['amb_couple_6_him', {x + gap}, -1]].forEach(([id, px, face]) => {{
                    const p = P.byId[id]; p.x = px; p.sprite.setX(px);
                    p.sprite.setFrame(p.meta[{'"stand"' if state == 'talk' else '"front"'}]);
                    p.sprite.setFlipX({'face < 0' if state == 'talk' else 'false'});
                    p.sprite.setDepth({'D.props + 0.05' if state == 'talk' else 'D.player + 0.02'});
                    p.inWay = {str(state == 'talk').lower()};
                    p.washAt = {{ x: px, k: {base} * {f}, wall: {S}.highlight.figureLevel(p).wall }};
                    p.washK = {base} * {f};
                }}); }})()""")
            wait(0.6)
            img, v = snap(b, x + 20)
            sx, fy = x - v[0], D6 - v[1]
            shots.append(img.crop((int(sx - 50), int(fy - 84), int(sx + 50 + gap), int(fy + 4))))
        out = Image.new("RGB", (sum(s.width for s in shots) + 4 * 3, shots[0].height), (255, 255, 255))
        at = 0
        for s in shots:
            out.paste(s, (at, 0))
            at += s.width + 4
        out.resize((out.width * 4, out.height * 4), Image.NEAREST).save(OUT / "r82-states.png")
        print("gap", gap, "today's wash k", base, "errors:", b.eval("window.__errors || []"))
    finally:
        b.close()


if __name__ == "__main__":
    main()
