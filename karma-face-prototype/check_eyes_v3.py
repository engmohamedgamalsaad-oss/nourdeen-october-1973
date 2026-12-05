import json
from PIL import Image, ImageDraw

d = json.load(open("landmarks_v3.json"))
lm = d["landmarks"]
def P(i): return (lm[i]["x1000"], lm[i]["y1000"])

# eye contour rings (canonical MediaPipe)
LEFT_EYE  = [362,382,381,380,374,373,390,249,263,466,388,387,386,385,384,398]
RIGHT_EYE = [33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246]
LIPS_OUT  = [61,146,91,181,84,17,314,405,321,375,291,409,270,269,267,0,37,39,40,185]
NOSE      = [168,6,197,195,5,4,1,19,94,2,164,0,11,12,13,14,15,16,17,18,200,199,198,175,152]

for name, ring in [("LEFT_EYE(subject L, image R)", LEFT_EYE),
                   ("RIGHT_EYE(subject R, image L)", RIGHT_EYE)]:
    xs = [P(i)[0] for i in ring]; ys = [P(i)[1] for i in ring]
    print(name, "x range", round(min(xs),1), "-", round(max(xs),1),
          " y range", round(min(ys),1), "-", round(max(ys),1))
    print("   362/263:", P(362), P(263), "| 33/133:", P(33), P(133))

# zoomed overlay of both eyes + mouth on the crop
im = Image.open("reference_face_crop_v3.png").convert("RGB")
W,H = im.size
def to_crop(x1000, y1000):
    return ((x1000/1000*1236 - 395/1000*1236)/(225/1000*1236)*W,
            (y1000/1000*1272 - 85/1000*1272)/(215/1000*1272)*H)
draw = ImageDraw.Draw(im)
def ring_draw(ring, col):
    pts=[to_crop(*P(i)) for i in ring]
    draw.line(pts+[pts[0]], fill=col, width=2)
    for i in ring:
        cx,cy=to_crop(*P(i))
        draw.ellipse([cx-2,cy-2,cx+2,cy+2], fill=col)
        draw.text((cx+2,cy-4), str(i), fill=col)
ring_draw(LEFT_EYE,(255,0,0))
ring_draw(RIGHT_EYE,(0,200,0))
ring_draw(LIPS_OUT,(0,0,255))
# nose tip/base
for i in (1,2,168,6):
    cx,cy=to_crop(*P(i)); draw.ellipse([cx-3,cy-3,cx+3,cy+3], fill=(255,165,0))
    draw.text((cx+3,cy-5), str(i), fill=(255,165,0))
im.resize((W*3,H*3), Image.LANCZOS).save("eyes_overlay_v3.png")
print("eyes overlay saved")
# nose width landmarks 98/327 and 129/358
print("nostril outer 98/327:", P(98), P(327), "width:", abs(P(98)[0]-P(327)[0]))
print("nose wings 129/358:", P(129), P(358))
