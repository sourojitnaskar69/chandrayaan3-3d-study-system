"""
Clean Standard Indexed Web PBR GLB Exporter (NO gltfpack node.scale distortion!)
  - Node transform = identity (translation=[0,0,0], scale=[1,1,1]) so animations, explode,
    raycasting, caliper measurement & external tools (Blender / Three.js / CAD) are 100% exact!
  - Smooth spherical/cylindrical UV mapping on VIK_MLI_Central_Dome & IMAC cones (no flat seams!)
  - Smart crease-angle splitting (smooth < 38° on domes/tanks/bells, crisp >= 38° on CAD edges)
  - Compressed embedded JPEG/PNG textures (1024px gold MLI + solar + ramp door, 512px normal/OSR/Cu/Ti)
  - Target size: ~4.5–7.5 MB (fast on phones & GitHub Pages!)
"""
from __future__ import annotations
import json
import math
import os
import shutil
import struct
import sys
from io import BytesIO
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from pbr_textures import generate_all

ROOT = r"I:\Vikram_Pragyan_3D_Study_System"
META_IN = os.path.join(ROOT, "cad", "freecad", "final_manifest.json")
TEX_DIR = os.path.join(ROOT, "cad", "textures")
STEP_SRC = os.path.join(ROOT, "cad", "step", "Chandrayaan3_Final.step")
WEB_MODEL_DIR = os.path.join(ROOT, "web", "public", "models")
WEB_DATA_DIR = os.path.join(ROOT, "web", "public", "data")
WEB_STEP_DIR = os.path.join(ROOT, "web", "public", "cad", "step")
WEB_GLB_OUT = os.path.join(WEB_MODEL_DIR, "chandrayaan3_final_pbr.glb")


def img_bytes(path: str, max_dim: int, fmt: str = "JPEG", quality: int = 88) -> Tuple[bytes, str]:
    im = Image.open(path).convert("RGB")
    if max(im.size) > max_dim:
        im.thumbnail((max_dim, max_dim), Image.LANCZOS)
    buf = BytesIO()
    if fmt == "PNG":
        im.save(buf, "PNG", optimize=True)
        return buf.getvalue(), "image/png"
    im.save(buf, "JPEG", quality=quality, optimize=True)
    return buf.getvalue(), "image/jpeg"


def smart_crease_normals(v: np.ndarray, f: np.ndarray, crease_deg: float = 38.0):
    v64 = v.astype(np.float64)
    f = f.astype(np.int32)
    v0, v1, v2 = v64[f[:, 0]], v64[f[:, 1]], v64[f[:, 2]]
    fn_raw = np.cross(v1 - v0, v2 - v0)
    fl = np.linalg.norm(fn_raw, axis=1, keepdims=True)
    fn = fn_raw / np.where(fl < 1e-12, 1.0, fl)

    nv = len(v)
    vn = np.zeros((nv, 3), dtype=np.float64)
    np.add.at(vn, f[:, 0], fn_raw)
    np.add.at(vn, f[:, 1], fn_raw)
    np.add.at(vn, f[:, 2], fn_raw)
    vl = np.linalg.norm(vn, axis=1, keepdims=True)
    vn = vn / np.where(vl < 1e-12, 1.0, vl)

    cos_t = math.cos(math.radians(crease_deg))
    dots = np.sum(fn[:, None, :] * vn[f], axis=2)
    sharp_corner = dots < cos_t
    if not np.any(sharp_corner):
        return v.astype(np.float32), vn.astype(np.float32), f.astype(np.uint32)

    vert_is_sharp = np.zeros(nv, dtype=bool)
    vert_is_sharp[f[sharp_corner]] = True
    corner_v = f.reshape(-1)
    corner_is_sharp = vert_is_sharp[corner_v]
    if not np.any(corner_is_sharp):
        return v.astype(np.float32), vn.astype(np.float32), f.astype(np.uint32)

    keep_smooth = ~vert_is_sharp
    smooth_old_idx = np.nonzero(keep_smooth)[0]
    remap_smooth = np.full(nv, -1, dtype=np.int32)
    remap_smooth[smooth_old_idx] = np.arange(len(smooth_old_idx), dtype=np.int32)

    out_v_parts = [v[smooth_old_idx].astype(np.float32)]
    out_n_parts = [vn[smooth_old_idx].astype(np.float32)]
    new_idx = np.empty(len(corner_v), dtype=np.uint32)
    smooth_mask = ~corner_is_sharp
    new_idx[smooth_mask] = remap_smooth[corner_v[smooth_mask]].astype(np.uint32)

    corner_fn = np.repeat(fn, 3, axis=0)[corner_is_sharp]
    s_v = corner_v[corner_is_sharp]
    qn = np.rint(corner_fn * 20.0).astype(np.int64) + 25
    keys = (s_v.astype(np.int64) << 21) | (qn[:, 0] << 14) | (qn[:, 1] << 7) | qn[:, 2]
    uniq_keys, inv = np.unique(keys, return_inverse=True)
    order = np.argsort(inv, kind="stable")
    inv_sorted = inv[order]
    boundaries = np.r_[0, np.nonzero(np.diff(inv_sorted))[0] + 1]
    first_pos = order[boundaries]

    rep_v = v[s_v[first_pos]].astype(np.float32)
    acc_n = np.zeros((len(uniq_keys), 3), dtype=np.float64)
    np.add.at(acc_n, inv, corner_fn)
    al = np.linalg.norm(acc_n, axis=1, keepdims=True)
    rep_n = (acc_n / np.where(al < 1e-12, 1.0, al)).astype(np.float32)

    offset = len(out_v_parts[0])
    out_v_parts.append(rep_v)
    out_n_parts.append(rep_n)
    new_idx[corner_is_sharp] = (offset + inv).astype(np.uint32)
    return np.vstack(out_v_parts), np.vstack(out_n_parts), new_idx.reshape(-1, 3)


def compute_uvs(v: np.ndarray, n: np.ndarray, tex_role: str, pid: str) -> np.ndarray:
    uv = np.zeros((len(v), 2), dtype=np.float32)
    if tex_role == "ramp_door":
        xmin, xmax = float(v[:, 0].min()), float(v[:, 0].max())
        zmin, zmax = float(v[:, 2].min()), float(v[:, 2].max())
        uv[:, 0] = (v[:, 0] - xmin) / max(xmax - xmin, 1.0)
        uv[:, 1] = 1.0 - (v[:, 2] - zmin) / max(zmax - zmin, 1.0)
        return np.clip(uv, 0.0, 1.0)
    if tex_role in ("solar_gaas", "solar_pm"):
        bmin, bmax = v.min(axis=0), v.max(axis=0)
        ext = bmax - bmin
        axes = np.argsort(ext)[::-1]
        a0, a1 = int(axes[0]), int(axes[1])
        uv[:, 0] = (v[:, a0] - bmin[a0]) / max(float(ext[a0]), 1.0)
        uv[:, 1] = 1.0 - (v[:, a1] - bmin[a1]) / max(float(ext[a1]), 1.0)
        return np.clip(uv, 0.0, 1.0)
    if "Dome" in pid or "IMAC_01" in pid or "IMAC_02" in pid:
        # Smooth cylindrical wrap around Z-axis (ZERO patchwork triplanar seams!)
        cx = 0.5 * (float(v[:, 0].min()) + float(v[:, 0].max()))
        cy = 0.5 * (float(v[:, 1].min()) + float(v[:, 1].max()))
        ang = np.arctan2(v[:, 1] - cy, v[:, 0] - cx) / (2.0 * np.pi) + 0.5
        uv[:, 0] = ang * (2.0 if "Dome" in pid else 3.0)
        uv[:, 1] = (v[:, 2] - float(v[:, 2].min())) / 520.0
        return uv
    if tex_role == "copper_footpad":
        # Cylindrical wrap around footpad center so amber-bronze rim & brushed sheen match photos!
        cx = 0.5 * (float(v[:, 0].min()) + float(v[:, 0].max()))
        cy = 0.5 * (float(v[:, 1].min()) + float(v[:, 1].max()))
        uv[:, 0] = np.arctan2(v[:, 1] - cy, v[:, 0] - cx) / (2.0 * np.pi) + 0.5
        zmin, zmax = float(v[:, 2].min()), float(v[:, 2].max())
        uv[:, 1] = 1.0 - np.clip((v[:, 2] - zmin) / max(zmax - zmin, 1.0), 0.0, 1.0)
        return uv
    scale = 480.0 if tex_role == "gold_mli" else (300.0 if tex_role == "osr_mirror" else 520.0)
    dom = np.argmax(np.abs(n), axis=1)
    m0, m1, m2 = dom == 0, dom == 1, dom == 2
    uv[m0, 0] = v[m0, 1] / scale; uv[m0, 1] = v[m0, 2] / scale
    uv[m1, 0] = v[m1, 0] / scale; uv[m1, 1] = v[m1, 2] / scale
    uv[m2, 0] = v[m2, 0] / scale; uv[m2, 1] = v[m2, 1] / scale
    return uv


def main():
    os.makedirs(WEB_MODEL_DIR, exist_ok=True)
    os.makedirs(WEB_DATA_DIR, exist_ok=True)
    os.makedirs(WEB_STEP_DIR, exist_ok=True)

    # Always regenerate latest photorealistic PBR textures!
    tex_map = generate_all(TEX_DIR)

    tex_compress = {
        "gold_mli":        (768, "JPEG", 90),
        "gold_mli_normal": (768, "PNG", 90),
        "solar_gaas":      (768, "JPEG", 90),
        "solar_pm":        (768, "JPEG", 90),
        "osr_mirror":      (512, "PNG", 90),
        "ramp_door":       (1024, "PNG", 90),
        "copper_footpad":  (512, "JPEG", 90),
        "titanium":        (512, "JPEG", 88),
    }

    meta = json.load(open(META_IN, encoding="utf-8"))
    parts = meta["parts"]
    print(f"Packing clean identity-transform PBR GLB from {len(parts)} parts...")

    S = 0.001  # mm -> meters
    bin_chunks: List[bytes] = []
    byte_off = 0

    def push(data: bytes) -> Tuple[int, int]:
        nonlocal byte_off
        pad = (-byte_off) % 4
        if pad:
            bin_chunks.append(b"\x00" * pad)
            byte_off += pad
        st = byte_off
        bin_chunks.append(data)
        byte_off += len(data)
        return st, len(data)

    buffer_views, accessors, images, textures, materials, meshes_g, nodes, scene_nodes = [], [], [], [], [], [], [], []
    tex_idx_cache: Dict[str, int] = {}
    mat_idx_cache: Dict[str, int] = {}

    def get_tex_idx(role: str) -> int:
        if role in tex_idx_cache:
            return tex_idx_cache[role]
        md, fmt, q = tex_compress[role]
        raw, mime = img_bytes(tex_map[role], md, fmt, q)
        o, ln = push(raw)
        bv = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": o, "byteLength": ln})
        ii = len(images)
        images.append({"bufferView": bv, "mimeType": mime, "name": os.path.basename(tex_map[role])})
        ti = len(textures)
        textures.append({"source": ii, "sampler": 0})
        tex_idx_cache[role] = ti
        return ti

    def get_mat_idx(ckey: str, color_rgb, tex_role: str) -> int:
        key = f"{ckey}|{tex_role}"
        if key in mat_idx_cache:
            return mat_idx_cache[key]
        met = 0.94 if ckey in ("gold_mli", "gold_bright", "titanium", "alu_silver", "steel_bolt",
                               "copper_lva", "copper_antenna", "wheel_gold", "spring_steel", "lra_mirror", "white_osr") else (
              0.70 if ckey in ("copper_footpad", "olive_damper", "steel_dark", "shape_green") else (
              0.42 if ckey in ("solar_gaas", "solar_pm", "nozzle_carbon") else 0.14))
        rgh = 0.14 if ckey in ("lra_mirror", "lens_glass") else (
              0.09 if ckey == "white_osr" else (
              0.15 if ckey in ("solar_gaas", "solar_pm") else (
              0.21 if ckey in ("gold_mli", "gold_bright") else (
              0.24 if ckey in ("alu_silver", "spring_steel", "steel_bolt", "titanium", "copper_lva") else (
              0.30 if ckey in ("copper_footpad", "olive_damper", "steel_dark", "shape_green", "wheel_gold") else (
              0.46 if ckey in ("nozzle_carbon", "ramp_black") else 0.54))))))
        pbr: Dict = {
            "baseColorFactor": [float(color_rgb[0]), float(color_rgb[1]), float(color_rgb[2]), 1.0],
            "metallicFactor": float(met),
            "roughnessFactor": float(rgh),
        }
        m_def: Dict = {"name": key, "pbrMetallicRoughness": pbr, "doubleSided": True}
        if tex_role == "gold_mli":
            pbr["baseColorTexture"] = {"index": get_tex_idx("gold_mli")}
            pbr["baseColorFactor"] = [1.0, 1.0, 1.0, 1.0]
            m_def["normalTexture"] = {"index": get_tex_idx("gold_mli_normal"), "scale": 1.45}
        elif tex_role in ("solar_gaas", "solar_pm", "osr_mirror", "ramp_door", "copper_footpad"):
            pbr["baseColorTexture"] = {"index": get_tex_idx(tex_role)}
            pbr["baseColorFactor"] = [1.0, 1.0, 1.0, 1.0]
        elif ckey == "titanium":
            pbr["baseColorTexture"] = {"index": get_tex_idx("titanium")}
            pbr["baseColorFactor"] = [1.0, 1.0, 1.0, 1.0]
        mi = len(materials)
        materials.append(m_def)
        mat_idx_cache[key] = mi
        return mi

    total_out_v = 0
    total_out_f = 0
    manifest_web = []

    for pd in parts:
        # Prefer compact web_mesh_json if present, else fall back to fresh final_meshes JSON
        wp = pd.get("web_mesh_json") or pd["mesh_json"]
        mj = json.load(open(wp, encoding="utf-8"))
        v_mm = np.array(mj["v"], dtype=np.float32)
        f_raw = np.array(mj["f"], dtype=np.int32)
        if len(f_raw) == 0:
            continue

        vs, ns, fs = smart_crease_normals(v_mm, f_raw, crease_deg=38.0)
        tex_role = pd.get("tex_role", "")
        if pd["color_key"] == "white_osr" and not tex_role:
            tex_role = "osr_mirror"
        uvs = compute_uvs(vs, ns, tex_role, pd["id"])

        # Z-up (mm) -> Y-up (m): (x, y, z) -> (x, z, -y) * 0.001 (identity node transform!)
        vy = np.stack([vs[:, 0] * S, vs[:, 2] * S, -vs[:, 1] * S], axis=-1).astype("<f4")
        ny = np.stack([ns[:, 0], ns[:, 2], -ns[:, 1]], axis=-1).astype("<f4")
        use_u16 = len(vy) < 65535
        ind = fs.astype("<u2" if use_u16 else "<u4").reshape(-1)
        idx_ctype = 5123 if use_u16 else 5125

        total_out_v += len(vy)
        total_out_f += len(fs)

        op, lp = push(vy.tobytes())
        bvp = len(buffer_views); buffer_views.append({"buffer": 0, "byteOffset": op, "byteLength": lp, "target": 34962})
        acp = len(accessors); accessors.append({
            "bufferView": bvp, "componentType": 5126, "count": len(vy), "type": "VEC3",
            "min": vy.min(axis=0).tolist(), "max": vy.max(axis=0).tolist(),
        })
        on, ln = push(ny.tobytes())
        bvn = len(buffer_views); buffer_views.append({"buffer": 0, "byteOffset": on, "byteLength": ln, "target": 34962})
        acn = len(accessors); accessors.append({"bufferView": bvn, "componentType": 5126, "count": len(ny), "type": "VEC3"})
        ou, lu = push(uvs.astype("<f4").tobytes())
        bvu = len(buffer_views); buffer_views.append({"buffer": 0, "byteOffset": ou, "byteLength": lu, "target": 34962})
        acu = len(accessors); accessors.append({"bufferView": bvu, "componentType": 5126, "count": len(uvs), "type": "VEC2"})
        oi, li = push(ind.tobytes())
        bvi = len(buffer_views); buffer_views.append({"buffer": 0, "byteOffset": oi, "byteLength": li, "target": 34963})
        aci = len(accessors); accessors.append({"bufferView": bvi, "componentType": idx_ctype, "count": len(ind), "type": "SCALAR"})

        mi_mat = get_mat_idx(pd["color_key"], pd["color"], tex_role)
        mg_i = len(meshes_g)
        meshes_g.append({
            "name": pd["id"],
            "primitives": [{
                "attributes": {"POSITION": acp, "NORMAL": acn, "TEXCOORD_0": acu},
                "indices": aci, "material": mi_mat, "mode": 4,
            }],
        })
        nd_i = len(nodes)
        nodes.append({
            "name": pd["id"], "mesh": mg_i,
            "extras": {
                "label": pd["label"], "group": pd["group"], "accuracy": pd["accuracy"],
                "complexity": pd["complexity"], "is_shell": pd["is_shell"],
            },
        })
        scene_nodes.append(nd_i)

        bb = pd["bbox_mm"]
        dims_mm = [round(bb[3] - bb[0], 1), round(bb[4] - bb[1], 1), round(bb[5] - bb[2], 1)]
        manifest_web.append({
            "id": pd["id"], "label": pd["label"], "group": pd["group"],
            "complexity": pd["complexity"], "accuracy": pd["accuracy"],
            "description": pd["description"], "specs": pd["specs"],
            "color_key": pd["color_key"], "tex_role": tex_role,
            "color_hex": "#{:02x}{:02x}{:02x}".format(
                int(pd["color"][0] * 255), int(pd["color"][1] * 255), int(pd["color"][2] * 255)
            ),
            "is_shell": pd["is_shell"], "dims_mm": dims_mm,
            "volume_litres": pd["volume_litres"], "triangles": int(len(fs)),
            "archival_triangles": int(pd.get("triangles", len(fs))),
            "stl_file": f"cad/stl/{pd['id']}.stl",
            "explode_yup": [round(pd["explode"][0] * S, 4), round(pd["explode"][2] * S, 4), round(-pd["explode"][1] * S, 4)],
            "center_yup": [round(0.5 * (bb[0] + bb[3]) * S, 4), round(0.5 * (bb[2] + bb[5]) * S, 4), round(-0.5 * (bb[1] + bb[4]) * S, 4)],
            "bbox_yup": [round(bb[0] * S, 4), round(bb[2] * S, 4), round(-bb[4] * S, 4), round(bb[3] * S, 4), round(bb[5] * S, 4), round(-bb[1] * S, 4)],
        })

    bin_data = b"".join(bin_chunks)
    if (-len(bin_data)) % 4:
        bin_data += b"\x00" * ((-len(bin_data)) % 4)
    gltf = {
        "asset": {"version": "2.0", "generator": "Chandrayaan-3 Identity-Scale Web PBR Exporter v2"},
        "scene": 0, "scenes": [{"name": "Chandrayaan3_Full_Stack", "nodes": scene_nodes}],
        "nodes": nodes, "meshes": meshes_g, "materials": materials,
        "buffers": [{"byteLength": len(bin_data)}], "bufferViews": buffer_views, "accessors": accessors,
        "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}],
        "images": images, "textures": textures,
    }
    jb = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    if (-len(jb)) % 4:
        jb += b" " * ((-len(jb)) % 4)
    with open(WEB_GLB_OUT, "wb") as fp:
        fp.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(jb) + 8 + len(bin_data)))
        fp.write(struct.pack("<II", len(jb), 0x4E4F534A))
        fp.write(jb)
        fp.write(struct.pack("<II", len(bin_data), 0x004E4942))
        fp.write(bin_data)

    if os.path.exists(STEP_SRC):
        shutil.copy2(STEP_SRC, os.path.join(WEB_STEP_DIR, "Chandrayaan3_Final.step"))

    mb = round(os.path.getsize(WEB_GLB_OUT) / (1024 * 1024), 2)
    web_manifest = {
        "project": "ISRO Chandrayaan-3 Interactive 3D Study System",
        "cad_source": "FreeCAD 26.3 B-Rep Solids (Chandrayaan3_Final.FCStd / .step)",
        "units": "meters (Y-up in Three.js/GLB) | mm (FreeCAD/STEP/STL)",
        "vikram_landed_ground_y": 2.07,
        "total_parts": len(manifest_web),
        "web_glb_mb": mb,
        "web_opt_glb_mb": mb,
        "web_triangles": total_out_f,
        "web_vertices": total_out_v,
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
    print(f"DONE! Identity-Scale Web PBR GLB: {mb:.2f} MB | {len(manifest_web)} parts | {total_out_v:,} verts | {total_out_f:,} tris")


if __name__ == "__main__":
    main()
