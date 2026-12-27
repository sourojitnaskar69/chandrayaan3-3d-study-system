"""Silky-smooth MeshPart web tessellation for Chandrayaan3_Final.FCStd (135 parts, ~160k tris, ~6.5 MB GLB!)."""
from __future__ import annotations
import json
import os
import FreeCAD
import MeshPart

ROOT = r"I:\Vikram_Pragyan_3D_Study_System"
FCSTD = os.path.join(ROOT, "cad", "freecad", "Chandrayaan3_Final.FCStd")
META_IN = os.path.join(ROOT, "cad", "freecad", "final_manifest.json")
WEB_TESS_DIR = os.path.join(ROOT, "cad", "web_meshes")

os.makedirs(WEB_TESS_DIR, exist_ok=True)
doc = FreeCAD.openDocument(FCSTD)
meta = json.load(open(META_IN, encoding="utf-8"))
tot = 0
for item in meta["parts"]:
    pid = item["id"]
    o = doc.getObject(pid)
    if o is None:
        print("MISSING:", pid)
        continue
    if "LRA" in pid:
        lin, ang = 0.8, 0.25
    elif any(k in pid for k in ("Bolts", "Harness", "Piping", "Thrusters", "Umbilical", "COPV_Helium")):
        lin, ang = 18.0, 0.72
    elif any(k in pid for k in ("Engine_800N", "LAM", "Tank", "Dome", "Sep_Ring", "FP_", "IMAC_0", "LVA_01", "LVA_02")):
        lin, ang = 4.0, 0.28
    elif any(k in pid for k in ("Wheel", "LEG_", "Rocker_Bogie", "RAMBHA", "ChaSTE", "MGA")):
        lin, ang = 6.0, 0.38
    else:
        lin, ang = 10.0, 0.48

    m = MeshPart.meshFromShape(Shape=o.Shape, LinearDeflection=lin, AngularDeflection=ang, Relative=False)
    if m.CountFacets > 10000 and "LRA" not in pid:
        m = MeshPart.meshFromShape(Shape=o.Shape, LinearDeflection=lin * 1.6, AngularDeflection=min(0.85, ang * 1.5), Relative=False)
    if m.CountFacets > 14000 and "LRA" not in pid:
        m = MeshPart.meshFromShape(Shape=o.Shape, LinearDeflection=lin * 2.4, AngularDeflection=1.05, Relative=False)
    verts = [p.Vector for p in m.Points]
    tris = [f.PointIndices for f in m.Facets]
    fp = os.path.join(WEB_TESS_DIR, f"{pid}.json")
    with open(fp, "w", encoding="utf-8") as tf:
        json.dump({"v": [[round(p.x, 1), round(p.y, 1), round(p.z, 1)] for p in verts],
                   "f": [[int(a), int(b), int(c)] for a, b, c in tris]}, tf, separators=(",", ":"))
    item["web_mesh_json"] = fp
    item["web_tris"] = len(tris)
    tot += len(tris)

meta["web_total_triangles"] = tot
with open(META_IN, "w", encoding="utf-8") as f:
    json.dump(meta, f, indent=2)
print(f"WEB TESS DONE: {len(meta['parts'])} parts | {tot:,} total tris")
