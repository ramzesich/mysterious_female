"""The mojito's scene made over, as a rough: six beats over the game's own picture of the place (cocktail/rough-*.png, ck-rough.png).
Nothing is generated: her built frames, the wish's own mojito pasted where a hand will hold it."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from ck_walk import *  # noqa: E402,F403
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import numpy as np  # noqa: E402
HERE = OUT.parent
icon = Image.open(ROOT / "assets/source/popups/tries/icons/40.png").convert("RGBA")
icon = icon.crop(icon.getbbox())
print("mojito", icon.size)
b = begin()
shots = {}
try:
    w = region8(b)
    at(w, 12, 131.2, "left", "cocktail")
    w.go("left", 125.0, secs=3, e=False)
    L = f"{W}.people.byId.npc_oldlady"
    A = f"{S}.cache.json.get('people-meta').people?.oldlady?.anims ?? {L}.meta.anims"
    b.eval(f"{L}.state = 'acting'; {L}.bubble.range = 0; {S}.world.story.oldLady.update = () => {{}};")
    b.eval(f"{W}.carryBox.items.slice(1).forEach(i => i.setAlpha(0))")
    print(b.eval(f"JSON.stringify([{L}.x, {L}.sprite.x, {L}.sprite.y, {L}.meta.anims.read, {L}.meta.anims.glare, {L}.meta.anims.doze, {S}.player.x, {S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y, {S}.textures.getFrame('sunbed').height, {W}.carryBox.items[0].y])"))
    def snap(key, clip, i):
        b.eval(f"{L}.sprite.anims.stop(); {L}.sprite.setFrame({L}.meta.anims.{clip}[{i}])")
        b.wait(0.1)
        shots[key] = walk.snap(b).convert("RGBA")
    snap("offer", "glare", 5)
    b.eval(f"{W}.carryBox.drop()")
    b.wait(0.3)
    snap("glare", "glare", 5)
    snap("read", "read", 0)
    snap("doze", "doze", 8)
    b.eval(f"{L}.sprite.setAlpha(0); {S}.player.setAlpha(0)")
    b.wait(0.1)
    shots["bed"] = walk.snap(b).convert("RGBA")
finally:
    b.close()
for k, v in shots.items():
    v.save(OUT / f"rough-base-{k}.png")
icon.save(OUT / "mojito-icon.png")
