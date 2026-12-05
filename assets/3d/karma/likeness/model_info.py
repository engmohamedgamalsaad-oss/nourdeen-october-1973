import json,struct,numpy as np,sys
P='/downloads/karma_hyper3d_fullbody_MOBILE_EXPERIMENT_NOT_FINAL_B33b-4efde285.glb'
b=open(P,'rb').read();jl,_=struct.unpack('<II',b[12:20]);j=json.loads(b[20:20+jl]);bin=b[20+jl+8:]
def acc(i):
    a=j['accessors'][i];bv=j['bufferViews'][a['bufferView']]
    n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];dt={5126:'f4',5123:'u2',5125:'u4',5121:'u1'}[a['componentType']]
    off=bv.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(bin,dtype=dt,count=a['count']*n,offset=off).reshape(a['count'],n)
def worldpos():
    N=j['nodes'];par={}
    for i,n in enumerate(N):
        for c in n.get('children',[]):par[c]=i
    def M(n):
        if 'matrix' in n:return np.array(n['matrix']).reshape(4,4).T
        T=np.eye(4);T[:3,3]=n.get('translation',[0,0,0]);x,y,z,w=n.get('rotation',[0,0,0,1])
        R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
        T[:3,:3]=R*np.array(n.get('scale',[1,1,1]));return T
    out={}
    for i,n in enumerate(N):
        m=M(n);k=i
        while k in par:k=par[k];m=M(N[k])@m
        out[n.get('name',i)]=m[:3,3]
    return out
if __name__=='__main__':
    W=worldpos()
    for k in['eye.L','eye.R','jaw','Head','Neck']:print(k,W[k])
    for pi,pr in enumerate(j['meshes'][0]['primitives']):
        v=acc(pr['attributes']['POSITION']);m=j['materials'][pr['material']]
        hv=v[v[:,1]>1.5]
        print(pi,m.get('name'),len(v),'head verts',len(hv),(hv.min(0).round(3),hv.max(0).round(3)) if len(hv) else '')
