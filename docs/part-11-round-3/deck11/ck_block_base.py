"""The sun deck bare at the old lady's spot (no bed, no bags, no her), for roughs of how she bars the way: cocktail/block-bare.png, with Bumbusik
standing aft of it (block-her.png)."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ck_walk import *  # noqa: E402,F403
b = begin()
try:
    w = region8(b)
    at(w, 12, 131.4, "left")
    b.eval(f"""(() => {{ const w = {W}; w.story.oldLady.update = () => {{}}; const L = w.people.byId.npc_oldlady; L.bubble.range = 0; L.sprite.setAlpha(0);
      for (const id of ['prop_sunbed', 'prop_lady_parasol']) w.things.find(t => t.id === id)?.items.forEach(i => i.setAlpha(0));
      const p = w.people.byId.riv_sundeck; p.sprite.setAlpha(0); }})()""")
    b.wait(0.3)
    walk.snap(b).save(OUT / "block-her.png")
    print(b.eval(f"JSON.stringify([{S}.player.x, {S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y])"))
    b.eval(f"{S}.player.setAlpha(0)")
    b.wait(0.1)
    walk.snap(b).save(OUT / "block-bare.png")
finally:
    b.close()
