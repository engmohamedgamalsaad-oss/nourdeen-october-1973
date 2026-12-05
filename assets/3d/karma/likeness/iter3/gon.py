import numpy as np,colorsys
from PIL import Image
def skin(a):
    a=a.astype(float)/255;mx=a.max(-1);mn=a.min(-1);s=(mx-mn)/(mx+1e-6);r,g,b=a[...,0],a[...,1],a[...,2]
    return (r>=g)&(g>=b-0.02)&(s>0.12)&(s<0.75)&(mx>0.40)
def scan(img,x0,y0,d,band=6):
    """RULE: from the mouth corner (x0,y0) scan horizontally outward (d=-1 left,+1 right) along rows y0-band..y0+band;
    gonion x = first position where 5 consecutive px are non-skin (fixed classifier). median over rows."""
    S=skin(img);xs=[]
    for y in range(int(y0)-band,int(y0)+band+1):
        x=int(x0);run=0;found=None
        while 0<=x<img.shape[1]:
            run=run+1 if not S[y,x] else 0
            if run>=5: found=x-4*d*-1 if False else x-d*4;break
            x+=d
        if found is not None:xs.append(found)
    return float(np.median(xs)) if xs else None
