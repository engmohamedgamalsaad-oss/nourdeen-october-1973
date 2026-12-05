import bpy, sys, math
import numpy as np
argv=sys.argv[sys.argv.index("--")+1:]
src,dst,dmax=argv[0],argv[1],float(argv[2])
bpy.ops.wm.open_mainfile(filepath=src)
h=bpy.data.objects["Head"]
def ss(t):
    t=max(0.0,min(1.0,t)); return t*t*(3-2*t)
for v in h.data.vertices:
    w=h.matrix_world @ v.co
    ax=abs(w.x)
    wx=ss((ax-0.060)/0.012)
    wz=ss((w.z-0.054)/0.010)*ss((0.111-w.z)/0.010)
    wy=ss((w.y-(-0.002))/0.008)
    wgt=wx*wz*wy
    if wgt<=0.0: continue
    w.x -= (1 if w.x>0 else -1)*dmax*wgt
    v.co=w
h.matrix_world.identity()
P=np.array([v.co[:] for v in h.data.vertices])
e=P[np.abs(P[:,0])>0.062]
print("EAR after: verts %d |x|max %.4f z %.4f..%.4f"%(len(e),np.abs(e[:,0]).max(),e[:,2].min(),e[:,2].max()))
bpy.ops.wm.save_as_mainfile(filepath=dst); print("WROTE",dst)
