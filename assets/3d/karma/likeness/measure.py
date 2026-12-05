#!/usr/bin/env python3
"""python3 measure.py landmarks.json -> likeness_<iter>.json, overlay_<iter>.png (lines only, no photo pixels), table.
Each side is rotated about its pupil midpoint so the pupil line is horizontal (removes head roll), then all
lengths are divided by that side's IPD. Vertical positions are measured down from the eye line."""
import json,sys,math,numpy as np
from PIL import Image,ImageDraw
L=json.load(open(sys.argv[1]));T=json.load(open('targets.json'))['landmarks']
def norm(d):
    pl,pr=np.array(d['pupilL']),np.array(d['pupilR']);mid=(pl+pr)/2;v=pr-pl;ipd=np.hypot(*v);a=-math.atan2(v[1],v[0])
    R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])
    P=lambda k:(R@(np.array(d[k])-mid))/ipd
    m={}
    m['roll_deg']=-math.degrees(a);m['ipd_px']=ipd
    m['eye_width']=d['eyeL_outer'] and (np.hypot(*(np.array(d['eyeL_outer'])-d['eyeL_inner']))+np.hypot(*(np.array(d['eyeR_outer'])-d['eyeR_inner'])))/2/ipd
    m['eye_height']=d['eye_height_px']/ipd;m['nose_width']=d['nose_width_px']/ipd
    m['nose_tip_below_eyes']=P('nose_tip')[1]
    m['mouth_width']=np.hypot(*(np.array(d['mouthL'])-d['mouthR']))/ipd
    m['mouth_below_eyes']=(P('mouthL')[1]+P('mouthR')[1])/2
    m['lip_height']=abs(P('lip_bottom')[1]-P('lip_top')[1]);m['chin_below_eyes']=P('chin')[1]
    m['jaw_width_mouth_lvl']=abs(P('jawR')[0]-P('jawL')[0]);m['cheek_width']=abs(P('cheekR')[0]-P('cheekL')[0])
    m['hairline_above_eyes']=-P('hairline')[1]
    ex=lambda y:(R@(np.array([d['hairline'][0],y])-mid))[1]/ipd
    m['ear_top_below_eyes']=ex(d['ear_top_px_y']);m['ear_bottom_below_eyes']=ex(d['ear_bottom_px_y'])
    m['face_w_over_h']=m['cheek_width']/(m['chin_below_eyes']+m['hairline_above_eyes'])
    pts={k:P(k) for k in d if isinstance(d[k],list) and len(d[k])==2}
    return m,pts
mr,pr=norm(L['ref']);mm,pm=norm(L['model'])
json.dump({'ref':mr,'model':mm},open(f"likeness_{L['iteration']}.json",'w'),indent=1,default=float)
json.dump({k:float(v) for k,v in mm.items()},open('/tmp/model_vals.json','w'))
print('roll deg ref %.1f model %.1f | IPD px ref %.1f model %.1f'%(mr['roll_deg'],mm['roll_deg'],mr['ipd_px'],mm['ipd_px']))
tot=ws=0
print(f"{'landmark':24}{'ref':>8}{'model':>8}  {'err IPD':>8} {'err %':>7} {'score':>6} w")
for k,t in T.items():
    if t['ref'] is None: print(f"{k:24}{'n/a':>8}{'n/a':>8}  not measurable from frontal photo");continue
    r=mr[k];m=mm[k];e=m-r;s=max(0,1-abs(e)/(3*t['tol']));tot+=s*t['w'];ws+=t['w']
    print(f"{k:24}{r:8.3f}{m:8.3f}  {e:+8.3f} {100*e/abs(r) if r else 0:+6.0f}% {100*s:6.0f} {t['w']}")
print(f"\nLIKENESS SCORE {L['iteration']}: {100*tot/ws:.1f}%")
# overlay: IPD-normalized, 250px per IPD, origin eye midpoint at (500,400)
im=Image.new('RGB',(1000,1000),'white');d=ImageDraw.Draw(im);S=250
def Q(p):return (500+p[0]*S,400+p[1]*S)
for pts,col in((pr,(220,30,30)),(pm,(30,60,220))):
    for a,b in(('cheekL','jawL'),('jawL','chin'),('chin','jawR'),('jawR','cheekR')):d.line([Q(pts[a]),Q(pts[b])],fill=col,width=3)
    d.line([Q(pts['eyeL_outer']),Q(pts['eyeL_inner'])],fill=col,width=3);d.line([Q(pts['eyeR_inner']),Q(pts['eyeR_outer'])],fill=col,width=3)
    d.line([Q(pts['mouthL']),Q(pts['lip_bottom']),Q(pts['mouthR']),Q(pts['lip_top']),Q(pts['mouthL'])],fill=col,width=3)
    nt=Q(pts['nose_tip']);d.ellipse([nt[0]-6,nt[1]-6,nt[0]+6,nt[1]+6],outline=col,width=3)
    for k in('pupilL','pupilR'):
        q=Q(pts[k]);d.ellipse([q[0]-5,q[1]-5,q[0]+5,q[1]+5],fill=col)
    hl=Q(pts['hairline']);d.line([(hl[0]-40,hl[1]),(hl[0]+40,hl[1])],fill=col,width=3)
d.line([(0,400),(1000,400)],fill=(190,190,190));d.text((10,10),'RED = reference (avatar photo, lines only)   BLUE = model B33b   frame: eye-line horizontal, 1 IPD = 250 px, origin = pupil midpoint',fill=(0,0,0))
im.save(f"overlay_{L['iteration']}.png")
