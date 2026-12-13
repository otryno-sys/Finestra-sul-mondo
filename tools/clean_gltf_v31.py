#!/usr/bin/env python3
"""Rimuove l'attributo vertex color duplicato COLOR_1 da GLB e glTF v3.

Blender esporta COLOR_0 (nodo Vertex Color) e COLOR_1 (attributo):
stessi dati due volte. Il runtime usa COLOR_0.
"""
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GLB = ROOT / "assets/models/finestra_nure_blockout_v31.glb"
GLTF = ROOT / "assets/models/finestra_nure_blockout_v31.gltf"


def clean(doc):
    removed = 0
    for mesh in doc.get("meshes", []):
        for prim in mesh.get("primitives", []):
            if prim.get("attributes", {}).pop("COLOR_1", None) is not None:
                removed += 1
    return removed


data = GLB.read_bytes()
clen, ctype = struct.unpack("<II", data[12:20])
doc = json.loads(data[20:20 + clen])
removed = clean(doc)
chunk = json.dumps(doc, separators=(",", ":")).encode()
chunk += b" " * ((4 - len(chunk) % 4) % 4)
rest = data[20 + clen:]
out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(chunk) + len(rest))
out += struct.pack("<II", len(chunk), 0x4E4F534A) + chunk + rest
GLB.write_bytes(out)
print("GLB: COLOR_1 rimosso da", removed, "primitive,", len(out), "byte")

doc = json.loads(GLTF.read_text())
removed = clean(doc)
GLTF.write_text(json.dumps(doc))
print("glTF: COLOR_1 rimosso da", removed, "primitive")
