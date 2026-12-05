import bpy
import json
import sys
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
src = argv[0]
out = argv[1]

bpy.ops.wm.read_factory_settings(use_empty=True)
if src.endswith('.gltf'):
    bpy.ops.import_scene.gltf(filepath=src)
else:
    bpy.ops.import_scene.gltf(filepath=src)

h = bpy.data.objects['Head']
depsgraph = bpy.context.evaluated_depsgraph_get()
rows = []
z = 0.006
while z <= 0.238:
    hit, loc, nor, idx = h.ray_cast(Vector((0.0, -0.40, z)), Vector((0, 1, 0)))
    if hit:
        rows.append([round(z * 1000, 2), round(loc.y * 1000, 2)])
    z += 0.002
print('rows', len(rows))
json.dump(rows, open(out, 'w'))
for r in rows[::10]:
    print('z %6.1f  front_y %8.2f' % (r[0], r[1]))
