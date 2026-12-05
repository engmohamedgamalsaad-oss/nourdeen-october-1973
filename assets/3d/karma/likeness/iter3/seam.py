import numpy as np,ortho,model_info as mi
from scipy import ndimage
def uvmap():
    enc=np.zeros((1024,1024,3),np.uint8);X,Y=np.meshgrid(np.arange(1024),np.arange(1024))
    enc[...,0]=X%256;enc[...,1]=(X//256)+4*(Y//256);enc[...,2]=Y%256
    ortho.TEX={i:enc for i in range(6)}
    im,_,_=ortho.render('front',None,textured=True);ortho.TEX=None
    x=im[...,0].astype(int)+256*(im[...,1].astype(int)%4);y=im[...,2].astype(int)+256*(im[...,1].astype(int)//4)
    return x,y
def seam_strength(im,pid):
    p1=pid==1;edge=p1&ndimage.binary_dilation(pid==0,iterations=1)&~ndimage.binary_erosion(p1)
    out=ndimage.binary_dilation(p1,iterations=2)&~p1&(pid==0)
    a=im[edge].astype(float);b=im[out].astype(float)
    # per-edge-pixel nearest outside pixel colour difference
    idx=ndimage.distance_transform_edt(~out,return_distances=False,return_indices=True)
    nb=im[idx[0][edge],idx[1][edge]].astype(float)
    return float(np.abs(a-nb).mean()),int(edge.sum())
def feather(t1,F=14):
    im,_,_=ortho.render('front',None,textured=True);_,pid,_=ortho.render('front')
    im0,_,_=ortho.render('front',{0},textured=True);x,y=uvmap()
    lab,n=ndimage.label(pid==0);sz=ndimage.sum(pid==0,lab,range(1,n+1));big0=np.isin(lab,[i+1 for i,z in enumerate(sz) if z>5000])
    p1=pid==1;d=ndimage.distance_transform_edt(p1)  # px from patch boundary (inside)
    band=p1&(d<=F)&(d>0)
    # only near prim0 (not buried boundary): prim0 pixels within F+4
    near0=ndimage.binary_dilation(pid==0,iterations=1) # all prim0 neighbours
    dist0=ndimage.distance_transform_edt(~big0)
    band&=dist0<=F
    a=(d/F).clip(0,1);a=a*a*(3-2*a)
    ni=ndimage.distance_transform_edt(~big0,return_distances=False,return_indices=True);tgt=im0[ni[0],ni[1]].astype(float);cur=im.astype(float)
    new=cur*a[...,None]+tgt*(1-a[...,None])
    ys,xs=np.nonzero(band);valid=(tgt[ys,xs].sum(1)>0)  # prim0 present
    ys,xs=ys[valid],xs[valid]
    acc=np.zeros(t1.shape);cnt=np.zeros(t1.shape[:2])
    tx=x[ys,xs].clip(0,1023);ty=y[ys,xs].clip(0,1023)
    np.add.at(acc,(ty,tx),new[ys,xs]);np.add.at(cnt,(ty,tx),1)
    hit=cnt>0;out=t1.astype(float).copy();out[hit]=acc[hit]/cnt[hit,None]
    return out,int(band.sum()),seam_strength(im,pid)
