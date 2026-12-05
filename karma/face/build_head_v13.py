"""Karma head v4 - parametric child head built in Blender.
Run:  blender -b --factory-startup --python build_v4.py -- <outdir> <tag> [json overrides]
Produces: <outdir>/head_<tag>.glb, head_<tag>.blend
Coordinates: Z up, face toward -Y, chin at z=0, single mesh object "Head".
"""
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--")+1:]
OUTDIR = argv[0]
TAG = argv[1]
OVR = json.loads(argv[2]) if len(argv) > 2 else {}

P = dict(
    H=0.192,                 # chin -> crown
    RX=0.0875, RY_F=0.1015, RY_B=0.0975, RZ_UP=0.0885,
    CZ=0.0985,               # centre height (chin at 0)
    # face frame
    EYE_Z=0.0865, EYE_X=0.0388, EYE_R=0.0200,
    OPEN_W=0.0195, OPEN_UP=0.0098, OPEN_DN=0.0087,
    IRIS_R=0.0080, PUPIL_R=0.0035, HL_R=0.0020,
    BROW_Z=0.0985, BROW_X0=0.0120, BROW_X1=0.0620, BROW_ARC=0.0050, BROW_W=0.0038,
    NOSE_Z=0.0620, NOSE_AMP=0.0070, NOSE_SIG=0.0105, NOSE_W=0.0105,
    MOUTH_Z=0.0452, MOUTH_W=0.0245, MOUTH_UP=0.0062, MOUTH_DN=0.0100, MOUTH_SMILE=0.0062,
    LIP_UP=0.0054, LIP_DN=0.0072,
    EAR_X=0.0730, EAR_Z=0.0795, EAR_Y=0.010, EAR_H=0.0150, EAR_D=0.0090, EAR_OUT=0.0045,
    NECK_R=0.0300, NECK_TOP=0.028, NECK_BOT=-0.038,
    JAW=0.30, CHEEK=0.0072, CHIN=0.0022,
    SKIN=(0.82, 0.60, 0.47, 1.0), BLUSH=(0.80, 0.44, 0.36, 1.0),
)
P.update(OVR)

# ---------------------------------------------------------------- helpers
def smoothstep_np(x, a, b):
    t = np.clip((x-a)/(b-a+1e-12), 0, 1)
    return t*t*(3-2*t)

def smoothstep(x, a, b):
    t = np.clip((x-a)/(b-a+1e-12), 0, 1)
    return t*t*(3-2*t)

def gauss3(p, c, s):
    d = p - np.asarray(c)
    return np.exp(-(d*d).sum(axis=1)/(2*s*s))

# ---------------------------------------------------------------- head surface
def head_base(n_theta=64, n_phi=96):
    """UV-sphere grid deformed into a child head. Returns verts (N,3), faces."""
    verts = []
    rings = []
    th = np.linspace(0, math.pi, n_theta+1)
    ph = np.linspace(0, 2*math.pi, n_phi, endpoint=False)
    # poles handled separately: ring 0 is a single vertex
    top = np.array([0.0, 0.0, P['CZ'] + P['RZ_UP']])
    bot = np.array([0.0, 0.0, P['CZ'] - (P['CZ'])])
    verts.append(top)
    for i in range(1, n_theta):
        t = th[i]
        row = []
        for j in range(n_phi):
            a = ph[j]
            st, ct = math.sin(t), math.cos(t)
            rz = P['RZ_UP'] if ct >= 0 else (P['CZ'])
            x = P['RX']*st*math.cos(a)
            y = (P['RY_F'] if math.sin(a) < 0 else P['RY_B'])*st*math.sin(a)
            z = rz*ct
            row.append(np.array([x, y, z + P['CZ']]))
        rings.append(row)
    idx = [[0]*n_phi for _ in range(len(rings))]
    for i, row in enumerate(rings):
        for j, p in enumerate(row):
            idx[i][j] = len(verts)
            verts.append(p)
    bot_i = len(verts)
    verts.append(bot)
    faces = []
    for j in range(n_phi):
        faces.append((0, idx[0][(j+1) % n_phi], idx[0][j]))
    for i in range(len(rings)-1):
        for j in range(n_phi):
            a = idx[i][j]; b = idx[i][(j+1) % n_phi]
            c = idx[i+1][(j+1) % n_phi]; d = idx[i+1][j]
            faces.append((a, b, c, d))
    for j in range(n_phi):
        faces.append((bot_i, idx[-1][j], idx[-1][(j+1) % n_phi]))
    V = np.array(verts)
    return V, faces

def shape_head(V):
    """Deform the base ellipsoid into child proportions (2D feature fields)."""
    V = V.copy()
    x, y, z = V[:, 0].copy(), V[:, 1].copy(), V[:, 2].copy()
    front = np.clip(-y/P['RY_F'], 0, 1)**1.4

    rxy = np.sqrt(x*x + y*y) + 1e-9
    r_t = 0.0740*(0.50 + 0.50*smoothstep(z, 0.004, 0.058))
    w = smoothstep(0.068, 0.010, z)*0.92
    x = x + (x/rxy*r_t - x)*w
    y = y + (y/rxy*r_t - y)*w
    f = 1.0 - 0.10*smoothstep(z, P['EYE_Z']-0.030, 0.006)
    x = x*f
    # widen at the eye/cheek line, smooth falloff up and down
    widen = 1.0 + 0.14*np.exp(-((z-P['EYE_Z'])/0.035)**2)
    x = x*widen

    def g2(cx, cz, s):
        return np.exp(-(((x-cx)**2 + (z-cz)**2)/(2*s*s)))

    for sx in (1, -1):
        g = g2(sx*0.050, 0.068, 0.030)*front
        y = y - P['CHEEK']*g
        x = x + sx*0.20*P['CHEEK']*g
        # jaw volume: fuller below the cheek, forward of the ear
        gj = g2(sx*0.062, 0.045, 0.024)
        x = x + sx*0.0034*gj
        y = y - 0.0022*gj*front
    y = y - P['CHIN']*g2(0.0, 0.022, 0.024)*front
    y = y - 0.0018*g2(0.0, 0.012, 0.018)*front
    y = y - 0.0030*g2(0.0, 0.058, 0.034)*front
    for sx in (1, -1):
        y = y + 0.0040*g2(sx*P['EYE_X'], P['EYE_Z'], 0.017)*front
    for sx in (1, -1):
        y = y - 0.0022*g2(sx*0.033, P['BROW_Z'], 0.014)*front
    y = y - P['NOSE_AMP']*g2(0.0, P['NOSE_Z']+0.012, 0.0085)*front
    y = y - P['NOSE_AMP']*1.15*g2(0.0, P['NOSE_Z'], 0.0090)*front
    y = y - 0.0026*g2(0.0, P['NOSE_Z']-0.004, 0.0060)*front
    for sx in (1, -1):
        y = y - 0.0018*g2(sx*0.0095, P['NOSE_Z']-0.006, 0.0058)*front
    y = y + 0.0026*g2(0.0, 0.150, 0.040)*front
    V[:, 0], V[:, 1], V[:, 2] = x, y, z
    return V

# ---------------------------------------------------------------- geometry builders
def sphere_grid(center, r, nu=28, nv=40, scale=(1,1,1), rot=None):
    V, F = [], []
    sc = np.array(scale)
    def place(p):
        p = p*sc
        if rot is not None:
            p = rot @ p
        return p + np.asarray(center)
    V.append(place(np.array([0, 0, r])))
    rows = []
    for i in range(1, nu):
        t = math.pi*i/nu
        row = []
        for j in range(nv):
            a = 2*math.pi*j/nv
            row.append(place(np.array([r*math.sin(t)*math.cos(a), r*math.sin(t)*math.sin(a), r*math.cos(t)])))
        rows.append(row)
    idx = []
    for row in rows:
        idx.append([len(V)+k for k in range(len(row))])
        V.extend(row)
    bi = len(V); V.append(place(np.array([0, 0, -r])))
    for j in range(nv):
        F.append((0, idx[0][(j+1) % nv], idx[0][j]))
    for i in range(len(rows)-1):
        for j in range(nv):
            F.append((idx[i][j], idx[i][(j+1) % nv], idx[i+1][(j+1) % nv], idx[i+1][j]))
    for j in range(nv):
        F.append((bi, idx[-1][j], idx[-1][(j+1) % nv]))
    return np.array(V), F

def strip_from_path(path, normals, width, taper=None):
    """Ribbon along a path: path (N,3), normals (N,3)."""
    V = []; F = []
    for i, (p, n) in enumerate(zip(path, normals)):
        if i == 0:
            t = path[1]-path[0]
        elif i == len(path)-1:
            t = path[-1]-path[-2]
        else:
            t = path[i+1]-path[i-1]
        t = t/np.linalg.norm(t)
        side = np.cross(t, n); side /= np.linalg.norm(side)
        w = width*(taper(i/(len(path)-1)) if taper else 1.0)/2
        V.append(p+side*w); V.append(p-side*w)
    for i in range(len(path)-1):
        F.append((2*i, 2*i+1, 2*i+3, 2*i+2))
    return np.array(V), F

# ---------------------------------------------------------------- build
def build():
    V, F = head_base()
    V = shape_head(V)
    parts = []   # (verts, faces, material, smooth, group)
    parts.append((V, F, 'skin', True, 'head'))

    # BVH of the head for placement
    bvh = BVHTree.FromPolygons([Vector(p) for p in V], [tuple(f) for f in F], all_triangles=False)
    def surf(x, z, back=0.0):
        loc, nor, idx, d = bvh.ray_cast(Vector((x, -0.6, z)), Vector((0, 1, 0)))
        if loc is None:
            return None, None
        return np.array(loc), np.array(nor)
    def surf_y(x, z):
        loc, nor = surf(x, z)
        return (loc[1] if loc is not None else -P['RY_F'])

    # ---------------- eyes (eyeball decal shell + lash line)
    for sx in (1, -1):
        ex = sx*P['EYE_X']; ez = P['EYE_Z']
        ys = surf_y(ex, ez)
        cy = ys + P['EYE_R'] - 0.0042
        C = np.array([ex, cy, ez])
        fwd = np.array([sx*0.08, -1.0, 0.01]); fwd /= np.linalg.norm(fwd)
        up = np.array([0.0, 0.0, 1.0])
        right = np.cross(up, fwd); right /= np.linalg.norm(right)
        up = np.cross(fwd, right)
        r = P['EYE_R']
        n = 64
        # shell: almond disc on the eyeball sphere, blended into the face at the rim
        Vs = []; Fs = []
        rings = 5
        Vs.append(C + fwd*(r+0.0038))
        for si in range(1, rings+1):
            u = si/rings
            for j in range(n):
                t = 2*math.pi*j/n
                a = P['OPEN_W']*u*math.cos(t)
                b = (P['OPEN_UP'] if math.sin(t) >= 0 else P['OPEN_DN'])*u*math.sin(t)
                rr = math.sqrt(max(r*r - (a*a+b*b), 1e-9))
                d = fwd*rr + right*a + up*b
                d = d/np.linalg.norm(d)
                gap = 0.0040*(1-u)**0.55 - 0.0022*smoothstep_np(u, 0.80, 1.0) - 0.0030*smoothstep_np(u, 0.62, 1.0)
                Vs.append(C + d*(r+gap))
        for j in range(n):
            Fs.append((0, 1+j, 1+(j+1) % n))
        for si in range(rings-1):
            for j in range(n):
                a0 = 1+si*n+j; a1 = 1+si*n+(j+1) % n
                b0 = 1+(si+1)*n+j; b1 = 1+(si+1)*n+(j+1) % n
                Fs.append((a0, a1, b1, b0))
        parts.append((np.array(Vs), Fs, 'sclera', True, 'eye'))
        # iris / pupil / highlight on the shell surface
        def cap(radius, gap, n2=40, shift=None):
            Vc = [C + fwd*(r+gap)]; Fc = []
            for j in range(n2):
                t = 2*math.pi*j/n2
                q = right*radius*math.cos(t) + up*radius*math.sin(t)
                rr = math.sqrt(max(r*r - radius*radius, 1e-9))
                d = fwd*rr + q
                d = d/np.linalg.norm(d)
                Vc.append(C + d*(r+gap))
            Vc = np.array(Vc)
            if shift is not None:
                Vc = Vc + shift
                dd = Vc - C
                L = np.linalg.norm(dd, axis=1)[:, None]
                Vc = C + dd/L*(r+gap)
            for j in range(n2):
                Fc.append((0, 1+j, 1+(j+1) % n2))
            return Vc, Fc
        Vi, Fi = cap(P['IRIS_R'], 0.0046)
        parts.append((Vi, Fi, 'iris', False, 'eye'))
        Vp, Fp = cap(P['PUPIL_R'], 0.0049)
        parts.append((Vp, Fp, 'pupil', False, 'eye'))
        Vh, Fh = cap(P['HL_R'], 0.0052, shift=right*(-0.0040*sx)+up*0.0046)
        parts.append((Vh, Fh, 'highlight', False, 'eye'))
        # lash line: dark band along the upper rim of the almond
        Vl = []; Fl = []
        m = 30
        for k in range(m+1):
            t = 0.06*math.pi + (0.88*math.pi)*k/m
            for band in (0, 1):
                u = 1.0 - 0.20*band
                a = P['OPEN_W']*u*math.cos(t)
                b = (P['OPEN_UP'] if math.sin(t) >= 0 else P['OPEN_DN'])*u*math.sin(t)
                rr = math.sqrt(max(r*r - (a*a+b*b), 1e-9))
                d = fwd*rr + right*a + up*b
                d = d/np.linalg.norm(d)
                Vl.append(C + d*(r+0.0040*(1-u)**0.55 - 0.0022*smoothstep_np(u,0.80,1.0)+0.0007))
        for k in range(m):
            Fl.append((2*k, 2*k+2, 2*k+3, 2*k+1))
        parts.append((np.array(Vl), Fl, 'lash', False, 'lash'))
        # lower lid rim
        Vr = []; Fr = []
        mr = 26
        for k in range(mr+1):
            t = 1.06*math.pi + (0.88*math.pi)*k/mr
            for band in (0, 1):
                u = 0.97 - 0.09*band
                a = P['OPEN_W']*u*math.cos(t)
                b = (P['OPEN_UP'] if math.sin(t) >= 0 else P['OPEN_DN'])*u*math.sin(t)
                rr = math.sqrt(max(r*r - (a*a+b*b), 1e-9))
                d = fwd*rr + right*a + up*b
                d = d/np.linalg.norm(d)
                Vr.append(C + d*(r+0.0010))
        for k in range(mr):
            Fr.append((2*k, 2*k+2, 2*k+3, 2*k+1))
        parts.append((np.array(Vr), Fr, 'lidrim', True, 'lidrim'))
        # lid crease: a soft skin ridge above the lash line
        Vc = []; Fc = []
        mc = 24
        for k in range(mc+1):
            t = 0.10*math.pi + (0.80*math.pi)*k/mc
            for band in (0, 1):
                u = 1.0 - (0.26 + 0.10*band)
                a = P['OPEN_W']*u*math.cos(t)
                b = (P['OPEN_UP'] if math.sin(t) >= 0 else P['OPEN_DN'])*u*math.sin(t)
                rr = math.sqrt(max(r*r - (a*a+b*b), 1e-9))
                d = fwd*rr + right*a + up*b
                d = d/np.linalg.norm(d)
                Vc.append(C + d*(r+0.0012+0.0032*(1-u)**0.8+0.0010))
        for k in range(mc):
            Fc.append((2*k, 2*k+2, 2*k+3, 2*k+1))
        parts.append((np.array(Vc), Fc, 'crease', True, 'crease'))

    # ---------------- brows
    for sx in (1, -1):
        pts = []; nrm = []
        m = 14
        for k in range(m+1):
            u = k/m
            bx = sx*(P['BROW_X0'] + (P['BROW_X1']-P['BROW_X0'])*u)
            bz = P['BROW_Z'] + P['BROW_ARC']*math.sin(math.pi*u*0.95) - 0.0022*u
            yy = surf_y(bx, bz)
            pts.append(np.array([bx, yy-0.0022, bz]))
            nrm.append(np.array([0, -1, 0]))
        Vb, Fb = strip_from_path(np.array(pts), np.array(nrm), P['BROW_W'],
                                 taper=lambda u: 0.35 + 0.65*math.sin(math.pi*min(1, u*0.98))**0.6)
        parts.append((Vb, Fb, 'brow', True, 'brow'))

    # ---------------- nostrils
    for sx in (1, -1):
        nx = sx*0.0062; nz = P['NOSE_Z']-0.0058
        yy = surf_y(nx, nz)
        Vs, Fs = sphere_grid(np.array([nx, yy-0.0004, nz]), 0.0022, 10, 14, scale=(1, 0.35, 0.65))
        parts.append((Vs, Fs, 'nostril', True, 'nostril'))

    # ---------------- mouth: recessed interior, teeth, rounded lips
    n = 56
    def mouth_curve(sv, scale=1.0):
        x = P['MOUTH_W']*sv*scale
        z = P['MOUTH_Z'] + P['MOUTH_SMILE']*(sv*sv)*scale
        return x, z
    def ring_pt(sv, top, u):
        """u: 0 at the lip line, 1 at the outer edge of the opening."""
        x, z = mouth_curve(sv)
        h = (P['MOUTH_UP'] if top else P['MOUTH_DN'])*(1-sv*sv)**0.55
        zz = z + (h*u if top else -h*u)
        return x, zz
    # interior bowl
    Vm = []; Fm = []
    depth = 0.014
    for top in (True, False):
        base = len(Vm)
        for k in range(4):
            u = 1 - k/3
            for i in range(n+1):
                sv = -1 + 2*i/n
                x, zz = ring_pt(sv, top, u)
                yy = surf_y(x, zz) - 0.0006 + depth*(k/3)**1.3*0.35
                Vm.append(np.array([x, yy, zz]))
        for k in range(3):
            for i in range(n):
                a = base+k*(n+1)+i; b = base+k*(n+1)+i+1
                c = base+(k+1)*(n+1)+i+1; d = base+(k+1)*(n+1)+i
                Fm.append((a, b, c, d))
    parts.append((np.array(Vm), Fm, 'mouthin', True, 'mouth'))
    # upper teeth band (slightly convex)
    Vt = []; Ft = []
    for k in range(2):
        for i in range(n+1):
            sv = -1 + 2*i/n
            x, zz = ring_pt(sv, True, 0.88 - 0.42*k - 0.10*k*(0.5+0.5*math.cos(2*math.pi*5*sv)))
            yy = surf_y(x, zz) - 0.0014 - 0.0004*k
            Vt.append(np.array([x, yy, zz]))
    for i in range(n):
        Ft.append((i, i+1, n+1+i+1, n+1+i))
    parts.append((np.array(Vt), Ft, 'teeth', False, 'mouth'))
    # lip seam
    Vsm = []; Fsm = []
    for k in (0, 1):
        for i in range(n+1):
            sv = -1 + 2*i/n
            x, z = mouth_curve(sv)
            zz = z - 0.0004*k
            yy = surf_y(x, zz) - 0.0030 + 0.0004*k
            Vsm.append(np.array([x, yy, zz]))
    for i in range(n):
        Fsm.append((i, i+1, n+1+i+1, n+1+i))
    parts.append((np.array(Vsm), Fsm, 'seam', False, 'mouth'))
    # lips: three-ring rounded bands outside the opening
    for top in (True, False):
        Vl = []; Fl = []
        for k in range(3):
            for i in range(n+1):
                sv = -1 + 2*i/n
                x, z = mouth_curve(sv)
                h = (P['MOUTH_UP'] if top else P['MOUTH_DN'])*(1-sv*sv)**0.55
                w = (P['LIP_UP'] if top else P['LIP_DN'])*(0.45+0.55*(1-sv*sv))
                bow = 0.0018*math.exp(-((sv)/0.30)**2)*(1 if top else 0)
                zz = z + (h + w*k/2) + bow if top else z - (h + w*k/2)
                bump = (0.0004, 0.0026, 0.0012)[k]
                yy = surf_y(x, zz) - bump
                Vl.append(np.array([x, yy, zz]))
        for k in range(2):
            for i in range(n):
                a = k*(n+1)+i; b = k*(n+1)+i+1
                c = (k+1)*(n+1)+i+1; d = (k+1)*(n+1)+i
                if top:
                    Fl.append((a, b, c, d))
                else:
                    Fl.append((d, c, b, a))
        parts.append((np.array(Vl), Fl, 'lip', True, 'mouth'))

    # ---------------- ears (bowl with a rim, tilted back)
    for sx in (1, -1):
        Ve = []; Fe = []
        rings = 4; m = 24
        tilt = math.radians(16*sx)
        for si in range(rings+1):
            u = si/rings
            shrink = 1 - 0.62*u
            for j in range(m):
                a = 2*math.pi*j/m
                ey = P['EAR_D']*math.cos(a)*shrink
                ez = P['EAR_H']*math.sin(a)*shrink
                ex = 0.0008 + P['EAR_OUT']*math.sin(math.pi*min(u*0.92, 1.0)) - 0.0060*u
                ry = ey*math.cos(tilt) - ex*math.sin(tilt)
                rx = ex*math.cos(tilt) + ey*math.sin(tilt)
                Ve.append(np.array([sx*(P['EAR_X'] + rx), P['EAR_Y'] + ry, P['EAR_Z'] + ez]))
        for si in range(rings):
            for j in range(m):
                a0 = si*m+j; a1 = si*m+(j+1) % m
                b0 = (si+1)*m+j; b1 = (si+1)*m+(j+1) % m
                if sx > 0:
                    Fe.append((a0, a1, b1, b0))
                else:
                    Fe.append((b0, b1, a1, a0))
        ci = len(Ve)
        Ve.append(np.array([sx*(P['EAR_X'] - 0.0035), P['EAR_Y'], P['EAR_Z']]))
        base = (rings)*m
        for j in range(m):
            if sx > 0:
                Fe.append((ci, base+j, base+(j+1) % m))
            else:
                Fe.append((ci, base+(j+1) % m, base+j))
        parts.append((np.array(Ve), Fe, 'skin', True, 'ear'))

    # ---------------- neck
    Vn = []; Fn = []
    rings = 6; m = 32
    for s in range(rings+1):
        u = s/rings
        z = P['NECK_TOP'] + (P['NECK_BOT']-P['NECK_TOP'])*u
        r = P['NECK_R']*(0.94 + 0.16*u)
        for j in range(m):
            a = 2*math.pi*j/m
            Vn.append(np.array([r*math.cos(a), r*math.sin(a)*1.10 + 0.017, z]))
    for s in range(rings):
        for j in range(m):
            a0 = s*m+j; a1 = s*m+(j+1) % m
            b0 = (s+1)*m+j; b1 = (s+1)*m+(j+1) % m
            Fn.append((b0, b1, a1, a0))
    parts.append((np.array(Vn), Fn, 'skin', True, 'neck'))

    return parts

# ---------------------------------------------------------------- assemble
parts = build()
mats = {
    'skin': ((0.84, 0.63, 0.50, 1), 0.55, None),
    'sclera': ((0.93, 0.92, 0.90, 1), 0.25, None),
    'iris': ((0.20, 0.105, 0.055, 1), 0.18, None),
    'pupil': ((0.03, 0.02, 0.015, 1), 0.15, None),
    'highlight': ((1, 1, 1, 1), 0.05, None),
    'lash': ((0.045, 0.028, 0.020, 1), 0.5, None),
    'brow': ((0.16, 0.095, 0.055, 1), 0.6, None),
    'nostril': ((0.32, 0.16, 0.12, 1), 0.6, None),
    'mouthin': ((0.20, 0.045, 0.045, 1), 0.7, None),
    'teeth': ((0.96, 0.95, 0.93, 1), 0.25, None),
    'lip': ((0.86, 0.38, 0.40, 1), 0.35, None),
    'crease': ((0.62, 0.40, 0.32, 1), 0.55, None),
    'lidrim': ((0.78, 0.55, 0.45, 1), 0.5, None),
    'seam': ((0.55, 0.22, 0.22, 1), 0.5, None),
    'hair': ((0.105, 0.062, 0.038, 1), 0.42, None),
}
mat_names = list(mats.keys())
verts = []; faces = []; mat_idx = []; smooth = []
ranges = {}
for V, F, m, sm, grp in parts:
    off = len(verts)
    verts.extend([tuple(p) for p in V])
    for f in F:
        faces.append(tuple(int(i)+off for i in f))
        mat_idx.append(mat_names.index(m))
        smooth.append(sm)
    ranges.setdefault(grp, []).append((off, len(verts)))

bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new("HeadMesh")
me.from_pydata(verts, [], faces)
me.validate(verbose=False)
me.update()
for i, poly in enumerate(me.polygons):
    poly.material_index = mat_idx[i]
    poly.use_smooth = smooth[i]
# vertex colours: skin tone with blush and a little shading
skin = np.array([0.86, 0.645, 0.515])
co_all = np.array([v.co[:] for v in me.vertices])
vcol = np.ones((len(me.vertices), 4))
vcol[:, :3] = skin
for sx in (1, -1):
    c = np.array([sx*0.055, -0.082, 0.062])
    d = np.linalg.norm(co_all - c, axis=1)
    g = np.exp(-(d/0.021)**2)
    vcol[:, 0] -= 0.10*g; vcol[:, 1] -= 0.24*g; vcol[:, 2] -= 0.20*g
for sx in (1, -1):
    c = np.array([sx*P['EYE_X'], -0.075, P['EYE_Z']+0.004])
    d = np.linalg.norm(co_all - c, axis=1)
    g = np.exp(-(d/0.016)**2)
    vcol[:, 0] -= 0.06*g; vcol[:, 1] -= 0.10*g; vcol[:, 2] -= 0.09*g
ca = me.color_attributes.new(name="Col", type='FLOAT_COLOR', domain='POINT')
ca.data.foreach_set("color", vcol.ravel())

for name in mat_names:
    col, rough, _ = mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = col
    if name == 'skin':
        nt = m.node_tree
        attr = nt.nodes.new("ShaderNodeVertexColor"); attr.layer_name = "Col"
        nt.links.new(attr.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    b.inputs["Roughness"].default_value = rough
    if name == 'highlight':
        b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
        b.inputs["Emission Strength"].default_value = 0.35
    m.diffuse_color = col
    me.materials.append(m)
ob = bpy.data.objects.new("Head", me)
bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob
ob.select_set(True)

# UVs
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
try:
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.004)
except Exception as e:
    print("UV FAIL", e)
bpy.ops.object.mode_set(mode='OBJECT')

# Smile shape key: open the mouth, raise corners, squint slightly
mouth_v = [i for a, b in ranges.get('mouth', []) for i in range(a, b)]
ob.shape_key_add(name="Basis")
sk = ob.shape_key_add(name="Smile", from_mix=False)
co = np.array([v.co[:] for v in me.vertices])
for i in mouth_v:
    x, y, z = co[i]
    zc = P['MOUTH_Z']
    s = np.clip(abs(x)/P['MOUTH_W'], 0, 1)
    # widen, raise corners, open
    x2 = x*1.10
    z2 = z + (z - zc)*(0.55 if z < zc else 0.9) + P['MOUTH_SMILE']*0.55*(s*s)
    sk.data[i].co = (x2, y-0.0006, z2)
for v in me.vertices:
    pass

print("TRIS", sum(len(p.vertices)-2 for p in me.polygons), "VERTS", len(me.vertices))

# export
glb = os.path.join(OUTDIR, "head_%s.glb" % TAG)
bpy.ops.object.select_all(action='DESELECT')
ob.select_set(True)
bpy.context.view_layer.objects.active = ob
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True,
                          export_normals=True, export_texcoords=True,
                          export_morph=True, export_morph_normal=False,
                          export_vertex_color='MATERIAL', export_apply=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTDIR, "head_%s.blend" % TAG))
print("WROTE", glb)
