import json, math
import numpy as np

d = json.load(open("landmarks_v3.json"))
lm = np.array([[p["x1000"], p["y1000"]] for p in d["landmarks"]])  # 478x2
z = np.array([p["z"] for p in d["landmarks"]])

# --- iris size (landmarks 468-472 right eye, 473-477 left eye) ---
for name, idxs in [("iris R", range(468,473)), ("iris L", range(473,478))]:
    pts = lm[list(idxs)]
    c = pts.mean(axis=0)
    r = np.linalg.norm(pts - c, axis=1).mean()
    print(f"{name}: centre {c.round(1)} mean radius {r:.1f} units -> diameter {2*r:.1f}")

# --- tilt from pupils ---
pr, pl = lm[468:473].mean(axis=0), lm[473:478].mean(axis=0)
print("pupils R", pr.round(1), "L", pl.round(1))
ang = math.atan2(pl[1]-pr[1], pl[0]-pr[0])  # y down; negative = left eye higher
print(f"pupil-line tilt: {math.degrees(ang):.2f} deg")
centre = (pr+pl)/2
# de-rotate by -ang around centre (rotate points so pupil line is horizontal)
ca, sa = math.cos(-ang), math.sin(-ang)
R = np.array([[ca, -sa],[sa, ca]])
lm2 = (lm - centre) @ R.T + centre
pr2, pl2 = lm2[468:473].mean(axis=0), lm2[473:478].mean(axis=0)
print("de-rotated pupils R", pr2.round(1), "L", pl2.round(1))

# --- face frame (grounding hairline, MP chin/cheeks) ---
hair_y = 102.6   # visual grounding, top centre of hairline
chin = lm2[152]
cx = (pr2[0]+pl2[0])/2
face_h = chin[1]-hair_y
cheekL, cheekR = lm2[234], lm2[454]
face_w = cheekR[0]-cheekL[0]
print(f"face centre x={cx:.1f} hairline y={hair_y} chin y={chin[1]:.1f} face_h={face_h:.1f} cheek {cheekL[0]:.1f}..{cheekR[0]:.1f} face_w={face_w:.1f} w/h={face_w/face_h:.3f}")
SCALE = 0.185/face_h
print(f"scale: 1 unit = {SCALE:.6f} m")
def M(i):
    """landmark -> mesh (x,y) metres, de-rotated"""
    x, y = lm2[i]
    return ((x-cx)*SCALE, 0.193-(y-hair_y)*SCALE)
def show(name, idxs):
    if isinstance(idxs, int): idxs=[idxs]
    pts=[M(i) for i in idxs]
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    print(f"  {name:28s} x {np.mean(xs):+.4f} (range {min(xs):+.4f}..{max(xs):+.4f})  y {np.mean(ys):.4f} (range {min(ys):.4f}..{max(ys):.4f})")
show("pupil R", range(468,473)); show("pupil L", range(473,478))
show("eye outer R (33)", 33); show("eye inner R (133)", 133)
show("eye inner L (362)", 362); show("eye outer L (263)", 263)
show("eye upper R", [159,160,161]); show("eye lower R", [145,146,153])
show("eye upper L", [386,387,388]); show("eye lower L", [374,373,390])
show("brow inner R (105)", 105); show("brow outer R (70)", 70)
show("brow inner L (336)", 336); show("brow outer L (300)", 300)
show("nose bridge (168,6)", [168,6]); show("nose tip (1)", 1); show("nose base (2)", 2)
show("nostril R (98)", 98); show("nostril L (327)", 327)
show("nose wing R (129)", 129); show("nose wing L (358)", 358)
show("mouth corner R (61)", 61); show("mouth corner L (291)", 291)
show("mouth centre (0)", 0); show("upper lip (13)", 13); show("lower lip (14)", 14)
show("chin (152)", 152); show("cheek R (234)", 234); show("cheek L (454)", 454)
show("jaw R (127)", 127); show("jaw L (356)", 356)
show("jaw R2 (132)", 132); show("jaw L2 (361)", 361)
show("chin side R (58)", 58); show("chin side L (288)", 288)
# ratios
ew = (abs(M(33)[0]-M(133)[0]) + abs(M(362)[0]-M(263)[0]))/2
print(f"eye width {ew:.4f} m  /face_w {ew/(face_w*SCALE):.3f}")
print(f"pupil spacing {(pl2[0]-pr2[0])*SCALE:.4f} m /face_w {(pl2[0]-pr2[0])/face_w:.3f}")
print(f"mouth smile width {abs(M(291)[0]-M(61)[0]):.4f} /face_w {abs(M(291)[0]-M(61)[0])/(face_w*SCALE):.3f}")
print(f"nose width {abs(M(327)[0]-M(98)[0]):.4f} /face_w {abs(M(327)[0]-M(98)[0])/(face_w*SCALE):.3f}")
print(f"mouth->chin {(chin[1]-lm2[0][1])*SCALE:.4f} /face_h {(chin[1]-lm2[0][1])/face_h:.3f}")
print(f"eye-line frac {(pr2[1]+pl2[1])/2} -> {(((pr2[1]+pl2[1])/2-hair_y)/face_h):.3f}")
print(f"jaw width {(lm2[356][0]-lm2[127][0])*SCALE:.4f} jaw/cheek {(lm2[356][0]-lm2[127][0])/face_w:.3f}")
np.save("landmarks_derotated_v3.npy", lm2)
json.dump({"centre": centre.tolist(), "tilt_deg": math.degrees(ang),
           "hair_y": hair_y, "face_h": float(face_h), "face_w": float(face_w),
           "cx": float(cx), "scale": float(SCALE)},
          open("landmark_frame_v3.json","w"), indent=1)
print("saved landmarks_derotated_v3.npy + landmark_frame_v3.json")
