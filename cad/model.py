"""Parametric 3D model of the Concept 1 window-cleaning robot (CadQuery).

Three suction modules on a rack-and-pinion frame; the centre module is fixed and
carries the battery and water supply.  All dimensions are in millimetres and are
preliminary concept values.  Axes: X along the rack frame, Y across it, Z away
from the glass (glass surface at Z = 0).

Run `python3 model.py` to write the STEP assembly, which SolidWorks can open.
"""
import math
import cadquery as cq

# ----------------------------------------------------------------- parameters
FRAME_L   = 860.0     # rack frame length
FRAME_W   = 130.0     # rack frame width
RAIL_T    = 12.0      # side rail thickness
FRAME_Z0  = 150.0     # underside of the rack frame above the glass
FRAME_H   = 38.0      # rack frame depth
END_T     = 10.0      # end plate thickness
MOD       = 1.5       # gear module
Z_PINION  = 60        # pinion ring teeth  (pitch dia 90)
Z_DRIVE   = 18        # drive gear teeth   (pitch dia 27)
FACE_W    = 10.0      # gear face width
RACK_PITCH_Y = 48.0   # rack pitch line, measured from the frame centre line
OFFSET_E  = 3.0       # pinion axis offset towards its own rack
S_SHOWN   = 270.0     # end-module position shown (travel 170 to 370)
S_MIN, S_MAX = 170.0, 370.0
BASE      = 120.0     # suction module base (square)
HOLDER    = 110.0     # steerable holder plate (square)
HOLDER_Z0 = 140.0
POD_L, POD_W, POD_Z0, POD_Z1 = 150.0, 42.5, 104.0, 160.0
TOP_Z     = 200.0     # top of the traverse motors (overall height)

PITCH = math.pi * MOD
RP = MOD * Z_PINION / 2.0          # 45
RD = MOD * Z_DRIVE / 2.0           # 13.5
DRIVE_ANGLE = -30.0                # position of the drive gear around the pinion (deg)

COL = dict(frame=(0.78, 0.80, 0.83), rack=(0.42, 0.48, 0.58), pinion=(0.95, 0.60, 0.15),
           drive=(0.80, 0.25, 0.20), carriage=(0.22, 0.45, 0.78), guide=(0.62, 0.64, 0.68),
           bridge=(0.20, 0.20, 0.23), battery=(0.96, 0.74, 0.36), tank=(0.52, 0.74, 0.95),
           chamber=(0.90, 0.90, 0.87), base=(0.36, 0.37, 0.40), tyre=(0.13, 0.13, 0.14),
           motor=(0.28, 0.29, 0.32), steel=(0.82, 0.83, 0.85), impeller=(0.55, 0.58, 0.62),
           brush=(0.15, 0.60, 0.58), holder=(0.70, 0.72, 0.76), skirt=(0.18, 0.18, 0.20),
           red=(0.85, 0.12, 0.10), blue=(0.20, 0.35, 0.80), glass=(0.80, 0.90, 0.96))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(d, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").circle(d / 2.0).extrude(z1 - z0).translate((x, y, z0))


def cyl_axis(d, length, start, axis):
    """Cylinder of diameter d starting at `start` and running along 'X' or 'Y'."""
    plane = "YZ" if axis == "X" else "XZ"
    c = cq.Workplane(plane).circle(d / 2.0).extrude(length if axis == "X" else -length)
    return c.translate(start)


def gear(teeth, z0, z1, bore, phase_deg, holes=0, hole_d=0.0, hole_r=0.0):
    """Spur gear with straight-sided teeth (20 deg flanks); one tooth is centred on phase_deg."""
    rp = MOD * teeth / 2.0
    rt, rr = rp + MOD, rp - 1.25 * MOD
    half_p = math.pi * MOD / 4.0
    tan20 = math.tan(math.radians(20))
    half_t = half_p - MOD * tan20
    half_r = min(half_p + 1.25 * MOD * tan20, math.pi * rr / teeth * 0.92)
    pts = []
    for k in range(teeth):
        a = math.radians(phase_deg) + 2 * math.pi * k / teeth
        for r, h in ((rr, -half_r), (rt, -half_t), (rt, half_t), (rr, half_r)):
            ang = a + h / r
            pts.append((r * math.cos(ang), r * math.sin(ang)))
    g = cq.Workplane("XY").polyline(pts).close().extrude(z1 - z0)
    g = g.cut(cq.Workplane("XY").circle(bore / 2.0).extrude(z1 - z0))
    for k in range(holes):
        a = 2 * math.pi * (k + 0.5) / holes
        g = g.cut(cq.Workplane("XY").circle(hole_d / 2.0).extrude(z1 - z0)
                  .translate((hole_r * math.cos(a), hole_r * math.sin(a), 0)))
    return g.translate((0, 0, z0))


def rack(x0, x1, x_space, z0, z1):
    """Rack on the +Y side with teeth pointing to -Y; a tooth space is centred at x_space."""
    tan20 = math.tan(math.radians(20))
    y_tip, y_root, y_back = RACK_PITCH_Y - MOD, RACK_PITCH_Y + 1.25 * MOD, FRAME_W / 2 - RAIL_T
    half_t = PITCH / 4 - MOD * tan20
    half_r = PITCH / 4 + 1.25 * MOD * tan20
    k0 = math.ceil((x0 + half_r - x_space) / PITCH - 0.5)
    k1 = math.floor((x1 - half_r - x_space) / PITCH - 0.5)
    pts = [(x0, y_back), (x0, y_root)]
    for k in range(k0, k1 + 1):
        xc = x_space + (k + 0.5) * PITCH
        pts += [(xc - half_r, y_root), (xc - half_t, y_tip), (xc + half_t, y_tip), (xc + half_r, y_root)]
    pts += [(x1, y_root), (x1, y_back)]
    return cq.Workplane("XY").polyline(pts).close().extrude(z1 - z0).translate((0, 0, z0))


def rot180(wp):
    return wp.rotate((0, 0, 0), (0, 0, 1), 180)


# --------------------------------------------------------------- sub-assemblies
def suction_module():
    """Suction, drive and cleaning module, centred on the origin; includes the holder plate."""
    p = []
    plate = box(-60, 60, -60, 60, 4, 10).edges("|Z").fillet(6)
    for sx in (1, -1):
        plate = plate.cut(box(sx * 50 - 6.5, sx * 50 + 6.5, -17, 17, 4, 10))
    p.append(("base plate", plate, "base"))
    skirt = box(-60, 60, -60, 60, 1, 4).edges("|Z").fillet(6).cut(box(-56, 56, -56, 56, 1, 4))
    p.append(("sealing skirt", skirt, "skirt"))
    chamber = box(-30, 30, -50, 50, 10, 62).edges("|Z").fillet(8).faces(">Z").edges().fillet(4)
    p.append(("suction chamber", chamber, "chamber"))
    p.append(("impeller housing", cyl(50, 62, 84), "impeller"))
    p.append(("impeller motor", cyl(26, 84, 96), "motor"))
    for sx in (1, -1):
        p.append(("wheel", cyl_axis(30, 12, (sx * 50 - 6, 0, 15), "X"), "tyre"))
        p.append(("wheel hub", cyl_axis(14, 1.5, (sx * 50 + (6 if sx > 0 else -7.5), 0, 15), "X"), "steel"))
        p.append(("wheel gearbox", box(min(sx * 32, sx * 43), max(sx * 32, sx * 43), -6, 6, 10, 22), "steel"))
        p.append(("wheel motor", cyl_axis(12, 24, (sx * 37.5, sx * 6 if sx > 0 else sx * 6 + 24, 16), "Y"), "motor"))
    for sx in (1, -1):
        ax, ay = sx * 40, -sx * 48           # lift actuators on one diagonal
        p.append(("lift actuator body", cyl(12, 10, 90, ax, ay), "motor"))
        p.append(("lift actuator rod", cyl(5, 90, HOLDER_Z0, ax, ay), "steel"))
        gx, gy = sx * 40, sx * 48            # guide rods on the other diagonal
        p.append(("guide bush", cyl(10, 10, 70, gx, gy), "impeller"))
        p.append(("guide rod", cyl(4, 70, HOLDER_Z0, gx, gy), "steel"))
    p.append(("brush holder", box(-60, 60, 60, 68, 4, 16), "base"))
    p.append(("brush strip", box(-58, 58, 61, 67, 0, 4), "brush"))
    for nx in (-40, 0, 40):
        p.append(("spray nozzle", cyl(5, 16, 20, nx, 64), "blue"))
    holder = box(-HOLDER / 2, HOLDER / 2, -HOLDER / 2, HOLDER / 2, HOLDER_Z0, HOLDER_Z0 + 6).edges("|Z").fillet(8)
    holder = holder.cut(cyl(18, HOLDER_Z0, HOLDER_Z0 + 6))
    p.append(("steerable holder", holder, "holder"))
    p.append(("holder bearing", cyl(30, HOLDER_Z0 + 6, HOLDER_Z0 + 9).cut(cyl(18, HOLDER_Z0 + 6, HOLDER_Z0 + 9)), "steel"))
    return p


def hub():
    h = cyl(18, HOLDER_Z0 - 3, 164).cut(cyl(10, HOLDER_Z0 - 3, 164))
    flange = cyl(26, HOLDER_Z0 - 3, HOLDER_Z0).cut(cyl(10, HOLDER_Z0 - 3, HOLDER_Z0))
    return [("hollow hub", h.union(flange), "steel")]


def carriage():
    """Carriage with pinion ring, drive gear and traverse motor, centred on the pinion axis."""
    gx = (RP + RD) * math.cos(math.radians(DRIVE_ANGLE))
    gy = (RP + RD) * math.sin(math.radians(DRIVE_ANGLE))
    p = []
    plate = box(-28, 68, -44, 18, 164, 172).edges("|Z").fillet(6)
    p.append(("carriage plate", plate, "carriage"))
    block = box(-25, 25, -14, 14, 172, 186).cut(box(-25, 25, -4.5, 4.5, 172, 180.5))
    p.append(("guide block (bearing slider)", block, "carriage"))
    p.append(("pinion ring", gear(Z_PINION, 151, 151 + FACE_W, 18, 90.0, holes=6, hole_d=18, hole_r=27), "pinion"))
    drive = gear(Z_DRIVE, 151, 151 + FACE_W, 4, DRIVE_ANGLE + 180 + 180.0 / Z_DRIVE).translate((gx, gy, 0))
    p.append(("drive gear", drive, "drive"))
    p.append(("drive shaft", cyl(4, 151, 172, gx, gy), "steel"))
    p.append(("traverse gearbox", cyl(20, 172, 186, gx, gy), "steel"))
    p.append(("traverse motor", cyl(16, 186, TOP_Z, gx, gy), "motor"))
    return p + hub()


def rack_frame(x0=-FRAME_L / 2, x1=FRAME_L / 2, ends=True):
    """Rack frame between x0 and x1 (a shorter piece is used for the detail drawing)."""
    z0, z1 = FRAME_Z0, FRAME_Z0 + FRAME_H
    w = FRAME_W / 2
    p = []
    railA = box(x0, x1, w - RAIL_T, w, z0, z1)
    p.append(("side rail A", railA, "frame"))
    p.append(("side rail B", rot180(box(-x1, -x0, w - RAIL_T, w, z0, z1)), "frame"))
    xi0, xi1 = (x0 + END_T, x1 - END_T) if ends else (x0, x1)
    p.append(("rack A", rack(xi0, xi1, -S_SHOWN, z0, z0 + 12), "rack"))
    p.append(("rack B", rot180(rack(-xi1, -xi0, -S_SHOWN, z0, z0 + 12)), "rack"))
    if ends:
        p.append(("end plate", box(x0, x0 + END_T, -(w - RAIL_T), w - RAIL_T, z0, z1), "frame"))
        p.append(("end plate", box(x1 - END_T, x1, -(w - RAIL_T), w - RAIL_T, z0, z1), "frame"))
    return p


def placed(parts, dx=0.0, dy=0.0, rot=False, prefix=""):
    out = []
    for name, wp, col in parts:
        if rot:
            wp = rot180(wp)
        out.append((prefix + name, wp.translate((dx, dy, 0)), col))
    return out


def build_assembly():
    w = FRAME_W / 2
    z0, z1 = FRAME_Z0, FRAME_Z0 + FRAME_H
    p = rack_frame()
    # fixed bridge: two cross-members and the bar that clamps the hub of module 2
    for sx in (1, -1):
        p.append(("bridge cross-member", box(min(sx * 56, sx * 64), max(sx * 56, sx * 64), -(w - RAIL_T), w - RAIL_T, z0, z1), "bridge"))
    p.append(("fixed bridge bar", box(-56, 56, -9, 9, 164, 172), "bridge"))
    # linear guides for the two carriages
    guide1 = box(-(FRAME_L / 2 - END_T), -64, OFFSET_E - 4, OFFSET_E + 4, 172, 180)
    p.append(("linear guide 1", guide1, "guide"))
    p.append(("linear guide 3", rot180(guide1), "guide"))
    # supply pods on the bridge
    bat = box(-POD_L / 2, POD_L / 2, 70, 70 + POD_W, POD_Z0, POD_Z1).edges("|Z").fillet(5)
    p.append(("battery pod", bat, "battery"))
    p.append(("battery pod bracket", box(-60, 60, w, 70, 150, POD_Z1), "bridge"))
    p.append(("emergency stop", cyl(16, POD_Z1, POD_Z1 + 10, -45, 70 + POD_W / 2), "red"))
    tank = box(-POD_L / 2, POD_L / 2, -70 - POD_W, -70, POD_Z0, POD_Z1).edges("|Z").fillet(5)
    p.append(("water tank and pump pod", tank, "tank"))
    p.append(("tank pod bracket", box(-60, 60, -70, -w, 150, POD_Z1), "bridge"))
    p.append(("filler cap", cyl(20, POD_Z1, POD_Z1 + 6, 40, -70 - POD_W / 2), "blue"))
    # module 2 (fixed), modules 1 and 3 (traversing)
    p += placed(suction_module(), prefix="module 2: ")
    p += placed(hub(), prefix="module 2: ")
    p += placed(suction_module(), -S_SHOWN, OFFSET_E, prefix="module 1: ")
    p += placed(carriage(), -S_SHOWN, OFFSET_E, prefix="module 1: ")
    p += placed(suction_module(), S_SHOWN, -OFFSET_E, prefix="module 3: ")
    p += placed(placed(carriage(), -S_SHOWN, OFFSET_E), rot=True, prefix="module 3: ")
    return p


def build_module_detail(half=105.0):
    """Module 1 with its carriage and a short piece of the rack frame, moved to x = 0."""
    p = placed(rack_frame(-S_SHOWN - half, -S_SHOWN + half, ends=False), S_SHOWN, 0)
    p.append(("linear guide 1", box(-half, half, OFFSET_E - 4, OFFSET_E + 4, 172, 180), "guide"))
    p += placed(suction_module(), 0, OFFSET_E)
    p += placed(carriage(), 0, OFFSET_E)
    return p


def write_step(parts, path):
    assy = cq.Assembly(name="window_cleaner_concept1")
    used = {}
    for name, wp, col in parts:
        n = name.replace(":", "").replace(" ", "_").replace("(", "").replace(")", "")
        used[n] = used.get(n, 0) + 1
        if used[n] > 1:
            n = f"{n}_{used[n]}"
        assy.add(wp, name=n, color=cq.Color(*COL[col]))
    assy.export(path)


if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    parts = build_assembly()
    write_step(parts, os.path.join(here, "window_cleaner_concept1.step"))
    bb = cq.Compound.makeCompound([w.val() for _, w, _ in parts]).BoundingBox()
    print(f"{len(parts)} parts; overall {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
