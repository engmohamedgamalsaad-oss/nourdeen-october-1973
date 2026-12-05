import numpy as np,blink,gon,model_info as mi
from scipy import ndimage
from PIL import Image,ImageDraw
def eyeUV(side,size=1024):
    pr=mi.j['meshes'][0]['primitives'][2];v=mi.acc(pr['attributes']['POSITION']).astype(float);uv=mi.acc(pr['attributes']['TEXCOORD_0']).astype(float);ix=mi.acc(pr['indices'])[:,0].reshape(-1,3)
    im=Image.new('L',(size,size),0);d=ImageDraw.Draw(im);cx=np.median(v[:,0])
    for t in ix:
        if (v[t,0].mean()<cx)==(side=='L'):d.polygon([(uv[k,0]%1*size,uv[k,1]%1*size) for k in t],fill=255)
    return np.array(im)>0
def measure(W=(1,1)):
    im,pid=blink.render_blink(W);m=pid==2;res={}
    lab,n=ndimage.label(m);sizes=ndimage.sum(m,lab,range(1,n+1));
    comps=[i+1 for i in np.argsort(sizes)[::-1][:2]]
    for c in comps:
        mm=lab==c;xs=np.nonzero(mm)[1].mean();side='L' if xs<np.median(np.nonzero(m)[1]) else 'R'
        ring=ndimage.binary_dilation(mm,iterations=22)&~ndimage.binary_dilation(mm,iterations=6)&((pid==0)|(pid==1))
        sk=gon.skin(im)&ring&(im.astype(int).sum(2)>330)
        res[side]=dict(lid=np.median(im[mm].astype(float),0),ring=np.median(im[sk].astype(float),0),npx=int(mm.sum()),nring=int(sk.sum()),cx=float(xs))
    return res
if __name__=='__main__':
    r=measure();
    for k,v in r.items():print(k,v)
