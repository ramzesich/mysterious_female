"""Cagney's redrawn, in place over the game's view with its people: cagneys-preview.png (now; 12AX in its own colours; 12AY washed 20%), cagneys-view.png (the game's full view)."""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "tools"), str(R / "assets/source/cagneys")]
import numpy as np
import build_cagneys as bc
from build_atrium import washed
import cagneys_rough as cr
from PIL import Image, ImageDraw, ImageFont
OUT = Path(__file__).resolve().parent; F = ImageFont.truetype("arialbd.ttf", 22)
def scene(wash):
    w = (lambda q: washed(q, wash)) if wash else (lambda q: q); room = Image.fromarray(bc.room()).convert("RGBA"); im = cr.now.copy(); im.paste(w(room), (0, 8))
    n = np.array(cr.now); lad = np.zeros(n.shape[:2], bool); lad[8:136, 136:158] = n[8:136, 136:158, :3].min(-1) > 120; L = n.copy(); L[~lad] = 0; im.alpha_composite(Image.fromarray(L))
    fr = im.copy(); cr.stand(im, w(cr.person("pastrychef", -1)), 268, 10); im.paste(fr.crop((170, 8 + 81, 354, 136)), (170, 8 + 81)); cr.stand(im, cr.CAKE, 226, 46)
    cr.stand(im, w(cr.piece("door-mahogany")), 48); lamp = cr.now.crop((42, 8 + 43, 55, 8 + 49)); q = np.array(lamp); q[..., 3] = np.where(q[..., 0].astype(int) > q[..., 2], 0, 255); im.alpha_composite(Image.fromarray(q), (42, 8 + 43)); cr.stand(im, cr.person("engineer"), 102)
    for q, x, up in ((cr.piece("steak-booth"), 388, -2), (cr.piece("steak-booth", True), 456, -2), (cr.person("cagneys_pearl"), 393, 0), (cr.person("cagneys_tweed", -1), 451, 0), (cr.piece("table-dinner"), 422, 0), (cr.piece("steak-plate"), 422, 27)): cr.stand(im, w(q), x, up)
    im.paste(cr.now.crop((0, 136, 484, 144)), (0, 136)); im.paste(cr.now.crop((0, 0, 15, 136)), (0, 0)); im.paste(cr.now.crop((473, 0, 484, 136)), (473, 0))
    sh = Image.open(R / "assets/sprites/her.png").convert("RGBA").crop((0, 0, 84, 84)); im.alpha_composite(sh, (318 - 42, 136 + 1 - 84)); return im
if __name__ == "__main__":
    L = (("now", cr.now), ("12AX   its own colours, as Cagney's is now", scene(0)), ("12AY   washed 20%, as Le Bistro and Los Lobos", scene(0.2))); o = Image.new("RGB", (1440, 3 * 462), "white"); d = ImageDraw.Draw(o)
    for i, (t, im) in enumerate(L): d.text((6, i * 462 + 3), t, "black", F); o.paste(im.convert("RGB").crop((0, 0, 480, 144)).resize((1440, 432), 0), (0, i * 462 + 30))
    o.save(OUT / "cagneys-preview.png")
