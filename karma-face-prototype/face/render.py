# Render the experimental head with the same camera + light as the v6 matplotlib renders.
# front      : elev 0,  azim 90   (ortho, eye level)
# three-quarter: elev 12, azim 45 (ortho)
import bpy, sys, os, math, json
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opts = {}
for i in range(0, len(argv), 2):
    opts[argv[i].lstrip('-')] = argv[i + 1]
view = opts.get('view', 'front')
scale = float(opts.get('scale', 0.40))
cx = float(opts.get('cx', 0.0))
cz = float(opts.get('cz', 0.12))
out = opts.get('out', f'/tmp/karma/out/render_{view}.png')
samples = int(opts.get('samples', 64))
pasp = float(opts.get('pasp', 1.0))
hide_neck = int(opts.get('hide_neck', 1))
res = int(opts.get('res', 840))
blend = opts.get('blend', '/tmp/karma/out/karma_head_eye_v7.blend')

bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
hide = opts.get('hide','')
if hide:
    for pfx in hide.split(','):
        for ob in bpy.data.objects:
            if ob.name.startswith(pfx):
                ob.hide_render = True
smile = float(opts.get('smile', -1.0))
if smile >= 0.0:
    for ob in bpy.data.objects:
        if ob.type == 'MESH' and ob.data.shape_keys:
            for kb in ob.data.shape_keys.key_blocks:
                if kb.name != 'Basis':
                    kb.value = smile
            ob.data.shape_keys.use_relative = True
            ob.data.update_tag()
            ob.update_tag()
            print('  shape key', ob.name, [k.name for k in ob.data.shape_keys.key_blocks], 'set to', smile)
    bpy.context.view_layer.update()
if hide_neck and 'Neck' in bpy.data.objects:
    bpy.data.objects['Neck'].hide_render = True

# ---- camera: matplotlib ortho view (elev, azim) mapped to head coords
views = {'front': (0.0, 90.0), 'tq': (12.0, 45.0), 'closeup': (0.0, 90.0), 'noseside': (0.0, 28.0), 'noseup': (-16.0, 90.0), 'noseup34': (-12.0, 40.0)}
el, az = views[view]
el_r, az_r = math.radians(el), math.radians(az)
m = Vector((math.cos(el_r) * math.cos(az_r), math.cos(el_r) * math.sin(az_r), math.sin(el_r)))
d = Vector((m.x, -m.y, m.z)).normalized()      # matplotlib(x, depth, height) -> blender(x, -y, z)
T = Vector((cx, -0.02, cz))
cam_data = bpy.data.cameras.new('Cam')
cam_data.type = 'ORTHO'
cam_data.ortho_scale = scale
cam = bpy.data.objects.new('Cam', cam_data)
sc.collection.objects.link(cam)
cam.location = T + d * 0.6
cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
sc.camera = cam

# ---- light: same direction as build_head_v6 LIGHT = (0.4, 0.75, 0.6) in (x, head-Z, head-Y)
L = Vector((0.4, 0.75, 0.6)).normalized()
Lb = Vector((L.x, -L.y, L.z))
sun_data = bpy.data.lights.new('Sun', 'SUN')
sun_data.energy = 0.38 * math.pi          # diffuse term 0.38 in the matplotlib shading
sun_data.angle = math.radians(3.0)
sun_data.use_shadow = False              # matplotlib shading casts no shadows
sun = bpy.data.objects.new('Sun', sun_data)
sc.collection.objects.link(sun)
sun.rotation_euler = Lb.to_track_quat('Z', 'Y').to_euler()

# ---- world ambient: 0.62 in the matplotlib shading formula
world = bpy.data.worlds.new('W')
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.62, 0.62, 0.62, 1.0)
bg.inputs['Strength'].default_value = 1.0

# ---- render settings
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = samples
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.render.film_transparent = True
sc.render.resolution_x = res
sc.render.resolution_y = res
sc.render.resolution_percentage = 100
sc.render.pixel_aspect_x = 1.0
sc.render.pixel_aspect_y = pasp
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.render.filepath = out
sc.view_settings.view_transform = 'Standard'   # no Filmic/AgX tone curve
bpy.ops.render.render(write_still=True)
print('[render]', out)
