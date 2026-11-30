"""The eight eating tries on their spots: the game's own picture of each place (the renderer's snapshot, game px), the
person hidden and the clip laid where they stand, the tangerine in the fist (behind the figure), one round at 6 a
second after a still of the standing frame; a GIF each and a sheet."""
import sys, json
sys.path.insert(0, r"C:\Users\ramze\Development\mysterious_female-deck4\tools")
import playtest as pt, walk
from PIL import Image
from fists import PICK, fruit, BITES
HERE = r"C:\Users\ramze\Development\mysterious_female-deck4\assets\source\people\tries-eat"
F = json.load(open(HERE + "/hold/fists.json"))
OFF = {w: {1: (1, -1), 2: (1, -1)} for w in ("res_pacer", "line_a", "line_c", "tourist")}
OFF["railman"] = {2: (0, -3)}
WHO = [('maitre', 'haz_host_5', 0, 5), ('agent', 'haz_line_5', 0, 5), ('atriumwoman', 'haz_stroll_5', 0, 5), ('railman', 'haz_stroll_5', 1, 5), ('res_pacer', 'haz_pacer_5', 0, 5),
       ('line_a', 'haz_line_5', 1, 5), ('line_b', 'haz_line_5', 2, 5), ('line_c', 'haz_line_5', 3, 5),
       ('cleaner', 'haz_cleaner_5', 0, 5), ('tourist', 'haz_lost_4', 0, 4)]
b = pt.Browser(stepped=True)
b.open("?reset&play&at=deck4-aft")
pt.wait(0.5)
S = "window.__ship"
shots = []
for who, mid, k, deck in WHO:
    if deck == 4:
        b.open("?reset&play&at=tourist4"); pt.wait(1.0)
    P = f"{S}.world.movers.find(m => m.def?.id === '{mid}').people[{k}]"
    b.eval(f"{P}.waitUntil = 1e12; {P}.lookUntil = 1e12")
    x = b.eval(f"{P}.x")
    b.teleport(x + (150 if deck == 4 else -110), pt.floor_y(deck)); pt.wait(0.6)
    b.eval(f"{P}.waitUntil = 1e12")
    px, py, dr = b.eval(f"[{P}.x, {P}.y, {P}.dir]")
    b.eval(f"{P}.sprite.setVisible(false)")
    b.eval(f"window.__ship.player.setVisible(false)")
    img = walk.snap(b)
    sx, sy = b.eval(f"[{S}.cameras.main.worldView.x, {S}.cameras.main.worldView.y]")
    b.eval(f"{P}.sprite.setVisible(true); window.__ship.player.setVisible(true)")
    shots.append((who, img, px - sx, py - sy, dr))
b.close()
sheet = []
for who, img, cx, fy, dr in shots:
    fr = [Image.open(f"{HERE}/hold/clip-{who}/{i}.png").convert("RGBA") for i in range(8)]
    stand = Image.open(f"{HERE}/{who}-start.png").convert("RGBA")
    bb = stand.getbbox(); mid = (bb[0] + bb[2]) / 2
    frames = []
    # (Three rounds of the clip from its first frame after the stand, as the game plays it; the bite at the frame where
    # the fist is highest, the next picture of the fruit from the frame after it, gone after the third.)
    # (The stand, then three rounds of the clip's eight frames: the bite at frame 3, the hand coming down at 5 with the
    # next picture of the fruit, gone after the third round's.)
    seq = [(None, None)]
    for rnd in range(3):
        for i in range(8):
            pic = BITES[rnd] if i < 5 else (BITES[rnd + 1] if rnd < 2 else None)
            seq.append((i, pic))
    for i, pic in seq:
        f = stand if i is None else fr[i]
        canvas = Image.new("RGBA", (68, 68))
        # (All over the hand since 2026-11-30's second look, the strolling woman's too. The bitten pictures 1 px forward
        # and 1 px up for 3, 4, 6, 8; the man beside her's half lifted onto his hand: the user.)
        over = True
        k = None if pic is None else next(j for j, q in enumerate(BITES) if q is pic)
        dx, dy = OFF.get(who, {}).get(k, (0, 0))
        if pic is not None:
            fx, fy_ = F[who][i]
        if pic is not None and not over: canvas.alpha_composite(pic, (fx - 5 + dx, fy_ - 5 + dy))
        canvas.alpha_composite(f)
        if pic is not None and over: canvas.alpha_composite(pic, (fx - 5 + dx, fy_ - 5 + dy))
        if dr < 0: canvas = canvas.transpose(Image.FLIP_LEFT_RIGHT)
        m = 68 - mid if dr < 0 else mid
        out = img.convert("RGBA").copy()
        out.alpha_composite(canvas, (round(cx - m), round(fy - 66)))
        crop = out.crop((round(cx) - 70, round(fy) - 75, round(cx) + 70, round(fy) + 8))
        frames.append(crop.resize((crop.width * 4, crop.height * 4), Image.NEAREST).convert("RGB"))
    frames[0].save(f"{HERE}/preview-{who}.gif", save_all=True, append_images=frames[1:], duration=[700] + [170] * (len(frames) - 1), loop=0)
    pick = list(range(9)) + [9 + 5, 17 + 4, 17 + 5]
    strip = Image.new("RGB", (140 * len(pick), 83))
    for j, q in enumerate(pick): strip.paste(frames[q].resize((140, 83), Image.NEAREST), (140 * j, 0))
    sheet.append(strip)
o = Image.new("RGB", (140 * 12, 83 * len(sheet)))
for j, s in enumerate(sheet): o.paste(s, (0, 83 * j))
o.resize((o.width * 2, o.height * 2), Image.NEAREST).save(f"{HERE}/preview-sheet.png")
print([(w, round(cx), round(fy), dr) for w, _, cx, fy, dr in shots])
