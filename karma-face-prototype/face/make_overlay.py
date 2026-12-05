import json
import numpy as np
from PIL import Image, ImageDraw

a = dict(json.load(open('/tmp/v6_prof.json')))
b_before = dict(json.load(open('/tmp/k10_prof.json')))
b_after = dict(json.load(open('/tmp/k10m_prof.json')))

LM = [('forehead', 165), ('nose top', 130), ('bridge dip', 120), ('nose tip', 102),
      ('subnasale', 86), ('lip', 68), ('chin', 30)]

print('point        z_mm    v6      before   d_before   after    d_after')
rows = []
for n, z in LM:
    k = min(a, key=lambda k: abs(k - z))
    db = b_before[k] - a[k]
    da = b_after[k] - a[k]
    rows.append((n, k, a[k], b_before[k], db, b_after[k], da))
    print('%-11s %5.1f %7.2f %8.2f %+9.2f %8.2f %+8.2f' % (n, k, a[k], b_before[k], db, b_after[k], da))
json.dump([[r[0], r[1], r[2], r[3], r[4], r[5], r[6]] for r in rows], open('/tmp/table7.json', 'w'))


def mask_of(path):
    im = Image.open(path).convert('RGBA')
    a_ = np.asarray(im)
    if a_[:, :, 3].min() < 250:
        return a_[:, :, 3] > 12
    return np.asarray(im.convert('L'), float) < 250


def outline(mask):
    pts = []
    ys, xs = np.where(mask)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    for x in range(x0, x1 + 1):
        col = np.where(mask[:, x])[0]
        if len(col):
            pts.append((x, col.min()))
            pts.append((x, col.max()))
    for y in range(y0, y1 + 1):
        row = np.where(mask[y])[0]
        if len(row):
            pts.append((row.min(), y))
            pts.append((row.max(), y))
    return pts, (x0, x1, y0, y1)


ref_m = mask_of('/tmp/ref_side.png')
ref_pts, ref_bb = outline(ref_m)


def make(mine_path, out_path, title):
    m = mask_of(mine_path)
    m_pts, m_bb = outline(m)
    sx = (ref_bb[1] - ref_bb[0]) / float(m_bb[1] - m_bb[0])
    sy = (ref_bb[3] - ref_bb[2]) / float(m_bb[3] - m_bb[2])
    img = Image.new('RGB', (840, 840), (255, 255, 255))
    d = ImageDraw.Draw(img)
    for x, y in ref_pts:
        d.point((x, y), fill=(0, 0, 0))
    for x, y in m_pts:
        xx = int(round((x - m_bb[0]) * sx + ref_bb[0]))
        yy = int(round((y - m_bb[2]) * sy + ref_bb[2]))
        if 0 <= xx < 840 and 0 <= yy < 840:
            d.point((xx, yy), fill=(215, 25, 25))
    d.text((20, 20), title, fill=(0, 0, 0))
    img.save(out_path)
    return out_path


make('/tmp/karma/out/s2.png', '/tmp/overlay_before.png', 'BEFORE: black = v6 reference, red = v10k')
make('/tmp/karma/out/m_sideR.png', '/tmp/overlay_after.png', 'AFTER: black = v6 reference, red = v10m')
print('overlays written')
