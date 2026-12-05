import bpy, bmesh, os
bpy.ops.wm.open_mainfile(filepath="/tmp/kw/karma_hair_v17m.blend")
before={}
for o in bpy.data.objects:
    if o.type=='MESH':
        o.data.calc_loop_triangles(); before[o.name]=len(o.data.loop_triangles)
for o in bpy.data.objects:
    if o.type!='MESH': continue
    bm=bmesh.new(); bm.from_mesh(o.data)
    n0=len(bm.verts)
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-4)
    bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth=True
    o.data.update()
    print("MERGE %-16s verts %5d -> %5d" % (o.name,n0,len(o.data.vertices)))
HAIR=[o for o in bpy.data.objects if o.name.startswith("KarmaHair")]
def export(path,sel):
    for o in bpy.data.objects:
        if o.type=='MESH': o.select_set(o in sel)
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True)
    print("EXPORTED",path,os.path.getsize(path),"bytes")
export("/downloads/karma_hair_v17m_indexed.glb",HAIR)
export("/downloads/karma_v17m_combined.glb",[o for o in bpy.data.objects if o.type=='MESH'])
def verify(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    tv=tt=0
    for o in bpy.data.objects:
        if o.type=='MESH':
            o.data.calc_loop_triangles(); tv+=len(o.data.vertices); tt+=len(o.data.loop_triangles)
    print("VERIFY %s verts %d tris %d ratio %.2f size %d" % (os.path.basename(path),tv,tt,tv/max(tt,1),os.path.getsize(path)))
verify("/downloads/karma_hair_v17m_indexed.glb")
verify("/downloads/karma_v17m_combined.glb")
