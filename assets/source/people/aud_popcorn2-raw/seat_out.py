"""The second popcorn guest (deck 6, 233.2 m; the user, 2026-12-02: a "second guest who spills his tub", "A woman"): try 1
(`edit_image_pro_flash` of `../aud_popcorn/stand.png`, job 0162a06b-a95d-4a30-ab1d-9c413f391338, "a different person in
exactly the same sitting pose") taken out of the seat the edit drew (a pixel inside the game's seat's shape close to the
seat's own colour there is the seat's), then set into the game's one seat as the audience are
(`../audience-seated/compose.py`: the backrest and the far arm behind her, from row 60 the near arm and the seat's front).
Out: `nochair.png`, `stand.png` (her game picture).    python seat_out.py"""
from PIL import Image

SEAT = Image.open("../../ship/theatre-seat-side/frame_0.png").convert("RGBA")
NEAR_FROM = 60
im = Image.open("try1.png").convert("RGBA")
out = im.copy()
px, sp = out.load(), SEAT.load()
for y in range(im.height):
    for x in range(im.width):
        c, s = px[x, y], sp[x, y]
        if s[3] and c[3] and sum(abs(c[i] - s[i]) for i in range(3)) < 70:
            px[x, y] = (0, 0, 0, 0)
# (What the edit's seat left behind her shoulder: its red, forward of the tub's columns.)
for y in range(im.height):
    for x in range(40):
        c = px[x, y]
        if c[3] and c[0] > 150 and c[1] < 70 and c[2] < 80:          # (the seat's own saturated red: never her red-brown hair)
            px[x, y] = (0, 0, 0, 0)
out.save("nochair.png")
far, near = SEAT.copy(), SEAT.copy()
far.paste((0, 0, 0, 0), (0, NEAR_FROM, SEAT.width, SEAT.height))
near.paste((0, 0, 0, 0), (0, 0, SEAT.width, NEAR_FROM))
st = far.copy()
st.alpha_composite(out)
st.alpha_composite(near)
st.save("stand.png")
print("ok")
