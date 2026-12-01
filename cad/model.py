"""Parametric 3D model of the selected window-cleaning robot, Concept 1 (CadQuery).

Three suction modules hang from a rack-and-pinion frame.  The two end modules travel
along the frame on carriages; the centre module is fixed and carries the battery, the
water tank, the pump and the control electronics.  Cleaning is done by a sliding
microfibre towel on each module (no rotating brush).

The values marked [calc] come from the mechanical design calculation record; the other
values are layout dimensions chosen to fit around them.  All dimensions are in
millimetres.  Axes: X along the rack frame, Y across it, Z away from the glass
(glass surface at Z = 0).

Run `python3 model.py` to write the STEP files, which SolidWorks can open: the whole
robot, module 1 with its carriage, the upper rack frame, and module 1 on the frame.
"""
import math
import cadquery as cq

# ------------------------------------------------- values from the calculation record
CHAMBER_X, CHAMBER_Y = 100.0, 200.0   # [calc] suction chamber footprint, 0.020 m2
WHEEL_D   = 60.0      # [calc] wheel radius 30
TUBE      = 40.0      # [calc] frame tube, 40 x 40 x 3 square hollow section, aluminium 6061
TUBE_T    = 3.0       # [calc]
S_MAX     = 500.0     # [calc] end-module centre at full extension (lever arm 0.5 m)
MOD       = 2.0       # [calc] gear module
Z_PINION  = 20        # [calc] pinion teeth (pitch dia 40)
FACE_W    = 10.0      # [calc] gear face width
LIFT_STROKE = 50.0    # [calc] lift actuator stroke (provisional), 100 N actuator
BRG_D, BRG_d, BRG_B = 22.0, 8.0, 7.0   # [calc] 608ZZ holder bearing

# ------------------------------------------------------------------ layout dimensions
FRAME_L   = 1140.0    # rack frame overall length
GAP       = 90.0      # clear gap between the two frame tubes
FRAME_W   = GAP + 2 * TUBE            # 170
FRAME_Z0  = 200.0     # underside of the frame tubes above the glass
END_T     = 5.0       # end plate thickness
RACK_PITCH_Y = 32.0   # rack pitch line, measured from the frame centre line
RACK_Z0   = FRAME_Z0 + 4.0
S_MIN     = 240.0     # end-module centre when retracted
S_SHOWN   = S_MAX     # position shown in the drawings
BASE_X, BASE_Y = 216.0, 230.0         # module base plate
WHEEL_X, WHEEL_W = 90.0, 20.0         # wheel centre from the module axis, wheel width
ACT_X, ACT_Y = 88.0, 98.0             # lift actuator and guide positions (module corners)
ACT_CLOSED, ACT_SHOWN = 110.0, 45.0   # actuator closed length and extension shown (= lift)
HOLDER_Z0, HOLDER_T = 170.0, 6.0      # steerable holder
PLATE_Z0, PLATE_T = 179.0, 8.0        # carriage plate and fixed bridge plate
RAIL_Y, RAIL_W, RAIL_H = 65.0, 12.0, 8.0   # linear guide rail under each tube
BLOCK_L, BLOCK_W = 35.0, 27.0         # linear guide block
PINION_X  = 50.0      # pinion axis, measured along the frame from the module axis
POD_L, POD_W, POD_Z0, POD_Z1 = 220.0, 60.0, 180.0, 260.0
POD_Y0    = 90.0      # inner face of the supply pods from the frame centre line
TOP_Z     = 275.0     # top of the traverse motors and the electronics enclosure

PITCH = math.pi * MOD
BACKLASH = 0.15                       # flank clearance used when drawing the teeth
RP = MOD * Z_PINION / 2.0             # 20
PINION_Y = RACK_PITCH_Y - RP          # 12: each pinion engages one rack only
MODULE_Y0, MODULE_Y1 = -BASE_Y / 2, 163.0   # module extent across the frame (towel side is +Y)

COL = dict(frame=(0.78, 0.80, 0.83), rack=(0.42, 0.48, 0.58), pinion=(0.95, 0.60, 0.15),
           carriage=(0.22, 0.45, 0.78), guide=(0.62, 0.64, 0.68), bridge=(0.20, 0.20, 0.23),
           battery=(0.96, 0.74, 0.36), tank=(0.52, 0.74, 0.95), chamber=(0.90, 0.90, 0.87),
           base=(0.36, 0.37, 0.40), tyre=(0.13, 0.13, 0.14), motor=(0.28, 0.29, 0.32),
           steel=(0.82, 0.83, 0.85), impeller=(0.55, 0.58, 0.62), holder=(0.70, 0.72, 0.76),
           skirt=(0.18, 0.18, 0.20), red=(0.85, 0.12, 0.10), blue=(0.20, 0.35, 0.80),
           glass=(0.80, 0.90, 0.96), foam=(0.93, 0.84, 0.45), towel=(0.10, 0.62, 0.60),
           ctrl=(0.16, 0.42, 0.30), block=(0.45, 0.62, 0.40))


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
    half_t = half_p - MOD * tan20 - BACKLASH
    half_r = min(half_p + 1.25 * MOD * tan20 - BACKLASH, math.pi * rr / teeth * 0.92)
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
    y_tip, y_root, y_back = RACK_PITCH_Y - MOD, RACK_PITCH_Y + 1.25 * MOD, GAP / 2
    half_t = PITCH / 4 - MOD * tan20 - BACKLASH
    half_r = PITCH / 4 + 1.25 * MOD * tan20 - BACKLASH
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
    """Suction, drive and cleaning module, centred on the origin; includes the holder."""
    bx, by = BASE_X / 2, BASE_Y / 2
    cx, cy = CHAMBER_X / 2, CHAMBER_Y / 2
    r = WHEEL_D / 2
    p = []
    plate = box(-bx, bx, -by, by, 6, 12).edges("|Z").fillet(10)
    plate = plate.cut(box(-cx, cx, -cy, cy, 6, 12))
    for sx in (1, -1):
        plate = plate.cut(box(sx * WHEEL_X - 12, sx * WHEEL_X + 12, -r - 4, r + 4, 6, 12))
    p.append(("base plate", plate, "base"))
    seal = box(-cx - 7, cx + 7, -cy - 7, cy + 7, 0, 6).edges("|Z").fillet(6).cut(box(-cx, cx, -cy, cy, 0, 6))
    p.append(("sealing lip", seal, "skirt"))
    chamber = box(-cx - 3, cx + 3, -cy - 3, cy + 3, 12, 50).edges("|Z").fillet(8).faces(">Z").edges().fillet(4)
    chamber = chamber.cut(box(-cx, cx, -cy, cy, 12, 46))
    p.append(("suction chamber", chamber, "chamber"))
    p.append(("impeller housing", cyl(90, 50, 80).union(box(0, 56, 21, 45, 54, 76)), "impeller"))
    p.append(("impeller motor", cyl(44, 80, 112), "motor"))
    for sx in (1, -1):
        p.append(("wheel", cyl_axis(WHEEL_D, WHEEL_W, (sx * WHEEL_X - WHEEL_W / 2, 0, r), "X"), "tyre"))
        p.append(("wheel hub", cyl_axis(26, 3, (sx * WHEEL_X + (WHEEL_W / 2 if sx > 0 else -WHEEL_W / 2 - 3), 0, r), "X"), "steel"))
        p.append(("wheel gearbox", box(min(sx * 55, sx * 78), max(sx * 55, sx * 78), -16, 16, r - 16, r + 16), "steel"))
        p.append(("wheel motor", cyl_axis(24, 46, (sx * 66, 16 if sx > 0 else -62, r), "Y"), "motor"))
    z_act = HOLDER_Z0 - ACT_SHOWN - ACT_CLOSED          # lower mount of the lift actuators
    for sx in (1, -1):
        ax, ay = sx * ACT_X, -sx * ACT_Y                # lift actuators on one diagonal
        p.append(("lift actuator bracket", box(ax - 12, ax + 12, ay - 11, ay + 11, 12, z_act), "base"))
        p.append(("lift actuator body", box(ax - 10, ax + 10, ay - 9, ay + 9, z_act, z_act + 100), "motor"))
        p.append(("lift actuator rod", cyl(8, z_act + 100, HOLDER_Z0, ax, ay), "steel"))
        gx, gy = sx * ACT_X, sx * ACT_Y                 # guide rods on the other diagonal
        p.append(("guide sleeve", cyl(16, 12, 100, gx, gy).cut(cyl(8.4, 12, 100, gx, gy)), "impeller"))
        p.append(("guide rod", cyl(8, 60, HOLDER_Z0, gx, gy), "steel"))
    # towel cleaning head on the +Y edge: no motor, the towel slides as the robot moves
    p.append(("towel head riser", box(-90, 90, 109, 115, 12, 34), "base"))
    p.append(("towel head bracket", box(-100, 100, 109, 163, 34, 38).edges("|Z").fillet(4), "base"))
    for nx in (-70, 70):
        p.append(("towel spring pin", cyl(6, 18, 34, nx, 135), "steel"))
        p.append(("towel spring", cyl(12, 18, 34, nx, 135).cut(cyl(6.5, 18, 34, nx, 135)), "guide"))
    p.append(("towel carrier", box(-bx, bx, 121, 149, 14, 18), "holder"))
    p.append(("compliant foam backing", box(-bx + 2, bx - 2, 122, 148, 4, 14), "foam"))
    p.append(("microfibre towel", box(-bx, bx, 120, 150, 0, 4), "towel"))
    p.append(("spray manifold", cyl_axis(8, 190, (-95, 157, 30), "X"), "blue"))
    for nx in (-70, 0, 70):
        p.append(("spray nozzle", cyl(6, 19, 26, nx, 157), "blue"))
    # steerable holder: hub disc with four arms to the actuators and guide rods
    ang = math.degrees(math.atan2(ACT_Y, ACT_X))
    reach = math.hypot(ACT_X, ACT_Y)
    z0, z1 = HOLDER_Z0, HOLDER_Z0 + HOLDER_T
    holder = cyl(70, z0, z1)
    for a in (ang, -ang):
        holder = holder.union(box(-reach, reach, -13, 13, z0, z1).rotate((0, 0, 0), (0, 0, 1), a))
    for sx in (1, -1):
        for sy in (1, -1):
            holder = holder.union(cyl(34, z0, z1, sx * ACT_X, sy * ACT_Y))
    p.append(("steerable holder", holder, "holder"))
    p.append(("thrust washer", cyl(20, z1, PLATE_Z0).cut(cyl(BRG_d, z1, PLATE_Z0)), "steel"))
    p.append(("holder spindle", cyl(BRG_d, z1, PLATE_Z0 + 26), "steel"))
    nut = cq.Workplane("XY").polygon(6, 14).extrude(5).translate((0, 0, PLATE_Z0 + 20))
    p.append(("spindle nut", nut.cut(cyl(BRG_d, PLATE_Z0 + 20, PLATE_Z0 + 25)), "steel"))
    return p


def spindle_bearing():
    """Bearing housing with two 608ZZ bearings for the holder spindle (on a carriage or the bridge)."""
    z0, z1 = PLATE_Z0 + PLATE_T, PLATE_Z0 + 20
    p = [("bearing housing", cyl(34, z0, z1).cut(cyl(BRG_D, z0, z1)), "holder")]
    for zb in (PLATE_Z0 + 0.5, z1 - BRG_B - 0.5):
        p.append(("608ZZ bearing", cyl(BRG_D, zb, zb + BRG_B).cut(cyl(BRG_d, zb, zb + BRG_B)), "steel"))
    return p


def carriage(drive=True):
    """Carriage with guide blocks, pinion and traverse motor, centred on the module axis."""
    zt = PLATE_Z0 + PLATE_T
    px, py = PINION_X, PINION_Y
    p = []
    plate = box(-60, 90, -80, 80, PLATE_Z0, zt).edges("|Z").fillet(6).cut(cyl(BRG_D, PLATE_Z0, zt))
    p.append(("carriage plate", plate, "carriage"))
    for bxc in (-42, 72):
        for sy in (1, -1):
            yc = sy * RAIL_Y
            blk = box(bxc - BLOCK_L / 2, bxc + BLOCK_L / 2, yc - BLOCK_W / 2, yc + BLOCK_W / 2, zt, zt + 10)
            blk = blk.cut(box(bxc - BLOCK_L / 2, bxc + BLOCK_L / 2, yc - RAIL_W / 2 - 0.3, yc + RAIL_W / 2 + 0.3, zt + 4.5, zt + 10))
            p.append(("linear guide block", blk, "block"))
    p += spindle_bearing()
    p.append(("pinion", gear(Z_PINION, RACK_Z0, RACK_Z0 + FACE_W, 8, 90.0).translate((px, py, 0)), "pinion"))
    p.append(("pinion shaft", cyl(8, zt, FRAME_Z0 + 20, px, py), "steel"))
    p.append(("pinion shaft support", cyl(18, zt, zt + 6, px, py).cut(cyl(8, zt, zt + 6, px, py)), "holder"))
    if drive:
        p.append(("motor plate", box(px - 34, px + 34, py - 28, py + 16, FRAME_Z0 + 20, FRAME_Z0 + 24).edges("|Z").fillet(3), "carriage"))
        for sx, sy in ((-30, -24), (30, -24), (-30, 12), (30, 12)):
            p.append(("motor plate standoff", cyl(6, zt, FRAME_Z0 + 20, px + sx, py + sy), "steel"))
        p.append(("traverse gearbox", cyl(36, FRAME_Z0 + 24, FRAME_Z0 + 50, px, py), "steel"))
        p.append(("traverse motor", cyl(32, FRAME_Z0 + 50, TOP_Z, px, py), "motor"))
    return p


def tube(x0, x1):
    """Square hollow section on the +Y side of the frame."""
    y0, y1, z0, z1 = GAP / 2, GAP / 2 + TUBE, FRAME_Z0, FRAME_Z0 + TUBE
    t = box(x0, x1, y0, y1, z0, z1).edges("|X").fillet(3.5)
    return t.cut(box(x0, x1, y0 + TUBE_T, y1 - TUBE_T, z0 + TUBE_T, z1 - TUBE_T))


def rack_frame(x0=-FRAME_L / 2, x1=FRAME_L / 2, ends=True):
    """Rack frame between x0 and x1 (a shorter piece is used for the detail drawing)."""
    z0, z1 = FRAME_Z0, FRAME_Z0 + TUBE
    xi0, xi1 = (x0 + END_T, x1 - END_T) if ends else (x0, x1)
    p = []
    p.append(("frame tube A", tube(xi0, xi1), "frame"))
    p.append(("frame tube B", rot180(tube(-xi1, -xi0)), "frame"))
    x_space = -S_SHOWN + PINION_X
    p.append(("rack A", rack(xi0, xi1, x_space, RACK_Z0, RACK_Z0 + FACE_W), "rack"))
    p.append(("rack B", rot180(rack(-xi1, -xi0, x_space, RACK_Z0, RACK_Z0 + FACE_W)), "rack"))
    spans = [(xi0 + 2, -64.0), (64.0, xi1 - 2)] if ends else [(xi0, xi1)]
    for a, b in spans:
        for sy in (1, -1):
            p.append(("linear guide rail", box(a, b, sy * RAIL_Y - RAIL_W / 2, sy * RAIL_Y + RAIL_W / 2, z0 - RAIL_H, z0), "guide"))
    if ends:
        w = FRAME_W / 2
        p.append(("end plate", box(x0, xi0, -w, w, z0, z1).edges("|X").fillet(3.5), "frame"))
        p.append(("end plate", box(xi1, x1, -w, w, z0, z1).edges("|X").fillet(3.5), "frame"))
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
    zt = PLATE_Z0 + PLATE_T
    p = rack_frame()
    # fixed bridge for module 2: plate under the tubes, spacers, top deck with the electronics
    plate = box(-60, 60, -80, 80, PLATE_Z0, zt).edges("|Z").fillet(6).cut(cyl(BRG_D, PLATE_Z0, zt))
    p.append(("fixed bridge plate", plate, "bridge"))
    for sy in (1, -1):
        p.append(("bridge spacer", box(-60, 60, min(sy * 52, sy * 78), max(sy * 52, sy * 78), zt, FRAME_Z0), "bridge"))
    p += placed(spindle_bearing(), prefix="module 2: ")
    p.append(("top deck", box(-70, 70, -w, w, FRAME_Z0 + TUBE, FRAME_Z0 + TUBE + 5).edges("|Z").fillet(4), "bridge"))
    p.append(("control electronics enclosure", box(-55, 55, -38, 38, FRAME_Z0 + TUBE + 5, TOP_Z).edges("|Z").fillet(5), "ctrl"))
    # supply pods on either side of the frame at the centre
    y0, y1 = POD_Y0, POD_Y0 + POD_W
    yc = (y0 + y1) / 2
    bat = box(-POD_L / 2, POD_L / 2, y0, y1, POD_Z0, POD_Z1).edges("|Z").fillet(6)
    p.append(("battery pod", bat, "battery"))
    p.append(("battery pod bracket", box(-100, 100, w, y0, FRAME_Z0 - 4, FRAME_Z0 + TUBE + 4), "bridge"))
    p.append(("emergency stop", cyl(22, POD_Z1, POD_Z1 + 12, -70, yc), "red"))
    tank = box(-POD_L / 2, POD_L / 2, -y1, -y0, POD_Z0, POD_Z1).edges("|Z").fillet(6)
    p.append(("water tank and pump pod", tank, "tank"))
    p.append(("tank pod bracket", box(-100, 100, -y0, -w, FRAME_Z0 - 4, FRAME_Z0 + TUBE + 4), "bridge"))
    p.append(("filler cap", cyl(28, POD_Z1, POD_Z1 + 8, 70, -yc), "blue"))
    # module 2 (fixed), modules 1 and 3 (traversing)
    p += placed(suction_module(), prefix="module 2: ")
    p += placed(suction_module(), -S_SHOWN, 0, prefix="module 1: ")
    p += placed(carriage(), -S_SHOWN, 0, prefix="module 1: ")
    p += placed(suction_module(), S_SHOWN, 0, prefix="module 3: ")
    p += placed(placed(carriage(), -S_SHOWN, 0), rot=True, prefix="module 3: ")
    return p


def build_module_detail(half=125.0, drive=True, module=True):
    """Module 1 with its carriage and a short piece of the rack frame, moved to x = 0."""
    p = placed(rack_frame(-S_SHOWN - half, -S_SHOWN + half, ends=False), S_SHOWN, 0)
    if module:
        p += placed(suction_module())
    p += placed(carriage(drive))
    return p


def build_module1():
    """Module 1 with its carriage, at its place in the assembly (module axis at x = -S_SHOWN)."""
    p = placed(suction_module(), -S_SHOWN, 0, prefix="module 1: ")
    p += placed(carriage(), -S_SHOWN, 0, prefix="module 1: ")
    return p


def build_upper_frame():
    """Upper rack frame only: two tubes, two racks, guide rails and end plates."""
    return rack_frame()


def sub_assemblies():
    """Separate STEP files: (file name, assembly name, parts).  All use the assembly coordinates."""
    m1, fr = build_module1(), build_upper_frame()
    return [("Mechatronics_module1.step", "Mechatronics_module1_with_carriage", m1),
            ("Mechatronics_upper_frame.step", "Mechatronics_upper_frame", fr),
            ("Mechatronics_module1_on_frame.step", "Mechatronics_module1_on_frame", fr + m1)]


def write_step(parts, path, name="Mechatronics_window_cleaning_robot"):
    assy = cq.Assembly(name=name)
    used = {}
    for name, wp, col in parts:
        n = name.replace(":", "").replace(" ", "_").replace("(", "").replace(")", "")
        used[n] = used.get(n, 0) + 1
        if used[n] > 1:
            n = f"{n}_{used[n]}"
        assy.add(wp, name=n, color=cq.Color(*COL[col]))
    assy.export(path)


def check_clearances(parts):
    """Report pairs of parts whose solids overlap by more than 1 mm3 (bounding boxes first)."""
    items = [(n, w.val(), w.val().BoundingBox()) for n, w, _ in parts]
    bad = []
    for i in range(len(items)):
        ni, si, bi = items[i]
        for j in range(i + 1, len(items)):
            nj, sj, bj = items[j]
            if (bi.xmax <= bj.xmin or bj.xmax <= bi.xmin or bi.ymax <= bj.ymin or bj.ymax <= bi.ymin
                    or bi.zmax <= bj.zmin or bj.zmax <= bi.zmin):
                continue
            v = si.intersect(sj).Volume()
            if v > 1.0:
                bad.append((ni, nj, v))
    return bad


if __name__ == "__main__":
    import os
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    parts = build_assembly()
    bb = cq.Compound.makeCompound([w.val() for _, w, _ in parts]).BoundingBox()
    print(f"{len(parts)} parts; overall {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
    if "--check" in sys.argv:
        for a, b, v in check_clearances(parts):
            print(f"overlap {v:8.1f} mm3: {a}  /  {b}")
    else:
        if "--parts" not in sys.argv:              # --parts: only the separate sub-assembly files
            write_step(parts, os.path.join(here, "Mechatronics_model.step"))
        for fname, aname, sub in sub_assemblies():
            write_step(sub, os.path.join(here, fname), aname)
            sb = cq.Compound.makeCompound([w.val() for _, w, _ in sub]).BoundingBox()
            print(f"{fname}: {len(sub)} parts; {sb.xlen:.1f} x {sb.ylen:.1f} x {sb.zlen:.1f} mm")
