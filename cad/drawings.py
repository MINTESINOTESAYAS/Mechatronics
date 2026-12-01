"""Dimensioned drawing sheets and a shaded picture of the Concept 1 model.

Run `python3 drawings.py`.  Writes, next to this file:
  drawing_sheet1_assembly.png   general arrangement: front, top, right and isometric views
  drawing_sheet2_module.png     end module with carriage: front, top, right and isometric views
  drawings.pdf                  both sheets
  isometric.png                 shaded isometric picture
  window_cleaner_concept1.step  3D assembly (opens in SolidWorks)
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from PIL import Image

import model
import render

HERE = os.path.dirname(os.path.abspath(__file__))
DC = "#0b2f8f"          # dimension colour
LW = 0.45


class Sheet:
    def __init__(self, w, h, dpi, font):
        self.w, self.h, self.dpi, self.font = w, h, dpi, font
        self.fig = plt.figure(figsize=(w / 25.4, h / 25.4), dpi=dpi)
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, w); self.ax.set_ylim(0, h); self.ax.axis("off")
        self.ax.plot([10, w - 10, w - 10, 10, 10], [10, 10, h - 10, h - 10, 10], color="k", lw=1.2)

    def text(self, x, y, s, size=None, **kw):
        kw.setdefault("ha", "left"); kw.setdefault("va", "center"); kw.setdefault("color", "k")
        return self.ax.text(x, y, s, fontsize=size or self.font, zorder=6, **kw)

    def title_block(self, x0, y0, title, subtitle, scale, sheet_no, size, w=180, h=50):
        ax = self.ax
        r = h / 4.2                                   # height of one row of cells
        ax.plot([x0, x0 + w, x0 + w, x0, x0], [y0, y0, y0 + h, y0 + h, y0], color="k", lw=1.0)
        for yy in (y0 + r, y0 + 2 * r):
            ax.plot([x0, x0 + w], [yy, yy], color="k", lw=0.6)
        for xx in (x0 + w / 3, x0 + 2 * w / 3):
            ax.plot([xx, xx], [y0, y0 + 2 * r], color="k", lw=0.6)
        f = self.font
        self.text(x0 + w / 2, y0 + 3.45 * r, title, size=f * 1.4, ha="center", weight="bold")
        self.text(x0 + w / 2, y0 + 2.5 * r, subtitle, size=f * 1.05, ha="center")
        cells = [("SCALE", scale), ("SHEET", sheet_no), ("SIZE", size),
                 ("UNITS", "mm"), ("PROJECTION", "Third angle"), ("STATUS", "Concept, preliminary")]
        for i, (k, v) in enumerate(cells):
            cx, cy = x0 + w / 3 * (i % 3) + 0.016 * w, y0 + 1.5 * r - r * (i // 3)
            self.text(cx, cy + 0.22 * r, k, size=f * 0.6, color="#555555")
            self.text(cx, cy - 0.2 * r, v, size=f * 0.88)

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

    def label(self, text, dy=-6):
        x0, x1, y0, y1 = self.box
        self.sheet.text((x0 + x1) / 2, y0 + dy, text, ha="center", weight="bold", size=self.sheet.font * 1.05)


def glass_pane(half_x, half_y):
    return [("glass pane", model.box(-half_x, half_x, -half_y, half_y, -5, 0), "glass")]


def sheet_assembly(mesh, pdf):
    sh = Sheet(594, 420, 220, 10)
    S = model.S_SHOWN
    L2, W2 = model.FRAME_L / 2, model.FRAME_W / 2
    zf0, zf1 = model.FRAME_Z0, model.FRAME_Z0 + model.FRAME_H
    ox = 240

    # ---- front view
    fr = View(sh, mesh, render.view_basis("front"), 2.5, (ox, 190))
    travel = f"{S:g}  (travel {model.S_MIN:g} to {model.S_MAX:g})"
    fr.dim_h(-S, 0, (-18, -18), -34, travel)
    fr.dim_h(0, S, (-18, -18), -34, travel)
    fr.dim_h(S - 60, S + 60, (-2, -2), -15)
    fr.dim_h(-L2, L2, (zf0 - 4, zf0 - 4), -62)
    fr.dim_v(0, zf0, (-S - 62, -L2), -L2 - 22)
    fr.dim_v(zf0, zf1, -L2, -L2 - 22)
    fr.dim_v(0, model.TOP_Z, (-S - 62, -S + 40), -L2 - 48)
    fr.dim_v(0, model.HOLDER_Z0, (S + 62, S + 57), L2 + 22)
    for x in (-S, 0, S):
        fr.centre_line((x, -10), (x, model.TOP_Z + 8))
    fr.note((-S + 51, model.TOP_Z - 6), (118, 282), "Traverse motor", ha="right")
    fr.note((-S + 80, zf0 + 20), (150, 282), "Rack frame")
    fr.note((40, model.POD_Z0 + 30), (270, 282), "Water tank and pump pod")
    fr.note((S - 40, 110), (316, 224), "Lift actuator", ha="right")
    fr.note((S - 30, 143), (316, 236), "Steerable holder", ha="right")
    fr.note((-S + 20, 45), (165, 208), "Suction chamber")
    fr.note((-S + 22, 78), (165, 220), "Impeller")
    fr.note((-S + 54, 14), (165, 196), "Wheel")
    fr.label("FRONT VIEW", dy=-33)

    # ---- top view
    tp = View(sh, mesh, render.view_basis("top"), 2.5, (ox, 345))
    tp.dim_h(-model.POD_L / 2, model.POD_L / 2, (112.5, 112.5), 132)
    tp.dim_v(-W2, W2, L2, L2 + 22)
    tp.dim_v(-112.5, 112.5, (75, 75), L2 + 48)
    tp.centre_line((-L2 - 10, 0), (L2 + 10, 0))
    tp.note((-S - 95, W2 - 16), (112, 381), "Rack A (module 1.5)")
    tp.note((-120, 3), (170, 381), "Linear guide")
    tp.note((20, 0), (286, 381), "Fixed bridge (clamps module 2)")
    tp.note((S + 20, 12), (372, 381), "Carriage")
    tp.note((-S - 20, -35), (100, 308), "Pinion ring, 60 teeth,\npitch dia. 90", ha="right")
    tp.note((-S + 51, -26), (150, 308), "Traverse motor on drive\ngear (18 teeth, dia. 27)")
    tp.note((S + 95, -W2 + 16), (372, 308), "Rack B (module 1.5)")
    sh.text(ox + 6, 345 + 91 / 2.5, "BATTERY POD", ha="center", size=9, color=DC)
    sh.text(ox - 8, 345 - 91 / 2.5, "WATER TANK + PUMP", ha="center", size=8.5, color=DC)
    tp.label("TOP VIEW", dy=-7)

    # ---- right view
    rt = View(sh, mesh, render.view_basis("right"), 2.5, (492, 190))
    rt.dim_h(-63, 65, (-4, -4), -32)
    rt.dim_h(-112.5, 112.5, (model.POD_Z0 - 4, model.POD_Z0 - 4), -62)
    rt.dim_h(-W2, W2, (model.TOP_Z, model.TOP_Z), 226)
    rt.dim_v(0, model.POD_Z0, (70, 112.5), 136)
    rt.dim_v(model.POD_Z0, model.POD_Z1, 112.5, 136)
    rt.dim_v(0, model.TOP_Z, (-63, -30), -136)
    rt.dim_h(70, 112.5, (model.POD_Z1 + 12, model.POD_Z1 + 4), 196, "42.5", shift=0.01)
    rt.note((62, 3), (540, 180), "Brush")
    rt.label("RIGHT VIEW", dy=-33)

    # ---- isometric view
    iso = View(sh, mesh, render.view_basis("iso", azim=-58, elev=28), 3.4, (205, 84), shaded=True, centre=True)
    iso.label("ISOMETRIC VIEW (not to scale)", dy=-3)

    notes = ["NOTES",
             "1. All dimensions are in millimetres.",
             "2. Concept-stage dimensions; to be confirmed in the detailed design.",
             f"3. End modules are shown at mid travel ({S:g} from the centre);",
             f"    travel is {model.S_MIN:g} to {model.S_MAX:g}.",
             "4. Gears and racks: module 1.5, 20 deg pressure angle.",
             f"5. Pinion 1 engages rack A and pinion 3 engages rack B; each axis is offset {model.OFFSET_E:g}.",
             "6. Module 2 is fixed to the frame and carries the battery and water supply.",
             "7. Overall size 860 x 225 x 200."]
    for i, line in enumerate(notes):
        sh.text(404, 128 - 6.2 * i, line, weight="bold" if i == 0 else "normal", size=9.5)
    sh.title_block(404, 12, "WINDOW CLEANING ROBOT - CONCEPT 1", "General arrangement: three modules on a rack-and-pinion frame",
                   "1 : 2.5", "1 of 2", "A2")
    return sh.save("drawing_sheet1_assembly.png", pdf)


def sheet_module(mesh, pdf):
    sh = Sheet(420, 297, 300, 7.5)
    e = model.OFFSET_E
    W2 = model.FRAME_W / 2
    HL = 85.0                                          # half-length of the frame piece shown
    zf0, zf1 = model.FRAME_Z0, model.FRAME_Z0 + model.FRAME_H
    gx = (model.RP + model.RD) * np.cos(np.radians(model.DRIVE_ANGLE))
    gy = (model.RP + model.RD) * np.sin(np.radians(model.DRIVE_ANGLE)) + e

    # ---- front view
    fr = View(sh, mesh, render.view_basis("front"), 2, (85, 52))
    fr.dim_h(-50, 50, (-2, -2), -14)
    fr.dim_h(-60, 60, (2, 2), -30)
    fr.dim_v(0, zf0, (-60, -HL), -HL - 15)
    fr.dim_v(zf0, zf1, -HL, -HL - 15)
    fr.dim_v(0, model.TOP_Z, (-60, gx - 8), -HL - 34)
    fr.centre_line((0, -6), (0, model.TOP_Z + 6))
    X = 140
    fr.note((gx + 6, 194), (X, 153), "Traverse motor")
    fr.note((70, 172), (X, 144), "Rack frame, 130 wide x 38 deep")
    fr.note((50, 143), (X, 135), "Steerable holder, 110 x 110 x 6")
    fr.note((40, 112), (X, 124), "Lift actuator, stroke 50\n(lift needed 35)")
    fr.note((22, 76), (X, 111), "Impeller housing, dia. 50")
    fr.note((27, 45), (X, 100), "Suction chamber,\n60 x 100 x 52")
    fr.note((55, 16), (X, 88), "Wheel, dia. 30 x 12")
    fr.note((59, 7), (X, 78), "Base plate, 120 x 120 x 6,\nwith sealing skirt")
    fr.label("FRONT VIEW", dy=-20)

    # ---- top view
    tp = View(sh, mesh, render.view_basis("top"), 2, (85, 224))
    tp.dim_v(-W2, W2, -HL, -HL - 15)
    tp.dim_v(-model.RACK_PITCH_Y, model.RACK_PITCH_Y, (-HL, -HL), -HL - 34)
    tp.centre_line((-HL - 6, 0), (HL + 6, 0))
    tp.centre_line((-62, e), (HL + 6, e))
    tp.centre_line((0, -72), (0, 78))
    X = 140
    tp.note((72, 51), (X, 266), "Rack A, module 1.5")
    tp.note((24, e + 38), (X, 257), "Pinion ring: 60 teeth, pitch dia. 90, face width 10")
    tp.note((18, e + 10), (X, 248), "Guide block (bearing slider)")
    tp.note((76, e + 2), (X, 239), "Linear guide, 8 x 8")
    tp.note((HL + 4, e / 2), (X, 230), f"Pinion axis offset {e:g} towards rack A")
    tp.note((gx + 6, gy + 4), (X, 219), "Traverse motor; drive gear below it:\n18 teeth, pitch dia. 27, centre distance 58.5")
    tp.note((62, e - 38), (X, 207), "Carriage plate, 96 x 62 x 8")
    tp.note((72, -51), (X, 198), "Rack B, module 1.5")
    sh.text(85 - (HL + 34) / 2 - 4.5, 224, "96 = distance between the rack pitch lines", rotation=90,
            ha="center", va="center", color=DC, size=6)
    tp.label("TOP VIEW", dy=-4)

    # ---- right view
    rt = View(sh, mesh, render.view_basis("right"), 2, (222, 52))
    rt.dim_h(e - 60, e + 60, (2, 2), -14)
    rt.dim_h(e - 60, e + 68, (2, 2), -30)
    rt.dim_h(-W2 + 12, W2 - 12, (zf1, zf1), 202, "106")
    rt.dim_h(-W2, W2, (zf1, zf1), 218)
    rt.dim_v(0, 96, (e + 68, e + 13), 86)
    rt.dim_v(96, model.HOLDER_Z0, (e + 13, e + 55), 86, "44")
    rt.dim_v(0, model.HOLDER_Z0, (e + 68, e + 55), 104)
    rt.note((-W2 + 5, zf1 - 10), (182, 167), "Side rail, 12 x 38;\nrack face width 12", ha="right")
    rt.label("RIGHT VIEW", dy=-20)

    # ---- isometric view
    iso = View(sh, mesh, render.view_basis("iso", azim=-52, elev=26), 2.5, (348, 214), shaded=True, centre=True)
    iso.note3d((60, e + 64, 2), (397, 163), "Brush strip", ha="right")
    iso.note3d((40, e + 64, 19), (404, 216), "Spray\nnozzle", ha="right")
    iso.note3d((40, e - 48, 60), (298, 160), "Lift actuator", ha="right")
    iso.note3d((-40, e - 48, 100), (298, 207), "Guide bush\nand rod", ha="right")
    iso.note3d((56, e, 20), (368, 155), "Wheel")
    iso.note3d((0, e, 186), (308, 270), "Guide block", ha="right")
    iso.note3d((-42, e - 8, 161), (298, 240), "Pinion ring", ha="right")
    iso.label("ISOMETRIC VIEW (not to scale)", dy=-14)

    notes = ["NOTES",
             "1. All dimensions are in millimetres.",
             "2. Concept-stage dimensions; to be confirmed in the detailed design.",
             "3. A short piece of the rack frame is shown.",
             "4. Module 3 is the same, turned 180 deg about the frame centre.",
             "5. Module 2 has no carriage; its hub is clamped by the fixed bridge."]
    for i, line in enumerate(notes):
        sh.text(292, 92 - 5.0 * i, line, weight="bold" if i == 0 else "normal", size=7)
    sh.title_block(290, 12, "WINDOW CLEANING ROBOT - CONCEPT 1", "End cleaning module (module 1) with carriage",
                   "1 : 2", "2 of 2", "A3", w=120, h=42)
    return sh.save("drawing_sheet2_module.png", pdf)


def main():
    parts = model.build_assembly()
    model.write_step(parts, os.path.join(HERE, "window_cleaner_concept1.step"))
    mesh = render.tessellate(parts, model.COL)
    mesh_iso = render.tessellate(parts + glass_pane(520, 200), model.COL)
    detail = render.tessellate(model.build_module_detail(85.0), model.COL)

    img, _ = render.render(mesh_iso, render.view_basis("iso", azim=-58, elev=28), 3.6, ss=2, shaded=True, line_px=1.8, pad=8)
    Image.fromarray((img * 255).astype(np.uint8)).save(os.path.join(HERE, "isometric.png"))

    with PdfPages(os.path.join(HERE, "drawings.pdf")) as pdf:
        sheet_assembly(mesh, pdf)
        sheet_module(detail, pdf)


if __name__ == "__main__":
    main()
