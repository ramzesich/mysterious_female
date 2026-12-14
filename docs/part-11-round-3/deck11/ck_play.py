"""The old lady as built, with real keys: the wall, the mojito from both sides, the horn's scene, tangerines. ck_play.py [film]"""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ck_walk import *  # noqa: E402,F403
from PIL import Image  # noqa: E402
OL = f"{W}.story.oldLady"
L = 128.5
b = begin()
ol = lambda: b.eval(f"{OL}.state()")


def get_past(w):
    for way, start, offs in (("right", 122.5, (126.6, 126.2, 125.6, 125.0)), ("left", 134.4, (130.4, 130.8, 131.4, 132.0))):
        sg, past = (1 if way == "right" else -1), []
        for dash in (False, True):
            for o in offs:
                at(w, 12, start, way)
                b.eval(f"{S}.save.tangerines = 20")
                b.key(way, True); j = False
                for i in range(150):
                    s = w.st()
                    if not j and (m(s["x"]) - o) * sg >= 0:
                        if dash: b.tap("d")
                        b.key("space", True); j = True
                    b.advance(1 / 60, draw=False)
                b.key("space", False); b.key(way, False)
                past.append(round(m(w.st()["x"]), 2))
        print("  from", way, "ends at", sorted(set(past)))


def tangerines(w):
    for way, marks in (("left", (129.8, 130.2, 131.0, 132.0, 133.0, 134.0)), ("right", (127.2, 126.8, 126.0, 125.0, 124.0, 123.0))):
        for lob in (False, True):
            got = []
            for mk in marks:
                b.eval(f"(l => [...l.all].forEach(t => l.remove(t)))({S}.loose); {S}.save.tangerines = 20")
                at(w, 12, mk, way)
                if lob: b.key("up", True)
                b.tap("f"); b.wait(0.1)
                if lob: b.key("up", False)
                b.wait(3.5)
                got.append(b.eval(f"({S}.loose.all.map(t => Math.round((t.img.x - 480) / 48 * 100) / 100 + (t.resting ? '' : '*')).join() || 'hers')"))
            print("  thrown", way, "lob" if lob else "roll", list(zip(marks, got)))


def mojito(w, start, way, film=None):
    b.eval(f"(P => {{ const i = {S}.save.flags.indexOf('lady'); if (i >= 0) {S}.save.flags.splice(i, 1); delete {S}.save.books[8]; }})()")
    at(w, 12, start, way, "cocktail")
    b.key(way, True)
    frames = []
    last, t = None, 0
    for i in range(1500):
        if i == 90: b.key(way, False); b.tap("e")
        s = w.st(); o = ol()
        k = (o["clip"], s["mode"], s["carry"], o["wall"])
        if k != last: print(f"   {i / 60:5.2f} s  her {m(s['x']):.2f} {s['mode']} {s['carry']}  lady {o['clip']} {o['at']} wall {o['wall']} busy {o['busy']}")
        last = k
        if film and i % 6 == 0: frames.append(walk.snap(b).convert("RGB"))
        else: b.advance(1 / 60, draw=False)
        if i > 200 and o["clip"] == "doze": break
    b.key(way, False)
    print("   ", b.eval(f"JSON.stringify([{S}.save.books, {S}.save.flags.includes('lady')])"), "her", round(m(w.st()["x"]), 2))
    if film:
        big = [f.resize((960, 540), 0) for f in frames]; big[0].save(OUT.parent / film, save_all=True, append_images=big[1:], duration=100, loop=0)


def horn(w, had, film=None):
    b.eval(f"(f => {{ f.includes('engineer') || {W}.story.P.setFlag('engineer'); }})({S}.save.flags)")
    if not had: b.eval(f"(f => {{ const i = f.indexOf('lady'); if (i >= 0) f.splice(i, 1); }})({S}.save.flags)")
    F = b.eval(f"{W}.data.funnel"); cx = b.eval(f"{W}.story.cordAt.x")
    b.eval(f"(() => {{ const s = {S}; s.spawnAt({{x: {cx} + 20, y: {F['y']}, route: 'inside'}}); }})()"); b.wait(1.2); b.tap("e")
    frames, last = [], None
    for i in range(1200):
        o = ol(); s = w.st()
        k = (o["clip"], o["book"], o["visible"])
        if k != last: print(f"   {i / 60:5.2f} s lady {o}")
        last = k
        if film and i % 4 == 0 and 110 < i < 520: frames.append(walk.snap(b).convert("RGB"))
        else: b.advance(1 / 60, draw=False)
        if i > 60 and s["mode"] == "play": break
    print("   horn", b.eval(f"{S}.save.flags.includes('horn')"), "things", b.eval(f"JSON.stringify({W}.things.filter(t => t.id === 'book_8').map(t => [t.x, {W}.shown(t)]))"))
    if film and frames:
        big = [f.resize((960, 540), 0) for f in frames]; big[0].save(OUT.parent / film, save_all=True, append_images=big[1:], duration=67, loop=0)


try:
    w = region8(b)
    film = "film" in sys.argv
    print("== the wall"); get_past(w)
    print("== tangerines"); tangerines(w)
    b.eval(f"(l => [...l.all].forEach(t => l.remove(t)))({S}.loose)")
    print("== the mojito, from aft"); mojito(w, 133.5, "left", "ck-play-1-mojito.gif" if film else None)
    print("== from forward"); mojito(w, 124.0, "right")
    print("== the horn"); horn(w, True, "ck-play-2-horn.gif" if film else None)
    print(b.eval("window.__errors || []"))
finally:
    b.close()
