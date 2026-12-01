"""Whisper Building geometry (pure Python, no dependencies).

All sizes in millimetres. The same code is pasted into the Blender script,
so the Blender model, the printable STL files and the TouchDesigner UV cells
all come from one source.

relief(): a watertight block made from a grid of cells. Every cell has a
depth d (0 = empty). The back of every filled cell is at w = 0 and its front
at w = d. This builds the building facade (recessed windows) and flat
plates with rectangular holes (the mailbox kit).
"""

# ---------------------------------------------------------------- relief mesh

def relief(xs, ys, D, labels=None, side_label="side", top_label=None,
           back_label="back"):
    """xs, ys: sorted cell edges. D[i][j]: depth of cell (i = column, j = row).
    labels[i][j]: name of the cell's front face. Returns (verts, tris, tri_labels)
    with verts as (u, v, w) and outward-facing triangles."""
    nx, ny = len(xs) - 1, len(ys) - 1

    def d(i, j):
        if 0 <= i < nx and 0 <= j < ny:
            return D[i][j]
        return 0.0

    def lab(i, j):
        if labels is None:
            return "front"
        return labels[i][j]

    verts, index = [], {}

    def vid(u, v, w):
        key = (round(u, 4), round(v, 4), round(w, 4))
        if key not in index:
            index[key] = len(verts)
            verts.append((u, v, w))
        return index[key]

    tris, tlabels = [], []

    def add(a, b, c, normal, label):
        pa, pb, pc = verts[a], verts[b], verts[c]
        e1 = [pb[k] - pa[k] for k in range(3)]
        e2 = [pc[k] - pa[k] for k in range(3)]
        n = (e1[1] * e2[2] - e1[2] * e2[1],
             e1[2] * e2[0] - e1[0] * e2[2],
             e1[0] * e2[1] - e1[1] * e2[0])
        area2 = sum(x * x for x in n)
        if area2 < 1e-12:
            return
        if sum(n[k] * normal[k] for k in range(3)) < 0:
            b, c = c, b
        tris.append((a, b, c))
        tlabels.append(label)

    def corner_levels(i, j):  # corner at (xs[i], ys[j])
        return sorted({0.0, d(i - 1, j - 1), d(i, j - 1), d(i - 1, j), d(i, j)})

    # front and back faces
    for i in range(nx):
        for j in range(ny):
            dd = D[i][j]
            if dd <= 0:
                continue
            x0, x1, y0, y1 = xs[i], xs[i + 1], ys[j], ys[j + 1]
            a, b, c, e = (vid(x0, y0, dd), vid(x1, y0, dd),
                          vid(x1, y1, dd), vid(x0, y1, dd))
            add(a, b, c, (0, 0, 1), lab(i, j))
            add(a, c, e, (0, 0, 1), lab(i, j))
            a, b, c, e = (vid(x0, y0, 0), vid(x1, y0, 0),
                          vid(x1, y1, 0), vid(x0, y1, 0))
            add(a, b, c, (0, 0, -1), back_label)
            add(a, c, e, (0, 0, -1), back_label)

    def wall(P, Q, lvP, lvQ, lo, hi, normal, label, make):
        # P, Q: (u, v) endpoints of the edge. Split the vertical span at the
        # levels found at each end so no T-junctions are left.
        sp = [lo] + [z for z in lvP if lo < z < hi] + [hi]
        sq = [lo] + [z for z in lvQ if lo < z < hi] + [hi]
        A = [make(P[0], P[1], z) for z in sp]
        B = [make(Q[0], Q[1], z) for z in sq]
        ia = ib = 0
        while ia < len(A) - 1 or ib < len(B) - 1:
            if ib == len(B) - 1 or (ia < len(A) - 1 and sp[ia + 1] <= sq[ib + 1]):
                add(A[ia], B[ib], A[ia + 1], normal, label)
                ia += 1
            else:
                add(A[ia], B[ib], B[ib + 1], normal, label)
                ib += 1

    # walls on vertical grid lines (normal along u)
    for i in range(nx + 1):
        for j in range(ny):
            dl, dr = d(i - 1, j), d(i, j)
            if abs(dl - dr) < 1e-9:
                continue
            lo, hi = min(dl, dr), max(dl, dr)
            normal = (1, 0, 0) if dl > dr else (-1, 0, 0)
            hi_cell = (i - 1, j) if dl > dr else (i, j)
            if lo > 0:
                label = frame_of(labels, hi_cell, lab)
            else:
                label = side_label
            wall((xs[i], ys[j]), (xs[i], ys[j + 1]), corner_levels(i, j),
                 corner_levels(i, j + 1), lo, hi, normal, label, vid)

    # walls on horizontal grid lines (normal along v)
    for j in range(ny + 1):
        for i in range(nx):
            db, dt = d(i, j - 1), d(i, j)
            if abs(db - dt) < 1e-9:
                continue
            lo, hi = min(db, dt), max(db, dt)
            normal = (0, 1, 0) if db > dt else (0, -1, 0)
            hi_cell = (i, j - 1) if db > dt else (i, j)
            if lo > 0:
                label = frame_of(labels, hi_cell, lab)
            elif j == ny and top_label:
                label = top_label
            else:
                label = side_label
            wall((xs[i], ys[j]), (xs[i + 1], ys[j]), corner_levels(i, j),
                 corner_levels(i + 1, j), lo, hi, normal, label, vid)

    return verts, tris, tlabels


def frame_of(labels, cell, lab):
    """Walls inside a recess take the label of the higher (surrounding) cell."""
    return lab(*cell)

# --------------------------------------------------------------- the building

W, DEPTH, H = 120.0, 40.0, 180.0      # building body (mm)
RECESS, DOOR_RECESS, BAND = 3.0, 5.0, 2.0
SPLIT = 104.0                         # print in two halves, joined here
COLS = 4

def building_layout():
    """Returns rectangles (name, x0, x1, y0, y1, depth) drawn over the facade."""
    rects = []
    win_w = 18.0
    gap = (W - COLS * win_w) / (COLS + 1)            # 9.6
    for floor in range(4):                           # 4 upper floors
        base = 40.0 + 32.0 * floor
        for c in range(COLS):
            x0 = gap + c * (win_w + gap)
            rects.append((f"W{floor * COLS + c + 1}", x0, x0 + win_w,
                          base + 6.0, base + 26.0, DEPTH - RECESS))
    rects.append(("S1", 10.0, 34.0, 10.0, 30.0, DEPTH - RECESS))   # shop windows
    rects.append(("S2", 86.0, 110.0, 10.0, 30.0, DEPTH - RECESS))
    rects.append(("DOOR", 48.0, 72.0, 0.0, 30.0, DEPTH - DOOR_RECESS))
    rects.append(("SIGN", 8.0, 112.0, 33.0, 38.0, DEPTH + BAND))    # shop sign
    rects.append(("BAND", 0.0, W, 166.0, 170.0, DEPTH + BAND))      # roof line
    return rects


def facade_grid(y_lo=0.0, y_hi=H):
    rects = building_layout()
    xs = sorted({0.0, W} | {r[1] for r in rects} | {r[2] for r in rects})
    ys = {y_lo, y_hi}
    for r in rects:
        for y in (r[3], r[4]):
            if y_lo < y < y_hi:
                ys.add(y)
    ys = sorted(ys)
    nx, ny = len(xs) - 1, len(ys) - 1
    D = [[DEPTH] * ny for _ in range(nx)]
    L = [["FRAME"] * ny for _ in range(nx)]
    for i in range(nx):
        cx = (xs[i] + xs[i + 1]) / 2
        for j in range(ny):
            cy = (ys[j] + ys[j + 1]) / 2
            for name, x0, x1, y0, y1, dep in rects:
                if x0 < cx < x1 and y0 < cy < y1:
                    D[i][j] = dep
                    L[i][j] = name
    return xs, ys, D, L


def to_world(verts, x_off=0.0, z_off=0.0):
    # (u, v, w) -> (x, y, z): u = width, v = height, w = depth.
    # Front of the building faces -y (towards the projector / Blender front view).
    return [(u + x_off, DEPTH / 2 - w, v + z_off) for (u, v, w) in verts]


def box_relief(w, d, h, label):
    xs, ys = [0.0, w], [0.0, h]
    return relief(xs, ys, [[d]], [[label]], side_label=label, top_label=label,
                  back_label=label)


def cylinder(cx, cy, z0, r, h, n=32):
    import math
    verts, tris = [], []
    for k in range(n):
        a = 2 * math.pi * k / n
        verts.append((cx + r * math.cos(a), cy + r * math.sin(a), z0))
        verts.append((cx + r * math.cos(a), cy + r * math.sin(a), z0 + h))
    c0, c1 = len(verts), len(verts) + 1
    verts += [(cx, cy, z0), (cx, cy, z0 + h)]
    for k in range(n):
        a0, a1 = 2 * k, 2 * k + 1
        b0, b1 = 2 * ((k + 1) % n), 2 * ((k + 1) % n) + 1
        tris += [(a0, b0, b1), (a0, b1, a1), (c0, b0, a0), (c1, a1, b1)]
    return verts, tris


def building_parts():
    """Returns dict name -> (world verts, tris, labels)."""
    parts = {}
    for name, lo, hi in (("building_lower", 0.0, SPLIT), ("building_upper", SPLIT, H)):
        xs, ys, D, L = facade_grid(lo, hi)
        top = "ROOF" if hi == H else "SIDE"
        v, t, l = relief(xs, ys, D, L, side_label="SIDE", top_label=top,
                         back_label="SIDE")
        parts[name] = (to_world(v), t, l)
    # roof pieces (printed separately, glued on)
    v, t, l = box_relief(30.0, 22.0, 18.0, "ROOF")       # stair hut
    parts["roof_hut"] = ([(u + 12.0, 20.0 - w, v_ + H) for (u, v_, w) in v], t, l)
    v, t = cylinder(88.0, 6.0, H, 12.0, 22.0)            # water tank
    parts["roof_tank"] = (v, t, ["ROOF"] * len(t))
    return parts

# TouchDesigner light cells: one pixel of a 1-row texture per name.
CELLS = ([f"W{k}" for k in range(1, 17)] + ["S1", "S2", "DOOR", "SIGN",
         "FRAME", "BAND", "SIDE", "ROOF"])

# --------------------------------------------------------------- mailbox kit

T = 3.0                                   # wall thickness
MB_W, MB_D, MB_H = 60.0, 50.0, 100.0      # outside size of the mailbox

def plate(w, h, holes=(), t=T, raised=()):
    """Flat plate w x h with rectangular holes (x0, x1, y0, y1) and raised
    areas (x0, x1, y0, y1, extra thickness)."""
    xs, ys = {0.0, w}, {0.0, h}
    for r in list(holes) + list(raised):
        xs |= {r[0], r[1]}
        ys |= {r[2], r[3]}
    xs, ys = sorted(xs), sorted(ys)
    D = [[t] * (len(ys) - 1) for _ in range(len(xs) - 1)]
    for i in range(len(xs) - 1):
        cx = (xs[i] + xs[i + 1]) / 2
        for j in range(len(ys) - 1):
            cy = (ys[j] + ys[j + 1]) / 2
            for r in raised:
                if r[0] < cx < r[1] and r[2] < cy < r[3]:
                    D[i][j] = t + r[4]
            for r in holes:
                if r[0] < cx < r[1] and r[2] < cy < r[3]:
                    D[i][j] = 0.0
    return relief(xs, ys, D)


def l_shape(arm_l, arm_w, flag_w, flag_h, t=3.0):
    xs = [0.0, arm_l - flag_w, arm_l]
    ys = [0.0, arm_w, flag_h]
    D = [[t, 0.0], [t, t]]
    return relief(xs, ys, D)


def mailbox_plates():
    """name -> (verts (u, v, w) lying flat, tris, size label). Letters A-G are
    printed on the assembly drawing."""
    inner_w, inner_d = MB_W - 2 * T, MB_D - 2 * T          # 54 x 44
    wall_h = MB_H - T                                      # 97 (stands on base)
    side_w = MB_D - 2 * T                                  # 44 (between front/back)
    lip = 0.4
    return {
        "A_front": plate(MB_W, wall_h, holes=[(10.0, 50.0, 62.0, 70.0)]),
        "B_back": plate(MB_W, wall_h, holes=[(23.0, 37.0, 6.0, 16.0)]),
        "C_left": plate(side_w, wall_h),
        "D_right_servo": plate(side_w, wall_h, holes=[(10.4, 33.6, 66.0, 78.6)]),
        "E_base": plate(MB_W, MB_D),
        "F_lid": plate(MB_W, MB_D, raised=[(T + lip, MB_W - T - lip,
                                            T + lip, MB_D - T - lip, 5.0)]),
        "G_flag": l_shape(60.0, 8.0, 26.0, 22.0),
    }

# --------------------------------------------------------------- file output

def write_stl(path, parts):
    import struct
    tris_all = []
    for verts, tris in parts:
        for a, b, c in tris:
            tris_all.append((verts[a], verts[b], verts[c]))
    with open(path, "wb") as f:
        f.write(b"Whisper Building".ljust(80, b" "))
        f.write(struct.pack("<I", len(tris_all)))
        for p, q, r in tris_all:
            e1 = [q[k] - p[k] for k in range(3)]
            e2 = [r[k] - p[k] for k in range(3)]
            n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2],
                 e1[0] * e2[1] - e1[1] * e2[0]]
            ln = sum(x * x for x in n) ** 0.5 or 1.0
            f.write(struct.pack("<12fH", *[x / ln for x in n], *p, *q, *r, 0))


def check_watertight(tris):
    """Every edge must be used exactly twice, once in each direction."""
    from collections import Counter
    c = Counter()
    for a, b, cc in tris:
        for e in ((a, b), (b, cc), (cc, a)):
            c[e] += 1
    bad = [e for e, k in c.items() if k != 1 or c.get((e[1], e[0]), 0) != 1]
    return len(bad)


# ======================================================================
# Blender part: run this file in Blender (Scripting tab -> Open -> Run Script)
# ======================================================================
import bpy

def make_object(name, verts_mm, tris, labels):
    # Blender works in metres: 120 mm -> 0.12 m. Centre the building on x.
    verts = [((x - W / 2) / 1000.0, y / 1000.0, z / 1000.0) for (x, y, z) in verts_mm]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], [tuple(t) for t in tris])
    mesh.update()
    uv = mesh.uv_layers.new(name="cells")
    n = len(CELLS)
    for poly, lab in zip(mesh.polygons, labels):
        u = (CELLS.index(lab) + 0.5) / n
        for li in poly.loop_indices:
            uv.data[li].uv = (u, 0.5)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj

for old in [o for o in bpy.data.objects if o.name.startswith(("building_", "roof_"))]:
    bpy.data.objects.remove(old, do_unlink=True)

for name, (v, t, l) in building_parts().items():
    make_object(name, v, t, l)

print("Whisper Building: 4 objects created ->", list(building_parts().keys()))
print("Export: select all 4, File > Export > Wavefront (.obj), Selected Only,"
      " Forward -Z, Up Y, UV Coordinates on, name whisper_building.obj")
