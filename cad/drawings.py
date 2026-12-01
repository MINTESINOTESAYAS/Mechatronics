"""Dimensioned drawing sheets and pictures of the selected window-cleaning robot (Concept 1).

Run `python3 drawings.py`.  Writes, next to this file:
  Mechatronics_drawing_sheet1_assembly.png   general arrangement: front, top, right and isometric views
  Mechatronics_drawing_sheet2_module.png     end module with carriage: front, top, right, detail and isometric views
  Mechatronics_drawings.pdf                  both sheets
  Mechatronics_isometric.png                 shaded isometric picture
  Mechatronics_views.png                     compact three-view figure used in the proposal
  Mechatronics_model.step                    3D assembly (opens in SolidWorks)
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from PIL import Image

Image.MAX_IMAGE_PIXELS = None

import model
import render

HERE = os.path.dirname(os.path.abspath(__file__))
DC = "#0b2f8f"          # dimension colour
LW = 0.5
FAST = bool(os.environ.get("FAST"))      # FAST=1: half resolution, no STEP file (layout checks)


class Sheet:
    def __init__(self, w, h, dpi, font, border=True):
        if FAST:
            dpi = dpi // 2
        self.w, self.h, self.dpi, self.font = w, h, dpi, font
        self.fig = plt.figure(figsize=(w / 25.4, h / 25.4), dpi=dpi)
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, w); self.ax.set_ylim(0, h); self.ax.axis("off")
        if not border:
            return
        self.ax.plot([10, w - 10, w - 10, 10, 10], [10, 10, h - 10, h - 10, 10], color="k", lw=1.4)
        n = 8                                          # zone marks along the border
        for i in range(1, n):
            xx = 10 + (w - 20) * i / n
            for ya, yb in ((10, 6), (h - 10, h - 6)):
                self.ax.plot([xx, xx], [ya, yb], color="k", lw=0.6)
        for i in range(1, 6):
            yy = 10 + (h - 20) * i / 6
            for xa, xb in ((10, 6), (w - 10, w - 6)):
                self.ax.plot([xa, xb], [yy, yy], color="k", lw=0.6)

    def text(self, x, y, s, size=None, **kw):
        kw.setdefault("ha", "left"); kw.setdefault("va", "center"); kw.setdefault("color", "k")
        return self.ax.text(x, y, s, fontsize=size or self.font, zorder=6, **kw)

    def title_block(self, x0, y0, title, subtitle, scale, sheet_no, size, drawing_no, w=180, h=62):
        ax = self.ax
        r = h / 5.2                                   # height of one row of cells
        ax.plot([x0, x0 + w, x0 + w, x0, x0], [y0, y0, y0 + h, y0 + h, y0], color="k", lw=1.0)
        for yy in (y0 + r, y0 + 2 * r, y0 + 3 * r):
            ax.plot([x0, x0 + w], [yy, yy], color="k", lw=0.6)
        for xx in (x0 + w / 3, x0 + 2 * w / 3):
            ax.plot([xx, xx], [y0, y0 + 3 * r], color="k", lw=0.6)
        f = self.font
        self.text(x0 + w / 2, y0 + 4.45 * r, title, size=f * 1.35, ha="center", weight="bold")
        self.text(x0 + w / 2, y0 + 3.5 * r, subtitle, size=f * 1.0, ha="center")
        cells = [("PROJECT", "Mechatronics"), ("DRAWING NO.", drawing_no), ("SHEET", sheet_no),
                 ("SCALE", scale), ("SIZE", size), ("UNITS", "mm"),
                 ("PROJECTION", "Third angle"), ("STATUS", "Preliminary design"), ("DATE", "2026-11-13")]
        for i, (k, v) in enumerate(cells):
            cx, cy = x0 + w / 3 * (i % 3) + 0.016 * w, y0 + 2.5 * r - r * (i // 3)
            self.text(cx, cy + 0.24 * r, k, size=f * 0.58, color="#555555")
            self.text(cx, cy - 0.2 * r, v, size=f * 0.85)

    def table(self, x0, y_top, widths, rows, title, row_h, size=None):
        """Ruled table: a title bar, then one line per row; returns the y of its lower edge."""
        ax = self.ax
        size = size or self.font * 0.85
        w = sum(widths)
        n = len(rows)
        y1 = y_top - row_h * 1.15
        y0 = y1 - n * row_h
        ax.fill([x0, x0 + w, x0 + w, x0], [y1, y1, y_top, y_top], color="#e6ebf5", zorder=2)
        ax.plot([x0, x0 + w, x0 + w, x0, x0], [y0, y0, y_top, y_top, y0], color="k", lw=0.9, zorder=3)
        self.text(x0 + w / 2, (y1 + y_top) / 2, title, size=size * 1.05, ha="center", weight="bold")
        for i in range(n + 1):
            yy = y1 - i * row_h
            ax.plot([x0, x0 + w], [yy, yy], color="k", lw=0.9 if i == 0 else 0.35, zorder=3)
        xx = x0
        for wd in widths[:-1]:
            xx += wd
            ax.plot([xx, xx], [y0, y1], color="k", lw=0.35, zorder=3)
        for i, row in enumerate(rows):
            xx = x0
            for wd, cell in zip(widths, row):
                self.text(xx + 1.8, y1 - (i + 0.5) * row_h, cell, size=size)
                xx += wd
        return y0

    def notes(self, x, y, lines, step, size=None):
        for i, line in enumerate(lines):
            self.text(x, y - step * i, line, weight="bold" if i == 0 else "normal", size=size or self.font * 0.9)

    def save(self, name, pdf=None):
        path = os.path.join(HERE, name)
        self.fig.savefig(path, dpi=self.dpi)
        if pdf is not None:
            pdf.savefig(self.fig, dpi=self.dpi)
        plt.close(self.fig)
        return path


class View:
    """One projected view placed on a sheet; (u, v) are model millimetres in the view plane."""

    def __init__(self, sheet, mesh, basis, scale, origin, shaded=False, centre=False, line_px=1.7):
        self.sheet, self.scale, self.ax, self.basis = sheet, scale, sheet.ax, basis
        img, (u0, u1, v0, v1) = render.render(mesh, basis, sheet.dpi / 25.4 / scale, ss=2,
                                              shaded=shaded, line_px=line_px)
        if centre:   # `origin` is the sheet position of the centre of the picture
            origin = (origin[0] - (u0 + u1) / 2 / scale, origin[1] - (v0 + v1) / 2 / scale)
        self.o = origin
        x0, y0 = self.pt(u0, v0); x1, y1 = self.pt(u1, v1)
        self.ax.imshow(img, extent=(x0, x1, y0, y1), zorder=1, interpolation="nearest")
        self.ax.set_xlim(0, sheet.w); self.ax.set_ylim(0, sheet.h)
        self.box = (x0, x1, y0, y1)

    def pt(self, u, v):
        return (self.o[0] + u / self.scale, self.o[1] + v / self.scale)

    def _line(self, p, q, **kw):
        kw.setdefault("color", DC); kw.setdefault("lw", LW)
        self.ax.plot([p[0], q[0]], [p[1], q[1]], zorder=5, solid_capstyle="butt", **kw)

    def _arrows(self, p, q):
        length = np.hypot(q[0] - p[0], q[1] - p[1])
        d = ((q[0] - p[0]) / length, (q[1] - p[1]) / length)
        kw = dict(color=DC, lw=LW, shrinkA=0, shrinkB=0, mutation_scale=self.sheet.font * 0.85)
        if length >= 9:
            self.ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="<|-|>", **kw), zorder=5)
            return False
        for a, sgn in ((p, -1), (q, 1)):       # short dimension: arrows point inwards from outside
            tail = (a[0] + sgn * 5 * d[0], a[1] + sgn * 5 * d[1])
            self.ax.annotate("", xy=a, xytext=tail, arrowprops=dict(arrowstyle="-|>", **kw), zorder=5)
        self._line(p, q)
        return True

    def dim_h(self, u1, u2, v_from, v_line, text=None, shift=0.0):
        """Horizontal dimension between u1 and u2; extension lines start at v_from, line at v_line."""
        vf = v_from if isinstance(v_from, (tuple, list)) else (v_from, v_from)
        p, q = self.pt(u1, v_line), self.pt(u2, v_line)
        for u, f, e in ((u1, vf[0], p), (u2, vf[1], q)):
            s = np.sign(v_line - f) or 1
            a = self.pt(u, f)
            self._line((a[0], a[1] + s * 1.0), (e[0], e[1] + s * 1.5), lw=LW * 0.8)
        small = self._arrows(p, q)
        text = text if text is not None else f"{abs(u2 - u1):g}"
        if small and shift == 0:
            self.sheet.text(q[0] + 6, q[1], text, color=DC, ha="left", va="center")
        else:
            self.sheet.text((p[0] + q[0]) / 2 + shift, p[1] + 0.6, text, color=DC, ha="center", va="bottom")

    def dim_v(self, v1, v2, u_from, u_line, text=None, shift=0.0):
        """Vertical dimension between v1 and v2; extension lines start at u_from, line at u_line."""
        uf = u_from if isinstance(u_from, (tuple, list)) else (u_from, u_from)
        p, q = self.pt(u_line, v1), self.pt(u_line, v2)
        for v, f, e in ((v1, uf[0], p), (v2, uf[1], q)):
            s = np.sign(u_line - f) or 1
            a = self.pt(f, v)
            self._line((a[0] + s * 1.0, a[1]), (e[0] + s * 1.5, e[1]), lw=LW * 0.8)
        small = self._arrows(p, q)
        text = text if text is not None else f"{abs(v2 - v1):g}"
        if small and shift == 0:
            self.sheet.text(q[0], q[1] + 6, text, color=DC, ha="center", va="bottom")
        else:
            self.sheet.text(p[0] - 0.6, (p[1] + q[1]) / 2 + shift, text, color=DC, ha="right", va="center", rotation=90)

    def leader(self, uv, to, text, ha=None):
        """Leader from the model point uv to the sheet offset `to` (mm), with a note."""
        a = self.pt(*uv)
        b = (a[0] + to[0], a[1] + to[1])
        self._line(a, b, lw=LW * 0.9)
        self.ax.plot([a[0]], [a[1]], marker="o", ms=1.8, color=DC, zorder=5)
        ha = ha or ("left" if to[0] >= 0 else "right")
        land = 3 if ha == "left" else -3
        self._line(b, (b[0] + land, b[1]), lw=LW * 0.9)
        self.sheet.text(b[0] + land * 1.25, b[1], text, color=DC, ha=ha, va="center")

    def note(self, uv, at, text, ha="left"):
        """Leader from the model point uv to the sheet position `at` (mm), with a note."""
        a = self.pt(*uv)
        self.leader(uv, (at[0] - a[0], at[1] - a[1]), text, ha=ha)

    def note3d(self, xyz, at, text, ha="left"):
        """As note(), for a point given in model space (used in the pictorial view)."""
        p = np.asarray(xyz, dtype=float)
        self.note((p @ self.basis[0], p @ self.basis[1]), at, text, ha=ha)

    def centre_line(self, uv1, uv2):
        self._line(self.pt(*uv1), self.pt(*uv2), color="#aa2222", lw=LW * 0.8, dashes=(10, 3, 2, 3))

    def label(self, text, dy=-6, sub=None):
        x0, x1, y0, y1 = self.box
        f = self.sheet.font
        self.sheet.text((x0 + x1) / 2, y0 + dy, text, ha="center", weight="bold", size=f * 1.1)
        if sub:
            self.sheet.text((x0 + x1) / 2, y0 + dy - f * 0.5, sub, ha="center", size=f * 0.85)


def glass_pane(half_x, half_y):
    return [("glass pane", model.box(-half_x, half_x, -half_y, half_y, -6, 0), "glass")]


DESIGN_DATA = [
    ("Total mass (towel-only cleaning)", "8.4 kg"),
    ("Mass per module", "2.8 kg"),
    ("Design safety factor", "1.5"),
    ("Friction coefficient, wet glass", "0.30"),
    ("Suction area per module", "0.020 m2  (100 x 200 chamber)"),
    ("Design suction pressure", "12.0 kPa  (two modules holding)"),
    ("Towel drag, three modules", "9 N  (0.30 x 10 N per module)"),
    ("Frame tube", "40 x 40 x 3 square hollow section"),
    ("Frame bending moment, factored", "20.6 N.m at 0.5 m lever arm"),
    ("Rack and pinion", "module 2, 20 teeth, pitch dia. 40"),
    ("Gear face width", "10"),
    ("Traverse motor torque", "0.75 N.m"),
    ("Lift actuator", "100 N, stroke 50 (provisional)"),
    ("Wheel and drive motor", "dia. 60; 1.3 N.m or more per wheel"),
    ("Holder bearing (candidate)", "608ZZ, 8 x 22 x 7"),
]

MATERIALS = [
    ("Rack frame, plates, holder", "Aluminium 6061"),
    ("Pinion and racks", "Steel"),
    ("Spindle, shafts, guide rods", "Stainless steel"),
    ("Sealing lip", "Rubber (silicone or EPDM)"),
    ("Cleaning towel", "Microfibre, replaceable"),
    ("Towel backing", "Compliant foam"),
]


def sheet_assembly(mesh, mesh_iso, pdf):
    sh = Sheet(841, 594, 180, 12)
    S = model.S_SHOWN
    L2, W2 = model.FRAME_L / 2, model.FRAME_W / 2
    zf0, zf1 = model.FRAME_Z0, model.FRAME_Z0 + model.TUBE
    XE = S + model.BASE_X / 2                          # outer edge of the end modules (608)
    ox, fy, ty = 310, 270, 490

    # ---- front view
    fr = View(sh, mesh, render.view_basis("front"), 2.5, (ox, fy))
    travel = f"{S:g}  (travel {model.S_MIN:g} to {model.S_MAX:g})"
    fr.dim_h(S - model.BASE_X / 2, XE, (-2, -2), -15)
    fr.dim_h(-S, 0, (-22, -22), -38, travel)
    fr.dim_h(0, S, (-22, -22), -38, travel)
    fr.dim_h(-XE, XE, (-2, -2), -62)
    fr.dim_h(-L2, L2, (zf1 + 3, zf1 + 3), 293)
    fr.dim_v(0, zf0, (-XE, -L2), -XE - 30)
    fr.dim_v(zf0, zf1, -L2, -XE - 30)
    fr.dim_v(0, model.TOP_Z, (-XE, -S + model.PINION_X - 18), -XE - 82)
    fr.dim_v(0, model.HOLDER_Z0, (XE, XE), XE + 30)
    for x in (-S, 0, S):
        fr.centre_line((x, -12), (x, model.TOP_Z + 8))
    fr.note((-S + model.PINION_X + 10, 264), (172, 400), "Traverse motor, 0.75 N.m")
    fr.note((-290, zf0 + 22), (238, 400), "Frame tube, 40 x 40 x 3")
    fr.note((-60, 236), (304, 400), "Water tank and pump pod")
    fr.note((40, 262), (388, 400), "Control electronics enclosure")
    X = 174
    fr.note((-S + 100, 173), (X, 331), "Steerable holder")
    fr.note((-S + 96, 80), (X, 319), "Lift actuator, 100 N, stroke 50")
    fr.note((-S + 30, 92), (X, 307), "Impeller housing and motor")
    fr.note((-S + 45, 34), (X, 295), "Suction chamber, 100 x 200")
    fr.note((-S + 104, 9), (X, 283), "Base plate, 216 x 230")
    X = 452
    fr.note((S - 86, 183), (X, 331), "Carriage on linear guide blocks", ha="right")
    fr.note((S - 88, 135), (X, 318), "Guide rod and sleeve", ha="right")
    fr.note((S - 76, 30), (X, 301), "Wheel gear motor, 1.3 N.m", ha="right")
    fr.note((S - 54, 3), (X, 286), "Sealing lip", ha="right")
    fr.label("FRONT VIEW", dy=-36, sub="Scale 1 : 2.5")

    # ---- top view
    tp = View(sh, mesh, render.view_basis("top"), 2.5, (ox, ty))
    tp.dim_h(-model.POD_L / 2, model.POD_L / 2, (152, 152), 172)
    tp.dim_v(-W2, W2, (L2, L2), XE + 30)
    tp.centre_line((-XE - 12, 0), (XE + 12, 0))
    tp.note((-S - 60, 142), (64, 573), "Towel cleaning head: microfibre towel on foam backing")
    tp.note((-240, 37), (205, 573), "Rack A, module 2")
    tp.note((250, 65), (392, 573), "Frame tube A")
    tp.note((S + 60, 70), (470, 573), "Steerable holder arm")
    tp.note((-S + model.PINION_X + 8, 4), (104, 419), "Traverse motor above the pinion (20 teeth, pitch dia. 40)")
    tp.note((-200, -37), (262, 419), "Rack B")
    tp.note((S - 4, -4), (372, 419), "Holder spindle, two 608ZZ bearings")
    tp.note((L2 - 2, -60), (498, 419), "End plate")
    yc = (model.POD_Y0 + model.POD_W / 2) / 2.5
    sh.text(ox + 12, ty + yc, "BATTERY POD", ha="center", size=11, color=DC)
    sh.text(ox - 10, ty - yc, "WATER TANK + PUMP", ha="center", size=11, color=DC)
    tp.label("TOP VIEW", dy=-10, sub="Scale 1 : 2.5")

    # ---- right view
    rx = 686
    rt = View(sh, mesh, render.view_basis("right"), 2.5, (rx, fy))
    y0m, y1m = model.MODULE_Y0, model.MODULE_Y1
    yp = model.POD_Y0 + model.POD_W
    rt.dim_h(y0m, -y0m, (-2, -2), -18)
    rt.dim_h(y0m, y1m, (-2, -2), -40)
    rt.dim_h(-yp, y1m, (model.POD_Z0 - 4, -2), -62)
    rt.dim_h(-W2, W2, (zf1 + 8, zf1 + 8), 300)
    rt.dim_h(model.POD_Y0, yp, (model.POD_Z1 + 4, model.POD_Z1 + 4), 284)
    rt.dim_v(0, model.POD_Z0, (y0m, -yp), -yp - 24)
    rt.dim_v(model.POD_Z0, model.POD_Z1, -yp, -yp - 24)
    rt.dim_v(0, model.TOP_Z, (y0m, -40), -yp - 56)
    X = 768
    rt.note((120, 225), (X, 352), "Battery pod")
    rt.note((22, 44), (X, 312), "Wheel, dia. 60 x 20")
    rt.note((158, 30), (X, 297), "Spray manifold\nand nozzles")
    rt.note((140, 3), (X, 268), "Microfibre towel")
    rt.label("RIGHT VIEW", dy=-36, sub="Scale 1 : 2.5")

    # ---- isometric view
    iso = View(sh, mesh_iso, render.view_basis("iso", azim=-58, elev=28), 3.3, (300, 128), shaded=True, centre=True)
    iso.label("ISOMETRIC VIEW", dy=-2, sub="Not to scale")

    sh.table(600, 581, (96, 128), DESIGN_DATA, "DESIGN DATA (from the design calculation record)", 9.2)
    sh.notes(600, 219, [
        "NOTES",
        "1. All dimensions are in millimetres.",
        "2. Preliminary design: values in the design data table come from the calculation",
        "    record; the remaining dimensions are layout values to be confirmed by FEA and tests.",
        f"3. End modules are shown at full extension ({S:g} from the centre); travel is {model.S_MIN:g} to {model.S_MAX:g}.",
        f"4. Pinion 1 engages rack A and pinion 3 engages rack B; each pinion axis is {model.PINION_Y:g} off the centre line.",
        "5. Module 2 is fixed to the frame and carries the battery, water tank, pump and electronics.",
        "6. Cleaning is by a sliding microfibre towel on each module; there is no rotating brush.",
        "7. Each module is lifted by two 100 N linear actuators and guided by two rods.",
        f"8. Overall size {2 * XE:g} x {yp + y1m:g} x {model.TOP_Z:g}; rack frame {model.FRAME_L:g} x {model.FRAME_W:g} x {model.TUBE:g}.",
    ], 8.6)
    sh.table(600, 131, (96, 128), MATERIALS[:5], "MATERIALS", 8.4)
    sh.title_block(600, 12, "SMART AUTONOMOUS WINDOW CLEANING ROBOT",
                   "General arrangement: three suction modules on a rack-and-pinion frame",
                   "1 : 2.5", "1 of 2", "A1", "MECH-WCR-01", w=224, h=62)
    return sh.save("Mechatronics_drawing_sheet1_assembly.png", pdf)


def sheet_module(mesh, mesh_detail, pdf):
    sh = Sheet(841, 594, 180, 12)
    HL = 125.0                                         # half-length of the frame piece shown
    W2 = model.FRAME_W / 2
    zf0, zf1 = model.FRAME_Z0, model.FRAME_Z0 + model.TUBE
    bx, by = model.BASE_X / 2, model.BASE_Y / 2
    px, py = model.PINION_X, model.PINION_Y
    sc = 1.5
    ox, fy, ty = 150, 110, 440

    # ---- front view
    fr = View(sh, mesh, render.view_basis("front"), sc, (ox, fy))
    fr.dim_h(-50, 50, (-2, -2), -14)
    fr.dim_h(-model.WHEEL_X, model.WHEEL_X, (-2, -2), -30)
    fr.dim_h(-bx, bx, (-2, -2), -46)
    fr.dim_v(0, model.HOLDER_Z0, (-bx, -105), -HL - 16)
    fr.dim_v(0, zf0, (-bx, -HL), -HL - 40)
    fr.dim_v(zf0, zf1, -HL, -HL - 40)
    fr.dim_v(0, model.TOP_Z, (-bx, px - 18), -HL - 66)
    fr.centre_line((0, -8), (0, model.TOP_Z + 8))
    X = 246
    fr.note((px + 14, 266), (X, 289), "Traverse motor and gearbox, 0.75 N.m")
    fr.note((px + 30, 222), (X, 277), "Motor plate on four standoffs")
    fr.note((110, 228), (X, 265), "Frame tube, 40 x 40 x 3, aluminium 6061")
    fr.note((80, 192), (X, 253), "Linear guide rail and block")
    fr.note((84, 183), (X, 241), "Carriage plate, 150 x 160 x 8")
    fr.note((98, 173), (X, 229), "Steerable holder, 6 thick")
    fr.note((90, 150), (X, 213), "Lift actuator rod")
    fr.note((94, 70), (X, 197), "Lift actuator, 100 N, stroke 50\n(shown extended 45)")
    fr.note((30, 100), (X, 179), "Impeller motor")
    fr.note((40, 66), (X, 167), "Impeller housing, dia. 90")
    fr.note((48, 32), (X, 155), "Suction chamber, 100 x 200 inside\n(0.020 m2)")
    fr.note((-66, 30), (X, 137), "Wheel gear motor, 1.3 N.m")
    fr.note((104, 9), (X, 125), "Base plate, 216 x 230 x 6")
    fr.note((54, 3), (X, 113), "Rubber sealing lip")
    fr.label("FRONT VIEW", dy=-42, sub="Scale 1 : 1.5")

    # ---- top view
    tp = View(sh, mesh, render.view_basis("top"), sc, (ox, ty))
    tp.dim_v(-W2, W2, (-HL, -HL), -HL - 16)
    tp.dim_v(-by, by, (-bx, -bx), -HL - 40)
    tp.dim_v(-by, model.MODULE_Y1, (-bx, -100), -HL - 66)
    tp.dim_h(0, px, (W2 + 6, W2 + 6), 150)
    tp.centre_line((-HL - 8, 0), (HL + 8, 0))
    tp.centre_line((0, -by - 8), (0, 132))
    X = 246
    tp.note((90, 157), (X, 544), "Spray manifold with three nozzles")
    tp.note((104, 135), (X, 532), "Towel carrier on two spring pins")
    tp.note((96, 112), (X, 520), "Towel head bracket")
    tp.note((118, 65), (X, 504), "Frame tube A")
    tp.note((112, 37), (X, 492), "Rack A, module 2")
    tp.note((px + 12, py + 4), (X, 476), "Traverse motor; the pinion is below it\n(20 teeth, pitch dia. 40, face width 10)")
    tp.note((4, 3), (X, 456), "Spindle nut; two 608ZZ bearings below")
    tp.note((112, -37), (X, 442), "Rack B (not engaged by this pinion)")
    tp.note((118, -65), (X, 430), "Frame tube B")
    tp.note((96, -92), (X, 414), "Steerable holder arm")
    tp.note((100, -108), (X, 402), "Base plate")
    tp.label("TOP VIEW", dy=-8, sub="Scale 1 : 1.5")

    # ---- right view
    rx = 452
    rt = View(sh, mesh, render.view_basis("right"), sc, (rx, fy))
    y1m = model.MODULE_Y1
    rt.dim_h(120, 150, (-2, -2), -14)
    rt.dim_h(-by, by, (-2, -2), -30)
    rt.dim_h(-by, y1m, (-2, -2), -46)
    rt.dim_h(-W2, W2, (zf1 + 3, zf1 + 3), 292)
    rt.dim_h(-W2, -W2 + model.TUBE, (zf1 + 3, zf1 + 3), 258)
    rt.dim_v(0, model.WHEEL_D, (0, 0), -by - 18)
    X = 578
    rt.note((80, 225), (X, 261), "Frame tube, 40 x 40 x 3")
    rt.note((65, 195), (X, 247), "Linear guide rail\nand block")
    rt.note((98, 135), (X, 215), "Guide rod, dia. 8, in a guide sleeve")
    rt.note((20, 46), (X, 195), "Wheel, dia. 60 x 20")
    rt.note((130, 36), (X, 179), "Towel head bracket")
    rt.note((157, 30), (X, 167), "Spray manifold")
    rt.note((135, 26), (X, 155), "Spring pin and spring")
    rt.note((145, 16), (X, 143), "Towel carrier")
    rt.note((146, 9), (X, 131), "Compliant foam backing")
    rt.note((148, 2), (X, 119), "Microfibre towel, 216 x 30")
    rt.label("RIGHT VIEW", dy=-42, sub="Scale 1 : 1.5")

    # ---- detail A: rack-and-pinion drive seen from above, motor and motor plate removed
    dx, dy = 437, 458
    dt = View(sh, mesh_detail, render.view_basis("top"), 1.0, (dx, dy))
    dt.dim_h(0, px, (-W2 - 3, -W2 - 3), -W2 - 14)
    dt.dim_v(0, py, (px, px), 92, text=f"{py:g}")
    dt.dim_v(-model.RACK_PITCH_Y, model.RACK_PITCH_Y, (-62, -62), -74, text="64  pitch lines")
    dt.dim_v(-model.GAP / 2, model.GAP / 2, (-62, -62), -90, text="90  gap")
    dt.centre_line((-70, 0), (98, 0))
    dt.centre_line((0, -30), (0, 30))
    dt.centre_line((px, py - 30), (px, py + 30))
    X = 548
    dt.note((px + 14, py + 14), (X, 526), "Pinion: module 2, 20 teeth,\npitch dia. 40, face width 10")
    dt.note((80, 36), (X, 506), "Rack A on the tube face")
    dt.note((px, py), (X, 492), "Pinion shaft, dia. 8")
    dt.note((14, 8), (X, 478), "Bearing housing, two 608ZZ")
    dt.note((84, -38), (X, 434), "Rack B")
    dt.note((86, -66), (X, 418), "Frame tube B; the guide rail\nand blocks are under it")
    dt.note((40, -74), (X, 398), "Carriage plate")
    dt.label("DETAIL A: RACK-AND-PINION DRIVE", dy=-22, sub="Top view, traverse motor and motor plate removed.  Scale 1 : 1")

    # ---- isometric view
    iso = View(sh, mesh, render.view_basis("iso", azim=-52, elev=26), 2.05, (740, 470), shaded=True, centre=True)
    iso.label("ISOMETRIC VIEW", dy=-4, sub="Not to scale")

    lines = ["1. All dimensions are in millimetres.",
             "2. A short piece of the rack frame is shown.",
             "3. Module 3 is the same, with its carriage turned 180 degrees",
             "    so that its pinion engages rack B.",
             "4. Module 2 has no carriage; its spindle runs in a bearing",
             "    housing on the fixed bridge plate.",
             "5. The module turns on the holder spindle, steered by its",
             "    two wheel motors.",
             "6. The towel slides on the glass as the robot moves; the foam",
             "    backing and two springs press it on the glass.",
             "7. To be confirmed by test: lift stroke, bearing size, towel",
             "    contact force and friction coefficients."]
    sh.notes(672, 284, ["NOTES"] + lines, 8.8)
    sh.table(672, 160, (78, 78), MATERIALS, "MATERIALS", 8.4)
    sh.title_block(608, 12, "SMART AUTONOMOUS WINDOW CLEANING ROBOT",
                   "End cleaning module (module 1) with its carriage",
                   "1 : 1.5", "2 of 2", "A1", "MECH-WCR-02", w=216, h=62)
    return sh.save("Mechatronics_drawing_sheet2_module.png", pdf)


def figure_views(mesh):
    """Compact figure for the proposal: top and front views with the principal dimensions."""
    sh = Sheet(170, 120, 400, 7.5, border=False)
    S, L2, W2 = model.S_SHOWN, model.FRAME_L / 2, model.FRAME_W / 2
    XE = S + model.BASE_X / 2
    sc, fy, ty = 9.0, 32, 99
    tp = View(sh, mesh, render.view_basis("top"), sc, (85, ty), line_px=1.2)
    tp.dim_v(-W2, W2, (L2, L2), XE + 45)
    tp.dim_v(-model.POD_Y0 - model.POD_W, model.MODULE_Y1, (-XE, -XE), -XE - 45)
    sh.text(85, ty + 120 / sc, "Battery", ha="center", size=6, color=DC)
    sh.text(85, ty - 120 / sc, "Water tank", ha="center", size=6, color=DC)
    tp.label("(a) Top view", dy=-3)
    fr = View(sh, mesh, render.view_basis("front"), sc, (85, fy), line_px=1.2)
    fr.dim_h(-S, 0, (-58, -58), -92)
    fr.dim_h(0, S, (-58, -58), -92)
    fr.dim_h(-XE, XE, (-5, -5), -152)
    fr.dim_h(-L2, L2, (model.FRAME_Z0 + 48, model.FRAME_Z0 + 48), 340)
    fr.dim_v(0, model.TOP_Z, (XE, S), XE + 45)
    fr.dim_v(0, model.FRAME_Z0, (-XE, -L2), -XE - 45)
    for x, name in ((-S, "Module 1"), (0, "Module 2 (fixed)"), (S, "Module 3")):
        sh.text(85 + x / sc, fy - 30 / sc, name, ha="center", size=6.5)
    fr.label("(b) Front view", dy=-21)
    path = os.path.join(HERE, "Mechatronics_views.png")
    sh.fig.savefig(path, dpi=sh.dpi)
    plt.close(sh.fig)
    return path


def flatten(name):
    """Rewrite a PNG without its alpha channel (smaller, and accepted by every PDF tool)."""
    path = os.path.join(HERE, name)
    Image.open(path).convert("RGB").save(path, optimize=True)


def main():
    parts = model.build_assembly()
    if not FAST:
        model.write_step(parts, os.path.join(HERE, "Mechatronics_model.step"))
    mesh = render.tessellate(parts, model.COL)
    mesh_iso = render.tessellate(parts + glass_pane(660, 235), model.COL)
    module = render.tessellate(model.build_module_detail(125.0), model.COL)
    detail = render.tessellate(model.build_module_detail(100.0, drive=False, module=False), model.COL)

    img, _ = render.render(mesh_iso, render.view_basis("iso", azim=-58, elev=28), 1.4 if FAST else 2.8, ss=2, shaded=True, line_px=1.8, pad=8)
    Image.fromarray((img * 255).astype(np.uint8)).save(os.path.join(HERE, "Mechatronics_isometric.png"))

    with PdfPages(os.path.join(HERE, "Mechatronics_drawings.pdf")) as pdf:
        sheet_assembly(mesh, mesh_iso, pdf)
        sheet_module(module, detail, pdf)
    figure_views(mesh)
    for name in ("Mechatronics_drawing_sheet1_assembly.png", "Mechatronics_drawing_sheet2_module.png",
                 "Mechatronics_views.png"):
        flatten(name)


if __name__ == "__main__":
    main()
