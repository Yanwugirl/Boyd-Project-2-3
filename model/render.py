"""Simple painter's-algorithm renderer for previews (no Blender here)."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '.')
import whisper_geom as g


def mailbox_assembly(flag_up=True, ox=150.0, oy=-25.0):
    P = g.mailbox_plates()
    T = g.T
    def place(name, f):
        v, t, _ = P[name]
        return [f(*p) for p in v], t
    parts = [
        place('E_base', lambda u, v, w: (u, v, w)),
        place('A_front', lambda u, v, w: (u, w, v + T)),
        place('B_back', lambda u, v, w: (u, g.MB_D - T + w, v + T)),
        place('C_left', lambda u, v, w: (w, T + u, v + T)),
        place('D_right_servo', lambda u, v, w: (g.MB_W - T + w, T + u, v + T)),
        place('F_lid', lambda u, v, w: (u, v, g.MB_H + T - w)),
    ]
    if flag_up:
        parts.append(place('G_flag', lambda u, v, w: (g.MB_W + 1 + w, 14 + v, 70 + u)))
    else:
        parts.append(place('G_flag', lambda u, v, w: (g.MB_W + 1 + w, 14 - 40 + u, 70 + v)))
    out = []
    for v, t in parts:
        out.append(([(x + ox, y + oy, z) for x, y, z in v], t))
    return out


def board(x0, x1, y0, y1, th=5.0):
    v, t, _ = g.box_relief(x1 - x0, th, y1 - y0, 'BOARD')
    # box_relief makes (u, v, w) = (width, height, depth); lay it flat
    return [(x0 + u, y0 + v_, -th + w) for (u, v_, w) in v], t


def render(items, path, size=(1600, 1100), eye=(330, -430, 240), target=(115, 0, 85),
           fov=34, bg=(12, 14, 24), ss=2, glow=True):
    W, H = size[0] * ss, size[1] * ss
    eye, target = np.array(eye, float), np.array(target, float)
    fwd = target - eye; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 0, 1]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    f = (H / 2) / math.tan(math.radians(fov) / 2)
    light = -fwd * 0.6 + np.array([0.2, -0.3, 0.75]); light /= np.linalg.norm(light)
    polys = []
    for verts, tris, colors, emiss in items:
        V = np.array(verts, float)
        for k, (a, b, c) in enumerate(tris):
            P = V[[a, b, c]]
            n = np.cross(P[1] - P[0], P[2] - P[0]); ln = np.linalg.norm(n)
            if ln < 1e-9:
                continue
            n /= ln
            cam = P - eye
            z = cam @ fwd
            if (z <= 1).any():
                continue
            sx = W / 2 + f * (cam @ right) / z
            sy = H / 2 - f * (cam @ up) / z
            col = np.array(colors[k], float)
            e = emiss[k]
            if e:
                shade = col
            else:
                lam = abs(n @ light)
                shade = col * (0.35 + 0.65 * lam)
            polys.append((z.mean(), list(zip(sx, sy)), tuple(int(min(255, x)) for x in shade), e, z))
    zbuf = np.full((H, W), np.inf)
    rgb = np.zeros((H, W, 3)); rgb[:] = bg
    emis = np.zeros((H, W, 3))
    for zm, pts, col, e, zs in polys:
        (x0, y0), (x1, y1), (x2, y2) = pts
        minx, maxx = int(max(0, math.floor(min(x0, x1, x2)))), int(min(W - 1, math.ceil(max(x0, x1, x2))))
        miny, maxy = int(max(0, math.floor(min(y0, y1, y2)))), int(min(H - 1, math.ceil(max(y0, y1, y2))))
        if minx > maxx or miny > maxy:
            continue
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-9:
            continue
        X, Y = np.meshgrid(np.arange(minx, maxx + 1) + 0.5, np.arange(miny, maxy + 1) + 0.5)
        a = ((y1 - y2) * (X - x2) + (x2 - x1) * (Y - y2)) / den
        b = ((y2 - y0) * (X - x2) + (x0 - x2) * (Y - y2)) / den
        c = 1 - a - b
        m = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6)
        if not m.any():
            continue
        iz = a / zs[0] + b / zs[1] + c / zs[2]
        z = 1 / np.maximum(iz, 1e-9)
        sub = zbuf[miny:maxy + 1, minx:maxx + 1]
        w = m & (z < sub - 1e-4)
        sub[w] = z[w]
        rgb[miny:maxy + 1, minx:maxx + 1][w] = col
        emis[miny:maxy + 1, minx:maxx + 1][w] = col if e else (0, 0, 0)
    img = Image.fromarray(np.clip(rgb, 0, 255).astype('uint8'))
    if glow:
        gl = Image.fromarray(np.clip(emis, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(18 * ss))
        arr = np.array(img, float) + np.array(gl, float) * 0.9
        img = Image.fromarray(np.clip(arr, 0, 255).astype('uint8'))
    img = img.resize(size, Image.LANCZOS)
    img.save(path)
    return path


def building_items(cell_color, cell_emissive):
    items = []
    for name, (v, t, l) in g.building_parts().items():
        cols = [cell_color(x) for x in l]
        em = [cell_emissive(x) for x in l]
        items.append((v, t, cols, em))
    return items


def plain(verts_tris, color, emissive=False):
    return [(v, t, [color] * len(t), [emissive] * len(t)) for v, t in verts_tris]


WARM = [(255, 196, 110), (255, 170, 90), (255, 214, 150), (250, 150, 80)]
COOL = [(140, 200, 255), (170, 150, 255), (120, 230, 220)]

if __name__ == '__main__':
    import random
    out = 'out/img/'
    import os; os.makedirs(out, exist_ok=True)
    brd = plain([board(-60, 260, -90, 90)], (215, 215, 210))

    # 1. clay render (daylight, white print)
    white = lambda c: (236, 236, 230)
    items = building_items(white, lambda c: False) + plain(mailbox_assembly(True), (236, 236, 230)) \
        + plain([board(-60, 260, -90, 90)], (190, 190, 185))
    render(items, out + 'clay.png', bg=(228, 226, 220), glow=False)

    # 2. night: some secrets already kept
    random.seed(7)
    lit = {'W2': WARM[0], 'W7': COOL[0], 'W9': WARM[2], 'W12': WARM[1], 'W15': COOL[1],
           'S1': WARM[3], 'SIGN': (255, 90, 150)}
    def col(c):
        if c in lit: return lit[c]
        if c.startswith('W') or c in ('S1', 'S2', 'DOOR'): return (22, 26, 44)
        if c == 'BAND': return (60, 70, 120)
        return (40, 46, 78)
    items = building_items(col, lambda c: c in lit) + \
        plain(mailbox_assembly(True), (200, 70, 60)) + plain([board(-60, 260, -90, 90)], (30, 32, 48))
    render(items, out + 'night.png')

    # 3. dark (someone shouted): all windows off, flag down
    def col2(c):
        if c.startswith('W') or c in ('S1', 'S2', 'DOOR', 'SIGN'): return (14, 16, 28)
        return (28, 32, 56)
    items = building_items(col2, lambda c: False) + \
        plain(mailbox_assembly(False), (130, 50, 45)) + plain([board(-60, 260, -90, 90)], (22, 24, 36))
    render(items, out + 'shout.png', glow=False)

    # 4. full building: many secrets after a night
    lit2 = {f'W{k}': random.choice(WARM + COOL) for k in random.sample(range(1, 17), 13)}
    lit2.update({'S1': WARM[0], 'S2': COOL[2], 'SIGN': (255, 90, 150), 'DOOR': WARM[2]})
    def col3(c):
        if c in lit2: return lit2[c]
        if c.startswith('W'): return (22, 26, 44)
        return (46, 52, 90)
    items = building_items(col3, lambda c: c in lit2) + \
        plain(mailbox_assembly(True), (200, 70, 60)) + plain([board(-60, 260, -90, 90)], (30, 32, 48))
    render(items, out + 'full.png')
    print('done')
