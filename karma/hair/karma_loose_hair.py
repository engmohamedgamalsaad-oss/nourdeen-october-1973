# Blender 3.x/4.x:  blender -b HEAD.blend -P karma_loose_hair.py
# كارما: ذيلين عاليين + ضفيرة جانبية + أطراف مموّجة + مشبكين (كائنات منفصلة).
# v2 after review. NOT run in Blender (see notes).
import bpy, bmesh, math, random, os
from mathutils import Vector as V, Matrix
# ---- CONFIG: insta تدخل القيم الحقيقية ----
HEAD_OBJ="Head"; ARMATURE=None; BONE="Head"
CENTER=V((0,0,1.62)); R=0.095                 # افتراض: مركز الجمجمة ونصف القطر (متر، إحداثيات العالم)
SEED=7
SKULL_CLEAR=0.004                             # أقل مسافة لأي نقطة شعر بره الكورة (R+SKULL_CLEAR)
SCALP=180; SEG=6; W=0.012
PT_STRANDS=36; PT_SEG=12; PT_LEN=0.32; PT_OUT=0.07; PT_W=0.010; ANCH_E=0.75
WAVE_AMP=0.022; WAVE_START=0.45
BR_SEG=16; BR_LEN=0.26; BR_E=1.15; BR_Y=-0.6; BR_W=0.014; BR_AMP=0.008; BR_TURNS=3
CLIP_SIZE=(0.024,0.008,0.012); CLIP_OUT=0.012  # y = السُمك (على اتجاه الـnormal)
HEAD_TRIS=9172; TOTAL=60000; HAIR_MAX=15000
OUT="//karma_loose_hair.glb"
COLOR=(0.12,0.07,0.04,1)
CLIP_COLOR=(0.95,0.45,0.65,1)

def sph(e,a):
    return V((math.sin(e)*math.cos(a),math.sin(e)*math.sin(a),math.cos(e)))

def perp(tg,n):
    s=tg.cross(n)
    return s.normalized() if s.length>1e-6 else V((1,0,0))

def push_out(p,rmin):
    # أي نقطة جوّه الكورة تتزاح لسطحها (rmin)
    d=p-CENTER; L=d.length
    if L>=rmin: return p
    d=(d/L*rmin) if L>1e-9 else V((0,0,rmin))

    return CENTER+d

def mk_mat(name,color,rough):
    m=bpy.data.materials.new(name); m.diffuse_color=color
    m.use_nodes=True
    m.use_backface_culling=False               # صريح: الـGLB يطلع doubleSided
    b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if b:
        b.inputs["Base Color"].default_value=color
        b.inputs["Roughness"].default_value=rough
    return m

def ribbon(bm,pts,nrm,w0,w1,rmin=R+SKULL_CLEAR):
    n=len(pts)-1; vs=[]
    for i,q in enumerate(pts):
        t=i/n
        tg=pts[min(i+1,n)]-pts[max(i-1,0)]
        tg=tg.normalized() if tg.length>1e-9 else V((0,0,-1))
        nn=nrm[i] if isinstance(nrm,list) else nrm
        s=perp(tg,nn)*(w0+(w1-w0)*t)/2
        vs+=[bm.verts.new(push_out(q+s,rmin)),bm.verts.new(push_out(q-s,rmin))]
    for i in range(n):
        bm.faces.new((vs[2*i],vs[2*i+1],vs[2*i+3],vs[2*i+2]))

def clip_bm(pos,nrm,tan):
    # صندوق متوجّه: y على الـnormal، z على اتجاه الضفيرة
    y=nrm.normalized()
    z=tan-y*tan.dot(y)
    z=z.normalized() if z.length>1e-6 else V((0,0,-1))
    x=y.cross(z)
    M=Matrix((x,y,z)).transposed()
    b=bmesh.new(); bmesh.ops.create_cube(b,size=1.0)

    for v in b.verts:
        v.co=M@V((v.co.x*CLIP_SIZE[0],v.co.y*CLIP_SIZE[1],v.co.z*CLIP_SIZE[2]))+pos
    return b

def head_tris():
    o=bpy.data.objects.get(HEAD_OBJ)
    if o is not None and o.type=='MESH':
        o.data.calc_loop_triangles()
        return max(len(o.data.loop_triangles),HEAD_TRIS)   # الأكبر = أحافظ
    return HEAD_TRIS

random.seed(SEED); bm=bmesh.new()
rr=R+0.006
ANCH={1:sph(ANCH_E,0.0), -1:sph(ANCH_E,math.pi)}

# 1) غطا الفروة
for _ in range(SCALP):
    a=random.uniform(0,2*math.pi); e=random.uniform(0.15,1.3)
    d=sph(e,a)
    if d.y<-0.35 and d.z<0.8: continue
    da=ANCH[1 if d.x>=0 else -1]
    if (d-da).length<0.02: continue             # خصلة طولها صفر = مثلثات منحلّة
    pts=[]; ns=[]
    for i in range(SEG+1):
        dd=(d*(1-i/SEG)+da*(i/SEG))
        dd=dd.normalized() if dd.length>1e-6 else da
        pts.append(CENTER+dd*rr); ns.append(dd)
    ribbon(bm,pts,ns,W,W*0.4)

# 2) الذيلين
for s in (1,-1):
    A=CENTER+ANCH[s]*rr

    for _ in range(PT_STRANDS):
        phi=random.uniform(0,2*math.pi); r0=random.uniform(0.3,1.0)
        ph=random.uniform(0,2*math.pi); fq=random.uniform(1.5,2.5)
        amp=WAVE_AMP*random.uniform(0.7,1.3); ln=PT_LEN*random.uniform(0.85,1.0)
        wd=random.uniform(-0.6,0.6); wv=V((math.cos(wd),math.sin(wd),0))
        f=V((math.cos(phi),math.sin(phi),0))
        pts=[]
        for i in range(PT_SEG+1):
            t=i/PT_SEG
            sp=(0.008+0.024*t**0.7)*r0
            out=V((s*PT_OUT*math.sin(min(t/0.35,1)*math.pi/2),0,0))
            env=max(0,t-WAVE_START)/(1-WAVE_START)
            w=wv*(amp*env*math.sin(2*math.pi*fq*t+ph))
            pts.append(A+out+V((0,0,-ln*t))+f*sp+w)
        ribbon(bm,pts,f,PT_W,PT_W*0.4)

# 3) الضفيرة الجانبية
clip_pos={}
rb=rr+0.008; dsb=BR_LEN/BR_SEG
for s in (1,-1):
    a=math.atan2(BR_Y,s); ee=BR_E
    p=CENTER+sph(ee,a)*rb; c=[p.copy()]; ns=[sph(ee,a)]
    for i in range(BR_SEG):
        if ee<math.pi/2:
            ee=min(ee+dsb/rb,math.pi/2); p=CENTER+sph(ee,a)*rb
        else:
            p=p+V((0,0,-dsb))
        c.append(p.copy()); ns.append(sph(ee,a))
    for k in range(3):
        pts=[]
        for i,q in enumerate(c):
            t=i/BR_SEG

            tg=(c[min(i+1,BR_SEG)]-c[max(i-1,0)]).normalized()
            sd=perp(tg,ns[i])
            phs=2*math.pi*BR_TURNS*t+k*2*math.pi/3
            pts.append(q+sd*math.cos(phs)*BR_AMP+ns[i]*math.sin(phs)*BR_AMP*0.5)
        ribbon(bm,pts,ns,BR_W,BR_W*0.5)
    clip_pos[s]=(c[0]+ns[0]*CLIP_OUT, ns[0], c[1]-c[0])

bmesh.ops.triangulate(bm,faces=bm.faces[:])
clips={s:clip_bm(*clip_pos[s]) for s in (1,-1)}
for b in clips.values():
    bmesh.ops.triangulate(b,faces=b.faces[:])
hair_tris=len(bm.faces); clip_tris=sum(len(b.faces) for b in clips.values())
tris=hair_tris+clip_tris; head=head_tris()
print("HAIR_TRIS",hair_tris,"CLIP_TRIS",clip_tris,"HEAD",head,"TOTAL",head+tris)
assert tris<=HAIR_MAX and head+tris<=TOTAL

hair_mat=mk_mat("HairMat",COLOR,0.6); clip_mat=mk_mat("ClipMat",CLIP_COLOR,0.4)

def mk_obj(name,b,m):
    me=bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(m); return o

objs=[mk_obj("KarmaHair",bm,hair_mat),
      mk_obj("Karma_Clip_PosX",clips[1],clip_mat),
      mk_obj("Karma_Clip_NegX",clips[-1],clip_mat)]

sel=list(objs)
if ARMATURE:
    arm=bpy.data.objects[ARMATURE]
    pb=arm.pose.bones[BONE]
    inv=(arm.matrix_world@pb.matrix@Matrix.Translation((0,pb.bone.length,0))).inverted()

    for ob in objs:
        ob.parent=arm; ob.parent_type='BONE'; ob.parent_bone=BONE
        ob.matrix_parent_inverse=inv
    sel.append(arm)                              # الأب لازم يتصدّر مع use_selection
try:
    if bpy.context.object and bpy.context.object.mode!='OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
except Exception: pass
bpy.ops.object.select_all(action='DESELECT')
for ob in sel: ob.select_set(True)
bpy.context.view_layer.objects.active=objs[0]
out=bpy.path.abspath(OUT)
if not bpy.data.filepath: out=os.path.join(os.getcwd(),os.path.basename(OUT))
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',use_selection=True)
print("EXPORTED",out)
