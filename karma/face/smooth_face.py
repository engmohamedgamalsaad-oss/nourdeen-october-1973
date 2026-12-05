import bpy, sys, math
import numpy as np
argv = sys.argv[sys.argv.index("--")+1:]
src, dst = argv[0], argv[1]
iters = int(argv[2]); lam = float(argv[3])
bpy.ops.wm.open_mainfile(filepath=src)
head = bpy.data.objects["Head"]
me = head.data
n = len(me.vertices)
co = np.array([v.co[:] for v in me.vertices])

nb = [[] for _ in range(n)]
for e in me.edges:
    a, b = e.vertices
    nb[a].append(b); nb[b].append(a)
deg = np.array([max(1, len(x)) for x in nb])
maxd = max(deg)
nbidx = np.full((n, maxd), -1, dtype=int)
for i, lst in enumerate(nb):
    for j, k in enumerate(lst):
        nbidx[i, j] = k

def mask(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    mz = np.clip((z - 0.005) / 0.012, 0, 1) * np.clip((0.082 - z) / 0.014, 0, 1)
    mx = np.clip((0.072 - np.abs(x)) / 0.016, 0, 1)
    my = np.clip((-0.020 - y) / 0.020, 0, 1)
    return mz * mx * my

for it in range(iters):
    P = co.copy()
    acc = np.zeros_like(P)
    cnt = np.zeros(n)
    for j in range(maxd):
        ids = nbidx[:, j]
        ok = ids >= 0
        acc[ok] += P[ids[ok]]
        cnt[ok] += 1
    cnt[cnt == 0] = 1
    avg = acc / cnt[:, None]
    m = mask(P)
    co = co + (lam * m)[:, None] * (avg - co)

for i, v in enumerate(me.vertices):
    v.co = co[i]

for zl in (0.043, 0.045):
    m = (np.abs(co[:, 2]-zl) < 0.0015) & (co[:, 1] < -0.055)
    if m.sum() > 2:
        print("seam z %.3f width %.4f" % (zl, co[m, 0].max()-co[m, 0].min()))
print("smoothed", iters, "iters lam", lam)
bpy.ops.wm.save_as_mainfile(filepath=dst)
print("WROTE", dst)
