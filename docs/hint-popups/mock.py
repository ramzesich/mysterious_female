"""The blocking hint's mock-up (the user, 2026-12-06: "Hint popup refactor"): near-catch 1 played to its end, the moment
the dash hint shows; over that frame the dim (the close-up's) and the plate in the middle of the screen, its line, and
under it a smaller line, centred (the user: "a smaller line on the bottom of the plaque, centered"). Two sizes: A the
plate at 2 game px to its art px (the line under it at 1, the hints' size now), B at 1.5. The canvas exactly (the
renderer's snapshot, 960 x 540, the UI's px), into docs/hint-popups/."""
import base64
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402

OUT = Path(__file__).resolve().parent

MOCK = r"""
(async ({ main, sub, k }) => {
    const s = window.__ship, P = s.popups, L = P.L, F = L.font;
    const { sizeTo } = await import('./src/popup.js');
    (window.__mock ?? []).forEach(o => o.destroy());
    s.alert.setVisible(false);
    const glyphH = F.base - F.top + 1;
    const width = t => { let w = 0; for (const ch of t) w += F.adv[ch.codePointAt(0)] ?? F.adv[32]; return w; };
    const mw = width(main), sw = width(sub);
    // In the plate's own px (shown at k): the line, then the smaller line (shown at 2, so 2 / k of a plate px each).
    const r = 2 / k, subH = Math.ceil((glyphH + 2) * r), subW = Math.ceil(sw * r);
    const [px, py] = [9, 6], gap = 3;
    const cw = Math.max(mw, subW), ch = glyphH + gap + subH;
    const B = L.bands.plate;
    const body = sizeTo(sizeTo(P.framePixels('plate'), cw + 2 * px, 1, B.x), ch + 2 * py, 0, B.y);
    const key = `mock-plate-${k}-${main}`;
    if (s.textures.exists(key)) s.textures.remove(key);
    const c = s.textures.createCanvas(key, body.w, body.h), ctx = c.getContext();
    ctx.putImageData(new ImageData(new Uint8ClampedArray(body.data), body.w, body.h), 0, 0);
    const top = Math.floor((body.h - ch) / 2);
    P.letters(ctx, main, Math.floor((body.w - mw) / 2), top - F.top, false, '#fbb954');
    c.refresh();
    const skey = `mock-sub-${k}-${sub}`;
    if (s.textures.exists(skey)) s.textures.remove(skey);
    const sc = s.textures.createCanvas(skey, sw + 8, F.height), sctx = sc.getContext();
    P.letters(sctx, sub, 0, 0, false, '#e4a672');
    sc.refresh();
    const cx = 480, cy = 270;
    const dim = s.add.rectangle(0, 0, 960, 540, 0x0d1422, 0.62).setOrigin(0);
    const plate = s.add.image(Math.round(cx - body.w * k / 2), Math.round(cy - body.h * k / 2), key).setOrigin(0).setScale(k);
    const subY = plate.y + (top + glyphH + gap) * k - F.top * 2;
    const subImg = s.add.image(Math.round(cx - sw), Math.round(subY), skey).setOrigin(0).setScale(2);
    window.__mock = [dim, plate, subImg];
    s.uiLayer.add(window.__mock);
    return [body.w, body.h];
})(%s)
"""


def snap(b):
    b.eval("window.__snap = null; window.__game.renderer.snapshot(img => { window.__snap = img.src; })")
    b.advance(1 / 60, draw=True)
    return Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",")[1]))).convert("RGB")


def main():
    b = pt.Browser(stepped=True)
    b.open("?play&at=pass5")
    js = lambda t: b.eval(f"(() => {{ return {t}; }})()")
    hint = "s => s.alert.visible && s.alert.text === 'D to dash'"
    b.key("right", True)
    t0 = pt.now()
    while js("window.__ship.mode") == "play" and pt.now() - t0 < 20:
        pt.wait(0.1)
    b.key("right", False)
    t0 = pt.now()
    while not js(f"({hint})(window.__ship)") and pt.now() - t0 < 20:
        pt.wait(0.1)
    pt.wait(0.3)
    snap(b).save(OUT / "now.png")
    import json
    for name, main_t, sub_t, k in (("A", "D to dash", "Esc to continue", 4), ("B", "D to dash", "Esc to continue", 3),
                                   ("A-ua", "D — ривок", "Esc — продовжити", 4)):
        print(name, b.eval(MOCK % json.dumps({"main": main_t, "sub": sub_t, "k": k}), settle=True))
        pt.wait(0.05)
        snap(b).save(OUT / f"mock-{name}.png")
    print("errors:", b.errors)


if __name__ == "__main__":
    main()
