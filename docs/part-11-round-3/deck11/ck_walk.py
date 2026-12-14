"""The cocktail's errand as play has it, walked with real keys (the user, 2026-12-13: "I think it was implemented automatically,
and I never actually tested it"): nothing of the game is changed. A small walker: a held direction, a jump where it is told to,
E at a door across the deck that stops her. A log of what changes (her mode, her load, a hit, where), pictures on the way.

    python docs/part-11-round-3/deck11/ck_walk.py <leg> [...]"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import floor_y, exact_x as X  # noqa: E402
OUT = Path(__file__).resolve().parent / "cocktail"          # (its pictures are made again by the scripts; not kept in the repo)
OUT.mkdir(exist_ok=True)
S, W = "window.__ship", "window.__ship.world"
m = lambda x: round((x - 480) / 48, 2)
STATE = (f"(() => {{ const s = {S}, p = s.player, w = s.world; return {{ x: p.x, y: p.y, mode: s.mode, carry: w.carry?.kind ?? null, "
         f"hit: s.lastMishap ? [s.lastMishap.id, s.lastMishap.name ?? null] : null, alert: s.alert?.visible ? s.alert.text : null, t: s.time.now, "
         f"tan: s.save.tangerines, down: p.body?.blocked.down || p.body?.touching.down, cp: s.save.activated.at(-1) }}; }})()")


class Walker:
    def __init__(self, b):
        self.b, self.last, self.t0 = b, None, None

    def st(self):
        return self.b.eval(STATE)

    def note(self, s, why=""):
        if self.t0 is None:
            self.t0 = s["t"]
        key = (s["mode"], s["carry"], str(s["hit"]), s["alert"], s["cp"], s["tan"])
        if key != self.last or why:
            print(f"  {(s['t'] - self.t0) / 1000:6.1f} s  {m(s['x']):6.1f} m  y {s['y']:.0f}  {s['mode']:8} carry={s['carry']} hit={s['hit']} say={s['alert']} tan={s['tan']} cp={s['cp']} {why}", flush=True)
        self.last = key

    def shot(self, name):
        walk.snap(self.b).save(OUT / f"{name}.png")
        self.note(self.st(), f"[{name}.png]")

    def flame(self, i, way):
        """By a Teppanyaki grill, short of its flame: she runs up, stops, lets it flare, and goes on in the lull after it."""
        f = self.b.eval(f"{W}.data.topdeck.flares[{i}]")
        sgn = 1 if way == "right" else -1
        self.go(way, m(f["x"] - sgn * (f["half"] + 34)), secs=20)
        q = f"{W}.story.flares[{i}].phase({S}.time.now)[0]"
        seen = False
        for k in range(900):
            ph = self.b.eval(q)
            seen = seen or ph == "on"
            if seen and ph == "calm":
                break
            if ph == "on" and not getattr(self, "flared", False):
                self.b.wait(0.3)
                self.shot(f"flame-{way}")
                self.flared = True
            self.b.advance(1 / 60, draw=False)
        self.note(self.st(), f"flame {i}: {'flared' if seen else 'quiet'}, {k} frames stood")
        return self.go(way, m(f["x"] + sgn * (f["half"] + 40)), secs=10)

    def go(self, way, to, jumps=(), shots=(), dashes=(), secs=60, stop_on_hit=True, stop_on_loss=False, hold=0.45, e=True):
        """Run `way` ("left", "right") to the metre `to`: a jump at each metre of `jumps`, a picture at each of `shots` (metre, name)."""
        b, sgn = self.b, 1 if way == "right" else -1
        jumps, shots, dashes = list(jumps), list(shots), list(dashes)
        b.key(way, True)
        up, still, px, t = 0, 0, None, 0
        had = self.st()["carry"]
        res = "there"
        while True:
            s = self.st()
            self.note(s)
            x = m(s["x"])
            if (x - to) * sgn >= 0:
                break
            if stop_on_hit and s["hit"] and s["mode"] in ("scare", "down", "gag", "scripted"):
                res = "hit"
                break
            if stop_on_loss and had and not s["carry"]:
                res = "lost"
                break
            if t > secs:
                res = "time"
                break
            if jumps and (x - jumps[0]) * sgn >= 0 and s["down"]:
                b.key("space", True)
                up = hold
                jumps.pop(0)
            if dashes and (x - dashes[0]) * sgn >= 0:
                b.tap("d")
                dashes.pop(0)
            if shots and (x - shots[0][0]) * sgn >= 0:
                self.shot(shots.pop(0)[1])
            still = still + 1 if px is not None and abs(s["x"] - px) < 0.2 and s["mode"] == "play" else 0
            px = s["x"]
            if still == 12 and e:
                b.tap("e")
                self.note(self.st(), "stopped: E")
            if still > (90 if e else 20):
                res = "stuck"
                break
            b.advance(1 / 60, draw=False)
            t += 1 / 60
            if up > 0:
                up -= 1 / 60
                if up <= 0:
                    b.key("space", False)
        b.key("space", False)
        b.key(way, False)
        self.note(self.st(), f"-> {res}")
        return res


def begin(link="?reset&play"):
    b = pt.Browser(stepped=True)
    b.open(link, start=None)
    b.wait(1.0)
    return b


def region8(b):
    """As she comes onto deck 12 the first time: over the cover onto the aft terrace."""
    pt.enter_region8(b)
    # (Her lamp: the Garden Cafe's, on her way to the sun cover.)
    b.teleport(X(190.5), floor_y(11))
    b.wait(0.4)
    b.hold("right", 0.9)
    b.teleport(X(216.6), floor_y(12))
    b.wait(0.4)
    b.eval(f"{S}.lastMishap = null; {S}.save.tangerines = 20; {S}.refreshHud()")      # (a dash costs one; by region 8 she has many)
    return Walker(b)


def leg_a(w):
    """Deck 12 from the aft terrace forward to the old lady, with nothing in her hands; E at her; on over her, and the midship stairs down."""
    w.shot("a0-terrace")
    w.go("left", 193.5, dashes=(212.0,), secs=90)
    w.flame(1, "left")
    w.flame(0, "left")
    w.go("left", 133.0, secs=90, stop_on_hit=False)
    w.shot("a1-first-sight")
    w.go("left", 130.6, secs=10, stop_on_hit=False)
    w.b.wait(0.8)
    w.shot("a2-wish")
    w.go("left", 125.0, secs=3, stop_on_hit=False)
    w.shot("a3-against-the-bed")
    w.b.tap("e")
    for i in range(6):
        w.b.wait(0.2)
        w.shot(f"a4-e-empty-{i}")


def at(w, deck, metre, way="right", load=None):
    b = w.b
    b.eval(f"(() => {{ const s = {S}; s.lastMishap = null; s.spawnAt({{x: {X(metre)}, y: {floor_y(deck)}, route: 'inside'}}); s.player.setFlipX({str(way == 'left').lower()}); }})()")
    b.wait(1.2)
    if load:
        b.eval(f"{W}.carryBox.take('{load}')")
        b.wait(0.3)
    w.t0 = None


def leg_b1(w):
    """Down to the bar the short way, nothing in her hands: the down key on the walk over the second pool."""
    at(w, 12, 136.0)
    w.b.key("down", True)
    for i in range(10):
        w.b.wait(0.15)
        w.shot(f"b1-drop-{i}")
    w.b.key("down", False)
    w.go("right", 141.0, secs=8)
    w.b.key("space", True); w.b.key("right", True); w.b.wait(0.6); w.b.key("space", False); w.b.key("right", False)
    w.go("right", 155.0, secs=20)
    w.shot("b1-bar")


def leg_b1dry(w):
    """The same over the first pool, drained since near-catch 5, right by the old lady."""
    at(w, 12, 130.2)
    w.b.key("down", True)
    for i in range(12):
        w.b.wait(0.15)
        w.shot(f"b1dry-{i}")
    w.b.key("down", False)
    w.b.wait(2)
    w.shot("b1dry-end")


def leg_b2(w):
    """Over her sunbed and down the midship stairs, then aft along deck 11 by the pools."""
    at(w, 12, 130.6, "left")
    w.go("left", 126.0, jumps=(130.2,), secs=6)
    w.shot("b2-over")
    w.go("left", 110.0, secs=20)
    at(w, 11, 109.5)
    w.go("right", 155.0, jumps=(115.2,), secs=40, stop_on_hit=False)
    w.shot("b2-bar")


def leg_c(w):
    """At the bar: what shows, E, the mojito in her hands."""
    at(w, 11, 152.2)
    w.shot("c0-before")
    w.go("right", 155.3, secs=6)
    w.b.wait(0.5)
    w.shot("c1-at-the-bar")
    w.b.wait(0.8)
    w.shot("c2-pulse")
    w.b.tap("e")
    w.b.wait(0.3)
    w.shot("c3-taken")
    w.go("right", 158.0, secs=6)
    w.shot("c4-carrying")
    w.b.wait(1.2)
    w.shot("c5-still")


def leg_d(w):
    """With the mojito from the bar, the only way that is left: aft, the aft stairs, forward along deck 12, to the old lady."""
    at(w, 11, 155.4, "right", "cocktail")
    r = w.go("right", 199.0, shots=[(164.5, "d1-queue"), (176.0, "d2-buffet")], secs=60)
    w.shot("d3-aft-stairs")
    if r == "hit" or not w.st()["carry"]:
        return
    w.b.hold("up", 3.4)
    w.shot("d4-deck-12")
    w.go("left", 193.5, secs=20)
    w.flame(1, "left")
    w.flame(0, "left")
    w.go("left", 130.6, shots=[(166.6, "d5-engineer"), (151.0, "d6-court"), (147.4, "d7-court")], secs=60, stop_on_loss=True)
    w.b.wait(0.6)
    w.shot("d8-back-at-her")


def leg_e(w):
    """The handing over, 12 pictures a second (hand-over.gif) and every fifth kept; then her tangerines."""
    from PIL import Image
    at(w, 12, 131.2, "left", "cocktail")
    w.go("left", 125.0, secs=3, e=False)
    w.shot("e-before")
    frames = []
    for i in range(96):
        if i == 4:
            w.b.tap("e")
        f = walk.snap(w.b)
        frames.append(f)
        if i % 4 == 0:
            f.save(OUT / f"e{i // 4:02d}.png")
        w.note(w.st())
        w.b.wait(1 / 12 - 1 / 60)
    big = [f.resize((960, 540), Image.NEAREST) for f in frames]
    big[0].save(OUT / "hand-over.gif", save_all=True, append_images=big[1:], duration=80, loop=0)
    w.shot("e-dozing")
    print(w.b.eval(f"JSON.stringify({S}.save.flags.slice(-3))"))
    w.b.tap("e")
    w.b.wait(0.4)
    w.go("left", 126.4, jumps=(130.0,), secs=6, e=False)
    w.shot("e-tangerines")
    w.go("right", 128.4, secs=3, e=False)
    w.shot("e-after")


def leg_f(w):
    """What else she may try with it in her hands: over the sunbed; the second pool's rim; the midship way; the aft lift."""
    at(w, 12, 131.5, "left", "cocktail")
    w.go("left", 126.0, jumps=(130.2,), secs=5, e=False)
    w.shot("f1-hop-at-the-bed")
    at(w, 11, 143.0, "left", "cocktail")
    w.go("left", 133.0, jumps=(140.9,), secs=6, stop_on_loss=True)
    w.b.wait(0.4)
    w.shot("f2-into-the-pool")
    at(w, 12, 137.0, "left", "cocktail")
    w.b.hold("down", 0.6)
    w.shot("f3-down-the-walk")


def leg_g(w):
    """The horn blown before she ever brought it: the bar, the sunbed."""
    w.b.eval(f"{W}.story.P.setFlag('horn')")
    w.b.wait(6)
    at(w, 11, 154.0)
    w.go("right", 155.3, secs=6)
    w.b.wait(0.6)
    w.shot("g1-bar-after-the-horn")
    w.b.tap("e")
    w.b.wait(0.3)
    w.shot("g2-taken-after-the-horn")
    at(w, 12, 130.6, "left", "cocktail")
    w.go("left", 128.5, secs=4)
    w.b.tap("e")
    w.b.wait(0.4)
    w.shot("g3-sunbed-after-the-horn")


if __name__ == "__main__":
    b = begin()
    try:
        w = region8(b)
        for leg in sys.argv[1:]:
            print("==", leg)
            globals()["leg_" + leg](w)
        print(b.eval("window.__errors || []"))
    finally:
        b.close()
