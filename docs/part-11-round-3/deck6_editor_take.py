"""The user's placements from the editor, taken as asked (2026-12-01: "See what I saved and take only the NPC's and the
amp from there. Show me on a screenshot that you got it right"): from docs/editor/2026-12-01-213642/placements.json the
people (the guitarist, the four of the audience) and the amp, each laid into the running game exactly as the editor
had it (its picture's middle at x, its bottom at y, mirrored as saved, at its saved depth); the cable and the two
drawings left out. Shot from the renderer at the game's px, her out of the picture.

    python docs/part-11-round-3/deck6_editor_take.py
Into docs/part-11-round-3/deck6/editor-take.png (and -2x.png).
"""
import base64
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from PIL import Image  # noqa: E402

import playtest as pt  # noqa: E402
import walk  # noqa: E402
from playtest import D6, wait  # noqa: E402

SAVED = ROOT / "docs/editor/2026-12-01-213642/placements.json"
TAKE = {"guitarist", "amp", "audience: burgundy man", "audience: wine lady", "audience: beer man", "guest in coral"}
OUT = Path(__file__).resolve().parent / "deck6"
S = "window.__ship"


def main():
    items = [it for it in json.load(open(SAVED))["items"] if it["id"] in TAKE and not it.get("removed")]
    assert len(items) == len(TAKE), [it["id"] for it in items]
    b = pt.Browser(stepped=True)
    try:
        b.open("?reset&play&did=bb1,lunch,bb_lift", start=None)
        wait(1.0)
        b.eval(f"{S}.spawnAt({{x: {143.0 * 48 + 480}, y: {D6}, route: 'inside'}})")
        wait(1.0)
        for it in items:
            data = base64.b64encode((ROOT / it["src"]).read_bytes()).decode()
            key = "take:" + it["id"]
            b.eval(f"""new Promise(done => {{ const s = {S}; const put = () => {{
                const img = s.add.image({it['x']}, {it['y']}, {json.dumps(key)}).setOrigin(0.5, 1).setDepth({it['depth']})
                    .setFlipX({str(bool(it.get('flip'))).lower()});
                s.worldLayer.add(img); done(true); }};
                if (s.textures.exists({json.dumps(key)})) return put();
                const im = new Image(); im.onload = () => {{ s.textures.addImage({json.dumps(key)}, im); put(); }};
                im.src = 'data:image/png;base64,{data}'; }})""")
        # The user's layering on this shot: "The two on the left, sitting at a round table: they should be obscured by the
        # armchairs, but they should obscure the table, as now" (each armchair's own picture again over its sitter: the
        # game's `cover`); "The guitarist and the amp: bring them in front of the floor" (the floor is at 6, the
        # background pieces under it at 3.1: they go to 8, the props', in front of the floor and behind her at 9).
        # (The amp back at its saved depth, behind the floor's edge: the user, "Ok, the amp layering fix: reverse it. Others look good".)
        LAYERS = {"guitarist": 8, "audience: burgundy man": 3.101, "guest in coral": 3.101}
        for it in items:
            if it["id"] in LAYERS:
                b.eval(f"{S}.worldLayer.list.find(q => q.texture && q.texture.key === {json.dumps('take:' + it['id'])}).setDepth({LAYERS[it['id']]})")
        for name in ("prop-437", "prop-438"):          # the two club chairs at the round table, drawn again over the two
            b.eval(f"""(() => {{ const s = {S}; const o = s.worldLayer.list.find(q => q.texture && q.texture.key === 'shipart'
                && q.frame.name === 'club-chair-side-w20' && Math.abs(q.x - {7158 if name == 'prop-437' else 7204}) < 1);
                const c = s.add.image(o.x, o.y, 'shipart', o.frame.name).setOrigin(0.5, 1).setFlipX(o.flipX).setDepth(3.102);
                s.worldLayer.add(c); }})()""")
        # The cable, drawn by rule as the user described it (deck6_cable_rule.py), in front of the floor and of him.
        cr = json.load(open(ROOT / "assets/source/things/tries/deck6/cable-rule.json"))
        data = base64.b64encode((ROOT / "assets/source/things/tries/deck6/cable-rule.png").read_bytes()).decode()
        b.eval(f"""new Promise(done => {{ const s = {S}; const im = new Image(); im.onload = () => {{
            if (!s.textures.exists('take:cable')) s.textures.addImage('take:cable', im);
            const c = s.add.image({cr['x']}, {cr['y']}, 'take:cable').setOrigin(0, 0).setDepth(8.01); s.worldLayer.add(c); done(true); }};
            im.src = 'data:image/png;base64,{data}'; }})""")
        b.eval(f"(() => {{ const s = {S}, c = s.cameras.main; s.viewOverride = 6; c.stopFollow(); c.centerOn({142.6 * 48 + 480}, {D6 - 70}); s.player.setAlpha(0); }})()")
        wait(1.5)
        img = walk.snap(b)
        OUT.mkdir(parents=True, exist_ok=True)
        img.save(OUT / "editor-take.png")
        img.resize((img.width * 2, img.height * 2), Image.NEAREST).save(OUT / "editor-take-2x.png")
        print(OUT / "editor-take-2x.png", b.errors[-3:])
    finally:
        b.close()


if __name__ == "__main__":
    main()
