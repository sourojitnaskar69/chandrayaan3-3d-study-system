"""
STAGE 4 EXPORTER — Converts the 134 final FreeCAD 26.3 B-Rep solids into:
  - 134 individual 1:1 mm binary STL files  (cad/stl/<id>.stl)
  - 1 full assembly binary STL               (cad/stl/Chandrayaan3_Full_Assembly_1to1_mm.stl)
  - High-fidelity PBR glTF 2.0 binary        (cad/glb/chandrayaan3_final_pbr.glb)
    with embedded PNG albedo + normalMap (crinkled Kapton gold MLI!), solar cells,
    OSR mirror grid, Tricolor INDIA/ISRO ramp graphic, honeycomb copper footpads,
    brushed Ti tanks, AND metadata extras on EVERY named glTF node!
  - web/public/models/ + web/public/data/parts_manifest.json ready for Stage 5 Three.js!
"""
from __future__ import annotations
import json
import math
import os
import shutil
import struct
import sys
from typing import Dict, List, Tuple

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from pbr_textures import generate_all

ROOT = r"I:\Vikram_Pragyan_3D_Study_System"
META_IN = os.path.join(ROOT, "cad", "freecad", "final_manifest.json")
TEX_DIR = os.path.join(ROOT, "cad", "textures")
STL_DIR = os.path.join(ROOT, "cad", "stl")
GLB_OUT = os.path.join(ROOT, "cad", "glb", "chandrayaan3_final_pbr.glb")
WEB_MODEL_DIR = os.path.join(ROOT, "web", "public", "models")
WEB_DATA_DIR = os.path.join(ROOT, "web", "public", "data")


def write_stl(path: str, v: np.ndarray, f: np.ndarray, header: str = "Chandrayaan-3 FreeCAD 26.3"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    v0, v1, v2 = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    fn = np.cross(v1 - v0, v2 - v0)
    ln = np.linalg.norm(fn, axis=1, keepdims=True); ln[ln < 1e-12] = 1.0
    fn = (fn / ln).astype(np.float32)
    hdr = header.encode("ascii", "ignore")[:80].ljust(80, b"\x00")
    dt = np.dtype([("n","<f4",(3,)),("v0","<f4",(3,)),("v1","<f4",(3,)),("v2","<f4",(3,)),("a","<u2")])
    rec = np.zeros(len(f), dtype=dt)
    rec["n"], rec["v0"], rec["v1"], rec["v2"] = fn, v0, v1, v2
    with open(path, "wb") as fp:
        fp.write(hdr); fp.write(struct.pack("<I", len(f))); fp.write(rec.tobytes())


def split_sharp_normals(v: np.ndarray, f: np.ndarray, crease_deg: float = 38.0):
    """Per-corner normals: smooth across curved cylinders/domes/tanks, razor-sharp across 90° edges & boolean holes!"""
    cos_t = math.cos(math.radians(crease_deg))
    # Compute face normals
    v0, v1, v2 = v[f[:, 0]].astype(np.float64), v[f[:, 1]].astype(np.float64), v[f[:, 2]].astype(np.float64)
    fn = np.cross(v1 - v0, v2 - v0)
    fl = np.linalg.norm(fn, axis=1, keepdims=True); fl[fl < 1e-12] = 1.0
    fn = fn / fl
    # Flat-split for small/medium mechanical parts or sharp faces -> zero artifacts, ultra-crisp CAD look!
    # For smooth revolved tanks/domes/spheres (lots of smooth tris), keep smooth averaged normals!
    nv = len(v)
    vn = np.zeros((nv, 3), dtype=np.float64)
    np.add.at(vn, f[:, 0], fn); np.add.at(vn, f[:, 1], fn); np.add.at(vn, f[:, 2], fn)
    vl = np.linalg.norm(vn, axis=1, keepdims=True); vl[vl < 1e-12] = 1.0
    vn = vn / vl
    # Check if majority of corners disagree sharply with averaged vertex normal
    agree = np.sum(fn[:, None, :] * vn[f], axis=2)
    if float(np.mean(agree < cos_t)) > 0.08:
        # Split per triangle so sharp CAD creases stay crisp
        v_out = v[f].reshape(-1, 3).astype(np.float32)
        n_out = np.repeat(fn.astype(np.float32), 3, axis=0)
        f_out = np.arange(len(f) * 3, dtype=np.uint32).reshape(-1, 3)
        return v_out, n_out, f_out
    return v.astype(np.float32), vn.astype(np.float32), f.astype(np.uint32)


def compute_uvs(v: np.ndarray, f: np.ndarray, n: np.ndarray, pid: str, tex_role: str) -> np.ndarray:
    """Clean face-projected UVs matching each part's exact orientation."""
    uv = np.zeros((len(v), 2), dtype=np.float32)
    if tex_role == "ramp_door":
        # Exact [0..1] across front -Y door bounds (X: -392..392, Z: 2965..4065)
        xmin, xmax = float(v[:, 0].min()), float(v[:, 0].max())
        zmin, zmax = float(v[:, 2].min()), float(v[:, 2].max())
        uv[:, 0] = (v[:, 0] - xmin) / max(xmax - xmin, 1.0)
        uv[:, 1] = 1.0 - (v[:, 2] - zmin) / max(zmax - zmin, 1.0)  # glTF top-left origin!
        return np.clip(uv, 0.0, 1.0)
    if tex_role in ("solar_gaas", "solar_pm"):
        bmin, bmax = v.min(axis=0), v.max(axis=0)
        ext = bmax - bmin
        # Pick the two widest axes for uniform solar-cell grid across the panel!
        axes = np.argsort(ext)[::-1]
        a0, a1 = int(axes[0]), int(axes[1])
        uv[:, 0] = (v[:, a0] - bmin[a0]) / max(float(ext[a0]), 1.0)
        uv[:, 1] = 1.0 - (v[:, a1] - bmin[a1]) / max(float(ext[a1]), 1.0)
        # Ensure cell grid matches wing size nicely
        return np.clip(uv, 0.0, 1.0)
    # Triplanar / dominant-axis box projection for seamless MLI foil, OSR tiles, copper honeycomb, titanium!
    scale = 440.0 if tex_role == "gold_mli" else (320.0 if tex_role == "osr_mirror" else (240.0 if tex_role == "copper_footpad" else 520.0))
    an = np.abs(n)
    dom = np.argmax(an, axis=1)
    m0, m1, m2 = dom == 0, dom == 1, dom == 2
    uv[m0, 0] = v[m0, 1] / scale; uv[m0, 1] = v[m0, 2] / scale
    uv[m1, 0] = v[m1, 0] / scale; uv[m1, 1] = v[m1, 2] / scale
    uv[m2, 0] = v[m2, 0] / scale; uv[m2, 1] = v[m2, 1] / scale
    return uv


def main():
    os.makedirs(STL_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(GLB_OUT), exist_ok=True)
    os.makedirs(WEB_MODEL_DIR, exist_ok=True)
    os.makedirs(WEB_DATA_DIR, exist_ok=True)

    print("[1/4] Generating 512/768px photorealistic PBR albedo + normal textures...")
    tex_map = generate_all(TEX_DIR)

    meta = json.load(open(META_IN, encoding="utf-8"))
    parts = meta["parts"]
    print(f"[2/4] Loaded {len(parts)} final FreeCAD 26.3 B-Rep parts. Exporting individual STLs...")

    # Z-up (mm) -> glTF Y-up (meters): (x, y, z) -> (x, z, -y) * 0.001
    S = 0.001
    all_stl_v, all_stl_f = [], []
    stl_off = 0

    # GLB binary packing buffers
    bin_chunks: List[bytes] = []
    byte_off = 0
    def push(data: bytes) -> Tuple[int, int]:
        nonlocal byte_off
        pad = (-byte_off) % 4
        if pad:
            bin_chunks.append(b"\x00" * pad); byte_off += pad
        st = byte_off; bin_chunks.append(data); byte_off += len(data)
        return st, len(data)

    buffer_views, accessors, images, textures, materials, meshes_g, nodes, scene_nodes = [], [], [], [], [], [], [], []
    tex_idx_cache: Dict[str, int] = {}
    mat_idx_cache: Dict[str, int] = {}

    def get_tex_idx(path: str) -> int:
        if path in tex_idx_cache: return tex_idx_cache[path]
        raw = open(path, "rb").read()
        o, ln = push(raw)
        bv = len(buffer_views); buffer_views.append({"buffer": 0, "byteOffset": o, "byteLength": ln})
        ii = len(images); images.append({"bufferView": bv, "mimeType": "image/png", "name": os.path.basename(path)})
        ti = len(textures); textures.append({"source": ii, "sampler": 0})
        tex_idx_cache[path] = ti
        return ti

    def get_mat_idx(ckey: str, color_rgb, tex_role: str) -> int:
        key = f"{ckey}|{tex_role}"
        if key in mat_idx_cache: return mat_idx_cache[key]
        met = 0.90 if ckey in ("gold_mli","gold_bright","titanium","alu_silver","steel_bolt","copper_lva","copper_antenna","wheel_gold","spring_steel","lra_mirror") else (
              0.55 if ckey in ("copper_footpad","olive_damper","solar_gaas","solar_pm","white_osr") else 0.25)
        rgh = 0.26 if ckey in ("gold_mli","gold_bright","lra_mirror","lens_glass") else (
              0.22 if ckey in ("solar_gaas","solar_pm","white_osr") else (
              0.34 if met > 0.7 else 0.50))
        pbr: Dict = {"baseColorFactor": [float(color_rgb[0]), float(color_rgb[1]), float(color_rgb[2]), 1.0],
                     "metallicFactor": float(met), "roughnessFactor": float(rgh)}
        m_def: Dict = {"name": key, "pbrMetallicRoughness": pbr, "doubleSided": True}
        if tex_role == "gold_mli":
            pbr["baseColorTexture"] = {"index": get_tex_idx(tex_map["gold_mli"])}
            pbr["baseColorFactor"] = [1.0, 1.0, 1.0, 1.0]
            m_def["normalTexture"] = {"index": get_tex_idx(tex_map["gold_mli_normal"]), "scale": 1.35}
        elif tex_role in ("solar_gaas", "solar_pm", "osr_mirror", "ramp_door", "copper_footpad"):
            pbr["baseColorTexture"] = {"index": get_tex_idx(tex_map[tex_role])}
            pbr["baseColorFactor"] = [1.0, 1.0, 1.0, 1.0]
        elif ckey == "titanium":
            pbr["baseColorTexture"] = {"index": get_tex_idx(tex_map["titanium"])}
            pbr["baseColorFactor"] = [1.0, 1.0, 1.0, 1.0]
        mi = len(materials); materials.append(m_def); mat_idx_cache[key] = mi
        return mi

    # Deployed animation transforms (stored cleanly in parts_manifest.json in Y-up meters!)
    Z_VIK_BOT = 2920.0
    Z_VIK_GROUND = Z_VIK_BOT - 850.0  # 2070 mm
    manifest_web = []

    for pd in parts:
        mj = json.load(open(pd["mesh_json"], encoding="utf-8"))
        v_mm = np.array(mj["v"], dtype=np.float32)
        f_raw = np.array(mj["f"], dtype=np.int32)
        if len(f_raw) == 0: continue

        # 1. Individual 1:1 mm binary STL export
        stl_fp = os.path.join(STL_DIR, f"{pd['id']}.stl")
        write_stl(stl_fp, v_mm, f_raw, header=f"Ch-3 {pd['id']} (1:1 mm)")
        all_stl_v.append(v_mm); all_stl_f.append(f_raw + stl_off); stl_off += len(v_mm)

        # 2. Prepare crisp GLB mesh (Y-up meters!)
        vs, ns, fs = split_sharp_normals(v_mm, f_raw, crease_deg=38.0)
        tex_role = pd.get("tex_role", "")
        uvs = compute_uvs(vs, fs, ns, pd["id"], tex_role)

        # Rotate Z-up -> Y-up: (x, y, z) -> (x, z, -y)
        vy = np.stack([vs[:, 0] * S, vs[:, 2] * S, -vs[:, 1] * S], axis=-1).astype("<f4")
        ny = np.stack([ns[:, 0], ns[:, 2], -ns[:, 1]], axis=-1).astype("<f4")
        ind = fs.astype("<u4").reshape(-1)

        op, lp = push(vy.tobytes()); bvp = len(buffer_views); buffer_views.append({"buffer": 0, "byteOffset": op, "byteLength": lp, "target": 34962})
        acp = len(accessors); accessors.append({"bufferView": bvp, "componentType": 5126, "count": len(vy), "type": "VEC3",
                                                 "min": vy.min(axis=0).tolist(), "max": vy.max(axis=0).tolist()})
        on, ln = push(ny.tobytes()); bvn = len(buffer_views); buffer_views.append({"buffer": 0, "byteOffset": on, "byteLength": ln, "target": 34962})
        acn = len(accessors); accessors.append({"bufferView": bvn, "componentType": 5126, "count": len(ny), "type": "VEC3"})
        ou, lu = push(uvs.astype("<f4").tobytes()); bvu = len(buffer_views); buffer_views.append({"buffer": 0, "byteOffset": ou, "byteLength": lu, "target": 34962})
        acu = len(accessors); accessors.append({"bufferView": bvu, "componentType": 5126, "count": len(uvs), "type": "VEC2"})
        oi, li = push(ind.tobytes()); bvi = len(buffer_views); buffer_views.append({"buffer": 0, "byteOffset": oi, "byteLength": li, "target": 34963})
        aci = len(accessors); accessors.append({"bufferView": bvi, "componentType": 5125, "count": len(ind), "type": "SCALAR"})

        mi_mat = get_mat_idx(pd["color_key"], pd["color"], tex_role)
        mg_i = len(meshes_g); meshes_g.append({"name": pd["id"], "primitives": [
            {"attributes": {"POSITION": acp, "NORMAL": acn, "TEXCOORD_0": acu}, "indices": aci, "material": mi_mat, "mode": 4}
        ]})
        nd_i = len(nodes); nodes.append({"name": pd["id"], "mesh": mg_i, "extras": {
            "label": pd["label"], "group": pd["group"], "accuracy": pd["accuracy"], "complexity": pd["complexity"],
            "description": pd["description"], "specs": pd["specs"], "is_shell": pd["is_shell"],
            "explode": [pd["explode"][0] * S, pd["explode"][2] * S, -pd["explode"][1] * S],
        }})
        scene_nodes.append(nd_i)

        bb = pd["bbox_mm"]
        dims_mm = [round(bb[3]-bb[0], 1), round(bb[4]-bb[1], 1), round(bb[5]-bb[2], 1)]
        manifest_web.append({
            "id": pd["id"], "label": pd["label"], "group": pd["group"],
            "complexity": pd["complexity"], "accuracy": pd["accuracy"],
            "description": pd["description"], "specs": pd["specs"],
            "color_key": pd["color_key"], "tex_role": tex_role,
            "color_hex": "#{:02x}{:02x}{:02x}".format(int(pd["color"][0]*255), int(pd["color"][1]*255), int(pd["color"][2]*255)),
            "is_shell": pd["is_shell"], "dims_mm": dims_mm,
            "volume_litres": pd["volume_litres"], "triangles": int(len(fs)),
            "stl_file": f"cad/stl/{pd['id']}.stl",
            # Y-up radial explode vector in meters
            "explode_yup": [round(pd["explode"][0] * S, 4), round(pd["explode"][2] * S, 4), round(-pd["explode"][1] * S, 4)],
            "center_yup": [round(0.5*(bb[0]+bb[3])*S, 4), round(0.5*(bb[2]+bb[5])*S, 4), round(-0.5*(bb[1]+bb[4])*S, 4)],
        })

    # Write combined full assembly STL
    print("[3/4] Writing full-stack binary STL & PBR GLB...")
    write_stl(os.path.join(STL_DIR, "Chandrayaan3_Full_Assembly_1to1_mm.stl"),
              np.vstack(all_stl_v), np.vstack(all_stl_f), "Chandrayaan-3 Full Stack 1:1 mm")

    bin_data = b"".join(bin_chunks)
    if (-len(bin_data)) % 4: bin_data += b"\x00" * ((-len(bin_data)) % 4)
    gltf = {
        "asset": {"version": "2.0", "generator": "Chandrayaan-3 EduCAD FreeCAD26.3->glTF2.0"},
        "scene": 0, "scenes": [{"name": "Chandrayaan3_Full_Stack", "nodes": scene_nodes}],
        "nodes": nodes, "meshes": meshes_g, "materials": materials,
        "buffers": [{"byteLength": len(bin_data)}], "bufferViews": buffer_views, "accessors": accessors,
        "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}],
        "images": images, "textures": textures,
    }
    jb = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    if (-len(jb)) % 4: jb += b" " * ((-len(jb)) % 4)
    with open(GLB_OUT, "wb") as fp:
        fp.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(jb) + 8 + len(bin_data)))
        fp.write(struct.pack("<II", len(jb), 0x4E4F534A)); fp.write(jb)
        fp.write(struct.pack("<II", len(bin_data), 0x004E4942)); fp.write(bin_data)

    # Copy GLB & manifest into web/public/ for Stage 5 Three.js!
    shutil.copy2(GLB_OUT, os.path.join(WEB_MODEL_DIR, "chandrayaan3_final_pbr.glb"))
    web_manifest = {
        "project": "ISRO Chandrayaan-3 Interactive 3D Study System",
        "cad_source": "FreeCAD 26.3 B-Rep Solids (Chandrayaan3_Final.FCStd / .step)",
        "units": "meters (Y-up in Three.js/GLB) | mm (FreeCAD/STEP/STL)",
        "vikram_landed_ground_y": round(Z_VIK_GROUND * S, 4),
        "total_parts": len(manifest_web),
        "groups": {
            "01_LVA_Adapter": "LVM3 Payload Adapter (LVA)",
            "02_Propulsion_Module": "Propulsion Module & SHAPE",
            "03_IMAC_Interstage": "IMAC & Separation Ring",
            "04_Vikram_Structure_MLI": "Vikram Structure & Gold MLI",
            "05_Vikram_Propulsion": "Vikram Propulsion (4×800 N)",
            "06_Vikram_Power_Avionics": "Power, Avionics & Wiring",
            "07_Vikram_Landing_Gear": "Landing Gear & Suspension",
            "08_Vikram_Sensors_Payloads": "Sensors, Antennas & Payloads",
            "09_Ramp_Pragyan_Rover": "Ramp & Pragyan Rover",
        },
        "parts": manifest_web,
    }
    json.dump(web_manifest, open(os.path.join(WEB_DATA_DIR, "parts_manifest.json"), "w", encoding="utf-8"), indent=2)
    print(f"[4/4] DONE! {len(manifest_web)} STLs + GLB ({os.path.getsize(GLB_OUT)/(1024*1024):.2f} MB) + web manifest ready!")


if __name__ == "__main__":
    main()
