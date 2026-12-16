"""Draws a shaded isometric 'brick' placeholder for every vehicle, in the
OpenTTD palette, using the sprite layout of tmpl_train in ng750.nml:
one row, boxes starting at y=1, x = 1, 10, 33, 66, 89, 98, 121, 154.

The brick is a real 3D box projected the way OpenTTD does it
(screen x = 2*(y - x), screen y = x + y - z), so every view and every
length is consistent. Paint over these PNGs to make the real vehicles.

Existing PNGs are never overwritten (so your artwork is safe);
run with --force to redraw all of them.

Lengths are read from the #define LEN_... lines in ng750.nml.
"""
import math
from PIL import Image, ImageDraw
from nml.palette import raw_palette_data

PAL = list(raw_palette_data[0])  # DEFAULT (Windows) palette

# ---- brick size (world units; 1 unit of length = 1/8 vehicle) ----
HEIGHT = 6          # body height in pixels
HALF_WIDTH = 1      # half the body width (keep it a whole number)
CHASSIS = 2         # dark band at the bottom of the sides (frame / wheels)

# company colour ramp 198 (dark) .. 205 (light): recoloured in game
TOP, LIT, SHADE, DARK = 205, 203, 200, 198
FRAME = 1           # filled in below with a near-black palette index

BOX_X = [1, 10, 33, 66, 89, 98, 121, 154]
# axis of travel in world coordinates for views N, NE, E, SE, S, SW, W, NW
AXIS = [(-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1)]
# where the old (verified) full-length silhouettes sat in each box:
# (centre x of bounding box, bottom y), measured from the NML train example
ANCHOR = [(3.5, 23), (10.5, 19), (15, 15), (10.5, 19)] * 2

def nearest(rgb):
    best, bi = 1e9, 1
    for i in range(1, 256):
        if 215 <= i <= 254:
            continue
        r, g, b = PAL[i*3:i*3+3]
        d = (r-rgb[0])**2 + (g-rgb[1])**2 + (b-rgb[2])**2
        if d < best: best, bi = d, i
    return bi

FRAME = nearest((35, 35, 35))

def proj(x, y, z):
    return 2 * (y - x), x + y - z

def brick_faces(view, length, height=None, top=None, z0=0, lit=None, shade=None):
    height = HEIGHT if height is None else height
    top = TOP if top is None else top
    ax, ay = AXIS[view]
    # perpendicular (width) direction; whole numbers keep the 2:1 pixel lines clean
    px, py = -ay, ax
    # front fixed at +4 units, rear at 4 - length
    f, r = 4, 4 - length
    def pt(a, s, z):  # a = along axis, s = side (-1/1), z = height
        return (ax*a + px*s*HALF_WIDTH, ay*a + py*s*HALF_WIDTH, z)
    c = {}
    for a, an in ((f, "f"), (r, "r")):
        for s, sn in ((-1, "L"), (1, "R")):
            for z, zn in ((z0, "b"), (height, "t")):
                c[an+sn+zn] = pt(a, s, z)
    faces = []
    # vertical faces: (corner names, outward normal in world xy)
    sides = [
        (("fLb", "fRb", "fRt", "fLt"), (ax, ay)),          # front end
        (("rLb", "rRb", "rRt", "rLt"), (-ax, -ay)),        # rear end
        (("fLb", "rLb", "rLt", "fLt"), (-px, -py)),        # left side
        (("fRb", "rRb", "rRt", "fRt"), (px, py)),          # right side
    ]
    for names, (nx, ny) in sides:
        facing = nx + ny                  # viewer looks from +x,+y
        if facing <= 0:
            continue
        # light from the left of the screen: faces pointing +x (screen-left) are lit
        L_, S_ = (lit or LIT), (shade or SHADE)
        colour = L_ if nx > ny else S_ if ny > nx else (L_ if lit else (LIT + SHADE) // 2)
        faces.append(([c[n] for n in names], colour, True))
    faces.append(([c[n] for n in ("fLt", "fRt", "rRt", "rLt")], top, False))
    return faces

def draw_view(d, view, length, height=None, top=None, row_y=0, tarp=0):
    faces = brick_faces(view, length, height, top)
    if tarp:   # load cover on top of the body: z = height .. height + tarp
        h0 = HEIGHT if height is None else height
        faces += [(pts, col, False) for pts, col, _ in
                  brick_faces(view, length, h0 + tarp, TARP_TOP, z0=h0, lit=TARP_LIT, shade=TARP_SHADE)]
    # calibrate: a full-length brick sits where the verified silhouette did
    full = [proj(*p) for f, _, _ in brick_faces(view, 8) for p in f]
    xs, ys = [p[0] for p in full], [p[1] for p in full]
    ax_, ay_ = ANCHOR[view]
    dx = round(ax_ - (min(xs) + max(xs)) / 2)
    dy = round(ay_ - max(ys))
    bx = BOX_X[view]
    for pts, colour, is_side in faces:
        sp = [(bx + round(proj(*p)[0] + dx), row_y + 1 + round(proj(*p)[1] + dy)) for p in pts]
        d.polygon(sp, fill=colour)
        if is_side and CHASSIS:
            # dark frame band along the bottom of each visible side
            bot = [p for p in pts if p[2] == 0]
            band = bot + [(p[0], p[1], CHASSIS) for p in reversed(bot)]
            sp = [(bx + round(proj(*p)[0] + dx), row_y + 1 + round(proj(*p)[1] + dy)) for p in band]
            d.polygon(sp, fill=FRAME)

# box sizes per view (w, h); views 4-7 use the same sizes as 0-3
BOX_SIZE = [(8, 24), (22, 20), (32, 16), (22, 20)] * 2
WHITE = 255  # outside the boxes: just a guide, never drawn in game

import os, sys
FORCE = "--force" in sys.argv

ROW = 26  # height of one sprite row; extra rows (loading stages) go below

def sheet(path, length, views=8, stages=None):
    """views=8: all directions (locos, anything with a distinct front/back).
    views=4: symmetric vehicles; the game reuses these 4 for the other
    directions (see tmpl_train_sym in ng750.nml).
    stages: optional list of (body height, top colour, tarp height), one
    sprite row each, e.g. empty / half / full loading stages."""
    if os.path.exists(path) and not FORCE:
        print("skipped (already exists):", path)
        return
    stages = stages or [(None, None, 0)]
    width = 178 if views == 8 else 89
    img = Image.new("P", (width, ROW * len(stages)), WHITE)
    img.putpalette(PAL)
    for r, (height, top, tarp) in enumerate(stages):
        y0 = ROW * r
        for view in range(views):
            # draw each view on its own layer, then copy only its box, so nothing
            # can spill into the white gap or a neighbouring box
            layer = Image.new("P", img.size, 0)
            draw_view(ImageDraw.Draw(layer), view, length, height, top, y0, tarp)
            w, h = BOX_SIZE[view]
            box = (BOX_X[view], y0 + 1, BOX_X[view] + w, y0 + 1 + h)
            img.paste(layer.crop(box), box[:2])   # blue (0) inside = transparent
    img.save(path)

# Lengths come from the #define LEN_... lines in ng750.nml, so there is one place to change them.
import re
_here = os.path.dirname(os.path.abspath(__file__))
_nml = open(os.path.join(_here, "..", "ng750.nml")).read()
LEN = {k: int(v) for k, v in re.findall(r"#define\s+(LEN_\w+)\s+(\d+)", _nml)}

# locomotives and tender: 8 views
sheet("gfx/vl7.png",         LEN["LEN_VL7"])
sheet("gfx/vl7_tender.png",  LEN["LEN_VL7_TENDER"])
sheet("gfx/nol4.png",        LEN["LEN_NOL4"])
# symmetric wagons: 4 views
# open wagon: 3 loading stages (rows) - empty, part loaded (low tarp), full (high tarp)
INSIDE = nearest((60, 45, 30))           # dark wagon floor seen from above
TARP_TOP, TARP_LIT, TARP_SHADE = nearest((110, 115, 80)), nearest((90, 95, 65)), nearest((65, 70, 45))
sheet("gfx/wagon_open.png",  LEN["LEN_OPEN"], views=4,
      stages=[(4, INSIDE, 0), (4, INSIDE, 1), (4, INSIDE, 3)])
sheet("gfx/wagon_van.png",   LEN["LEN_VAN"],   views=4)
sheet("gfx/wagon_tank.png",  LEN["LEN_TANK"],  views=4)
sheet("gfx/coach.png",       LEN["LEN_COACH"], views=4)
print("placeholders written")
