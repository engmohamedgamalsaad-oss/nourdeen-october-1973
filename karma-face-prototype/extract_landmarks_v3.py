"""Karma face v3 — Step 1: extract MediaPipe Face Landmarker landmarks (468)
from the reference front photo, LOCALLY, CPU only, no upload.

The photo is used for MEASUREMENTS ONLY (landmark coordinates). No pixel
copy, no texture, no projection onto the mesh.

Crop: same face crop as build_head.py (x 395..620, y 85..300 in 0-1000
coords of the full image). Output: landmarks_v3.json in this folder.
"""
import json
import os

import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REF = "/home/hatch/workspace/user/files/grok_image_1793818452434_0_0_lbwr.jpg"
MODEL = "/tmp/face_landmarker.task"
CROP = (395, 85, 620, 300)  # 0-1000 coords, x0,y0,x1,y1
OUT = os.path.join(HERE, "landmarks_v3.json")

im = Image.open(REF).convert("RGB")
W, H = im.size
print("reference size:", W, H)
x0 = int(CROP[0] / 1000 * W)
y0 = int(CROP[1] / 1000 * H)
x1 = int(CROP[2] / 1000 * W)
y1 = int(CROP[3] / 1000 * H)
crop = im.crop((x0, y0, x1, y1))
crop_path = os.path.join(HERE, "reference_face_crop_v3.png")
crop.save(crop_path)
print("face crop saved:", crop_path, crop.size)

options = vision.FaceLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path=MODEL),
    running_mode=vision.RunningMode.IMAGE,
    num_faces=1,
)
landmarker = vision.FaceLandmarker.create_from_options(options)
mp_image = mp.Image.create_from_file(crop_path)
result = landmarker.detect(mp_image)
print("faces detected:", len(result.face_landmarks))
assert len(result.face_landmarks) == 1, "expected exactly 1 face"
lm = result.face_landmarks[0]
print("landmarks:", len(lm))
# Newer face_landmarker.task returns 478: the classic 468 + 10 iris
# landmarks (468-477). We keep all, and use 0-467 as the face mesh.
assert len(lm) in (468, 478)

cw, ch = crop.size
pts = []
for p in lm:
    # crop-relative 0..1, then full-image 0..1000 coords
    fx = (x0 + p.x * cw) / W * 1000.0
    fy = (y0 + p.y * ch) / H * 1000.0
    pts.append({"x_crop": p.x, "y_crop": p.y, "z": p.z,
                "x1000": fx, "y1000": fy})

data = {
    "source": "grok_image_1793818452434_0_0_lbwr.jpg (face crop only)",
    "method": "MediaPipe Face Landmarker (face_landmarker.task, float16), "
              "local CPU, no upload",
    "crop_1000": list(CROP),
    "image_size": [W, H],
    "crop_size_px": [cw, ch],
    "n_landmarks": len(pts),
    "landmarks": pts,
}
with open(OUT, "w") as f:
    json.dump(data, f, indent=1)
print("wrote", OUT)

# quick sanity: face bounding landmarks in 0-1000 space
def show(idx, name):
    p = pts[idx]
    print(f"  {name:28s} idx {idx:3d}  x={p['x1000']:6.1f} y={p['y1000']:6.1f} z={p['z']:+.4f}")

show(10, "forehead top (hairline)")
show(152, "chin bottom")
show(234, "face edge L (cheek)")
show(454, "face edge R (cheek)")
show(33, "eye outer R (image L)")
show(133, "eye inner R (image L)")
show(362, "eye outer L (image R)")
show(263, "eye inner L (image R)")
show(468 - 468 + 468, "n/a") if False else None
show(1, "nose tip")
show(2, "nose bottom")
show(61, "mouth corner R (image L)")
show(291, "mouth corner L (image R)")
show(13, "upper lip centre")
show(14, "lower lip centre")
show(0, "mouth centre (lip line)")
