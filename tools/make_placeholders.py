"""Draws a shaded isometric 'brick' placeholder for every vehicle, in the
OpenTTD palette, using the sprite layout of tmpl_train in ng750.nml:
one row, boxes starting at y=1, x = 1, 10, 33, 66, 89, 98, 121, 154.

The brick is a real 3D box projected the way OpenTTD does it
(screen x = 2*(y - x), screen y = x + y - z), so every view and every
length is consistent. Paint over these PNGs to make the real vehicles.

Existing PNGs are never overwritten (so your artwork is safe);
run with --force to redraw all of them.

Lengths are in 1/8 of a full vehicle - keep them in sync with "length:" in ng750.nml.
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

def brick_faces(view, length):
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
            for z, zn in ((0, "b"), (HEIGHT, "t")):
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
        colour = LIT if nx > ny else SHADE if ny > nx else (LIT + SHADE) // 2
        faces.append(([c[n] for n in names], colour, True))
    faces.append(([c[n] for n in ("fLt", "fRt", "rRt", "rLt")], TOP, False))
    return faces

def draw_view(d, view, length):
    faces = brick_faces(view, length)
    # calibrate: a full-length brick sits where the verified silhouette did
    full = [proj(*p) for f, _, _ in brick_faces(view, 8) for p in f]
    xs, ys = [p[0] for p in full], [p[1] for p in full]
    ax_, ay_ = ANCHOR[view]
    dx = round(ax_ - (min(xs) + max(xs)) / 2)
    dy = round(ay_ - max(ys))
    bx = BOX_X[view]
    for pts, colour, is_side in faces:
        sp = [(bx + round(proj(*p)[0] + dx), 1 + round(proj(*p)[1] + dy)) for p in pts]
        d.polygon(sp, fill=colour)
        if is_side and CHASSIS:
            # dark frame band along the bottom of each visible side
            bot = [p for p in pts if p[2] == 0]
            band = bot + [(p[0], p[1], CHASSIS) for p in reversed(bot)]
            sp = [(bx + round(proj(*p)[0] + dx), 1 + round(proj(*p)[1] + dy)) for p in band]
            d.polygon(sp, fill=FRAME)

# box sizes per view (w, h); views 4-7 use the same sizes as 0-3
BOX_SIZE = [(8, 24), (22, 20), (32, 16), (22, 20)] * 2
WHITE = 255  # outside the boxes: just a guide, never drawn in game

import os, sys
FORCE = "--force" in sys.argv

def sheet(path, length, views=8):
    """views=8: all directions (locos, anything with a distinct front/back).
    views=4: symmetric vehicles; the game reuses these 4 for the other
    directions (see tmpl_train_sym in ng750.nml)."""
    if os.path.exists(path) and not FORCE:
        print("skipped (already exists):", path)
        return
    width = 178 if views == 8 else 89
    img = Image.new("P", (width, 26), WHITE)
    img.putpalette(PAL)
    for view in range(views):
        # draw each view on its own layer, then copy only its box, so nothing
        # can spill into the white gap or a neighbouring box
        layer = Image.new("P", (width, 26), 0)
        draw_view(ImageDraw.Draw(layer), view, length)
        w, h = BOX_SIZE[view]
        box = (BOX_X[view], 1, BOX_X[view] + w, 1 + h)
        img.paste(layer.crop(box), box[:2])   # blue (0) inside = transparent
    img.save(path)

# locomotives: 8 views (lengths must match "length:" in ng750.nml)
sheet("gfx/diesel.png",      7)
sheet("gfx/vl7_tender.png",  3)   # tender for the VL7 (articulated part)
# symmetric wagons: 4 views (lengths must match "length:" AND tmpl_train_sym(...))
sheet("gfx/wagon_open.png",  5, views=4)
sheet("gfx/wagon_van.png",   5, views=4)
sheet("gfx/coach.png",       7, views=4)
print("placeholders written")
