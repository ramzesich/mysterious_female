"""The crew cabin's picture (`pic_crewcabin`): the user's photo of Bumbot by the fruit bowl
(`reference/photos/Bumbot/2026-07-17 17.19.17.heic`, git-ignored, never committed), he and the bowl kept sharp and the
room blurred round them, the blur starting at their edges and growing outward (the user, 2026-12-09). What was sent to
PixelLab is this, run as `python blur.py <out dir> 2 7 180 c1` from the repo's root (C1: 2 px at their edges to 7 at
180 px away, on the 576 x 432 picture); its output is not kept here (the room, blurred, is still their home)."""
import sys, numpy as np, cv2
from PIL import Image, ImageOps, ImageFilter
import pillow_heif; pillow_heif.register_heif_opener()
T = sys.argv[1]
S = 2  # work at 1152 x 864
im = ImageOps.exif_transpose(Image.open("reference/photos/Bumbot/2026-07-17 17.19.17.heic")).convert("RGB").resize((576*S, 432*S), Image.LANCZOS)
a = np.array(im)
mask = np.full(a.shape[:2], cv2.GC_BGD, np.uint8)
def rect(x0, y0, x1, y1, v): mask[y0*S:y1*S, x0*S:x1*S] = v
rect(178, 165, 512, 368, cv2.GC_PR_FGD)   # the cat
rect(84, 262, 192, 372, cv2.GC_PR_FGD)    # the bowl
rect(230, 230, 470, 330, cv2.GC_FGD)      # his body, surely
rect(205, 210, 275, 270, cv2.GC_FGD)      # his head
rect(100, 300, 180, 355, cv2.GC_FGD)      # the bowl's body
rect(212, 150, 262, 203, cv2.GC_BGD)      # between his ears
rect(276, 150, 298, 193, cv2.GC_BGD)      # the door frame over his ear
rect(40, 335, 93, 385, cv2.GC_BGD)        # the phone
bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
cv2.grabCut(cv2.cvtColor(a, cv2.COLOR_RGB2BGR), mask, None, bg, fg, 6, cv2.GC_INIT_WITH_MASK)
m = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
# keep the two largest pieces, fill holes
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
keep = sorted(range(1, n), key=lambda i: -st[i, cv2.CC_STAT_AREA])[:2]
m = np.isin(lab, keep).astype(np.uint8) * 255
cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
m = cv2.drawContours(np.zeros_like(m), cnts, -1, 255, -1)
Image.fromarray(m).resize((576, 432), Image.LANCZOS).save(f"{T}/bowl_mask.png")
# The blur starts right at their edges and grows outward (the user, 2026-12-09: "It should start right at the edges of them
# and slowly increase while we move outwards"): its radius R0 at the edge to RMAX at RAMP px (576 px scale). What is behind
# them is filled in from round them first (inpaint), so the blur near them is the wall's, not his black.
R0, RMAX, RAMP = (float(v) for v in sys.argv[2:5])
grow = cv2.dilate(m, np.ones((7 * S, 7 * S), np.uint8))
bgfill = cv2.inpaint(cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR), grow, 9 * S, cv2.INPAINT_TELEA)
bgim = Image.fromarray(cv2.cvtColor(bgfill, cv2.COLOR_BGR2RGB))
dist = cv2.distanceTransform((m == 0).astype(np.uint8), cv2.DIST_L2, 5) / S
r = R0 + (RMAX - R0) * np.clip(dist / RAMP, 0, 1)
levels = np.linspace(R0, RMAX, 9)
stack = [np.array(bgim.filter(ImageFilter.GaussianBlur(L * S)), np.float32) for L in levels]
k = (r - R0) / (levels[1] - levels[0]); i0 = np.clip(np.floor(k).astype(int), 0, len(levels) - 2); f = (k - i0)[..., None]
bl = np.zeros_like(stack[0])
for j in range(len(levels) - 1):
    sel = (i0 == j)[..., None]
    bl += sel * (stack[j] * (1 - f) + stack[j + 1] * f)
soft = np.array(Image.fromarray(m).filter(ImageFilter.GaussianBlur(0.8 * S)), np.float32)[..., None] / 255
out = np.array(im, np.float32) * soft + bl * (1 - soft)
out = Image.fromarray(out.clip(0, 255).astype(np.uint8)).resize((576, 432), Image.LANCZOS)
out.save(f"{T}/bowl_blurred_{sys.argv[5]}.png")
