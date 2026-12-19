"""Deck 4's gangway lobby (60 to 74 m) drawn flat by rule at the game's size, for the user's judgement (2026-12-19: "Show me a rough first, I will judge"; then "Yes" to 4A with the cones of light gone, the door's yellow and black only along its foot, the carpet left as it is). 672 x 128 px, the ceiling to the floor line.
After the user's photo (reference/photos/gangway.jpg, not in the repository, not sent anywhere): the low panelled ceiling, cream panels, the blue diamond carpet, the tall orange banner. At sea: the side door shut, the bag scanner off.
What stands before it stays (px from 60 m): the officer 269, the crew door 562 to 590, the porter's round as far as 192; moved in the rough: the exit sign 66, the ship picture 226, the plant 628, the extinguisher 342; the hose cabinet 317 stays.
    python roughs.py <folder>: rough-4A.png, and the generator's inputs: send-wall.png (256 x 128, the wall alone, its pattern 128 px long), send-a.png (the door, the desk, the banner), send-b.png (the scanner, the trays), on green."""
import sys
from PIL import Image, ImageDraw
W, H, GREEN = 672, 128, (0, 177, 64)
CREAM, CREAML, CREAMD, JOINT = (236, 227, 208), (244, 237, 222), (220, 209, 186), (200, 188, 164)
STEEL, STEELL, STEELD, STEELDD = (172, 180, 188), (214, 220, 226), (126, 136, 148), (84, 92, 106)
CEIL, CEILL, CEILD = (226, 222, 212), (242, 240, 232), (190, 184, 172)
DARK, YEL, ORANGE, ORANGED, WHITE, GLOW = (46, 50, 62), (238, 190, 60), (232, 104, 54), (198, 78, 40), (250, 248, 242), (255, 246, 210)
F = {"W": "10001 10001 10101 10101 01010", "E": "111 100 110 100 111", "L": "100 100 100 100 111", "C": "111 100 100 100 111", "O": "111 101 101 101 111", "M": "10001 11011 10101 10001 10001", "A": "010 101 111 101 101", "B": "110 101 110 101 110", "R": "110 101 110 101 101", "D": "110 101 101 101 110"}
def word(d, m, y, t, c):
    g = [F[ch].split() for ch in t]; x = m - (sum(len(a[0]) + 1 for a in g) - 1) // 2
    for a in g:
        [d.point((x + i, y + j), fill=c) for j, r in enumerate(a) for i, v in enumerate(r) if v == "1"]; x += len(a[0]) + 1
def room(wall=True, things=True, words=True):
    im = Image.new("RGB", (W, H), GREEN); d = ImageDraw.Draw(im); R = lambda a, b, c, e, f: d.rectangle((a, b, c, e), fill=f)
    if wall: the_wall(d, R)
    if things: the_things(d, R, words)
    return im
def the_wall(d, R):
    # The ceiling: long panels, round lights; a pool of light on the wall under each.
    R(0, 0, W, 12, CEIL); [R(0, y, W, y, CEILD) for y in (4, 8)]; R(0, 12, W, 12, CEILL); R(0, 13, W, 14, STEEL); R(0, 15, W, 15, CREAMD)
    # The wall: cream panels 64 px wide, a steel trim at her waist, a steel skirting.
    R(0, 16, W, 127, CREAM)
    for x in range(56, W, 128): d.ellipse((x - 7, 9, x + 7, 13), fill=STEELD); R(x - 5, 10, x + 5, 12, GLOW)
    for x in range(24, W, 64): R(x, 16, x, 121, JOINT); R(x + 1, 16, x + 1, 121, CREAML)
    R(0, 92, W, 92, STEELL); R(0, 93, W, 94, STEEL); R(0, 95, W, 95, CREAMD); R(0, 121, W, 121, STEELL); R(0, 122, W, 127, STEEL)
def the_things(d, R, words):
    # The side door, 62.1 to 63.4 m: heavy steel in its frame, two portholes on the sea, a lever, yellow and black along its foot.
    a, b, t = 100, 164, 42; R(a, t, b, 127, STEELDD)
    R(a + 1, t + 1, b - 1, 127, STEELD); R(a + 1, t + 1, b - 1, t + 1, STEELL); R(a + 1, t + 1, a + 1, 127, STEELL)
    R(a + 6, t + 6, b - 6, 127, STEELL); R(a + 7, t + 7, b - 6, 127, STEEL); m = (a + b) // 2; R(m, t + 6, m, 127, STEELDD); R(m + 1, t + 7, m + 1, 127, STEELL)
    for x in (m - 13, m + 13): d.ellipse((x - 9, t + 13, x + 9, t + 31), fill=STEELDD); d.ellipse((x - 8, t + 14, x + 8, t + 30), fill=STEELL); d.ellipse((x - 6, t + 16, x + 6, t + 28), fill=(168, 208, 232)); d.chord((x - 6, t + 16, x + 6, t + 28), 8, 172, fill=(62, 118, 160))
    for x in (a + 8, b - 11): [R(x, y, x + 3, y + 7, STEELD) for y in (t + 12, t + 66)]
    R(m - 5, t + 44, m + 6, t + 54, STEELD); R(m - 18, t + 47, m + 18, t + 50, STEELDD); R(m - 18, t + 47, m + 18, t + 47, STEELL); d.ellipse((m - 2, t + 46, m + 3, t + 51), fill=(200, 60, 52))
    for y in range(117, 125): [d.point((x, y), fill=YEL if (x + y) // 5 % 2 else DARK) for x in range(a + 7, b - 6)]
    R(a - 3, 125, b + 3, 127, STEELDD)
    # The officer's desk, 64.4 to 65.2 m: a standing desk, a screen, the card reader on its post with a green light.
    R(212, 86, 250, 88, STEELL); R(212, 89, 250, 90, STEELD); R(215, 91, 247, 127, (64, 92, 132)); R(215, 91, 217, 127, (92, 122, 160)); R(221, 97, 243, 118, (76, 106, 146)); R(215, 124, 247, 127, STEELDD)
    d.polygon([(217, 70), (234, 68), (234, 82), (217, 82)], fill=DARK); d.polygon([(219, 72), (232, 70), (232, 80), (219, 80)], fill=(110, 168, 200)); R(224, 83, 228, 85, STEELDD)
    R(243, 76, 244, 85, STEELDD); R(239, 68, 249, 76, DARK); R(241, 70, 247, 72, (96, 214, 120)); R(240, 74, 248, 74, STEELL)
    # The bag scanner, 67.5 to 70.1 m: rollers, the tunnel with its rubber strips, rollers; off. The grey trays.
    for x0, x1 in ((360, 392), (444, 486)):
        R(x0, 99, x1, 100, STEELL); R(x0, 101, x1, 105, STEELD); [d.ellipse((x, 96, x + 4, 100), fill=STEEL, outline=STEELDD) for x in range(x0, x1 - 3, 6)]
        [R(x, 106, x + 2, 127, STEELDD) for x in (x0 + 3, x1 - 6)]; R(x0 + 3, 118, x1 - 4, 119, STEELD)
    R(390, 70, 446, 127, (206, 208, 204)); R(390, 70, 446, 71, WHITE); R(390, 112, 446, 127, (112, 120, 132)); R(390, 126, 446, 127, DARK); d.rectangle((390, 70, 446, 127), outline=STEELDD)
    R(398, 79, 416, 92, DARK); R(400, 81, 414, 90, (58, 74, 92)); R(421, 80, 438, 83, (40, 90, 150)); [d.ellipse((x, 87, x + 3, 90), fill=c) for x, c in ((421, (150, 60, 56)), (428, STEELD), (435, STEELD))]
    for x0 in (384, 446): [R(x, 78, x, 98, DARK if (x - x0) % 2 else STEELDD) for x in range(x0, x0 + 7)]; R(x0, 76, x0 + 6, 77, STEELD)
    R(454, 88, 478, 89, STEELL); R(455, 90, 477, 95, (134, 142, 154))
    for k in range(7): y = 124 - k * 4; R(490, y, 508, y, STEELL); R(491, y + 1, 507, y + 3, (134, 142, 154) if k % 2 else (120, 128, 142))
    # The tall banner on its foot, 70.7 to 71.5 m.
    R(515, 50, 552, 51, STEELL); R(516, 52, 551, 124, ORANGE); R(516, 52, 517, 124, (244, 134, 80)); R(550, 52, 551, 124, ORANGED); R(513, 124, 554, 127, STEEL); R(513, 127, 554, 127, STEELDD)
    if words: word(d, 534, 60, "WELCOME", WHITE); word(d, 534, 68, "ABOARD", WHITE)
    d.ellipse((524, 82, 544, 102), fill=YEL); d.ellipse((528, 86, 540, 98), fill=(248, 220, 110))
    R(518, 104, 549, 105, WHITE); d.polygon([(521, 108), (547, 108), (543, 114), (525, 114)], fill=WHITE); R(528, 105, 540, 107, WHITE)
THINGS = dict(door=(97, 42, 168, 128), desk=(212, 68, 251, 128), banner=(513, 50, 555, 128), scanner=(360, 70, 487, 128), trays=(490, 100, 509, 128))      # (their boxes)
SHEETS = dict(a=("door", "desk", "banner"), b=("scanner", "trays"))
if __name__ == "__main__":
    O = sys.argv[1]; room().save(f"{O}/rough-4A.png"); room(things=False).crop((0, 0, 256, 128)).save(f"{O}/send-wall.png"); t = room(wall=False, words=False)
    for k, names in SHEETS.items():
        im = Image.new("RGB", (256, 96), GREEN); gap = (256 - sum(THINGS[n][2] - THINGS[n][0] for n in names)) // (len(names) + 1); x = gap
        for n in names: b = THINGS[n]; im.paste(t.crop(b), (x, 92 - (b[3] - b[1]))); print(k, n, x, 92 - (b[3] - b[1]), b[2] - b[0], b[3] - b[1]); x += b[2] - b[0] + gap
        im.save(f"{O}/send-{k}.png")
