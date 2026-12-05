# Hair v4 = hair cards on Karma head v6: procedural alpha atlas + UV cards + base cap
# blender -b -noaudio --factory-startup --python hair_v4.py
import bpy, bmesh, math, random
from mathutils import Vector as V, Matrix

HEAD_OBJ="Head"
HEAD_BBOX_MIN=V((-0.07942,-0.10239,0.00546)); HEAD_BBOX_MAX=V((0.07942,0.09430,0.24000))
CHECK_BBOX=True; BBOX_TOL=0.003
CENTER=V((0,0.0009,0.1395)); R=0.1072
RAY_START=0.20; RAY_MAX=0.60; NB=0.5
HEAD_TRIS_MEASURED=9856; EXISTING_TRIS=12048
EAR_L_BBOX=(V((-0.0881,0.0240,0.0760)),V((-0.0700,0.0500,0.1240)))
EAR_R_BBOX=(V((0.0700,0.0240,0.0760)),V((0.0881,0.0500,0.1240)))
EAR_MARGIN=0.005; EAR_FADE=0.012; EAR_SIDE_MIN=0.03
HL_Z=[(0.00,0.190),(0.30,0.187),(0.64,0.162),(1.00,0.155),(1.50,0.150),
      (1.85,0.146),(2.15,0.138),(2.50,0.085),(2.85,0.040),(3.1416,0.030)]
HL_Z=[(a,z-0.012) for a,z in HL_Z]
# --- v17 on head v10m: forehead hairline 12 mm lower, temple curve brought forward ---
def _interp(tab,x):
    if x<=tab[0][0]: return tab[0][1]
    for i in range(len(tab)-1):
        a1,v1=tab[i]; a2,v2=tab[i+1]
        if x<=a2:
            t=(x-a1)/(a2-a1); return v1+(v2-v1)*t
    return tab[-1][1]
_HL2=[(0.0,0.012),(0.64,0.012),(0.90,0.018),(1.20,0.022),(1.55,0.018),(1.90,0.004),(2.20,0.0),(3.1416,0.0)]
HL_Z=[(a,z-_interp(_HL2,a)) for a,z in HL_Z]
print("HL_FRONT",round(HL_Z[0][1],4),"HL_TEMPLE",round(_interp([(a,z) for a,z in HL_Z],1.20),4))   # hairline 12 mm lower than v4 (6 mm more for the new head)
EDGE_NOISE_Z=0.003
E0=0.05; E_SEARCH_MAX=2.9; BISECT=20
SEED=23
# --- base cap (solid hair colour, no alpha) ---
NR=16; NC=72; CAP_OFF=0.0032; CAP_VOL=0.002
# --- cards ---
FLOW_LAYERS=3; FLOW_N=48; FLOW_SEG=10; FLOW_LEN=0.20; FLOW_W=0.075; FLOW_BIAS=1.2; FLOW_WAVE=0.0015
FLOW_OFF=0.0075; FLOW_LAYER_GAP=0.004; FLOW_PART_CLEAR=0.0; FLOW_END_MARGIN=0.002
LONG_LAYERS=2; LONG_CLUMPS=32; LONG_PER_CLUMP=3; LONG_SEG=16; LONG_LEN=0.26; LONG_W=0.085; LONG_PHI0=1.02
LONG_OFF=0.006; LONG_LAYER_GAP=0.006; LONG_WAVE=0.018; WAVE_START=0.40; HANG_FLARE=0.20; LONG_TWIST=1.1; FLOW_TWIST=0.35
EAR_LAYERS=0; EAR_N=0; EAR_SEG=12; EAR_LEN=0.17; EAR_W=0.032; EAR_TWIST=1.6
WISP_N=24
ATLAS="/downloads/hair_atlas_v3_512.png"; AT_COLS=4; AT_ROWS=4; AT_PAD=0.035
SIDE_SCALE={1:1.05,-1:0.95}
HAIR_MAX=15000; INNER_N=24; INNER_SEG=16; INNER_LEN=0.235; INNER_W=0.165
CROWN_N=0; CROWN_SEG=9; CROWN_LEN=0.09; CROWN_W=0.05
SIDE_N=12; SIDE_SEG=14; SIDE_LEN=0.215; SIDE_W=0.055; TOTAL=60000
HAIR_COLOR=(0.062,0.038,0.022,1); CAP_COLOR=(0.042,0.025,0.014,1); PART_COLOR=(0.042,0.025,0.014,1)
OUT="//karma_hair_v17m.glb"

def sph(e,a): return V((math.sin(e)*math.cos(a),math.sin(e)*math.sin(a),math.cos(e)))
def sstep(x):
    x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
def perp(tg,n):
    s=tg.cross(n); return s.normalized() if s.length>1e-6 else V((1,0,0))

HEAD=bpy.data.objects[HEAD_OBJ]; DG=bpy.context.evaluated_depsgraph_get()
MW=HEAD.matrix_world; MI=MW.inverted(); MI3=MI.to_3x3(); MN=MW.to_3x3().inverted().transposed()
HE=HEAD.evaluated_get(DG)
# --- head-agnostic: drop detached islands far from the head, then measure what is left ---
_bmh=bmesh.new(); _bmh.from_mesh(HEAD.data)
_far=[v for v in _bmh.verts if abs(v.co.x)>0.30 or abs(v.co.y)>0.30 or v.co.z>0.40 or v.co.z<-0.10]
if _far:
    bmesh.ops.delete(_bmh,geom=_far,context='VERTS'); _bmh.to_mesh(HEAD.data); HEAD.data.update()
print("REMOVED_FAR_VERTS",len(_far)); _bmh.free()
_bb=[MW@v.co for v in HEAD.data.vertices]
BB_MIN=V((min(p.x for p in _bb),min(p.y for p in _bb),min(p.z for p in _bb)))
BB_MAX=V((max(p.x for p in _bb),max(p.y for p in _bb),max(p.z for p in _bb)))
print("HEAD_BBOX world min",tuple(round(v,5) for v in BB_MIN),"max",tuple(round(v,5) for v in BB_MAX))
_h=BB_MAX.z-BB_MIN.z
assert 0.20<_h<0.30,"head height %.3f m is not a ~240 mm head"%_h
def _obb(nm):
    o=bpy.data.objects.get(nm)
    if o is None or o.type!='MESH' or not len(o.data.vertices): return None
    ps=[o.matrix_world@v.co for v in o.data.vertices]
    return (V((min(p.x for p in ps),min(p.y for p in ps),min(p.z for p in ps))),
            V((max(p.x for p in ps),max(p.y for p in ps),max(p.z for p in ps))))
if _obb("EarL"): EAR_L_BBOX=_obb("EarL")
if _obb("EarR"): EAR_R_BBOX=_obb("EarR")
print("EAR_L",EAR_L_BBOX,"EAR_R",EAR_R_BBOX)
_me=HE.to_mesh(); HEAD_TRIS=sum(len(p.vertices)-2 for p in _me.polygons); HE.to_mesh_clear()
SCENE_BASE=EXISTING_TRIS+(HEAD_TRIS-HEAD_TRIS_MEASURED)
print("HEAD_TRIS evaluated",HEAD_TRIS,"measured",HEAD_TRIS_MEASURED,"SCENE_BASE",SCENE_BASE)
if HEAD_TRIS!=HEAD_TRIS_MEASURED: print("NOTE head tri count",HEAD_TRIS,"vs v6",HEAD_TRIS_MEASURED)

ST={"casts":0,"snaps":0,"miss":0}
def cast(o,d):
    ST["casts"]+=1
    ok,loc,nl,_=HEAD.ray_cast(MI@o,(MI3@d).normalized(),distance=RAY_MAX,depsgraph=DG)
    return (MW@loc,(MN@nl).normalized()) if ok else None
def snap(d):
    ST["snaps"]+=1
    r=cast(CENTER+d*RAY_START,-d)
    if r is None:
        ST["miss"]+=1; return CENTER+d*R,d.copy()
    P,N=r
    if N.dot(d)<0: N=-N
    return P,(N*(1-NB)+d*NB).normalized()
def zhit(d):
    r=cast(CENTER+d*RAY_START,-d)
    return None if r is None else r[0].z

EARS={1:EAR_R_BBOX,-1:EAR_L_BBOX}
def avoid_ears(p):
    for s,(lo,hi) in EARS.items():
        if p.x*s<EAR_SIDE_MIN: continue
        xo=max(abs(lo.x),abs(hi.x))+EAR_MARGIN; ax=abs(p.x)
        if ax>=xo: continue
        wy=sstep((p.y-(lo.y-EAR_FADE))/EAR_FADE)*sstep((hi.y+EAR_FADE-p.y)/EAR_FADE)
        wz=sstep((p.z-(lo.z-EAR_FADE))/EAR_FADE)*sstep((hi.z+EAR_FADE-p.z)/EAR_FADE)
        w=wy*wz
        if w>0: return V((s*(ax+(xo-ax)*w),p.y,p.z))
    return p

def hl_z(ph):
    k=HL_Z; n=len(k); i=0
    while i<n-2 and ph>k[i+1][0]: i+=1
    a1,z1=k[i]; a2,z2=k[i+1]
    z0=k[i-1][1] if i>0 else k[1][1]
    z3=k[i+2][1] if i+2<n else k[n-2][1]
    t=min(1.0,max(0.0,(ph-a1)/(a2-a1)))
    return 0.5*((2*z1)+(z2-z0)*t+(2*z0-5*z1+4*z2-z3)*t*t+(3*z1-z0-3*z2+z3)*t**3)
def phi_of(p): return math.atan2(abs(p.x-CENTER.x),-(p.y-CENTER.y))
def below_hairline(p,margin): return p.z<hl_z(phi_of(p))+margin
_EC={}
def edge_e(u):
    key=round(u,5)
    if key in _EC: return _EC[key]
    ph=u if u<=math.pi else 2*math.pi-u
    zt=hl_z(ph)+EDGE_NOISE_Z*(0.6*math.sin(5*u+1.3)+0.4*math.sin(11*u+0.4))
    a0=-math.pi/2+u; lo,hi=E0,E_SEARCH_MAX
    for _ in range(BISECT):
        mid=0.5*(lo+hi); z=zhit(sph(mid,a0))
        if z is None or z<zt: hi=mid
        else: lo=mid
    _EC[key]=max(E0+0.3,0.5*(lo+hi)); return _EC[key]
def part_delta(e):
    w=sstep((e-0.5)/0.2)
    d0=min(0.003,math.asin(min(1.0,(0.0025/2)/max(R*math.sin(e),1e-6))))
    return d0*w,w
def dir_at(u,t):
    e=E0+(edge_e(u)-E0)*t
    dl,gw=part_delta(e)
    a=-math.pi/2+dl+u*(1-dl/math.pi)
    return sph(e,a),e,gw

def march(d0,n,ds,off,bias=None,stop=None):
    if bias is None: bias=V((0,0,0))
    P,N=snap(d0); p=P; c=[P+N*off]; ns=[N]; on=True
    for _ in range(n):
        if on and N.z>0.05:
            gv=V((0,0,-1))+bias; tv=gv-N*gv.dot(N)
            if tv.length<1e-4: tv=V((0,0,-1))
            p2=p+tv.normalized()*ds
            r=cast(p2+N*0.04,-N)
            if r is not None:
                p,N2=r
                if N2.dot(N)<0: N2=-N2
                N=(N+N2).normalized(); c.append(p+N*off); ns.append(N)
                if stop and stop(c[-1]): break
                continue
        on=False
        h=V((ns[-1].x,ns[-1].y,0)); h=h.normalized() if h.length>1e-4 else V((0,0,0))
        c.append(c[-1]+(V((0,0,-1))+h*HANG_FLARE).normalized()*ds); ns.append(ns[-1])
        if stop and stop(c[-1]): break
    return c,ns

def cell_uv(cell):
    col=cell%AT_COLS; row=cell//AT_COLS
    u0=(col+AT_PAD)/AT_COLS; u1=(col+1-AT_PAD)/AT_COLS
    v_top=1.0-(row+AT_PAD)/AT_ROWS; v_bot=1.0-(row+1-AT_PAD)/AT_ROWS
    return u0,u1,v_top,v_bot

def face_clip(pts,ns):
    """cut a card at the hairline: no hair below the hairline in the front sector"""
    for i,p in enumerate(pts):
        ph=phi_of(p)
        if ph<1.45 and p.z<hl_z(ph)-0.002: return i
    return len(pts)

def card(bmx,uvl,pts,nrm,w0,w1,cell,twist=0.0):
    """flat card strip with UVs into the atlas cell; twists along its length"""
    if isinstance(nrm,list):
        k=face_clip(pts,nrm)
        if k<4: return
        if k<len(pts): pts=pts[:k]; nrm=nrm[:k]
    n=len(pts)-1; vs=[]
    u0,u1,v_top,v_bot=cell_uv(cell)
    x0=abs(pts[0].x)
    for i,q in enumerate(pts):
        t=i/n; tg=pts[min(i+1,n)]-pts[max(i-1,0)]
        tg=tg.normalized() if tg.length>1e-9 else V((0,0,-1))
        nn=nrm[i] if isinstance(nrm,list) else nrm
        s=perp(tg,nn)*(w0+(w1-w0)*t)/2
        if twist:
            s=Matrix.Rotation(twist*t,4,tg)@s
        q=avoid_ears(q)
        if abs(q.x)>0.045: q=V((math.copysign(abs(q.x)-0.005,q.x),q.y,q.z))
        a=bmx.verts.new(q+s); b=bmx.verts.new(q-s)
        br=(1.0+0.55*sstep((x0-0.005)/0.045))*(1.0-0.08*t)
        for vv in (a,b): vv[COL]=(br,br,br,1.0)
        vs+=[a,b]
    for i in range(n):
        f=bmx.faces.new((vs[2*i],vs[2*i+1],vs[2*i+3],vs[2*i+2]))
        uvs=[(u0,v_top+(v_bot-v_top)*i/n),(u1,v_top+(v_bot-v_top)*i/n),
             (u1,v_top+(v_bot-v_top)*(i+1)/n),(u0,v_top+(v_bot-v_top)*(i+1)/n)]
        for lp,uv in zip(f.loops,uvs): lp[uvl].uv=uv

def strand(bmx,uvl,d0,seg,length,off,w0,w1,bias,wamp,cell,twist=0.0,stop=None,wphase=None,wfreq=None):
    c,ns=march(d0,seg,length/seg,off,bias,stop)
    if len(c)-1<2: return
    sg=len(c)-1
    ph=wphase if wphase is not None else random.uniform(0,2*math.pi)
    fq=wfreq if wfreq is not None else random.uniform(1.0,2.4)
    wd=random.uniform(0,2*math.pi)
    ph2=random.uniform(0,2*math.pi); fq2=random.uniform(0.35,0.8)
    wv=V((math.cos(wd),math.sin(wd),0)); pts=[]
    for i,q in enumerate(c):
        t=i/sg; env=max(0,t-WAVE_START)/(1-WAVE_START)
        off1=wamp*env*math.sin(2*math.pi*fq*t+ph)
        off2=wamp*0.7*env*math.sin(2*math.pi*fq2*t+ph2)
        pts.append(q+wv*(off1+off2))
    card(bmx,uvl,pts,ns,w0,w1,cell,twist)

random.seed(SEED)
bm=bmesh.new(); bc=bmesh.new()
uvl=bm.loops.layers.uv.verify()
COL=bm.verts.layers.float_color.new("Col")

# ---------- base cap ----------
g=[]
for r in range(NR+1):
    t=r/NR; row=[]
    for j in range(NC+1):
        u=2*math.pi*j/NC
        d,e,gw=dir_at(u,t)
        P,N=snap(d)
        rt=sstep((1-t)/0.30)
        ct=1-gw*(1-sstep(min(j,NC-j)/4.0))
        bump=sstep(t/0.45)*(1-sstep((t-0.75)/0.25))
        base=CAP_OFF+CAP_VOL*bump
        row.append(bc.verts.new(P+N*(0.0028+(base-0.0028)*min(rt,ct))))
    g.append(row)
for r in range(NR):
    for j in range(NC):
        bc.faces.new((g[r][j],g[r+1][j],g[r+1][j+1],g[r][j+1]))
Pa,Na=snap(V((0,0,1))); apex=bc.verts.new(Pa+Na*CAP_OFF)
for j in range(NC):
    bc.faces.new((apex,g[0][j],g[0][j+1]))
bmesh.ops.remove_doubles(bc,verts=list(bc.verts),dist=1e-5)

NCEL=AT_COLS*AT_ROWS
# ---------- flow cards over the cap (layers) ----------
n_flow=0
for L in range(FLOW_LAYERS):
    for i in range(FLOW_N):
        u=random.uniform(0.06,2*math.pi-0.06); t=random.uniform(0.06,0.50)
        d,e,gw=dir_at(u,t)
        P0,_n=snap(d)
        if abs(P0.x)<FLOW_PART_CLEAR: continue
        sx=1.0 if P0.x>0 else -1.0
        w=FLOW_W*random.uniform(0.8,1.2)
        strand(bm,uvl,d,FLOW_SEG,FLOW_LEN*random.uniform(0.85,1.15),
               FLOW_OFF+L*FLOW_LAYER_GAP,w,w*1.00,V((sx,d.y*0.4,0))*FLOW_BIAS,
               FLOW_WAVE,random.randrange(NCEL),FLOW_TWIST*random.uniform(-1,1),
               stop=lambda p:below_hairline(p,FLOW_END_MARGIN))
        n_flow+=1

# ---------- front fringe: cards hugging the front cap down to the hairline ----------
FRONT_N=20; FRONT_LAYERS=4; FRONT_SEG=8
n_front=0
for L in range(FRONT_LAYERS):
    for side in (1,-1):
        for k in range(FRONT_N):
            u0=random.uniform(0.06,1.25)*side
            t0=random.uniform(0.0,0.22); t1=0.97
            off=0.0045+L*0.0032
            pts=[]; ns=[]
            for i in range(FRONT_SEG+1):
                t=t0+(t1-t0)*i/FRONT_SEG
                uu=u0*(1.0+0.10*sstep((t-0.30)/0.50))
                d,e,gw=dir_at(uu,t)
                P,N=snap(d)
                pts.append(P+N*off); ns.append(N)
            if abs(pts[0].x)<FLOW_PART_CLEAR: continue
            w=random.uniform(0.060,0.090)
            card(bm,uvl,pts,ns,w,w*0.95,random.randrange(NCEL),random.uniform(-0.35,0.35))
            n_front+=1

# ---------- long cards: clumps of 3 sharing wave + atlas cell ----------
for L in range(LONG_LAYERS):
    for cl in range(LONG_CLUMPS):
        ph0=random.uniform(LONG_PHI0,math.pi)
        phase=random.uniform(0,2*math.pi); freq=random.uniform(1.0,2.0)
        cellc=random.randrange(NCEL); t0=random.uniform(0.35,0.72)
        sgn=1 if random.random()<0.5 else -1
        for k in range(LONG_PER_CLUMP):
            ph=ph0+random.uniform(-0.022,0.022)
            u=ph if sgn>0 else 2*math.pi-ph
            d,e,gw=dir_at(u,t0+random.uniform(-0.05,0.05))
            w=LONG_W*random.uniform(0.8,1.2)
            strand(bm,uvl,d,LONG_SEG,LONG_LEN*SIDE_SCALE[sgn]*random.uniform(0.82,1.10),
                   LONG_OFF+L*LONG_LAYER_GAP,w,w*1.08,None,LONG_WAVE,cellc,
                   LONG_TWIST*random.uniform(-0.6,0.6),wphase=phase,wfreq=freq)

# ---------- cards over the ears ----------
for L in range(EAR_LAYERS):
    for s in (1,-1):
        for _ in range(EAR_N):
            ph=random.uniform(1.30,1.85); u=ph if s>0 else 2*math.pi-ph
            d,e,gw=dir_at(u,random.uniform(0.42,0.70))
            w=EAR_W*random.uniform(0.9,1.1)
            strand(bm,uvl,d,EAR_SEG,EAR_LEN*random.uniform(0.85,1.0),
                   LONG_OFF+L*LONG_LAYER_GAP,w,w*0.9,None,LONG_WAVE,random.randrange(NCEL),
                   EAR_TWIST*random.uniform(-1,1))

# ---------- crown cover: short cards across the top of the part ----------
for i in range(CROWN_N):
    sgn=1 if i%2==0 else -1
    u=random.uniform(0.015,0.30)
    u=u if sgn>0 else 2*math.pi-u
    d,e,gw=dir_at(u,random.uniform(0.0,0.14))
    w=CROWN_W*random.uniform(0.8,1.2)
    strand(bm,uvl,d,CROWN_SEG,CROWN_LEN*random.uniform(0.85,1.15),
           FLOW_OFF+0.004,w,w*0.9,V((sgn*0.8,0,0)),0.0015,random.randrange(NCEL),
           0.6*random.uniform(-1,1))

# ---------- inner mass: wide cards, dense coverage under the outer layers ----------
for i in range(INNER_N):
    ph=random.uniform(1.00,math.pi); u=ph if random.random()<0.5 else 2*math.pi-ph
    d,e,gw=dir_at(u,random.uniform(0.40,0.78))
    w=INNER_W*random.uniform(0.85,1.15)
    strand(bm,uvl,d,INNER_SEG,INNER_LEN*random.uniform(0.85,1.05),
           LONG_OFF*0.6,w,w*1.05,None,LONG_WAVE*0.6,random.randrange(NCEL),
           LONG_TWIST*random.uniform(-0.5,0.5))

# ---------- side cards over the temple hairline edge (hide the cap boundary) ----------
for s in (1,-1):
    for i in range(SIDE_N):
        ph=random.uniform(1.28,1.72); u=ph if s>0 else 2*math.pi-ph
        d,e,gw=dir_at(u,random.uniform(0.55,0.88))
        w=SIDE_W*random.uniform(0.85,1.15)
        strand(bm,uvl,d,SIDE_SEG,SIDE_LEN*random.uniform(0.85,1.05),
               LONG_OFF+LONG_LAYER_GAP,w,w*0.9,None,LONG_WAVE*0.8,random.randrange(NCEL),
               1.3*random.uniform(-1,1))

# ---------- hairline wisps ----------
for _ in range(WISP_N):
    ph=random.uniform(0.55,2.95); u=ph if random.random()<0.5 else 2*math.pi-ph
    d,e,gw=dir_at(u,random.uniform(0.82,1.0))
    strand(bm,uvl,d,5,random.uniform(0.016,0.036),0.0022,0.022,0.020,None,0.0015,random.randrange(NCEL),
           FLOW_TWIST*random.uniform(-1,1))

# ---------- hard cull: delete any card face in front of the face ----------
FACE_BOX=((-0.066,0.066),(-0.20,-0.052),(0.050,0.165))   # x, y, z
def in_face(c):
    return (FACE_BOX[0][0]<c.x<FACE_BOX[0][1] and FACE_BOX[1][0]<c.y<FACE_BOX[1][1]
            and FACE_BOX[2][0]<c.z<FACE_BOX[2][1])
kill=[f for f in bm.faces if in_face(f.calc_center_median())]
if kill:
    bmesh.ops.delete(bm,geom=kill,context='FACES')
    loose=[v for v in bm.verts if not v.link_faces]
    if loose: bmesh.ops.delete(bm,geom=loose,context='VERTS')
print("CULLED_FACES",len(kill))

bmesh.ops.triangulate(bc,faces=bc.faces[:]); bmesh.ops.triangulate(bm,faces=bm.faces[:])
cap_tris=len(bc.faces); card_tris=len(bm.faces)
tris=cap_tris+card_tris
print("FRONT_CARDS",n_front); print("CAP_TRIS",cap_tris,"CARD_TRIS",card_tris,"HAIR_TOTAL",tris,"SCENE_TOTAL",SCENE_BASE+tris,"FLOW_CARDS",n_flow)
print("RAYCAST snaps",ST["snaps"],"miss",ST["miss"],"casts",ST["casts"])
assert ST["miss"]<=0.05*ST["snaps"],"raycast misses"
assert tris<=HAIR_MAX and SCENE_BASE+tris<=TOTAL,"over budget"

# ---------- materials ----------
img=bpy.data.images.load(ATLAS); img.pack()
def cap_mat():
    m=bpy.data.materials.new("HairCapMat"); m.use_nodes=True; m.diffuse_color=CAP_COLOR
    b=m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value=CAP_COLOR
    b.inputs["Roughness"].default_value=0.80
    for k in ("Specular IOR Level","Specular"):
        if k in b.inputs: b.inputs[k].default_value=0.0
    return m
def card_mat():
    m=bpy.data.materials.new("HairCardMat"); m.use_nodes=True; m.diffuse_color=HAIR_COLOR
    nt=m.node_tree; nodes=nt.nodes; links=nt.links
    b=nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value=0.65
    tex=nodes.new("ShaderNodeTexImage"); tex.image=img; tex.interpolation='Linear'; tex.extension='CLIP'
    mix=nodes.new("ShaderNodeMixRGB"); mix.blend_type='MULTIPLY'; mix.inputs[0].default_value=1.0
    mix.inputs[2].default_value=HAIR_COLOR
    vcol=nodes.new("ShaderNodeVertexColor"); vcol.layer_name="Col"
    mul2=nodes.new("ShaderNodeMixRGB"); mul2.blend_type='MULTIPLY'; mul2.inputs[0].default_value=1.0
    links.new(tex.outputs["Color"],mix.inputs[1])
    links.new(mix.outputs["Color"],mul2.inputs[1])
    links.new(vcol.outputs["Color"],mul2.inputs[2])
    links.new(mul2.outputs["Color"],b.inputs["Base Color"])
    links.new(tex.outputs["Alpha"],b.inputs["Alpha"])
    for attr,val in (("blend_method",'CLIP'),("shadow_method",'CLIP'),("alpha_threshold",0.46)):
        try: setattr(m,attr,val)
        except Exception: pass
    m.use_backface_culling=False
    return m
def mk_obj(name,b,m):
    me=bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(m); return o
# dark groove along the centre part
bp=bmesh.new()
pts=[]
for i in range(22):
    t=0.13+0.87*i/21.0
    d,e,gw=dir_at(0.0,t)
    P,N=snap(d)
    pts.append(P+N*0.0016)
vsl=[]
for i,q in enumerate(pts):
    tg=pts[min(i+1,21)]-pts[max(i-1,0)]
    tg=tg.normalized() if tg.length>1e-9 else V((0,0,-1))
    s=perp(tg,V((0,0,1)))*0.0025
    vsl+=[bp.verts.new(q+s),bp.verts.new(q-s)]
for i in range(21):
    bp.faces.new((vsl[2*i],vsl[2*i+1],vsl[2*i+3],vsl[2*i+2]))
bmesh.ops.triangulate(bp,faces=bp.faces[:])
def part_mat():
    m=bpy.data.materials.new("HairPartMat"); m.use_nodes=True; m.diffuse_color=PART_COLOR
    b=m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value=PART_COLOR
    b.inputs["Roughness"].default_value=0.9
    for k in ("Specular IOR Level","Specular"):
        if k in b.inputs: b.inputs[k].default_value=0.0
    return m
objs=[mk_obj("KarmaHairCap",bc,cap_mat()),mk_obj("KarmaHairCards",bm,card_mat()),mk_obj("KarmaHairPart",bp,part_mat())]
print("HAIR_OBJS",[(o.name,len(o.data.polygons)) for o in objs])
bpy.ops.object.select_all(action='DESELECT')
for ob in objs: ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=bpy.path.abspath(OUT),export_format='GLB',use_selection=True)
print("DONE_V4")
