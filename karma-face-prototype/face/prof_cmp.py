import numpy as np
import trimesh
import json


def prof(path):
    s = trimesh.load(path)
    g = s.geometry
    H = g['Head'] if 'Head' in g else list(g.values())[0]
    V = np.asarray(H.vertices) * 1000.0
    up, dep = V[:, 1], V[:, 2]
    us = np.arange(np.ceil(up.min()) + 1, np.floor(up.max()) - 1, 0.5)
    vals = []
    for u in us:
        m = (np.abs(up - u) < 0.75) & (np.abs(V[:, 0]) < 45)
        vals.append(dep[m].max() if m.sum() >= 3 else np.nan)
    return us, np.array(vals)


u6, d6 = prof('/tmp/work/repo/karma-face-prototype/head.gltf')
uk, dk = prof('/tmp/karma/out/karma_head_eye_v10.glb')
grid = np.arange(10, 236, 0.5)
a = np.interp(grid, u6, d6)
b = np.interp(grid, uk, dk)
Hh = 235.0
names = [('forehead', 0.68), ('nose top', 0.55), ('bridge dip', 0.50),
         ('nose tip', 0.40), ('subnasale', 0.33), ('lip', 0.26), ('chin', 0.10)]
print('point        up_mm      v6     v10k    delta')
for n, f in names:
    u = 5.0 + f * Hh
    i = int(np.argmin(np.abs(grid - u)))
    print('%-11s %7.1f %8.1f %8.1f %+8.1f' % (n, grid[i], a[i], b[i], b[i] - a[i]))
i = int(np.nanargmax(np.abs(b - a)))
print('worst |delta| %.1f mm at up %.1f' % (abs(b[i] - a[i]), grid[i]))
np.savez('/tmp/prof_cmp.npz', grid=grid, v6=a, v10k=b)
json.dump({'grid': grid.tolist(), 'v6': a.tolist(), 'v10k': b.tolist()}, open('/tmp/prof_cmp.json', 'w'))
