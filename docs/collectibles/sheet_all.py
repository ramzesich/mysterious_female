import json, sys
from PIL import Image, ImageDraw, ImageFont
R = sys.argv[1]; OUT = sys.argv[2]
def atlas(n):
    im = Image.open(f"{R}/assets/sprites/{n}.png").convert("RGBA")
    fr = json.load(open(f"{R}/assets/sprites/{n}.json"))["frames"]
    return lambda k: im.crop((fr[k]["frame"]["x"], fr[k]["frame"]["y"], fr[k]["frame"]["x"]+fr[k]["frame"]["w"], fr[k]["frame"]["y"]+fr[k]["frame"]["h"]))
C, T = atlas("closeups"), atlas("things")
ITEMS = [("Feather toy","feather","feather-toy"),("Wool ball","wool","wool"),("Snack tube","snack","snack-tube"),
 ("RC car","car","rc-car"),("Collar bell","bell","collar-bell"),("Massage gun","massage","massage-gun"),
 ("Sardine tin","sardines","sardine-tin"),("Tennis ball","ball","tennis-ball"),
 ("Ukrainian flag","flag","flag-ua"),("Bookmark book","bookmark","bookmark-book"),("Albuca plant","plant","plant-pot"),
 ("Massage pad","pad","massage-pad"),
 ("T-shirt","tshirt","tshirt-folded"),("Sleep mask","sleepmask","sleepmask"),("Handheld","handheld","handheld"),("Guitar pick","pick","guitar-pick")]
OWNER = ["Bumbot's"]*8 + ["Hers"]*4 + ["His"]*4
try: F = ImageFont.truetype("arial.ttf", 22); FS = ImageFont.truetype("arial.ttf", 16)
except Exception: F = FS = ImageFont.load_default()
CW, CH, COLS = 520, 330, 4
sheet = Image.new("RGB", (CW*COLS, CH*4), (46, 50, 62))
d = ImageDraw.Draw(sheet)
for i,(name,ck,tk) in enumerate(ITEMS):
    x0, y0 = (i%COLS)*CW, (i//COLS)*CH
    d.rectangle((x0+4,y0+4,x0+CW-4,y0+CH-4), outline=(90,96,112), width=2)
    d.text((x0+14,y0+10), f"{i+1}. {name}", fill=(255,230,150), font=F)
    d.text((x0+14,y0+38), OWNER[i], fill=(170,180,200), font=FS)
    c = C(ck); s = min(2, 260//max(c.size))
    c2 = c.resize((c.width*s, c.height*s), Image.NEAREST)
    bg = Image.new("RGB", (232, 232), (28, 30, 38)); bg.paste(c2, ((232-c2.width)//2, (232-c2.height)//2), c2)
    sheet.paste(bg, (x0+14, y0+70)); d.text((x0+14,y0+306), f"close-up x{s}", fill=(170,180,200), font=FS)
    t = T(tk); s2 = max(1, min(6, 200//max(t.size)))
    t2 = t.resize((t.width*s2, t.height*s2), Image.NEAREST)
    bg = Image.new("RGB", (232, 200), (200, 196, 186)); bg.paste(t2, ((232-t2.width)//2, (200-t2.height)//2), t2)
    sheet.paste(bg, (x0+270, y0+70))
    bg1 = Image.new("RGB", (60, 28), (200,196,186)); bg1.paste(t, ((60-t.width)//2, max(0,(28-t.height)//2)), t)
    sheet.paste(bg1, (x0+270, y0+278)); d.text((x0+336,y0+284), f"world x{s2}, x1 ({t.width}x{t.height})", fill=(170,180,200), font=FS)
sheet.save(OUT)
