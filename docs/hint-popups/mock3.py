"""The blocking hint's mock-up, round 3 (the user: "Move the smaller text further away/down"): the plate as round 2
sized it (with its gap of 7), the two lines set `space` plate px apart inside it, the block centred. Round 2 (the user, 2026-12-06: "Let's take B as a basis, then: 1. Enlarge the plaque at
least 1.5x each side. 2. Move the smaller text a bit further away from the general text. Show me a few variants: the
longest text, the shortest text, and the medium one"). B's lettering (3 screen px to the plate's px, the line under it
at 2), the plate 1.5 times B's each way, the gap before the small line 3 plate px to 7. The longest (the Ukrainian
throw on the controller) is 1.5 x 774 px, wider than the screen: shown capped at the screen's width and on two lines."""
import base64
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402

OUT = Path(__file__).resolve().parent

MOCK = r"""
(async ({ lines, sub, k, grow, gap, cap, space }) => {
    const s = window.__ship, P = s.popups, L = P.L, F = L.font;
    const { sizeTo } = await import('./src/popup.js');
    (window.__mock ?? []).forEach(o => o.destroy());
    s.alert.setVisible(false);
    const glyphH = F.base - F.top + 1, lineGap = 4;
    const width = t => { let w = 0; for (const ch of t) w += F.adv[ch.codePointAt(0)] ?? F.adv[32]; return w; };
    const r = 2 / k, sw = width(sub), subH = Math.ceil((glyphH + 2) * r), subW = Math.ceil(sw * r);
    const [px, py] = [9, 6];
    const cw = Math.max(...lines.map(width), subW);
    const ch = lines.length * glyphH + (lines.length - 1) * lineGap + gap + subH;
    // (1.5 times the plate B showed, whose frame is at least its own size: sized, then grown.)
    const B = L.bands.plate, frame = P.framePixels('plate');
    const base = sizeTo(sizeTo(frame, cw + 2 * px, 1, B.x), ch + 2 * py, 0, B.y);
    let W = Math.round(base.w * grow), H = Math.round(base.h * grow);
    const maxW = cap ? Math.floor((960 - 2 * cap) / k) : 1e9;
    while (sizeTo(frame, W, 1, B.x).w > maxW) W -= 1;
    const body = sizeTo(sizeTo(frame, W, 1, B.x), H, 0, B.y);
    const key = `mock3-${Math.random()}`;
    const c = s.textures.createCanvas(key, body.w, body.h), ctx = c.getContext();
    ctx.putImageData(new ImageData(new Uint8ClampedArray(body.data), body.w, body.h), 0, 0);
    const ch2 = ch - gap + space, top = Math.floor((body.h - ch2) / 2);
    gap = space;
    lines.forEach((t, i) => P.letters(ctx, t, Math.floor((body.w - width(t)) / 2), top + i * (glyphH + lineGap) - F.top, false, '#fbb954'));
    c.refresh();
    const skey = `mock2s-${Math.random()}`;
    const sc = s.textures.createCanvas(skey, sw + 8, F.height), sctx = sc.getContext();
    P.letters(sctx, sub, 0, 0, false, '#e4a672');
    sc.refresh();
    const dim = s.add.rectangle(0, 0, 960, 540, 0x0d1422, 0.62).setOrigin(0);
    const plate = s.add.image(Math.round(480 - body.w * k / 2), Math.round(270 - body.h * k / 2), key).setOrigin(0).setScale(k);
    const textBottom = top + lines.length * glyphH + (lines.length - 1) * lineGap;
    const subImg = s.add.image(Math.round(480 - sw), Math.round(plate.y + (textBottom + gap) * k - F.top * 2), skey).setOrigin(0).setScale(2);
    window.__mock = [dim, plate, subImg];
    s.uiLayer.add(window.__mock);
    return [body.w * k, body.h * k];
})(%s)
"""

VARIANTS = [
    (f"{name}-{space}", lines, sub, cap, space)
    for space in (12, 17)
    for name, lines, sub, cap in (("short", ["D to dash"], "Esc to continue", 0),
                                  ("long", ["RT — кинути мандаринку, ↑ + RT — підкинути"], "B — продовжити", 12))
]


def snap(b):
    b.eval("window.__snap = null; window.__game.renderer.snapshot(img => { window.__snap = img.src; })")
    b.advance(1 / 60, draw=True)
    return Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",")[1]))).convert("RGB")


def main():
    b = pt.Browser(stepped=True)
    b.open("?play&at=pass5")
    js = lambda t: b.eval(f"(() => {{ return {t}; }})()")
    b.key("right", True)
    t0 = pt.now()
    while js("window.__ship.mode") == "play" and pt.now() - t0 < 20:
        pt.wait(0.1)
    b.key("right", False)
    t0 = pt.now()
    while not js("window.__ship.alert.visible && window.__ship.alert.text === 'D to dash'") and pt.now() - t0 < 20:
        pt.wait(0.1)
    pt.wait(0.3)
    # (The world held for the shots, so every variant is over the same frame.)
    for name, lines, sub, cap, space in VARIANTS:
        size = b.eval(MOCK % json.dumps(dict(lines=lines, sub=sub, k=3, grow=1.5, gap=7, cap=cap, space=space)), settle=True)
        snap(b).save(OUT / f"mock3-{name}.png")
        print(name, size)
    print("errors:", b.errors)


if __name__ == "__main__":
    main()
