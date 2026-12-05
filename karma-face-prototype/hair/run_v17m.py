import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/tmp/kw/head_v10m.glb")
src=open("/tmp/kw/hair_v17.py").read()
g={"__name__":"__main__","__file__":"/tmp/kw/hair_v17.py"}
try:
    exec(compile(src,"hair_v17.py","exec"),g)
except Exception as e:
    import traceback; traceback.print_exc(); print("FAILED",type(e).__name__,e)
bpy.ops.wm.save_as_mainfile(filepath="/tmp/kw/karma_hair_v17m.blend")
print("SAVED_BLEND")
