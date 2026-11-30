"""The eating hand's fist in each frame of the eleven eating tries: the forward-most pixel that differs from the
standing frame, in the body's band; the tangerine laid there (behind the figure) for the preview."""
from PIL import Image
import json
PICK = {'atriumwoman': 'atriumwoman-a', 'railman': 'railman-a', 'res_pacer': 'res_pacer-a', 'line_a': 'line_a-c',
        'line_b': 'line_b-a', 'line_c': 'line_c-a', 'cleaner': 'cleaner-a', 'tourist': 'tourist-b', 'minibar': 'minibar-a',
        'towel_steward': 'towel_steward-a', 'housekeeper': 'housekeeper-a'}
PAL = {'K': '#2e222f', 'o': '#fb6b1d', 'O': '#ea4f36', 'h': '#fdcbb0', 'l': '#239063', 'L': '#165a4c'}
ROWS = ['....K.KK..', '...KlKllK.', '..KollLK..', '.KoooooOK.', 'KoohhooOOK', 'KohoooooOK', 'KOoOoooOOK', '.KOOOOOOK.', '..KOOOOK..', '...KKKK...']
PAL['y'] = '#fbb954'
BIT1 = ['..........', '..........', '..KKK.....', '.KoooK....', 'KoohhyK...', 'KohooyyKK.', 'KOoOoooyOK', '.KOOOOOOK.', '..KOOOOK..', '...KKKK...']
BIT2 = ['..........'] * 5 + ['KyyyyyyyyK', 'KOoOoooOOK', '.KOOOOOOK.', '..KOOOOK..', '...KKKK...']
def _pic(rows):
    im = Image.new('RGBA', (10, 10))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.': im.putpixel((x, y), tuple(int(PAL[c][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return im
fruit = _pic(ROWS)
BITES = [fruit, _pic(BIT1), _pic(BIT2)]

def fist(f0, f):
    w, h = f.size
    pts = []
    for y in range(14, 50):
        for x in range(w):
            a, b = f.getpixel((x, y)), f0.getpixel((x, y))
            if a[3] > 128 and (b[3] < 128 or sum(abs(a[i] - b[i]) for i in range(3)) > 60):
                pts.append((x, y))
    if not pts: return None
    xm = max(p[0] for p in pts)
    near = [p for p in pts if p[0] >= xm - 2]
    return (xm - 1, round(sum(p[1] for p in near) / len(near)))

if __name__ == '__main__':
    out = {}
    for n, d in PICK.items():
        fr = [Image.open(f'{d}/{i}.png').convert('RGBA') for i in range(9)]
        out[n] = [fist(fr[0], fr[i]) for i in range(1, 9)]
    json.dump(out, open('fists.json', 'w'), indent=0)
    for n, v in out.items(): print(n, v)
