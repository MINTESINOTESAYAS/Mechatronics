"""Small software renderer for the CadQuery model: orthographic projection with a z-buffer.

It produces hidden-line-removed line drawings and shaded-with-edges pictures without
needing a graphics card or a display.
"""
import numpy as np
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
from OCP.TopAbs import TopAbs_REVERSED


def tessellate(parts, colours, tol=0.04, ang=0.10):
    """Return triangles (N,3,3), a face id per triangle and a colour per triangle."""
    tris, fids, cols = [], [], []
    fid = 0
    for _, wp, col in parts:
        shape = wp.val()
        shape.mesh(tol, ang)
        rgb = colours[col]
        for f in shape.Faces():
            loc = TopLoc_Location()
            poly = BRep_Tool.Triangulation_s(f.wrapped, loc)
            if poly is None:
                continue
            trsf = loc.Transformation()
            nodes = np.empty((poly.NbNodes(), 3))
            for i in range(1, poly.NbNodes() + 1):
                pnt = poly.Node(i).Transformed(trsf)
                nodes[i - 1] = (pnt.X(), pnt.Y(), pnt.Z())
            idx = np.array([poly.Triangle(i).Get() for i in range(1, poly.NbTriangles() + 1)]) - 1
            if f.wrapped.Orientation() == TopAbs_REVERSED:
                idx = idx[:, [0, 2, 1]]
            tris.append(nodes[idx])
            fids.append(np.full(len(idx), fid))
            cols.append(np.tile(rgb, (len(idx), 1)))
            fid += 1
    return np.concatenate(tris), np.concatenate(fids), np.concatenate(cols)


def view_basis(name, azim=None, elev=None):
    """Rows: screen right, screen up, direction towards the viewer."""
    if name == "front":      # viewer on the -Y side
        r, u, d = (1, 0, 0), (0, 0, 1), (0, -1, 0)
    elif name == "right":    # viewer on the +X side
        r, u, d = (0, 1, 0), (0, 0, 1), (1, 0, 0)
    elif name == "top":      # viewer on the +Z side
        r, u, d = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    else:                    # pictorial view from azimuth/elevation (degrees)
        a, e = np.radians(azim), np.radians(elev)
        d = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
        r = np.cross((0, 0, 1), d); r /= np.linalg.norm(r)
        u = np.cross(d, r)
    return np.array([r, u, d], dtype=float)


def render(mesh, basis, px_per_mm, ss=2, line_px=1.6, shaded=False, pad=2.0, background=(1, 1, 1)):
    """Render the mesh. Returns (image HxWx3 in 0..1, (umin, umax, vmin, vmax) in model mm)."""
    tris, fids, cols = mesh
    s = px_per_mm * ss
    P = tris @ basis.T                                   # (N,3,3): u, v, depth
    normals = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    keep = normals[:, 2] > 1e-9                          # back-face culling
    P, fid, col, normals = P[keep], fids[keep], cols[keep], normals[keep]
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    umin, vmin = P[..., 0].min() - pad, P[..., 1].min() - pad
    umax, vmax = P[..., 0].max() + pad, P[..., 1].max() + pad
    W = int(np.ceil((umax - umin) * s / ss)) * ss
    H = int(np.ceil((vmax - vmin) * s / ss)) * ss
    umax, vmin = umin + W / s, vmax - H / s
    X = (P[..., 0] - umin) * s
    Y = (vmax - P[..., 1]) * s
    Z = P[..., 2].astype(np.float32)
    zbuf = np.full((H, W), -np.inf, dtype=np.float32)
    idbuf = np.full((H, W), -1, dtype=np.int32)
    tribuf = np.full((H, W), -1, dtype=np.int32)
    x0 = np.clip(np.floor(X.min(1)).astype(int), 0, W - 1); x1 = np.clip(np.ceil(X.max(1)).astype(int), 0, W - 1)
    y0 = np.clip(np.floor(Y.min(1)).astype(int), 0, H - 1); y1 = np.clip(np.ceil(Y.max(1)).astype(int), 0, H - 1)
    den = (Y[:, 1] - Y[:, 2]) * (X[:, 0] - X[:, 2]) + (X[:, 2] - X[:, 1]) * (Y[:, 0] - Y[:, 2])
    for t in np.nonzero(np.abs(den) > 1e-9)[0]:
        xs = np.arange(x0[t], x1[t] + 1) + 0.5
        ys = (np.arange(y0[t], y1[t] + 1) + 0.5)[:, None]
        w0 = ((Y[t, 1] - Y[t, 2]) * (xs - X[t, 2]) + (X[t, 2] - X[t, 1]) * (ys - Y[t, 2])) / den[t]
        w1 = ((Y[t, 2] - Y[t, 0]) * (xs - X[t, 2]) + (X[t, 0] - X[t, 2]) * (ys - Y[t, 2])) / den[t]
        w2 = 1.0 - w0 - w1
        z = w0 * Z[t, 0] + w1 * Z[t, 1] + w2 * Z[t, 2]
        sub = (slice(y0[t], y1[t] + 1), slice(x0[t], x1[t] + 1))
        upd = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4) & (z > zbuf[sub])
        if upd.any():
            zbuf[sub][upd] = z[upd]
            idbuf[sub][upd] = fid[t]
            tribuf[sub][upd] = t
    # edges: boundaries between faces, and depth steps (silhouettes)
    zf = np.where(np.isfinite(zbuf), zbuf, -1e6)
    edge = np.zeros((H, W), dtype=bool)
    dh = (idbuf[:, 1:] != idbuf[:, :-1]) | (np.abs(zf[:, 1:] - zf[:, :-1]) > 2.5)
    dv = (idbuf[1:, :] != idbuf[:-1, :]) | (np.abs(zf[1:, :] - zf[:-1, :]) > 2.5)
    edge[:, 1:] |= dh; edge[:, :-1] |= dh
    edge[1:, :] |= dv; edge[:-1, :] |= dv
    r = max(0, int(round((line_px * ss - 2) / 2)))
    for _ in range(r):
        e2 = edge.copy()
        e2[1:, :] |= edge[:-1, :]; e2[:-1, :] |= edge[1:, :]
        e2[:, 1:] |= edge[:, :-1]; e2[:, :-1] |= edge[:, 1:]
        edge = e2
    if shaded:
        light = np.array([-0.35, 0.45, 0.82]); light /= np.linalg.norm(light)
        inten = 0.50 + 0.55 * np.clip(normals @ light, 0, 1)
        tri_rgb = np.clip(col * inten[:, None], 0, 1)
        img = np.empty((H, W, 3), dtype=np.float32)
        img[:] = background
        hit = tribuf >= 0
        img[hit] = tri_rgb[tribuf[hit]]
        img[edge] *= 0.22
    else:
        img = np.ones((H, W, 3), dtype=np.float32)
        img[edge] = 0.0
    img = img.reshape(H // ss, ss, W // ss, ss, 3).mean(axis=(1, 3))
    return img, (umin, umax, vmin, vmax)
