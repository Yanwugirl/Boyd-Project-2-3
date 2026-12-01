import sys, json
sys.path.insert(0, '.')
import whisper_geom as g

def vol(v, t):
    s = 0
    for a, b, c in t:
        p, q, r = v[a], v[b], v[c]
        s += (p[0]*(q[1]*r[2]-q[2]*r[1]) - p[1]*(q[0]*r[2]-q[2]*r[0]) + p[2]*(q[0]*r[1]-q[1]*r[0]))/6
    return s

bp = g.building_parts()
# --- print files: lower half as is, upper half moved down to sit on the bed
lv, lt, _ = bp['building_lower']
uv_, ut, _ = bp['building_upper']
uv_bed = [(x, y, z - g.SPLIT) for (x, y, z) in uv_]
hv, ht, _ = bp['roof_hut']; hv = [(x, y, z - g.H) for x, y, z in hv]
tv, tt, _ = bp['roof_tank']; tv = [(x - 40, y + 30, z - g.H) for x, y, z in tv]
g.write_stl('out/print/1_building_lower.stl', [(lv, lt)])
g.write_stl('out/print/2_building_upper.stl', [(uv_bed, ut)])
g.write_stl('out/print/3_roof_hut_and_tank.stl', [(hv, ht), (tv, tt)])
print('volumes cm3', round(vol(lv, lt)/1000,1), round(vol(uv_bed, ut)/1000,1), round(vol(hv,ht)/1000,1), round(vol(tv,tt)/1000,1))

# --- mailbox plates laid out on a 180 x 180 bed
plates = g.mailbox_plates()
layout = {'A_front': (1, 5, 5), 'B_back': (1, 70, 5), 'C_left': (1, 135, 5),
          'D_right_servo': (2, 5, 5), 'E_base': (2, 54, 5), 'F_lid': (2, 118, 5),
          'G_flag': (2, 54, 62)}
groups = {1: [], 2: []}
for name, (v, t, _) in plates.items():
    k, ox, oy = layout[name]
    vv = [(u + ox, w_ + oy, z) for (u, w_, z) in v]
    print(name, 'vol', round(vol(vv, t)/1000, 2))
    groups[k].append((vv, t))
for k, grp in groups.items():
    g.write_stl(f'out/print/{3+k}_mailbox_plates_{k}.stl', grp)
    allx = [p[0] for vv,_ in grp for p in vv]; ally=[p[1] for vv,_ in grp for p in vv]
    print('bed', k, 'extent', max(allx), max(ally))

# --- OBJ with one UV point per light cell, for Blender / TouchDesigner
N = len(g.CELLS)
uvs = {c: ((i + 0.5) / N, 0.5) for i, c in enumerate(g.CELLS)}
with open('out/model/whisper_building.obj', 'w') as f:
    f.write('# Whisper Building - units: metres, Y up (TouchDesigner)\n')
    f.write(f'# {N} light cells: ' + ' '.join(g.CELLS) + '\n')
    for i, c in enumerate(g.CELLS):
        f.write(f'vt {uvs[c][0]:.6f} 0.5\n')
    base = 0
    for name, (v, t, l) in bp.items():
        f.write(f'o {name}\n')
        for x, y, z in v:  # mm -> m, z-up -> y-up (x, z, -y)
            f.write(f'v {x/1000 - g.W/2000:.5f} {z/1000:.5f} {-y/1000:.5f}\n')
        for (a, b, c), lab in zip(t, l):
            k = g.CELLS.index(lab) + 1
            f.write(f'f {a+1+base}/{k} {b+1+base}/{k} {c+1+base}/{k}\n')
        base += len(v)
json.dump({'cells': g.CELLS}, open('out/model/cells.json', 'w'), indent=1)
print('cells', N)
