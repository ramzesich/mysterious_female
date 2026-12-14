"""Two more pieces laid into the running game (nothing of it changed): a tangerine thrown to Washie, washed and tossed back (washie-wash.gif, .png), and
the cafe's two diners at their tables as she walks by (diners.gif, diners.png)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from caf_mock import *  # noqa: E402,F403

CL = ROOT / "assets/source/people"
HE, HER = 9752, 9622
PALM = {2: (62, 53), 3: (62, 51), 4: (62, 51), 10: (62, 51), 11: (59, 50), 12: (54, 47), 13: (57, 52), 14: (53, 47), 15: (55, 51), 16: (56, 53), 17: (53, 48), 18: (52, 47), 19: (55, 51), 20: (61, 50)}
REL, CATCH = 420, 900
STEPS = [(1, 80), (2, 80), (3, 150), (4, 130), (3, 90), (4, 130), (3, 90), (10, 70), (11, 70)] + [(f, 75) for f in (12, 13, 14, 15, 16, 17, 18, 19)] + [(20, 120), (21, 90), (22, 80), (23, 80), (24, 80)]
T0 = CATCH - 160
BACK = T0 + sum(ms for f, ms in STEPS[:[f for f, _ in STEPS].index(21)])
HOME = BACK + 520


def frame(T):
    t = T - T0
    if t < 0:
        return None
    for f, ms in STEPS:
        if t < ms:
            return f
        t -= ms
    return None


def wash(T):
    """(her frame, his (sheet, frame, flip), fruit (x, y, turn) or None, a squirt 0..1 or None, glint 0..1 or None, words)"""
    her = 646 + min(7, int(T / 95)) if T < 760 else 0
    f = frame(T)
    he = ("sing", int(T / 95) % 16, False) if f is None else ("wash", f, True)
    hand = lambda q: (HE - (q[0] - 48), F - (90 - q[1]))
    fruit = None
    if REL <= T < CATCH:
        k = (T - REL) / (CATCH - REL)
        a, b = (HER + 14, F - 52), hand(PALM[3])
        fruit = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k - 4 * 24 * k * (1 - k))
    elif CATCH <= T < BACK:
        fruit = hand(PALM.get(f, PALM[3]))
    elif BACK <= T < HOME:
        k = (T - BACK) / (HOME - BACK)
        a, b = (HE - 18, F - 36), (HER + 6, F - 34)
        fruit = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k - 4 * 26 * k * (1 - k))
    sq = None
    for t0 in (T0 + 310, T0 + 530):
        if t0 <= T < t0 + 190:
            sq = (T - t0) / 190
    return her, he, fruit, sq, (T - BACK) / (HOME + 300 - BACK) if BACK <= T < HOME + 300 else None, "Washie, washie!" if T0 + 250 < T < BACK - 500 else "Happy, happy!" if BACK - 450 < T < HOME + 300 else None


def sheet(b, key, path, w):
    im = Image.open(path)
    put(b, key, washed(im) if key.startswith("d-") else im, 0, 0, 8.3)
    b.eval(f"(() => {{ const t = {S}.textures.get('{key}'); for (let i = 0; i < {im.width // w}; i++) t.add(i, 0, i * {w}, 0, {w}, {im.height}); window.__mock['{key}'].setVisible(false); }})()")


def save(frames, name, ms):
    big = [im.resize((960, 540), 0) for im in frames]
    big[0].save(OUT / f"{name}.gif", save_all=True, append_images=big[1:], duration=ms, loop=0, disposal=1)


def main():
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&at=buffet&did=bb5", start=None)
        b.wait(1.0)
        b.eval(f"{S}.scareContact = () => false")
        lay(b)
        b.eval("window.__mock['m-tiles'].setVisible(true); window.__mock['m-lit'].setVisible(true); window.__washie.setVisible(false)")
        for n in ("sing", "wash"):
            sheet(b, f"s-{n}", CL / "washie-raw/clips" / f"{n}.png", 96)
        for n in ("man", "lady"):
            sheet(b, f"d-{n}", CL / "cafe-diners-raw/clips" / f"{n}.png", 88)
        b.eval(f"{S}.spawnAt({{x: {HER}, y: {F}, route: 'inside'}})")
        b.advance(1.5, draw=False)
        b.eval(f"""(() => {{ const s = {S};
            window.__he = s.add.image({HE}, {F} + 6, 's-sing', 0).setOrigin(0.5, 1).setDepth(8.3); window.__sh = s.add.image({HER}, {F} + 1, 'her', 0).setOrigin(0.5, 1).setDepth(9);
            window.__tan = s.add.image(0, 0, 'tangerine').setDepth(9.1); window.__fx = s.add.graphics().setDepth(9.2); s.worldLayer.add([window.__he, window.__sh, window.__tan, window.__fx]);
            s.popups.list.forEach(p => p.setVisible(false)); s.alert.setVisible(false);
            const p = window.__hp = s.popups.make('speech', () => ({{ x: {HE}, y: {F} - 50, top: {F} - 60 }}), 1);
            return [window.__tan.width, window.__tan.height]; }})()""")
        shots, T = [], 0
        while T < HOME + 700:
            hf, (ks, kf, flip), fr, sq, gl, words = wash(T)
            x, y = (round(fr[0]), round(fr[1])) if fr else (0, 0)
            b.eval(f"""(() => {{ const s = {S}, g = window.__fx; s.player.setAlpha(0); window.__sh.setTexture('her', {hf});
                window.__he.setTexture('s-{ks}', {kf}).setFlipX({str(flip).lower()}); window.__tan.setVisible({str(bool(fr)).lower()}).setPosition({x}, {y}); g.clear();
                const k = {sq if sq is not None else -1};
                if (k >= 0) for (let i = 0; i < 12; i++) {{ const a = Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1, c = Math.abs(Math.sin(i * 78.233) * 12543.123) % 1; if (c > 1.3 - k) continue;
                    g.fillStyle([0x8fd3ff, 0x4d9be6, 0xffffff][i % 3], 1).fillRect({HE} - 10 - Math.round(a * 8), {F} - 43 + Math.round((c * 7) * Math.min(1, k * 2) + k * 2), 1, 1); }}
                const q = {gl if gl is not None else -1};
                if (q >= 0 && {str(bool(fr)).lower()}) {{ const z = Math.floor(q * 12) % 3; g.fillStyle(0xffffff, 1).fillRect({x} + 4 - z, {y} - 5, 2 * z + 1, 1).fillRect({x} + 4, {y} - 5 - z, 1, 2 * z + 1); }}
                const p = window.__hp, t = {json.dumps(words)}; if (t) p.setText(t).setVisible(true); else p.setVisible(false);
                s.cameras.main.stopFollow(); s.cameras.main.centerOn(9680, s.cameras.main.midPoint.y); }})()""")
            shots.append((T, walk.snap(b)))
            T += 50
        save([im for _, im in shots], "washie-wash", 50)
        s = Image.new("RGB", (2 * 808, 3 * 382), (20, 20, 30))
        for i, (t, w) in enumerate(((650, "1 she throws him a tangerine"), (CATCH + 40, "2 he catches it"), (T0 + 400, "3 two squirts"), (T0 + 1150, "4 polished on his shirt"), (BACK + 60, "5 tossed back"), (BACK + 330, "6 glinting"))):
            im = min(shots, key=lambda q: abs(q[0] - t))[1]
            c = im.crop((110, 46, 378, 172)).resize((804, 378), 0)
            label(c, w)
            s.paste(c, (i % 2 * 808, i // 2 * 382))
        s.save(OUT / "washie-wash.png")

        # The diners: the man's chair 3 px forward, as he was drawn; the coffee cups off their tables.
        xs = (int(X(162.0)), int(X(164.6)))
        b.eval(f"""(() => {{ const s = {S}; window.__he.setVisible(false); window.__tan.setVisible(false); window.__fx.clear(); window.__hp.setVisible(false);
            for (const o of s.worldLayer.list) {{ if (o.texture?.key === 'people' && o.tintMode === Phaser.TintModes.FILL) o.setVisible(false); if (/^coffee-cup/.test(String(o.frame?.name)) && o.x > 8200 && o.x < 8400) o.setVisible(false); }}
            window.__mock['m-chair0a'].x -= 3;
            window.__dm = s.add.image({xs[0]}, {F} + 8, 'd-man', 0).setOrigin(0.5, 1).setDepth(3.18); window.__dl = s.add.image({xs[1]}, {F} + 8, 'd-lady', 0).setOrigin(0.5, 1).setDepth(3.18); s.worldLayer.add([window.__dm, window.__dl]); }})()""")
        b.eval(f"{S}.spawnAt({{x: 8330, y: {F}, route: 'inside'}})")
        b.advance(1.5, draw=False)
        man = [(0, 260), (1, 100), (2, 90), (3, 140), (4, 100), (5, 120), (6, 110), (7, 110), (8, 110), (9, 120)] + [(14, 130), (13, 130)] * 5
        lady = [(0, 900), (1, 120), (2, 120), (3, 130), (4, 130), (5, 500), (6, 500), (8, 130), (9, 130), (10, 130), (11, 130), (12, 130), (13, 130), (14, 150), (15, 150), (0, 1000)]
        def at(steps, t):
            t %= sum(m for _, m in steps)
            for f, m in steps:
                if t < m:
                    return f
                t -= m
        out = []
        for k in range(84):
            t = k * 70
            hx = 8200 + max(0, t - 900) / 1000 * 136
            run = f"'her', {17 + int(t / 75) % 8}" if t > 900 else "'her', 0"
            b.eval(f"(() => {{ const s = {S}; s.player.setAlpha(0); window.__sh.setTexture({run}).setPosition({round(hx)}, {F} + 1).setVisible(true); window.__dm.setFrame({at(man, t)}); window.__dl.setFrame({at(lady, t)}); s.cameras.main.stopFollow(); s.cameras.main.centerOn({max(8330, round(hx))}, s.cameras.main.midPoint.y); }})()")
            out.append(walk.snap(b))
        save(out, "diners", 70)
        c = out[4].crop((100, 80, 345, 172)).resize((1225, 460), 0)
        c.save(OUT / "diners.png")
        print("errors:", b.eval("window.__errors || []"), BACK, HOME)
    finally:
        b.close()


if __name__ == "__main__":
    main()
