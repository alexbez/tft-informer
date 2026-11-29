"""Parametric desk stand for a 3.5" SPI TFT (MSP3520, 320x480) + ESP32-S3-DevKitC-1.

Seen from the front, standing on the desk (portrait, leaning back by `tilt`):

        +-----------------+
        |  +-----------+  |
        |  |           |  |      the screen sits in a box; behind it, a 42 mm deep
        |  |  3.5" TFT |  |      space holds the Dupont wiring and, lying across
        |  |  320x480  |  |      the box, the ESP32-S3 board (USB-C out of the
  SD -> |  |           |  | <- USB-C  right side wall)
        |  +-----------+  |
        |                 |
        \_________________/  <- wedge foot, sets the viewing angle

Parts (exported to out/, in print orientation):
  stand_front.stl   box + front bezel + wedge foot (print front face down, no supports)
  stand_back.stl    back cover; the ESP32 board lies in its cradle (print outside
                    down, no supports)

Run:  /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd stand.py
      PREVIEW=1 ... renders the preview PNGs too (slow).

Coordinates ("box frame"): X to the right as seen from the front, Y up along the
screen, Z towards the viewer. Z = 0 is the front face, the back cover is at -Z.
The display PCB occupies X = -28.17..28.17, Y = 0..98.
"""

import math
import os
import sys

import FreeCAD
import Part
from FreeCAD import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
for a in sys.argv:
    if a.endswith("stand.py"):
        HERE = os.path.dirname(os.path.abspath(a))
OUT = os.environ.get("OUT_DIR", os.path.join(HERE, "out"))

# =============================================================================
# Parameters (mm, degrees)
# =============================================================================
P = dict(
    # --- printing / fit (Bambu Lab, 0.4 mm nozzle, PLA/PETG) ---
    fit=0.3,            # clearance around boards
    wall=2.0,           # side / top / bottom walls
    face=2.0,           # front face
    floor=2.0,          # back cover plate
    top_r=6.0,          # outer radius of the two top corners
    edge_r=1.0,         # rounding of the front face and back plate outer edges

    # --- stand ---
    tilt=20.0,          # screen leans back from vertical
    foot_extra=8.0,     # the foot reaches this far behind the back cover
    foot_end_t=1.5,     # thickness of the foot's rear tip

    # --- MSP3520 display (lcdwiki MSP3520_Size.pdf, front view: x from the
    #     left PCB edge, y from the top edge; J4/SD pads at the top, J2 at the bottom) ---
    lcd_w=56.34, lcd_h=98.0, lcd_t=1.6,
    lcd_stack=4.2,                        # RTP 1.2 + LCD 2.5 + back tape 0.5: glass front -> PCB front
    lcd_rtp=(0.67, 6.64, 55.00, 84.36),   # touch panel outline (x, y, w, h), 1.2 thick
    lcd_bl=(0.42, 6.54, 55.50, 84.96),    # LCD / backlight outline, 3.0 thick incl. tape
    lcd_aa=(3.69, 9.95, 48.96, 73.44),    # active (visible) area
    lcd_hole=(3.42, 3.0), lcd_hole_dx=49.5, lcd_hole_dy=92.0, lcd_hole_d=3.2,
    lcd_back_parts=3.0,                   # "3.00 Max (SMD)" on the back
    lcd_back_zone=(6.0, 92.0),            # y range with parts on the back (none at the hole rows)
    # J2: 14 pins, pin 1 at x 11.66, 2.0 mm from the bottom edge, pins point to the back
    lcd_hdr_x0=11.66, lcd_hdr_y=96.0, lcd_hdr_n=14, pitch=2.54,
    lcd_hdr_spacer=2.54, lcd_hdr_pin=8.38, lcd_hdr_front=1.19,
    # SD socket on the back, card enters from the left PCB edge (front view);
    # the drawing only gives 32.15 from the top edge, the rest is scaled off the drawing
    lcd_sd=(1.6, 17.6, 19.2, 29.4), lcd_sd_card_y=32.15,
    sd_slot=True, sd_slot_l=27.0, sd_slot_h=3.6,

    glass_gap=0.3,      # glass front -> inside of the front face
    win_margin=0.6,     # window = active area + this on every side
    win_chamfer=1.2,
    standoff_d=5.5, lcd_pilot_d=2.5, lcd_screw_head=(5.5, 2.0),

    # --- ESP32-S3-DevKitC-1 (Espressif PCB drawing: 62.74 x 25.40) ---
    # u: along the board from the USB end, v: across, w: up from the component side
    esp_l=62.74, esp_w=25.4, esp_t=1.6,
    esp_rows=22.86, esp_pins=22, esp_pin0=3.0,      # first pin centre from the USB end
    esp_mod=(18.0, 25.5, 3.1),                      # WROOM-1 at the far end: length, width, height
    esp_usb_v=(-6.0, 6.0), esp_usb=(8.94, 7.35, 3.26), esp_usb_over=0.5,
    esp_parts_h=3.0,                                # other parts on the component side
    esp_stub=2.0,                                   # pin stubs + solder on the component side
    esp_y=30.0,         # board centre line (box Y)
    usb_side=+1,        # +1: USB-C through the right side wall, -1: left
    # pre-soldered pins point to the front; Dupont plugs on them, wires bend over the display back
    plug_spacer=2.5, plug_l=14.0,
    wire_room=5.0,      # plug ends -> display back parts, room for the wire bends
    usb_plug=(8.4, 2.6, 6.6), usb_overmold=(12.4, 6.5, 22.0),   # cable plug: shell / overmold w, h, l
    usb_open=(7.8, 0.4),                            # opening height, extra width per side

    rib_t=6.0, rib_gap=0.1,     # ribs from the front face hold the ESP32 at both ends
    pad_gap=0.1,                # cradle pads under the module / USB receptacles
    fence_t=1.2, fence_gap=0.3,
    fence_above=1.5,            # fences rise this far above the board's pin side
    # snap hooks over the far (module) end of the ESP32: they flex outwards as the board is pressed in
    hook_t=1.0, hook_v=(4.0, 9.0), hook_gap=0.2, hook_lip=0.7, hook_lip_t=0.8, lip_gap=0.1,
    # stops against the inner end of the WROOM module (keep the board from sliding towards the USB end)
    stop_l=1.5, stop_v=(8.5, 9.9), stop_up=1.0, stop_gap=0.15,

    # --- back cover ---
    rim_t=1.2, rim_h=2.0, rim_gap=0.2,
    boss_d=6.4, boss_top=-25.0,     # pillar runs from the back cover to here (14.6 mm long)
    boss_clear=0.3,     # pillars sit beside the display, this far from its edge, so the display
                        # drops straight into the box past them
    boss_y=11.5,        # pillar centres this far from the top / bottom inside walls
    # the pillars are joined to the side walls along their length, with a 45 deg taper at the end
    access_d=7.0,       # free column above each display screw (head 5.5 + screwdriver room)
    screw_pilot_d=2.6, screw_clear_d=3.4, screw_len=None,
    cbore_d=6.5, cbore_h=1.0,   # flat-bottomed recess for the cover screws' pan heads
    cbore_skin=0.2,     # one-layer skin over the screw hole at the recess bottom, so the recess
                        # roof prints as a clean bridge; the screw pokes through it. 0 = open hole
    vents=5, vent_w=2.4, vent_l=30.0, vent_y=(64.0, 90.0),
)
globals().update(P)

# =============================================================================
# Derived layout
# =============================================================================
t_rad = math.radians(tilt)


def lcd_xy(dx, dy):
    """Drawing coordinates (front view, from the top-left PCB corner) -> box X, Y."""
    return dx - lcd_w / 2.0, lcd_h - dy


# Z stack, front to back
face_in = -face
z_glass = face_in - glass_gap                 # touch panel front
z_lcd = z_glass - 1.2                         # LCD front
z_pf = z_glass - lcd_stack                    # display PCB front
z_pb = z_pf - lcd_t                           # display PCB back
z_parts = z_pb - lcd_back_parts               # display back parts end
z_tips = z_parts - wire_room                  # ESP32 Dupont plug ends
z_epin = z_tips - plug_l - plug_spacer        # ESP32 pin side (faces the display)
z_ec = z_epin - esp_t                         # ESP32 component side (faces the back cover)
z_ci = z_ec - max(esp_mod[2], esp_usb[2]) - pad_gap - 2.0   # inside of the back cover (2 mm pads)
z_back = z_ci - floor                         # outside of the back cover
depth = -z_back

# Box (inside / outside)
esp_end = esp_l + esp_usb_over                # USB receptacle face -> far PCB end
bx = lcd_w / 2 + fit + boss_clear + boss_d / 2        # pillar centre X, beside the display
in_w = max(lcd_w + 2 * fit + 2 * 3.0, esp_end + 0.2 + 0.4,
           2 * (bx + boss_d / 2 - 0.7))                 # pillar sunk 0.7 mm into the wall
in_w = math.ceil(in_w * 2) / 2
in_y0, in_y1 = -0.5, lcd_h + 0.5
out_w = in_w + 2 * wall
y0, y1 = in_y0 - wall, in_y1 + wall
foot_len = depth + foot_extra
foot_drop = foot_end_t + foot_len * math.tan(t_rad)     # foot height under the front face

# ESP32 placement: centred across the box, so the ribs at both side walls reach its ends
s = usb_side
x_usb_face = s * (esp_end / 2)
x_usb_end = x_usb_face - s * esp_usb_over     # PCB end at the USB side


def e2b(u, v, w):
    """ESP32 board coordinates -> box coordinates."""
    return V(x_usb_end - s * u, esp_y + v, z_ec - w)


def ebox(u0, u1, v0, v1, w0, w1):
    a, b = e2b(u0, v0, w0), e2b(u1, v1, w1)
    return box(min(a.x, b.x), min(a.y, b.y), min(a.z, b.z),
               max(a.x, b.x), max(a.y, b.y), max(a.z, b.z))


# =============================================================================
# Helpers
# =============================================================================
def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(d, x, y, z0, z1):
    return Part.makeCylinder(d / 2.0, z1 - z0, V(x, y, z0), V(0, 0, 1))


def top_rounded_box(x0, x1, ya, yb, z0, z1, r):
    """Box whose two top (max Y) edges along Z are rounded."""
    b = box(x0, ya, z0, x1, yb, z1)
    if r <= 0:
        return b
    edges = [e for e in b.Edges
             if abs(e.Vertexes[0].Z - e.Vertexes[1].Z) > 1e-6
             and all(abs(v.Y - yb) < 1e-6 for v in e.Vertexes)]
    return b.makeFillet(r, edges)


def prism_x(x0, x1, pts_yz):
    pts = [V(x0, y, z) for (y, z) in pts_yz]
    face_ = Part.Face(Part.makePolygon(pts + [pts[0]]))
    return face_.extrude(V(x1 - x0, 0, 0))


def prism_y(y0_, y1_, pts_xz):
    pts = [V(x, y0_, z) for (x, z) in pts_xz]
    face_ = Part.Face(Part.makePolygon(pts + [pts[0]]))
    return face_.extrude(V(0, y1_ - y0_, 0))


def frustum(cx, cy, z0, l0, w0, z1, l1, w1):
    def rect(z, l, w):
        return Part.makePolygon([V(cx - l / 2, cy - w / 2, z), V(cx + l / 2, cy - w / 2, z),
                                 V(cx + l / 2, cy + w / 2, z), V(cx - l / 2, cy + w / 2, z),
                                 V(cx - l / 2, cy - w / 2, z)])
    return Part.makeLoft([rect(z0, l0, w0), rect(z1, l1, w1)], True)


def round_edges_at(shape, z, r, outer_only=None):
    edges = [e for e in shape.Edges if all(abs(v.Z - z) < 1e-6 for v in e.Vertexes)]
    if outer_only:
        edges = [e for e in edges if outer_only(e)]
    try:
        return shape.makeFillet(r, edges)
    except Exception as ex:  # keep the sharp edge if OCC cannot fillet
        print("edge rounding skipped:", ex)
        return shape


def fuse(shapes):
    out = shapes[0]
    for o in shapes[1:]:
        out = out.fuse(o)
    return out.removeSplitter()


def cut_all(shape, cuts):
    for c in cuts:
        shape = shape.cut(c)
    return shape.removeSplitter()


lcd_holes = []
for sx in (-1, 1):
    for sy in (0, 1):
        hx, hy = lcd_xy(lcd_hole[0], lcd_hole[1] + sy * lcd_hole_dy)
        lcd_holes.append((sx * abs(hx), hy))

bosses = [(sx * bx, yy) for sx in (-1, 1) for yy in (in_y0 + boss_y, in_y1 - boss_y)]

usb_open_w = (esp_usb_v[1] - esp_usb_v[0]) + usb_overmold[0] + 2 * usb_open[1]
usb_zc = z_ec - esp_usb[2] / 2
usb_open_z = (z_ci - 0.1, usb_zc + usb_open[0] / 2)

sd_y = lcd_h - lcd_sd_card_y


# =============================================================================
# Front part: bezel, box walls, wedge foot
# =============================================================================
def foot():
    e, run = foot_end_t, foot_len
    return prism_x(-out_w / 2, out_w / 2,
                   [(y0, 0.0), (y0 - foot_drop, 0.0), (y0 - e, -run), (y0, -run)])


def pillar_rect(x, y, grow=0.0):
    """Footprint of a boss pillar: from its inner side out into the side wall."""
    sx = 1 if x > 0 else -1
    r = boss_d / 2 + grow
    xa, xb = sorted((x - sx * r, sx * (in_w / 2 + 1.0)))
    return sx, xa, xb, y - r, y + r


def wall_pillar(x, y):
    """Boss column joined to the side wall along its whole length, rounded on the inside,
    with a 45 deg taper towards the front face so it prints without supports."""
    sx, xa, xb, ya, yb = pillar_rect(x, y)
    xw = sx * (in_w / 2 + 1.0)
    xa2, xb2 = sorted((x, xw))
    col = fuse([box(xa2, ya, z_ci, xb2, yb, boss_top), cyl(boss_d, x, y, z_ci, boss_top)])
    h = (xb - xa) + 0.2
    za = boss_top - 0.01
    sq0 = Part.makePolygon([V(xa, ya, za), V(xb, ya, za), V(xb, yb, za), V(xa, yb, za),
                            V(xa, ya, za)])
    ta, tb = sorted((xw, xw - sx * 0.05))
    zt = boss_top + h
    sq1 = Part.makePolygon([V(ta, ya, zt), V(tb, ya, zt), V(tb, yb, zt), V(ta, yb, zt),
                            V(ta, ya, zt)])
    wedge = Part.makeLoft([sq0, sq1], True)
    # trim the wedge to the pillar's own rounded outline, so the taper continues the round
    # pillar seamlessly instead of sticking out as a square block
    d_shape = fuse([box(xa2, ya, za - 0.01, xb2, yb, zt + 0.01),
                    cyl(boss_d, x, y, za - 0.01, zt + 0.01)])
    return fuse([col, wedge.common(d_shape)])


def front_part():
    outer = fuse([top_rounded_box(-out_w / 2, out_w / 2, y0, y1, z_ci, 0.0, top_r), foot()])
    outer = round_edges_at(outer, 0.0, edge_r)
    inner = top_rounded_box(-in_w / 2, in_w / 2, in_y0, in_y1, z_ci - 1, face_in, top_r - wall)
    shell = outer.cut(inner)

    adds = []
    # display standoffs
    for (x, y) in lcd_holes:
        adds.append(cyl(standoff_d, x, y, z_pf, face_in + 0.01))
    # back-cover screw bosses: solid pillars joined to the side walls
    clip = top_rounded_box(-out_w / 2, out_w / 2, y0, y1, z_ci - 1, 1, top_r)
    for (x, y) in bosses:
        adds.append(wall_pillar(x, y).common(clip))
    # ESP32 hold-down ribs at both board ends (on the pin side, between the pin rows)
    xr = lcd_w / 2 + fit + 0.35
    for sx in (-1, 1):
        x_a, x_b = sorted((sx * xr, sx * (in_w / 2 + 0.01)))
        adds.append(box(x_a, esp_y - rib_t / 2, z_epin + rib_gap, x_b, esp_y + rib_t / 2,
                        face_in + 0.01))
    shell = fuse([shell] + adds)

    cuts = []
    # screen window with an outer chamfer
    ax0, ay1 = lcd_xy(lcd_aa[0], lcd_aa[1])
    ax1, ay0 = lcd_xy(lcd_aa[0] + lcd_aa[2], lcd_aa[1] + lcd_aa[3])
    wl, wh = ax1 - ax0 + 2 * win_margin, ay1 - ay0 + 2 * win_margin
    wcx, wcy = (ax0 + ax1) / 2, (ay0 + ay1) / 2
    cuts.append(box(wcx - wl / 2, wcy - wh / 2, face_in - 0.1, wcx + wl / 2, wcy + wh / 2, 0.1))
    cuts.append(frustum(wcx, wcy, -win_chamfer, wl, wh, 0.01,
                        wl + 2 * win_chamfer + 0.02, wh + 2 * win_chamfer + 0.02))
    # pilot holes: display standoffs (1 mm of face left in front), cover bosses
    for (x, y) in lcd_holes:
        cuts.append(cyl(lcd_pilot_d, x, y, z_pf - 0.1, -1.0))
    for (x, y) in bosses:
        cuts.append(cyl(screw_pilot_d, x, y, z_ci - 0.1, boss_top - 1.0))
    # USB-C opening: a notch at the back edge of the side wall, closed by the cover
    xs = s * in_w / 2
    xa, xb = sorted((xs - s * 0.5, s * (out_w / 2 + 1)))
    cuts.append(box(xa, esp_y - usb_open_w / 2, usb_open_z[0], xb, esp_y + usb_open_w / 2,
                    usb_open_z[1]))
    # SD card slot in the left wall (as seen from the front)
    if sd_slot:
        cuts.append(box(-out_w / 2 - 1, sd_y - sd_slot_l / 2, z_pb - sd_slot_h + 0.1,
                        -in_w / 2 + 0.5, sd_y + sd_slot_l / 2, z_pb + 0.1))
    return cut_all(shell, cuts)


# =============================================================================
# Back cover with the ESP32 cradle
# =============================================================================
def back_cover():
    plate = top_rounded_box(-out_w / 2, out_w / 2, y0, y1, z_back, z_ci, top_r)
    plate = round_edges_at(plate, z_back, edge_r)
    g = rim_gap
    rim = top_rounded_box(-in_w / 2 + g, in_w / 2 - g, in_y0 + g, in_y1 - g, z_ci - 0.01,
                          z_ci + rim_h, top_r - wall - g).cut(
        top_rounded_box(-in_w / 2 + g + rim_t, in_w / 2 - g - rim_t, in_y0 + g + rim_t,
                        in_y1 - g - rim_t, z_ci - 1, z_ci + rim_h + 1,
                        max(top_r - wall - g - rim_t, 0.5)))
    rim_cuts = []
    for (x, y) in bosses:      # clear the corner pillars
        sx, xa, xb, ya, yb = pillar_rect(x, y, rim_gap)
        rim_cuts.append(box(xa, ya, z_ci - 1, xb, yb, z_ci + rim_h + 1))
    xs = s * in_w / 2
    xa, xb = sorted((xs - s * 3.0, xs + s * 1.0))
    rim_cuts.append(box(xa, esp_y - usb_open_w / 2 - 0.5, z_ci - 1,
                        xb, esp_y + usb_open_w / 2 + 0.5, z_ci + rim_h + 1))
    rim = cut_all(rim, rim_cuts)

    adds = [plate, rim]
    # cradle pads: under the WROOM module and under the two USB-C receptacles
    ml, mw, mh = esp_mod
    adds.append(ebox(esp_l - ml + 1.0, esp_l - 1.0, -mw / 2 + 2.0, mw / 2 - 2.0,
                     mh + pad_gap, (z_ec - z_ci) + 0.01))
    uw, ul, uh = esp_usb
    for v in esp_usb_v:
        adds.append(ebox(0.5, ul - esp_usb_over - 0.5, v - uw / 2 + 1.0, v + uw / 2 - 1.0,
                         uh + pad_gap, (z_ec - z_ci) + 0.01))
    # fences along the long board edges
    x_lo = -in_w / 2 + g + rim_t + 0.5
    x_hi = in_w / 2 - g - rim_t - 0.5
    for sv in (-1, 1):
        ya = esp_y + sv * (esp_w / 2 + fence_gap)
        yb = ya + sv * fence_t
        adds.append(box(x_lo, min(ya, yb), z_ci - 0.01, x_hi, max(ya, yb), z_epin + fence_above))
    # snap hooks at the far end: arm beside the board end, lip over the pin side, 45 deg lead-in
    x_far = x_usb_end - s * esp_l                     # far PCB end (the module is flush with it)
    zl0 = z_epin + lip_gap
    zl1 = zl0 + hook_lip_t
    z_top = zl1 + hook_lip + 0.2
    xa_in = x_far - s * hook_gap                      # arm face towards the board
    xa_out = xa_in - s * hook_t
    x_lip = x_far + s * hook_lip
    for sv in (-1, 1):
        ya, yb = sorted((esp_y + sv * hook_v[0], esp_y + sv * hook_v[1]))
        arm = box(min(xa_in, xa_out), ya, z_ci - 0.01, max(xa_in, xa_out), yb, z_top)
        lip = prism_y(ya, yb, [(xa_in, zl0), (x_lip, zl0), (x_lip, zl1), (xa_in, z_top)])
        adds += [arm, lip]
    # stops at the module's inner end, beside it (clear of the parts and the pin stubs)
    ml, mh = esp_mod[0], esp_mod[2]
    for sv in (-1, 1):
        adds.append(ebox(esp_l - ml - stop_gap - stop_l, esp_l - ml - stop_gap,
                         sv * stop_v[0], sv * stop_v[1], mh - stop_up, (z_ec - z_ci) + 0.01))
    cover = fuse(adds)

    cuts = []
    for (x, y) in bosses:      # clearance hole + flat counterbore for a pan head
        cuts.append(cyl(screw_clear_d, x, y, z_back + cbore_h + cbore_skin, z_ci + 1))
        cuts.append(cyl(cbore_d, x, y, z_back - 1, z_back + cbore_h))
    # vent slots behind the upper part of the display
    if vents:
        pitch_v = (vent_y[1] - vent_y[0]) / max(vents - 1, 1)
        for i in range(vents):
            y = vent_y[0] + i * pitch_v
            cuts.append(Part.makeBox(vent_l, vent_w, floor + 2,
                                     V(-vent_l / 2, y - vent_w / 2, z_back - 1)))
    return cut_all(cover, cuts)


# =============================================================================
# Board models (for checks and previews)
# =============================================================================
def lcd_rect(r, za, zb):
    x0, y1_ = lcd_xy(r[0], r[1])
    x1, y0_ = lcd_xy(r[0] + r[2], r[1] + r[3])
    return box(x0, y0_, min(za, zb), x1, y1_, max(za, zb))


def display_model():
    pcb = box(-lcd_w / 2, 0, z_pb, lcd_w / 2, lcd_h, z_pf)
    for (x, y) in lcd_holes:
        pcb = pcb.cut(cyl(lcd_hole_d, x, y, z_pb - 1, z_pf + 1))
    rtp = lcd_rect(lcd_rtp, z_glass, z_lcd)
    lcd = lcd_rect(lcd_bl, z_lcd, z_pf)
    hx0, hy = lcd_xy(lcd_hdr_x0, lcd_hdr_y)
    hx1 = hx0 + (lcd_hdr_n - 1) * pitch
    hw = pitch / 2
    stubs = box(hx0 - 0.32, hy - 0.32, z_pf, hx1 + 0.32, hy + 0.32, z_pf + lcd_hdr_front)
    spacer = box(hx0 - hw, hy - hw, z_pb - lcd_hdr_spacer, hx1 + hw, hy + hw, z_pb)
    plugs = box(hx0 - hw, hy - hw, z_pb - lcd_hdr_spacer - plug_l, hx1 + hw, hy + hw,
                z_pb - lcd_hdr_spacer)
    ya, yb = lcd_back_zone
    parts = box(-lcd_w / 2, lcd_h - yb, z_parts, lcd_w / 2, lcd_h - ya, z_pb)
    heads = fuse([cyl(lcd_screw_head[0], x, y, z_pb - lcd_screw_head[1], z_pb)
                  for (x, y) in lcd_holes])
    board = fuse([pcb, rtp, lcd, stubs, spacer])
    card = None
    if sd_slot:   # full-size SD card pushed into the socket from the left
        sx0, _ = lcd_xy(lcd_sd[0], 0)
        card = box(-out_w / 2 - 15, sd_y - 12.0, z_pb - 0.4 - 2.1, sx0 + 10, sd_y + 12.0,
                   z_pb - 0.4)
    return dict(board=board, rtp=rtp, plugs=plugs, parts=parts, heads=heads, card=card)


def esp32_model():
    pcb = ebox(0, esp_l, -esp_w / 2, esp_w / 2, -esp_t, 0)
    ml, mw, mh = esp_mod
    module = ebox(esp_l - ml, esp_l, -mw / 2, mw / 2, 0, mh)
    uw, ul, uh = esp_usb
    usb = fuse([ebox(-esp_usb_over, ul - esp_usb_over, v - uw / 2, v + uw / 2, 0, uh)
                for v in esp_usb_v])
    parts = ebox(ul, esp_l - ml - 0.5, -8.0, 8.0, 0, esp_parts_h)
    u0 = esp_pin0 - pitch / 2
    u1 = esp_pin0 + (esp_pins - 1) * pitch + pitch / 2
    stubs, spacers, plugs = [], [], []
    for v in (-esp_rows / 2, esp_rows / 2):
        stubs.append(ebox(u0, u1, v - 1.0, v + 1.0, 0, esp_stub))
        spacers.append(ebox(u0, u1, v - pitch / 2, v + pitch / 2, -esp_t - plug_spacer, -esp_t))
        plugs.append(ebox(u0, u1, v - pitch / 2, v + pitch / 2, -esp_t - plug_spacer - plug_l,
                          -esp_t - plug_spacer))
    board = fuse([pcb, module, usb, parts] + stubs + spacers)
    return dict(board=board, pcb=pcb, module=module, usb=usb, plugs=fuse(plugs))


def usb_cable(v):
    """USB-C cable plug inserted into the receptacle at board position v."""
    pw, ph, pl = usb_plug
    ow, oh, ol = usb_overmold
    yc, zc = esp_y + v, usb_zc
    xa = x_usb_face
    shell = box(min(xa, xa - s * pl), yc - pw / 2, zc - ph / 2, max(xa, xa - s * pl),
                yc + pw / 2, zc + ph / 2)
    mold = box(min(xa, xa + s * ol), yc - ow / 2, zc - oh / 2, max(xa, xa + s * ol),
               yc + ow / 2, zc + oh / 2)
    return shell, mold


# =============================================================================
# Build, check, export
# =============================================================================
def check_solid(name, sh):
    ok = sh.isValid() and len(sh.Solids) == 1 and len(sh.Shells) == 1 and sh.Shells[0].isClosed()
    b = sh.BoundBox
    print(f"[{name}] valid={sh.isValid()} solids={len(sh.Solids)} shells={len(sh.Shells)} "
          f"closed={sh.Shells[0].isClosed()} size={b.XLength:.1f} x {b.YLength:.1f} x "
          f"{b.ZLength:.1f} mm volume={sh.Volume / 1000:.1f} cm3  {'OK' if ok else 'FAIL'}")
    return ok


def overlap(a, b):
    try:
        return a.common(b).Volume
    except Exception:
        return float("nan")


MAX_BRIDGE = 30.0   # mm; longer flat roofs would need supports


def overhang_report(name, sh):
    """Find downward faces steeper than 45 deg above the bed (sh in print orientation).

    Flat roofs (bridges) are fine if short; anything else steeper than 45 deg fails.
    The lowest part of the bed-side edge rounding (z <= 0.3 * edge_r) is ignored.
    """
    import numpy as np
    ok, found = True, False
    for f in sh.Faces:
        pts, tris = f.tessellate(0.05)
        if not tris:
            continue
        Pm = np.array([[p.x, p.y, p.z] for p in pts])
        T = Pm[np.array(tris)]
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        area = np.linalg.norm(n, axis=1) / 2
        nz = n[:, 2] / (2 * area + 1e-12)
        # make the normals point out of the solid: probe just off the largest triangle
        k = int(np.argmax(area))
        c = T[k].mean(axis=0) + 0.02 * n[k] / (2 * area[k])
        if sh.isInside(V(*c), 0.001, False):
            nz = -nz
        bad = (nz < -0.74)   # 45 deg cones/countersinks are fine (-0.707)
        bad &= (T[:, :, 2].min(axis=1) > 0.3 * edge_r + 0.01)
        a = area[bad].sum()
        if a < 0.5:
            continue
        found = True
        b = f.BoundBox
        flat = abs(b.ZLength) < 0.01
        span = max(b.XLength, b.YLength)   # conservative: the longer side
        good = flat and span <= MAX_BRIDGE
        ok &= good
        kind = f"bridge, span {span:.1f} mm" if flat else "slope"
        print(f"  {name}: {a:7.1f} mm2 at z={b.ZMin:.1f}, {b.XLength:.1f} x {b.YLength:.1f} mm "
              f"({kind})  {'OK' if good else 'NEEDS SUPPORT'}")
    if not found:
        print(f"  {name}: none  OK")
    return ok


def to_desk(sh):
    """Box frame -> desk frame (X right, Y away from the viewer, Z up)."""
    out = sh.copy()
    out.rotate(V(0, 0, 0), V(1, 0, 0), 90.0 - tilt)
    return out


def main():
    import Mesh
    os.makedirs(OUT, exist_ok=True)
    front = front_part()
    back = back_cover()
    ok = True
    ok &= check_solid("front", front)
    ok &= check_solid("back", back)

    global screw_len
    bite_max = boss_top - 1.0 - z_ci
    if screw_len is None:
        screw_len = next(L for L in (8, 10, 12, 16, 20) if L - (floor - cbore_h) >= 9.5)
    bite = screw_len - (floor - cbore_h)
    print(f"outer size: {out_w:.1f} wide x {y1 - y0:.1f} along the screen x {depth:.1f} deep, "
          f"foot {foot_len:.1f} long, {foot_drop:.1f} under the front")
    print(f"tilt {tilt:.0f} deg; cover screws 4x M3x{screw_len} pan head, bite {bite:.1f} mm "
          f"(max {bite_max:.1f}); display screws 4x M3x6 (or M2.5x6)")

    d = display_model()
    e = esp32_model()
    checks = [("front part vs back cover", front, back),
              ("display vs front part", d["board"], front),
              ("display vs back cover", d["board"], back),
              ("display back parts vs front part", d["parts"], front),
              ("display screw heads vs front part", d["heads"], front),
              ("display J2 plugs vs front part", d["plugs"], front),
              ("display J2 plugs vs back cover", d["plugs"], back),
              ("ESP32 vs front part", e["board"], front),
              ("ESP32 vs back cover", e["board"], back),
              ("ESP32 vs display", e["board"], d["board"]),
              ("ESP32 plugs vs front part", e["plugs"], front),
              ("ESP32 plugs vs back cover", e["plugs"], back),
              ("ESP32 plugs vs display back parts", e["plugs"], d["parts"]),
              ("ESP32 plugs vs display J2 plugs", e["plugs"], d["plugs"]),
              ("ESP32 vs display J2 plugs", e["board"], d["plugs"])]
    for v in esp_usb_v:
        sh, mold = usb_cable(v)
        checks += [(f"USB-C cable ({'+' if v > 0 else '-'}) vs front part", fuse([sh, mold]), front),
                   (f"USB-C cable ({'+' if v > 0 else '-'}) vs back cover", fuse([sh, mold]), back)]
    if d["card"] is not None:
        checks.append(("SD card vs front part", d["card"], front))
    print("interference:")
    for name, a, b in checks:
        vol = overlap(a, b)
        good = vol < 0.01
        ok &= good
        print(f"  {name:38s} overlap {vol:8.3f} mm3  {'OK' if good else 'COLLISION'}")

    print("gaps:")

    def gap(name, a, b, lo, hi=None):
        g = a.distToShape(b)[0]
        good = g >= lo - 1e-6 and (hi is None or g <= hi + 1e-6)
        rng = f">= {lo}" if hi is None else f"{lo}..{hi}"
        print(f"  {name:38s} {g:7.2f} mm (want {rng})  {'OK' if good else 'FAIL'}")
        return good

    ok &= gap("ESP32 plug ends -> display back parts", e["plugs"], d["parts"], wire_room - 0.01)
    ok &= gap("display J2 plugs -> back cover", d["plugs"], back, 3.0)
    ok &= gap("ESP32 pin side -> hold-down ribs", e["pcb"], front, 0.0, 0.3)
    ok &= gap("ESP32 module -> cradle pad", e["module"], back, 0.0, 0.3)
    ok &= gap("ESP32 USB-C -> cradle pads", e["usb"], back, 0.0, 0.3)
    ok &= gap("display glass -> front face", d["rtp"], front, 0.1, 0.5)
    ok &= gap("ESP32 pin side -> snap hook lips", e["pcb"], back, 0.0, 0.3)
    stop_zone = ebox(esp_l - esp_mod[0] - stop_gap - stop_l - 0.5, esp_l - esp_mod[0] - 0.01,
                     -esp_w / 2, esp_w / 2, 0.01, esp_mod[2] + 0.05)
    ok &= gap("ESP32 module end -> module stops", e["module"], back.common(stop_zone), 0.05, 0.3)
    # the hooks really reach over the board, and the stops really overlap the module's end
    x_far = x_usb_end - s * esp_l
    lip_probe = box(min(x_far, x_far + s * hook_lip) + 0.05 * s, esp_y + hook_v[0] + 0.5,
                    z_epin + 0.01, max(x_far, x_far + s * hook_lip) - 0.05 * s,
                    esp_y + hook_v[1] - 0.5, z_epin + lip_gap + 0.3)
    hooked = overlap(lip_probe, back) > 0.01
    ok &= hooked
    print(f"  {'snap hooks reach over the ESP32 end':38s} {hook_lip:.1f} mm  "
          f"{'OK' if hooked else 'FAIL'}")

    # the display goes in glass first, straight down through the open back: nothing in the
    # front part may stick into its outline behind its final position
    drop = box(-lcd_w / 2, 0, z_ci - 5, lcd_w / 2, lcd_h, z_pf - 0.01)
    vol = overlap(drop, front)
    good = vol < 0.01
    ok &= good
    print(f"  {'display drops straight in':38s} blocked {vol:7.3f} mm3  "
          f"{'OK' if good else 'BLOCKED'}")

    # the display screws go in after the display is in the front part: each needs a free
    # straight column behind it for the screw head and the screwdriver
    reach = fuse([cyl(access_d, x, y, z_ci - 30, z_pb - 0.01) for (x, y) in lcd_holes])
    vol = overlap(reach, front)
    good = vol < 0.01
    ok &= good
    print(f"  {'display screws: screwdriver access':38s} blocked {vol:7.3f} mm3 "
          f"(column d {access_d})  {'OK' if good else 'BLOCKED'}")

    # stability: centre of mass (uniform density) over the foot's desk contact
    fd, bd = to_desk(front), to_desk(back)
    zmin = fd.BoundBox.ZMin
    ys = [vx.Y for vx in fd.Vertexes if abs(vx.Z - zmin) < 0.05]
    cm = (fd.Solids[0].CenterOfMass * fd.Volume + bd.Solids[0].CenterOfMass * bd.Volume) / (
        fd.Volume + bd.Volume)
    margin = min(cm.y - min(ys), max(ys) - cm.y)
    good = margin >= 8.0
    ok &= good
    print(f"stability: desk contact Y {min(ys):.1f}..{max(ys):.1f}, centre of mass Y {cm.y:.1f} "
          f"(margin {margin:.1f} mm, want >= 8)  {'OK' if good else 'TIPPY'}")

    # --- exports, print orientation ---
    front_p = front.copy()
    front_p.rotate(V(0, 0, 0), V(0, 1, 0), 180)     # front face down
    front_p.translate(V(0, 0, -front_p.BoundBox.ZMin))
    back_p = back.copy()                               # outside already faces -Z
    back_p.translate(V(0, 0, -back_p.BoundBox.ZMin))
    print("overhangs steeper than 45 deg, in print orientation (bridges are listed too):")
    for name, sh in (("front part", front_p), ("back cover", back_p)):
        ok &= overhang_report(name, sh)
    for name, sh in (("stand_front", front_p), ("stand_back", back_p)):
        Mesh.export([_feature(name, sh)], os.path.join(OUT, name + ".stl"))
        sh.exportStep(os.path.join(OUT, name + ".step"))
    models = [d["board"], d["plugs"], e["board"], e["plugs"]]
    Part.makeCompound([to_desk(x) for x in [front, back] + models]).exportStep(
        os.path.join(OUT, "stand_assembly.step"))

    print("ALL CHECKS OK" if ok else "SOME CHECKS FAILED")
    if os.environ.get("PREVIEW") != "1":
        print("previews skipped (PREVIEW=1 to render)")
        return
    sys.path.insert(0, HERE)
    from render import render
    grey, dark = (0.80, 0.81, 0.84), (0.32, 0.34, 0.38)
    green, blue, black, purple = (0.2, 0.55, 0.3), (0.25, 0.35, 0.8), (0.1, 0.1, 0.1), (0.55, 0.2, 0.6)
    glass = (0.08, 0.1, 0.18)
    boards = [(d["board"], green), (d["plugs"], purple), (e["board"], blue), (e["plugs"], purple)]
    scr = lcd_rect(lcd_aa, z_glass + 0.02, z_glass)
    render([(to_desk(front), grey), (to_desk(back), dark), (to_desk(scr), glass)],
           os.path.join(OUT, "preview_assembly.png"),
           views=((18, -115), (18, 55), (0, 0)), titles=["front", "back", "side"], size=5)
    render([(to_desk(front), grey)] + [(to_desk(b), c) for b, c in boards],
           os.path.join(OUT, "preview_inside.png"), views=((25, 70),),
           titles=["back cover removed"], size=7)
    render([(front, grey)], os.path.join(OUT, "preview_front_part.png"),
           views=((-55, -60),), titles=["front part, inside"], size=7)
    render([(back, dark), (e["board"], blue)], os.path.join(OUT, "preview_back_cover.png"),
           views=((55, -60),), titles=["back cover with the ESP32 in its cradle"], size=7)
    print("previews written")


def _feature(name, sh):
    doc = FreeCAD.ActiveDocument or FreeCAD.newDocument("stand")
    f = doc.addObject("Part::Feature", name)
    f.Shape = sh
    return f


main()
