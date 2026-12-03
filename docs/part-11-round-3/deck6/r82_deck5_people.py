"""Every person placed on deck 5 (2026-12-03, the user: "Let me see all of currently placed NPC's on deck 5. I want to
level them all equally, including these two"), each in the running game from the renderer snapshot with her standing
beside them, the floor line marked, and how far their picture's foot is from hers (she is drawn PLAYER.sink, 1 px, under
her body's foot; `dy` -1 draws someone 1 px lower).

    python docs/part-11-round-3/deck6/r82_deck5_people.py
Into docs/part-11-round-3/deck6/r82-deck5-people.png (3x).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image, ImageDraw  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D5, wait  # noqa: E402

OUT = Path(__file__).resolve().parent
S = "window.__ship"
W, H = 76, 84


def main():
    b = pt.Browser(stepped=True)
    shots = []
    try:
        b.open("?reset&play", start=None)
        wait(1.0)
        b.eval(f"{S}.scareContact = () => false")
        people = b.eval(f"""(() => {S}.world.people.list.filter(p => Math.abs(p.y - {D5}) < 2 && (p.route ?? 'inside') === 'inside')
            .map(p => [p.id, p.who, Math.round(p.x), p.sprite.y - {D5}]).sort((a, c) => a[2] - c[2]))()""")
        for pid, who, x, off in people:
            b.eval(f"{S}.spawnAt({{x: {x - 30}, y: {D5}, route: 'inside'}})")
            wait(0.8)
            b.eval(f"{S}.tweens.killTweensOf({S}.player); {S}.player.setVelocityX(0); {S}.player.setFlipX(false)")
            b.eval(f"(p => {{ p.sprite.anims.stop(); }})({S}.world.people.byId['{pid}'])")
            b.eval(f"{S}.cameras.main.stopFollow(); {S}.cameras.main.centerOn({x - 10}, {D5 - 40})")
            wait(0.2)
            img = walk.snap(b)
            v = b.eval(f"(c => [c.worldView.x, c.worldView.y])({S}.cameras.main)")
            cx, fy = x - 15 - v[0], D5 - v[1]
            crop = img.crop((int(cx - W / 2), int(fy - H + 8), int(cx + W / 2), int(fy + 8))).convert("RGBA")
            her = b.eval(f"(p => Math.round(p.y + p.displayHeight * (1 - p.originY)) - {D5})({S}.player)")
            shots.append((who, off - her, crop))
        print("errors:", b.eval("window.__errors || []"))
    finally:
        b.close()
    per, Z = 7, 3
    rows = (len(shots) + per - 1) // per
    out = Image.new("RGB", (per * (W * Z + 6), rows * (H * Z + 18)), (255, 255, 255))
    d = ImageDraw.Draw(out)
    for k, (who, rel, crop) in enumerate(shots):
        x0, y0 = (k % per) * (W * Z + 6), (k // per) * (H * Z + 18)
        out.paste(crop.resize((W * Z, H * Z), Image.NEAREST), (x0, y0))
        d.line([(x0, y0 + (H - 8) * Z), (x0 + W * Z, y0 + (H - 8) * Z)], fill=(255, 0, 0))
        d.text((x0 + 2, y0 + H * Z + 2), f"{who}: {'level with her' if rel == 0 else f'{-rel} px higher' if rel < 0 else f'{rel} px lower'}",
               fill=(0, 0, 0) if rel == 0 else (200, 0, 0))
    out.save(OUT / "r82-deck5-people.png")
    print([(w, r) for w, r, _ in shots])


if __name__ == "__main__":
    main()
