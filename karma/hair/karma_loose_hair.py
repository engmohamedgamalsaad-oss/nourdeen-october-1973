# Blender 3.x/4.x:  blender -b HEAD.blend -P karma_loose_hair.py
import bpy, bmesh, math, random
from mathutils import Vector as V
# ---- CONFIG: insta تدخل القيم الحقيقية ----
HEAD_OBJ="Head"; ARMATURE=None; BONE="Head"   # افتراض: اسم الكائن/العظمة
CENTER=V((0,0,1.62)); R=0.095; L=0.22         # افتراض: مركز الجمجمة، نصف القطر، الطول (متر)
STRANDS=240; SEG=6; W=0.012; SEED=7
HEAD_TRIS=9172; TOTAL=60000; HAIR_MAX=15000
OUT="//karma_loose_hair.glb"
random.seed(SEED); bm=bmesh.new()
for _ in range(STRANDS):
    a=random.uniform(0,2*math.pi); e=random.uniform(0.15,1.2)
    d=V((math.sin(e)*math.cos(a),math.sin(e)*math.sin(a),math.cos(e)))
    if d.y<-0.35 and d.z<0.8: continue        # افتراض: الوش ناحية -Y، نسيبه فاضي
    p=CENTER+d*(R+0.006); dh=V((d.x,d.y,0)); pts=[p.copy()]
    for i in range(SEG):
        p=p+(dh*0.2+V((0,0,-1)))*(L/SEG); pts.append(p.copy())
    vs=[]
    for i,q in enumerate(pts):
        t=i/SEG; tg=(pts[min(i+1,SEG)]-pts[max(i-1,0)]).normalized()
        s=tg.cross(d).normalized()*W*(1-0.6*t)/2
        vs+=[bm.verts.new(q+s),bm.verts.new(q-s)]
    for i in range(SEG):
        bm.faces.new((vs[2*i],vs[2*i+1],vs[2*i+3],vs[2*i+2]))
bmesh.ops.triangulate(bm,faces=bm.faces[:])
tris=len(bm.faces); print("HAIR_TRIS",tris,"TOTAL",HEAD_TRIS+tris)
assert tris<=HAIR_MAX and HEAD_TRIS+tris<=TOTAL
me=bpy.data.meshes.new("LooseHair"); bm.to_mesh(me); bm.free()
ob=bpy.data.objects.new("LooseHair",me); bpy.context.collection.objects.link(ob)
m=bpy.data.materials.new("HairMat"); m.diffuse_color=(0.12,0.07,0.04,1)  # لون ثابت، بدون خامات وش
me.materials.append(m)
if ARMATURE:
    ob.parent=bpy.data.objects[ARMATURE]; ob.parent_type='BONE'; ob.parent_bone=BONE
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=bpy.path.abspath(OUT),export_format='GLB',use_selection=True)
