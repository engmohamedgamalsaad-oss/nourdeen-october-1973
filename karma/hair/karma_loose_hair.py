# Blender 3.x/4.x:  blender -b HEAD.blend -P karma_loose_hair.py
import bpy, bmesh, math, random
from mathutils import Vector as V, Matrix
# ---- CONFIG: insta تدخل القيم الحقيقية ----
HEAD_OBJ="Head"; ARMATURE=None; BONE="Head"   # افتراض: اسم الكائن/العظمة (HEAD_OBJ محجوز، مش مستخدم دلوقتي)
CENTER=V((0,0,1.62)); R=0.095; L=0.22         # افتراض: مركز الجمجمة، نصف القطر، الطول (متر)
STRANDS=240; SEG=6; W=0.012; SEED=7
HEAD_TRIS=9172; TOTAL=60000; HAIR_MAX=15000
OUT="//karma_loose_hair.glb"
COLOR=(0.12,0.07,0.04,1)

def sph(e,a):
    return V((math.sin(e)*math.cos(a),math.sin(e)*math.sin(a),math.cos(e)))

random.seed(SEED); bm=bmesh.new()
rr=R+0.006; ds=L/SEG
for _ in range(STRANDS):
    a=random.uniform(0,2*math.pi); e=random.uniform(0.15,1.2)
    d=sph(e,a)
    if d.y<-0.35 and d.z<0.8: continue        # افتراض: الوش ناحية -Y، نسيبه فاضي
    ee=e; p=CENTER+d*rr; pts=[p.copy()]
    for i in range(SEG):
        if ee<math.pi/2:                       # امشي على سطح الكورة لحد خط الاستواء
            ee=min(ee+ds/rr,math.pi/2); p=CENTER+sph(ee,a)*rr
        else:                                  # بعدها انزل عمودي
            p=p+V((0,0,-ds))
        pts.append(p.copy())
    vs=[]
    for i,q in enumerate(pts):
        t=i/SEG; tg=(pts[min(i+1,SEG)]-pts[max(i-1,0)]).normalized()
        n=(q-CENTER).normalized()
        s=tg.cross(n)

        s=(s.normalized() if s.length>1e-6 else V((1,0,0)))*W*(1-0.6*t)/2
        vs+=[bm.verts.new(q+s),bm.verts.new(q-s)]
    for i in range(SEG):
        bm.faces.new((vs[2*i],vs[2*i+1],vs[2*i+3],vs[2*i+2]))
bmesh.ops.triangulate(bm,faces=bm.faces[:])
tris=len(bm.faces); print("HAIR_TRIS",tris,"TOTAL",HEAD_TRIS+tris)
assert tris<=HAIR_MAX and HEAD_TRIS+tris<=TOTAL
me=bpy.data.meshes.new("LooseHair"); bm.to_mesh(me); bm.free()
ob=bpy.data.objects.new("LooseHair",me); bpy.context.collection.objects.link(ob)
m=bpy.data.materials.new("HairMat"); m.diffuse_color=COLOR   # لون ثابت، بدون خامات وش
m.use_nodes=True
bsdf=m.node_tree.nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value=COLOR
    bsdf.inputs["Roughness"].default_value=0.6
me.materials.append(m)
if ARMATURE:
    arm=bpy.data.objects[ARMATURE]
    ob.parent=arm; ob.parent_type='BONE'; ob.parent_bone=BONE
    # التركيب على العظمة بيبقى نسبة لذيل العظمة: نعوّض عشان الشعر يفضل مكانه
    pb=arm.pose.bones[BONE]
    ob.matrix_parent_inverse=(arm.matrix_world@pb.matrix@Matrix.Translation((0,pb.bone.length,0))).inverted()
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=bpy.path.abspath(OUT),export_format='GLB',use_selection=True)
