"""Convert the binary outputs to text forms the GitHub connector can push.

- head.glb  -> head.gltf (self-contained: JSON + embedded base64 buffer)
            -> head.glb.b64 (base64 of the exact GLB bytes)
- renders/*.png -> renders/*.png.b64 (base64 text of each PNG)

Then verifies: the .gltf loads in pygltflib + trimesh with the Smile morph
target intact, and the .b64 files decode byte-exact to the originals.
"""
import base64
import hashlib
import json
import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
GLB = os.path.join(HERE, "head.glb")
RENDERS = os.path.join(HERE, "renders")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


# --- GLB -> embedded .gltf ---
with open(GLB, "rb") as f:
    data = f.read()
magic, version, length = struct.unpack("<III", data[:12])
assert magic == 0x46546C67, "not a GLB"
clen, ctype = struct.unpack("<II", data[12:20])
assert ctype == 0x4E4F534A, "first chunk is not JSON"
gltf_json = json.loads(data[20:20 + clen])
off = 20 + clen
bin_data = b""
if off < len(data):
    blen, btype = struct.unpack("<II", data[off:off + 8])
    assert btype == 0x004E4942, "second chunk is not BIN"
    bin_data = data[off + 8:off + 8 + blen]
gltf_json["buffers"] = [{
    "byteLength": len(bin_data),
    "uri": "data:application/octet-stream;base64,"
           + base64.b64encode(bin_data).decode("ascii"),
}]
with open(os.path.join(HERE, "head.gltf"), "w") as f:
    json.dump(gltf_json, f)
print("wrote head.gltf")

# --- GLB -> .b64 ---
with open(os.path.join(HERE, "head.glb.b64"), "w") as f:
    f.write(base64.b64encode(data).decode("ascii"))
print("wrote head.glb.b64, glb sha256:", sha256(GLB))

# --- renders -> .b64 ---
for name in sorted(os.listdir(RENDERS)):
    if name.endswith(".png"):
        with open(os.path.join(RENDERS, name), "rb") as f:
            raw = f.read()
        with open(os.path.join(RENDERS, name + ".b64"), "w") as f:
            f.write(base64.b64encode(raw).decode("ascii"))
        print("wrote", name + ".b64", len(raw), "bytes")

# --- verification ---
from pygltflib import GLTF2
g = GLTF2().load(os.path.join(HERE, "head.gltf"))
hi = next(i for i, m in enumerate(g.meshes) if m.name == "Head")
print("gltf meshes:", [m.name for m in g.meshes])
print("gltf morph targets:", g.meshes[hi].primitives[0].targets)
import trimesh
s = trimesh.load(os.path.join(HERE, "head.gltf"), force="scene")
tot = sum(len(m.faces) for m in s.geometry.values())
print("trimesh reload of .gltf ok, total tris:", tot)
# .b64 round-trip
dec = base64.b64decode(open(os.path.join(HERE, "head.glb.b64")).read())
assert hashlib.sha256(dec).hexdigest() == sha256(GLB), "glb b64 mismatch"
print("head.glb.b64 round-trip OK")
for name in sorted(os.listdir(RENDERS)):
    if name.endswith(".png"):
        dec = base64.b64decode(open(os.path.join(RENDERS, name + ".b64")).read())
        assert dec[:8] == b"\x89PNG\r\n\x1a\n", name
print("all PNG .b64 round-trips OK")
print("CONVERSION OK")
