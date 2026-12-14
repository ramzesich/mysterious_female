"""The stretch of deck 12 forward of the old lady, before the horn and after it, with real keys: the midship stairs, the three lifts, the forward stairs,
past her from aft. shut-before-after.png"""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ck_walk import *  # noqa: E402,F403
from playtest import flight_feet  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
b = begin(); pics = {}


def stairs(core, secs=4.5):
    (x, y), _ = flight_feet(f"stairs-{core}-11-12")
    b.eval(f"{S}.lockedUntil = 0"); b.teleport(x, y); b.wait(0.5); b.hold("up", secs); s = w.st()
    print(f"   {core} stairs up from deck 11: y {s['y']:.0f} (deck 12 is {floor_y(12)}), {m(s['x'])} m, sign lit: {b.eval(f'{S}.progress.flightPasses({S}.flights.find(f => f.name === ' + chr(39) + f'stairs-{core}-11-12' + chr(39) + f'), true)')}")


def lift(core, frm=11):
    i = b.eval(f"{S}.lifts.findIndex(l => l.id === 'lift-{core}')")
    b.teleport(b.eval(f"{S}.lifts[{i}].x"), floor_y(frm)); b.wait(0.4); b.tap("e"); b.wait_for(f"{S}.liftRun && {S}.liftRun.choosing", timeout=6)
    for _ in range(9): b.tap("up"); b.wait(0.05)
    top = b.eval(f"{S}.liftRun.lift.floors[{S}.liftRun.cursor].deck")
    lit = b.eval(f"{S}.liftRun.lift.floors.filter(f => {S}.progress.landingOpen(f)).map(f => f.deck).join()")
    print(f"   {core} lift from deck {frm}: the cursor goes up to {top}; lit {lit}"); pic = walk.snap(b)
    if core == "midship" and top == 12:
        b.tap("e"); b.wait(4); print("   ridden to", w.st()["y"], m(w.st()["x"]))
    else: b.tap("left"); b.wait(0.4)
    return pic


def round_():
    stairs("midship"); pics.setdefault(when + " stairs", walk.snap(b))
    pics[when + " lift"] = lift("midship"); lift("forward"); lift("aft"); stairs("forward")


try:
    w = region8(b); when = "before"
    print("== before the horn"); round_()
    x = b.eval(f"{W}.movers.find(m => m.def?.id === 'blk_carpenter').on"); print("   the carpenter there:", x)
    at(w, 12, 133.0, "left"); b.key("left", True)
    for i in range(6): b.tap("d"); b.tap("space"); b.wait(0.7)
    b.key("left", False); b.wait(0.5); print("   at the old lady, jumping and dashing at her 4 s: stopped at", m(w.st()["x"]))
    when = "after"; print("== after the horn")
    b.eval(f"{W}.story.P.setFlag('horn')"); b.wait(3); b.eval(f"{W}.refresh()"); round_()
    print("   the carpenter there:", b.eval(f"{W}.movers.find(m => m.def?.id === 'blk_carpenter').on"))
    at(w, 12, 133.0, "left"); print("   past her sunbed:", w.go("left", 124.0, secs=8, e=False))
    print(b.eval("window.__errors || []"))
finally:
    b.close()
F = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 22); s = Image.new("RGB", (1928, 1088), (20, 20, 28)); d = ImageDraw.Draw(s)
for n, k in enumerate(("before stairs", "before lift", "after stairs", "after lift")):
    x, y = n % 2 * 968, n // 2 * 548; s.paste(pics[k].convert("RGB").resize((960, 540), 0), (x, y))
    t = k.replace("before", "before the horn:").replace("after", "after the horn:"); d.rectangle((x + 300, y, x + 660, y + 32), fill=(0, 0, 0)); d.text((x + 308, y), t, font=F, fill=(255, 255, 255))
s.save(OUT.parent / "shut-before-after.png")
