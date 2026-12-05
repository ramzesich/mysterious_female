"""Rows 85 and 86, the sleepwalker in the running game (2026-12-05), from the renderer's snapshot, the game's whole view,
10 frames a second:
  watch   his round, she aside
  bump    she walks into him (the bounce, 10f)
  hop     she hops at him (held back, down in front of him)
  cry     her cry: he wakes, stands aside 3 s washed, she walks past in front; he dozes back
  tan     a tangerine rolled at him (it rolls past)
  alarm   she goes into his cabin, E at the clock: it rings, he comes in, lies down; she goes out; 5 s on he comes out
    python docs/part-11-round-3/deck6/r86_play.py <case>  ->  r86-play-<case>.gif (2x); his state printed
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
M = f"{S}.world.movers.find(m => m.def && m.def.id === 'haz_sleeper_6')"


def state(b):
    return b.eval(f"(m => [m.state, Math.round(m.b), m.dir, Math.round({S}.player.x), {S}.route, {S}.mode, ({S}.lastMishap || {{}}).id || ''])({M})")


def wait_state(b, want, limit=40):
    for _ in range(int(limit / 0.05)):
        if state(b)[0] in want:
            return
        b.advance(0.05, draw=False)


def main():
    case = sys.argv[1] if len(sys.argv) > 1 else "watch"
    b = pt.Browser(stepped=True)
    frames = []
    try:
        b.open("?reset&play&did=bb1&tangerines=infinite" if case in ("cry", "tan") else "?reset&play", start=None)
        wait(1.0)
        d = b.eval(f"(m => m.def)({M})")
        b.eval(f"{S}.spawnAt({{x: {d['fwd'] - 150}, y: {D6}, route: 'inside'}})")
        wait(1.0)
        held, secs = None, {"watch": 16, "bump": 7, "hop": 7, "cry": 9, "tan": 6, "alarm": 26}[case]
        if case in ("bump", "hop", "cry", "tan"):
            # (She waits forward of him until he is walking forward at her, then stands 90 px ahead of him.)
            for _ in range(800):
                st = state(b)
                if st[0] == "walk" and st[2] < 0 and st[1] < d["door"] - 20:
                    break
                b.advance(0.05, draw=False)
            b.eval(f"{S}.spawnAt({{x: {state(b)[1] - 110}, y: {D6}, route: 'inside'}})")
            b.advance(0.1, draw=False)
            b.eval(f"{S}.player.setFlipX(false)")
        if case == "alarm":
            b.eval(f"{S}.spawnAt({{x: {d['roomX0'] + 30}, y: {D6}, route: '{d['room']}'}})")
            b.advance(0.5, draw=False)
            b.eval(f"{S}.player.setFlipX(true)")
        phase = 0
        for i in range(secs * 10):
            st = state(b)
            if case == "bump" and i == 2:
                b.key("right", True); held = "right"
            if case == "hop" and i == 2:
                b.key("right", True); held = "right"
            if case == "hop" and i == 3:
                b.key("space", True); b.advance(0.15, draw=False); b.key("space", False)
                b.key("right", False); held = None
            if case == "cry" and i == 3:
                b.key("d", True); b.advance(0.05, draw=False); b.key("d", False)
            if case == "cry" and i == 9:
                b.key("right", True); held = "right"
            if case == "tan" and i == 3:
                b.key("f", True); b.advance(0.05, draw=False); b.key("f", False)
            if case == "alarm":
                if phase == 0 and i == 5:
                    b.key("left", True); b.advance(0.3, draw=False); b.key("left", False)
                    b.key("e", True); b.advance(0.05, draw=False); b.key("e", False); phase = 1
                if phase == 1 and st[0] == "sleep":
                    phase = 2; t_sleep = i
                if phase == 2 and i > t_sleep + 15:
                    b.eval(f"{S}.spawnAt({{x: {d['door']}, y: {D6}, route: '{d['room']}'}})")
                    b.advance(0.2, draw=False)
                    b.key("e", True); b.advance(0.05, draw=False); b.key("e", False); phase = 3
                if phase == 3 and st[4] == "inside":
                    b.eval(f"{S}.spawnAt({{x: {d['door'] - 140}, y: {D6}, route: 'inside'}})"); phase = 4
            if held and st[5] != "play":
                b.key(held, False); held = None
            b.advance(0.1, draw=False)
            frames.append(walk.snap(b))
            if i % 5 == 0:
                print(round(i / 10, 1), st)
        if held:
            b.key(held, False)
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in frames]
    big[0].save(OUT / f"r86-play-{case}.gif", save_all=True, append_images=big[1:], duration=100, loop=0)


if __name__ == "__main__":
    main()
