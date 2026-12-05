#!/usr/bin/env python3
"""Ortho z-buffer renderer of B33b bind pose (no skin), flat-shaded, primitives colour-coded or grey.
Camera: orthographic, view dir -Z (front, camera at +Z) or -X (side, camera at +X, +Z points screen-left... see CAM).
Frame (fixed, documented): CAM[view] = centre (cx,cy) in model units, half_height in model units, size px.
Returns image array and mapping fn model->px: px=(x-cx)/hh*size/2+size/2 ; py=size/2-(y-cy)/hh*size/2"""
import numpy as np,sys
from PIL import Image
from model_info import j,acc
SIZE=1000
CAM={'front':dict(cx=0.03,cy=1.55,hh=0.30,axis='x',sign=1,depth='z'),
     'side': dict(cx=0.0,cy=1.55,hh=0.30,axis='z',sign=1,depth='x')}
def tris():
    out=[];off=0
    for pi,pr in enumerate(j['meshes'][0]['primitives']):
        v=acc(pr['attributes']['POSITION']).astype(float);ix=acc(pr['indices'])[:,0].reshape(-1,3)
        out.append((pi,v,ix,acc(pr['attributes']['TEXCOORD_0']).astype(float)))
    return out
import io
def textures():
    from PIL import Image
    import struct
    out={}
    for pi,pr in enumerate(j['meshes'][0]['primitives']):
        m=j['materials'][pr['material']];t=m['pbrMetallicRoughness'].get('baseColorTexture')
        if t is None: out[pi]=None;continue
        im=j['images'][j['textures'][t['index']]['source']];bv=j['bufferViews'][im['bufferView']]
        from model_info import bin as B
        out[pi]=np.array(Image.open(io.BytesIO(B[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']])).convert('RGB'))
    return out
TEX=None
def render(view,prims=None,color=True,textured=False):
    global TEX
    if textured and TEX is None: TEX=textures()
    c=CAM[view];ai={'x':0,'y':1,'z':2}[c['axis']];di={'x':0,'z':2}[c['depth']]
    H=np.zeros((SIZE,SIZE),float)-1e9;img=np.zeros((SIZE,SIZE,3),np.uint8);pid=np.full((SIZE,SIZE),-1)
    cols=[(230,190,160),(255,80,80),(80,160,255),(90,60,40),(200,170,140),(200,120,120)]
    for pi,v,ix,uv in tris():
        if prims is not None and pi not in prims:continue
        u=(v[:,ai]-c['cx'])*c['sign']/c['hh']*SIZE/2+SIZE/2;w=SIZE/2-(v[:,1]-c['cy'])/c['hh']*SIZE/2;d=v[:,di]
        for t in ix:
            xs=u[t];ys=w[t]
            if ys.max()<0 or ys.min()>=SIZE or xs.max()<0 or xs.min()>=SIZE:continue
            x0,x1=int(max(0,xs.min())),int(min(SIZE-1,xs.max()));y0,y1=int(max(0,ys.min())),int(min(SIZE-1,ys.max()))
            X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
            dd=(ys[1]-ys[2])*(xs[0]-xs[2])+(xs[2]-xs[1])*(ys[0]-ys[2])
            if abs(dd)<1e-9:continue
            l1=((ys[1]-ys[2])*(X-xs[2])+(xs[2]-xs[1])*(Y-ys[2]))/dd;l2=((ys[2]-ys[0])*(X-xs[2])+(xs[0]-xs[2])*(Y-ys[2]))/dd;l3=1-l1-l2
            m=(l1>=-1e-6)&(l2>=-1e-6)&(l3>=-1e-6);z=l1*d[t[0]]+l2*d[t[1]]+l3*d[t[2]]
            sub=H[y0:y1+1,x0:x1+1];upd=m&(z>sub);sub[upd]=z[upd]
            if textured and TEX.get(pi) is not None:
                T=TEX[pi];uu=l1*uv[t[0],0]+l2*uv[t[1],0]+l3*uv[t[2],0];vv=l1*uv[t[0],1]+l2*uv[t[1],1]+l3*uv[t[2],1]
                ti=np.clip((uu%1*T.shape[1]).astype(int),0,T.shape[1]-1);tj=np.clip((vv%1*T.shape[0]).astype(int),0,T.shape[0]-1)
                img[y0:y1+1,x0:x1+1][upd]=T[tj,ti][upd]
            else: img[y0:y1+1,x0:x1+1][upd]=(cols[pi] if color else (200,200,200));pid[y0:y1+1,x0:x1+1][upd]=pi
    return img,pid,H
def px(view,x,y,z=0):
    c=CAM[view];a={'x':x,'z':z}[c['axis']];return ((a-c['cx'])*c['sign']/c['hh']*SIZE/2+SIZE/2, SIZE/2-(y-c['cy'])/c['hh']*SIZE/2)
if __name__=='__main__':
    for v in('front','side'):
        for tag,pr in(('nohair',{0,1,2,4,5}),('hair',None)):
            im,_,_=render(v,pr,textured=True);Image.fromarray(im).save(f'/downloads/harness/tex_{v}_{tag}.png')
        im,pid,H=render(v);Image.fromarray(im).save(f'/downloads/harness/render_{v}.png');np.save(f'/tmp/pid_{v}.npy',pid);np.save(f'/tmp/depth_{v}.npy',H)
