import sys, io, base64, os, json
sys.path.insert(0, r"C:\Users\ramze\Development\mysterious_female-refine\tools")
from PIL import Image
import playtest as P
OUT = os.path.dirname(os.path.abspath(__file__)); S = "window.__ship"; ST = f"{S}.world.story"
b = P.Browser(stepped=True, closeups=False)
def snap():
    b.eval(f"window.__snap = null; {S}.game.renderer.snapshot(img => {{ window.__snap = img.src; }})")
    b.advance(1/60, draw=True); b.wait_for("window.__snap", timeout=10)
    im = Image.open(io.BytesIO(base64.b64decode(b.eval("window.__snap").split(",", 1)[1]))).convert("RGB")
    return im.resize((im.width // 2, im.height // 2), Image.NEAREST)
FX = f"(() => {{ const a = []; for (const q of ({ST}.flashOf ?? [])) for (const o of (q.fx ?? [])) {{ for (const g of [o.fill, o.beam, o.glow]) a.push(g.visible ? g.alpha : 0); a.push(o.core.visible ? o.core.fillAlpha : 0); }} return Math.max(0, ...a); }})()"
try:
    b.open("?reset&play&flash=C"); b.wait(1.0)
    fl = json.loads(b.eval(f"JSON.stringify({S}.world.data.flashes)"))
    deck = 144
    cases = []
    for i, f in list(enumerate(fl))[int(os.environ.get('FROM', 0)):]:
        mid = (f["x0"] + f["x1"]) / 2
        cases += [(f"flash{i} same deck (control)", mid, f["y"], "inside", i),
                  (f"flash{i} deck above", mid, f["y"] - deck, "inside", i),
                  (f"flash{i} deck below", mid, f["y"] + deck, "inside", i)]
    if not os.environ.get("FROM"): cases.append(("flash0 promenade outside the studio", (fl[0]["x0"] + fl[0]["x1"]) / 2, fl[0]["y"], "promenade", 0))
    for name, x, y, route, i in cases:
        b.teleport(x - 60, y, route); b.wait(1.2)
        b.eval(f"{ST}.flashOf?.forEach(q => {{ q.at = {S}.time.now + 40; }})")
        peak = 0
        for k in range(8):
            b.advance(1/30); peak = max(peak, b.eval(FX))
        b.eval(f"{ST}.flashOf?.forEach(q => {{ q.at = {S}.time.now + 40; }})"); b.advance(0.08)
        im = snap(); fn = name.replace(" ", "_") + ".png"; im.save(f"{OUT}/around-{fn}")
        print(b.eval(f"JSON.stringify({ST}.flashOf.map(q => q.burst))"), end=' ')
        print(f"{name:42s} route={b.eval(f'{S}.route')} y={b.eval(f'Math.round({S}.player.y)')} peak alpha={peak:.2f}")
    if os.environ.get('FROM'): raise SystemExit
    # The outside view (O) in the middle of a burst on deck 6
    f = fl[0]; mid = (f["x0"] + f["x1"]) / 2
    b.teleport(mid - 30, f["y"], "inside"); b.wait(1.2)
    b.eval(f"{ST}.flashOf[0].at = {S}.time.now + 40"); b.advance(0.1)
    print("burst on, alpha", round(b.eval(FX), 2))
    b.tap("o"); b.advance(0.1)
    print("outside view: alpha", round(b.eval(FX), 2), "after 1 s:", end=" "); b.advance(1.0); print(round(b.eval(FX), 2))
    snap().save(f"{OUT}/around-outside-view.png")
    b.eval(f"{ST}.flashOf[0].at = {S}.time.now + 40"); b.advance(0.2)
    print("a flash due while in the outside view: alpha", round(b.eval(FX), 2))
    snap().save(f"{OUT}/around-outside-view-2.png")
    b.tap("o"); b.advance(0.3)
    print("back from the outside view: alpha", round(b.eval(FX), 2), "visible", b.eval(f"{ST}.flashOf[0].fx[0].glow.visible"))
    print("errors", b.errors)
finally:
    b.close()
