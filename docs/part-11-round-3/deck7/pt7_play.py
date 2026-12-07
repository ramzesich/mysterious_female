"""Deck 7's play-test, 7: the VR girl in the game, recorded: her round, a punch from the front, from behind, a tangerine in each.
Into pt7-play.gif and pt7-play.png (2x).

    python docs/part-11-round-3/deck7/pt7_play.py"""
import json
import sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
import playtest as pt
import walk
from playtest import D7, exact_x as X
S = "window.__ship"
Q = f"{S}.world.movers.find(m => m.def?.id === 'haz_vrgirl_7')"
b = pt.Browser(stepped=True)
frames, keep = [], []
st = lambda: json.loads(b.eval(f"JSON.stringify({Q}.state())"))


def rec(secs, every=0.05, stop=None):
    n = 0
    while n * every < secs:
        b.advance(every, draw=False)
        img = walk.snap(b)
        v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
        y = int(D7 - v[1])
        frames.append(img.crop((0, y - 110, 480, y + 12)))
        n += 1
        if stop and stop():
            return True
    return False


def stage(name, extra="", t=6):
    for _ in range(int(t / 0.05)):
        b.advance(0.05, draw=False)
        q = st()
        if q["stage"] == name and (not extra or eval(extra, {}, {"q": q})):
            return True
    print("never", name, extra, st())
    return False


def settle():
    for _ in range(300):
        b.advance(0.05, draw=False)
        if b.eval(f"{S}.mode === 'play' && !{S}.scareFrom && !{S}.isSafe()"):
            return


try:
    b.open("?play&stay&at=arcade7&tangerines=infinite", start=None)
    pt.wait(1.2)
    print("start", st(), b.eval(f"[{S}.player.x, {S}.player.y]"))
    xs = []
    rec(6)
    print("round", st())
    # front
    stage("walk", "q['way'] < 0")
    b.teleport(X(189.9), D7)
    b.key("right", True)
    ok = rec(3, stop=lambda: b.eval(f"!!{S}.lastMishap"))
    b.key("right", False)
    print("front", ok, b.eval(f"JSON.stringify({S}.lastMishap)"), st())
    rec(4.5)
    settle()
    b.eval(f"{S}.lastMishap = null")
    # at her back: she runs past in the breather, stands with her back to the girl
    b.teleport(X(189.0), D7)
    stage("puff")
    q = st()
    b.teleport(q["x"] + 40, D7)
    b.eval(f"{S}.player.setFlipX(false)")
    print("behind?", q)
    rec(7, stop=lambda: b.eval(f"!!{S}.lastMishap"))
    print("back", b.eval(f"JSON.stringify({S}.lastMishap)"), st())
    rec(4)
    settle()
    # tangerine at her fists
    b.teleport(X(189.6), D7)
    b.eval(f"{S}.player.setFlipX(false)")
    stage("walk", "q['way'] < 0")
    b.tap("f")
    rec(2.2)
    print("punched", st(), b.eval(f"JSON.stringify({S}.loose.all.map(t => [Math.round(t.img.x), t.punchedAt ?? 0]))"))
    stage("puff")
    b.teleport(X(190.2) - 10, D7)
    b.eval(f"{S}.player.setFlipX(false)")
    b.tap("f")
    rec(6)
    print("eaten", st())
finally:
    b.close()
pal = frames[10].convert("RGB").quantize(250)
out = [f.convert("RGB").resize((960, 244), 0).quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
out[0].save(HERE / "pt7-play.gif", save_all=True, append_images=out[1:], duration=50, loop=0)
pick = frames[::max(1, len(frames) // 30)][:30]
o = Image.new("RGB", (483 * 3, 125 * 10), "white")
for i, f in enumerate(pick):
    o.paste(f, (i % 3 * 483, i // 3 * 125))
o.save(HERE / "pt7-play.png")
print(len(frames))
