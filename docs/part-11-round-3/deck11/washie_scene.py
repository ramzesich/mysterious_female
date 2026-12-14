"""The first meeting by the lifts, laid into the running game (nothing of the game changed), every moment a function of one clock T (ms):
she runs in, he sings alone; she stops, her hands out, two squirts; she rubs them; both turn to us and wiggle, each with the whole line; she is free.
washie-scene.gif (the game's view), washie-scene.png (its moments, labelled)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from caf_mock import *  # noqa: E402,F403

CL = ROOT / "assets/source/people/washie-raw/clips"
HE, HER = 9752, 9702
STOP = 1150                                     # she is taken
FREE = STOP + 3150
END = FREE + 1150
RUN = 136
LINE = "Washie, washie, happy, happy!"


def pick(T, steps, t0):
    """The frame of a schedule [(frame, ms), ...] at T."""
    t = T - t0
    for f, ms in steps:
        if t < ms:
            return f
        t -= ms
    return steps[-1][0]


def at(T):
    """(her: sheet, frame, x; his: sheet, frame, flip; puff 0..1 or None; her words, his words; sparkle 0..1 or None)"""
    sing = ("sing", int(T / 95) % 16, False)
    if T < STOP:
        x = HER - (STOP - T) / 1000 * RUN
        return ("run", int(T / 75) % 8, x), sing, None, None, "Washie, washie!" if 80 < T < 620 else "Happy, happy!" if 660 < T < STOP else None, None
    t = T - STOP
    if t < 1780:
        her = ("her-rub", pick(t, [(0, 60), (1, 80), (2, 80), (3, 180), (4, 160), (5, 160), (6, 170)] + [(f, 70) for f in (8, 9, 10, 11, 12, 13, 14, 15, 16, 17)] + [(19, 90), (20, 400)], 0), HER)
    elif t < 3150:
        her = ("her-wiggle", pick(t, [(1, 80)] + [(f, 92) for f in range(2, 15)] + [(15, 90)], 1780), HER)
    else:
        return ("run", int(T / 75) % 8, HER + (t - 3150) / 1000 * RUN), ("sing", int((t - 3150) / 95) % 16, False), None, None, None, (t - 3150) / 600 if t < 3750 else None
    if t < 90:
        he = sing
    elif t < 1330:
        he = ("squirt", pick(t, [(0, 70), (1, 70), (2, 70), (3, 110), (4, 60), (6, 180), (4, 80), (6, 200), (13, 90), (14, 80), (15, 80), (0, 400)], 90), True)
    elif t < 1780:
        he = ("sing", int((t - 1330) / 95) % 16, False)
    else:
        he = ("wiggle", pick(t, [(1, 80)] + [(f, 92) for f in range(2, 15)] + [(1, 90)], 1780), False)
    puff = (t - 470) / 200 if 470 <= t < 670 else (t - 750) / 220 if 750 <= t < 970 else None
    both = t >= 1780
    return her, he, puff, LINE if both else None, LINE if both else None, None


def main():
    b = pt.Browser(stepped=True)
    frames = []
    try:
        b.open("?reset&play&at=buffet&did=bb5", start=None)
        b.wait(1.0)
        b.eval(f"{S}.scareContact = () => false")
        lay(b)
        b.eval("window.__mock['m-tiles'].setVisible(true); window.__mock['m-lit'].setVisible(true); window.__washie.setVisible(false)")
        for n in ("sing", "squirt", "wiggle", "her-rub", "her-wiggle"):
            im = Image.open(CL / f"{n}.png")
            put(b, f"s-{n}", im, 0, 0, 8.3)
            b.eval(f"(() => {{ const t = {S}.textures.get('s-{n}'); for (let i = 0; i < {im.width // 96}; i++) t.add(i, 0, i * 96, 0, 96, 96); window.__mock['s-{n}'].setVisible(false); }})()")
        b.eval(f"{S}.spawnAt({{x: {HER}, y: {F}, route: 'inside'}})")
        b.advance(1.5, draw=False)
        b.eval(f"""(() => {{ const s = {S};
            window.__he = s.add.image(0, {F} + 6, 's-sing', 0).setOrigin(0.5, 1).setDepth(8.3); window.__sh = s.add.image(0, {F} + 7, 's-her-rub', 0).setOrigin(0.5, 1).setDepth(9);
            window.__fx = s.add.graphics().setDepth(9.2); s.worldLayer.add([window.__he, window.__sh, window.__fx]);
            s.popups.list.forEach(p => p.setVisible(false)); s.alert.setVisible(false);
            const mk = (head, side) => {{ const p = s.popups.make('speech', head, 1);
                p.place = function (view) {{ const {{ items, kind }} = this.contents(), k = this.o.texture(kind, items); this.img.setTexture(k);
                    const W = this.img.width, H = this.img.height, h = this.speaker(); let x = Math.round(side < 0 ? h.x - W + 16 : side > 0 ? h.x - 16 : h.x - W / 2);
                    x = Math.max(view.x + 4, Math.min(view.right - 4 - W, x)); const y = Math.round(h.top - 12 - H);
                    this.box = {{ x, y, w: W, h: H }}; this.img.setPosition(x, y).setVisible(true); this.tail.clear(); this.drawTail(x, y, W, H, h); }}; return p; }};
            window.__hp = mk(() => ({{ x: {HE}, y: {F} - 50, top: {F} - 60 }}), 1); window.__sp = mk(() => ({{ x: {HER}, y: {F} - 50, top: {F} - 60 }}), -1); }})()""")
        her0 = b.eval(f"{S}.player.displayOriginY")
        T = 0
        while T < END:
            (hs, hf, hx), (ms_, mf, flip), puff, hw, mw, spark = at(T)
            b.eval(f"""(() => {{ const s = {S}, sh = window.__sh, he = window.__he, g = window.__fx; s.player.setAlpha(0);
                const run = '{hs}' === 'run'; if (run) sh.setTexture('her', 17 + {hf}).setPosition(Math.round({hx}), {F} + 1); else sh.setTexture('s-{hs}', {hf}).setPosition({HER}, {F} + 7);
                he.setTexture('s-{ms_}', {mf}).setFlipX({str(flip).lower()}).setPosition({HE}, {F} + 6);
                g.clear();
                const k = {puff if puff is not None else -1};
                if (k >= 0) {{ const x0 = {HE} - 24, y0 = {F} - 41; for (let i = 0; i < 26; i++) {{ const a = Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1, c = Math.abs(Math.sin(i * 78.233) * 12543.123) % 1;
                    if (c > 1.25 - k) continue; const r = Math.min(1, k * 2.2) * (2 + 13 * Math.sqrt(a)), w = (c - 0.5) * 0.95 * r;
                    g.fillStyle([0x8fd3ff, 0x4d9be6, 0xffffff][i % 3], 1).fillRect(Math.round(x0 - r), Math.round(y0 + w + r * 0.35 + k * k * 4), 1, 1); }} }}
                const q = {spark if spark is not None else -1};
                if (q >= 0) {{ const hx = Math.round({hx}) + 6; [[0, -30, 0], [9, -36, 0.25], [-8, -38, 0.45]].forEach(([dx, dy, d]) => {{ const u = (q - d) / 0.5; if (u < 0 || u > 1) return; const z = u < 0.3 || u > 0.7 ? 1 : 2;
                    g.fillStyle(0xffffff, 1).fillRect(hx + dx - z, {F} + dy, 2 * z + 1, 1).fillRect(hx + dx, {F} + dy - z, 1, 2 * z + 1); }}); }}
                const set = (p, t) => {{ if (t) p.setText(t).setVisible(true); else p.setVisible(false); }};
                set(window.__sp, {json.dumps(hw)}); set(window.__hp, {json.dumps(mw)});
                s.cameras.main.stopFollow(); s.cameras.main.centerOn(Math.round(Math.max({HER} - 60, Math.min({HER} + 70, {hx}))), s.cameras.main.midPoint.y); }})()""")
            frames.append((T, walk.snap(b)))
            T += 50
        print("errors:", b.eval("window.__errors || []"), len(frames))
    finally:
        b.close()
    big = [im.resize((960, 540), 0) for _, im in frames]
    big[0].save(OUT / "washie-scene.gif", save_all=True, append_images=big[1:], duration=50, loop=0, disposal=1)
    pickT = [(300, "1 he sings alone"), (STOP + 350, "2 her hands out"), (STOP + 550, "3 first squirt"), (STOP + 850, "4 second squirt"), (STOP + 1200, "5 she rubs them"),
             (STOP + 2150, "6 the duet"), (STOP + 2650, "7 and on"), (FREE + 250, "8 a sparkle, free to go")]
    s = Image.new("RGB", (2 * 804, 4 * 364), (20, 20, 30))
    for i, (t, w) in enumerate(pickT):
        im = min(frames, key=lambda q: abs(q[0] - t))[1]
        c = im.crop((150, 82, 350, 172)).resize((800, 360), 0) if i not in (0, 5, 6) else im.crop((64, 10, 464, 190)).resize((800, 360), 0)
        label(c, w)
        s.paste(c, (i % 2 * 804, i // 2 * 364))
    s.save(OUT / "washie-scene.png")


if __name__ == "__main__":
    main()
