import json, math
from PIL import Image, ImageDraw

d = json.load(open("landmarks_v3.json"))
lm = d["landmarks"]  # 0..477, x1000/y1000 in full-image space
def P(i): return (lm[i]["x1000"], lm[i]["y1000"])

# --- overlay on the face crop ---
im = Image.open("reference_face_crop_v3.png").convert("RGB")
W, H = im.size
# crop box in 0-1000: x 395..620, y 85..300 of 1236x1272
def to_crop(x1000, y1000):
    px = (x1000/1000*1236 - 395/1000*1236) / (225/1000*1236) * W
    py = (y1000/1000*1272 - 85/1000*1272) / (215/1000*1272) * H
    return px, py
draw = ImageDraw.Draw(im)
KEY = {10:"hairline",152:"chin",234:"cheekL",454:"cheekR",33:"eyeOutR",133:"eyeInR",
       362:"eyeOutL",263:"eyeInL",1:"noseTip",2:"noseBase",61:"mouthR",291:"mouthL",
       13:"upLip",14:"loLip",0:"mouthC",105:"browInR?",52:"brow?",70:"browL",
       55:"browR",285:"browL2",296:"browR2",168:"noseBridge",6:"noseBridge2",
       127:"jawL",356:"jawR",132:"jawL2",361:"jawR2"}
for i,(x,y) in enumerate([(p["x1000"],p["y1000"]) for p in lm[:468]]):
    cx,cy = to_crop(x,y)
    r = 2 if i in KEY else 1
    col = (255,0,0) if i in KEY else (0,180,255)
    draw.ellipse([cx-r,cy-r,cx+r,cy+r], fill=col)
for i,name in KEY.items():
    cx,cy = to_crop(*P(i))
    draw.text((cx+3,cy-6), f"{i}:{name}", fill=(255,0,0))
im = im.resize((W*3, H*3), Image.LANCZOS)
im.save("landmarks_overlay_v3.png")
print("overlay saved")

# --- ratios from MediaPipe (0-1000 space) ---
hair = P(10); chin = P(152)
face_h = chin[1]-hair[1]
cheekL, cheekR = P(234), P(454)
face_w = cheekR[0]-cheekL[0]
print(f"face height (hairline->chin) = {face_h:.1f}  face width = {face_w:.1f}  w/h = {face_w/face_h:.3f} (v2: 0.968)")
def dist(a,b): return math.hypot(a[0]-b[0], a[1]-b[1])
eor, eir = P(33), P(133)   # image-left eye (subject right)
eol, eil = P(362), P(263) # image-right eye (subject left)
ew_r = dist(eor,eir); ew_l = dist(eol,eil)
print(f"eye widths: R {ew_r:.1f} L {ew_l:.1f}  avg/face_w = {(ew_r+ew_l)/2/face_w:.3f} (v2: 0.208)")
print(f"inter-eye gap (inner corners) = {eil[0]-eir[0]:.1f}  gap/eye_w = {(eil[0]-eir[0])/((ew_r+ew_l)/2):.3f} (v2: 1.159)")
# eye centres: average of iris landmarks 468-472 (right eye) and 473-477 (left eye)
def iris_c(idxs):
    xs=[lm[i]["x1000"] for i in idxs]; ys=[lm[i]["y1000"] for i in idxs]
    return (sum(xs)/len(xs), sum(ys)/len(ys))
cr = iris_c(range(468,473)); cl = iris_c(range(473,478))
print(f"pupil centres: R {cr} L {cl}  spacing/face_w = {(cl[0]-cr[0])/face_w:.3f} (v2: 0.443)")
print(f"eye-line height frac = {((cr[1]+cl[1])/2 - hair[1])/face_h:.3f} (v2: 0.463)")
nose_w = dist(P(98), P(327))
print(f"nose width = {nose_w:.1f}  /face_w = {nose_w/face_w:.3f} (v2: 0.169)")
mouth_w = dist(P(61), P(291))
print(f"mouth width (smiling, as photographed) = {mouth_w:.1f}  /face_w = {mouth_w/face_w:.3f} (v2 smile: 0.389)")
print(f"mouth->chin = {chin[1]-(P(61)[1]+P(291)[1])/2:.1f}  /face_h = {(chin[1]-(P(61)[1]+P(291)[1])/2)/face_h:.3f} (v2: 0.164)")
jawL, jawR = P(127), P(356)
print(f"jaw width (idx 127/356) = {jawR[0]-jawL[0]:.1f}  jaw/cheek = {(jawR[0]-jawL[0])/face_w:.3f} (v2: 0.978)")
# brow: inner 105/55? MediaPipe brow: right brow 70,63,105,66,107 ; left brow 336,296,334,293,300
print("brow inner R idx105:", P(105), " brow inner L idx336:", P(336))
print("brow outer R idx70:", P(70), " brow outer L idx300:", P(300))
print("nose tip:", P(1), " nose bridge idx168:", P(168), " idx6:", P(6))
