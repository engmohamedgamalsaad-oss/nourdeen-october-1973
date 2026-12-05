import sys, json
import numpy as np
import trimesh


def islands(mesh):
    f = np.asarray(mesh.faces)
    n = len(np.asarray(mesh.vertices))
    parent = np.arange(n)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for tri in f:
        a, b, c = int(tri[0]), int(tri[1]), int(tri[2])
        ra, rb, rc = find(a), find(b), find(c)
        if rb != ra:
            parent[rb] = ra
        rc = find(c)
        ra = find(a)
        if rc != ra:
            parent[rc] = ra
    roots = {}
    for i in range(n):
        r = find(i)
        roots.setdefault(r, []).append(i)
    return [np.array(v) for v in roots.values()]


path = sys.argv[1]
s = trimesh.load(path)
out = {'file': path, 'parts': {}, 'islands_total': 0}
allmin = np.array([1e9, 1e9, 1e9])
allmax = np.array([-1e9, -1e9, -1e9])
for name, g in sorted(s.geometry.items()):
    v = np.asarray(g.vertices)
    if not len(v):
        continue
    allmin = np.minimum(allmin, v.min(0))
    allmax = np.maximum(allmax, v.max(0))
    g2 = g.copy()
    g2.merge_vertices()
    comps = islands(g2)
    rec = {'tris': int(len(g.faces)), 'islands': len(comps)}
    if len(comps) > 1:
        rec['island_bounds_mm'] = []
        for idx in comps:
            vv = v[idx] * 1000
            rec['island_bounds_mm'].append([round(float(x), 2) for x in vv.min(0)] +
                                           [round(float(x), 2) for x in vv.max(0)])
    out['parts'][name] = rec
    out['islands_total'] += len(comps)
out['bbox_mm'] = {'min': [round(float(x), 2) for x in allmin * 1000],
                  'max': [round(float(x), 2) for x in allmax * 1000]}
out['bbox_size_mm'] = [round(float(a - b), 2) for a, b in zip(allmax, allmin)]
out['tris_total'] = int(sum(len(g.faces) for g in s.geometry.values()))
print(json.dumps(out, indent=1))
