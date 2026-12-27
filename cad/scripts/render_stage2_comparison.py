"""
Render Stage 2 native FreeCAD 26.3 B-Rep solids (from tessellated FreeCAD meshes)
and create a side-by-side comparison sheet against real ISRO flight photos & CAD!
"""
from __future__ import annotations
import json
import math
import os
import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"I:\Vikram_Pragyan_3D_Study_System"
META = os.path.join(ROOT, "cad", "freecad", "stage2_manifest.json")
OUT_DIR = os.path.join(ROOT, "docs", "comparisons")


def look_at(eye, target, up=(0, 0, 1)):
    e, t, u = np.asarray(eye, float), np.asarray(target, float), np.asarray(up, float)
    f = t - e; f /= max(np.linalg.norm(f), 1e-12)
    r = np.cross(f, u)
    if np.linalg.norm(r) < 1e-6: r = np.cross(f, np.array([0, 1, 0.0]))
    r /= max(np.linalg.norm(r), 1e-12)
    u2 = np.cross(r, f)
    M = np.eye(4); M[0, :3], M[1, :3], M[2, :3] = r, u2, -f; M[:3, 3] = -M[:3, :3] @ e
    return M


def render_parts(parts_data, eye, target, w=620, h=700, fov=32.0, up=(0, 0, 1),
                 explode=0.0, hide_shells=False, title="", bg=(0.07, 0.09, 0.14)):
    img = np.broadcast_to(np.array(bg, np.float32)[None, None, :], (h, w, 3)).copy()
    zbuf = np.full((h, w), np.inf, dtype=np.float32)
    view = look_at(eye, target, up).T.astype(np.float32)
    f = 0.5 * h / math.tan(math.radians(fov * 0.5))
    cx, cy = w * 0.5, h * 0.5
    eye_v = np.asarray(eye, np.float32)
    l1 = np.array([-0.52, -0.68, 0.72], np.float32); l1 /= np.linalg.norm(l1)
    l2 = np.array([0.75, 0.25, 0.35], np.float32); l2 /= np.linalg.norm(l2)
    l3 = np.array([0.20, 0.85, 0.45], np.float32); l3 /= np.linalg.norm(l3)

    for pd, v, faces, vn in parts_data:
        if hide_shells and pd["is_shell"]:
            continue
        ev = np.array(pd["explode"], np.float32) * explode
        vw = v + ev if explode > 0 else v
        vc = (np.hstack([vw, np.ones((len(vw), 1), np.float32)]) @ view)[:, :3]
        depth = -vc[:, 2]
        ok = (depth[faces[:, 0]] > 20) & (depth[faces[:, 1]] > 20) & (depth[faces[:, 2]] > 20)
        if not np.any(ok): continue
        fo = faces[ok]
        inv_d = 1.0 / np.maximum(depth, 1e-4)
        sx = cx + vc[:, 0] * f * inv_d
        sy = cy - vc[:, 1] * f * inv_d
        tx0, tx1, tx2 = sx[fo[:, 0]], sx[fo[:, 1]], sx[fo[:, 2]]
        ty0, ty1, ty2 = sy[fo[:, 0]], sy[fo[:, 1]], sy[fo[:, 2]]
        area = (tx1 - tx0) * (ty2 - ty0) - (tx2 - tx0) * (ty1 - ty0)
        xn = np.floor(np.minimum(np.minimum(tx0, tx1), tx2)).astype(np.int32)
        xx = np.ceil(np.maximum(np.maximum(tx0, tx1), tx2)).astype(np.int32)
        yn = np.floor(np.minimum(np.minimum(ty0, ty1), ty2)).astype(np.int32)
        yx = np.ceil(np.maximum(np.maximum(ty0, ty1), ty2)).astype(np.int32)
        keep = (np.abs(area) > 0.25) & (xx >= 0) & (xn < w) & (yx >= 0) & (yn < h)
        if not np.any(keep): continue
        fo, area = fo[keep], area[keep]
        xn = np.maximum(0, xn[keep]); xx = np.minimum(w - 1, xx[keep])
        yn = np.maximum(0, yn[keep]); yx = np.minimum(h - 1, yx[keep])
        col = np.array(pd["color"], np.float32)
        ck = pd["color_key"]
        met = 0.85 if ck in ("gold_mli","gold_bright","titanium","alu_silver","steel_bolt","copper_lva","copper_coil","white_osr") else 0.30
        shin = 48.0 if met > 0.5 else 24.0

        # Painter fast-path per triangle with Z-buffer
        for k in range(len(fo)):
            i0, i1, i2 = fo[k]
            x0, x1, y0, y1 = int(xn[k]), int(xx[k]), int(yn[k]), int(yx[k])
            if x0 > x1 or y0 > y1: continue
            ax0, ay0, az0 = sx[i0], sy[i0], depth[i0]
            ax1, ay1, az1 = sx[i1], sy[i1], depth[i1]
            ax2, ay2, az2 = sx[i2], sy[i2], depth[i2]
            ia = 1.0 / area[k]
            px = np.arange(x0, x1 + 1, dtype=np.float32)[None, :]
            py = np.arange(y0, y1 + 1, dtype=np.float32)[:, None]
            w0 = ((ax1 - px) * (ay2 - py) - (ax2 - px) * (ay1 - py)) * ia
            w1 = ((ax2 - px) * (ay0 - py) - (ax0 - px) * (ay2 - py)) * ia
            w2 = 1.0 - w0 - w1
            ins = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
            if not np.any(ins): continue
            iz0, iz1, iz2 = 1.0 / az0, 1.0 / az1, 1.0 / az2
            zz = 1.0 / np.maximum(w0 * iz0 + w1 * iz1 + w2 * iz2, 1e-6)
            zb = zbuf[y0:y1+1, x0:x1+1]
            m = ins & (zz < zb)
            if not np.any(m): continue
            zb[m] = zz[m]
            b0 = (w0 * iz0 * zz)[m]; b1 = (w1 * iz1 * zz)[m]; b2 = (w2 * iz2 * zz)[m]
            n = b0[:, None]*vn[i0] + b1[:, None]*vn[i1] + b2[:, None]*vn[i2]
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-8)
            wp = b0[:, None]*vw[i0] + b1[:, None]*vw[i1] + b2[:, None]*vw[i2]
            vd = eye_v[None, :] - wp; vd /= np.maximum(np.linalg.norm(vd, axis=1, keepdims=True), 1e-8)
            n = np.where(np.sum(n * vd, axis=1, keepdims=True) < 0, -n, n)
            nd1 = np.clip(n @ l1, 0, 1)[:, None]; nd2 = np.clip(n @ l2, 0, 1)[:, None]; nd3 = np.clip(n @ l3, 0, 1)[:, None]
            h1 = l1 + vd; h1 /= np.maximum(np.linalg.norm(h1, axis=1, keepdims=True), 1e-8)
            s1 = (np.clip(np.sum(n * h1, axis=1), 0, 1) ** shin)[:, None]
            sc = col * met + (1.0 - met)
            ds = 1.0 - 0.50 * met
            img[y0:y1+1, x0:x1+1][m] = np.clip(col * (0.28 + 0.80*nd1*ds + 0.34*nd2*ds + 0.22*nd3) + sc*0.52*s1, 0, 1)

    pil = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGB")
    if title:
        d = ImageDraw.Draw(pil)
        try: fnt = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 15)
        except: fnt = ImageFont.load_default()
        d.rectangle([0, 0, w, 28], fill=(10, 14, 22))
        d.text((10, 5), title, fill=(240, 204, 102), font=fnt)
    return pil


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    meta = json.load(open(META, encoding="utf-8"))
    parts_data = []
    for pd in meta["parts"]:
        mj = json.load(open(pd.get("preview_json") or pd["mesh_json"], encoding="utf-8"))
        v = np.array(mj["v"], np.float32)
        f = np.array(mj["f"], np.int32)
        if len(f) == 0: continue
        if len(f) > 15000:
            step = max(1, len(f) // 10000)
            f = f[::step]
        # Compute flat-weighted vertex normals cleanly
        vn = np.zeros_like(v, np.float64)
        v0, v1, v2 = v[f[:,0]].astype(np.float64), v[f[:,1]].astype(np.float64), v[f[:,2]].astype(np.float64)
        fn = np.cross(v1 - v0, v2 - v0)
        np.add.at(vn, f[:,0], fn); np.add.at(vn, f[:,1], fn); np.add.at(vn, f[:,2], fn)
        vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-8)
        parts_data.append((pd, v, f, vn.astype(np.float32)))

    print(f"Loaded {len(parts_data)} FreeCAD B-Rep solids for rendering.")
    # Key views
    im_iso = render_parts(parts_data, (-4900, -5600, 3200), (0, 0, 2250), w=600, h=700, title="FreeCAD B-Rep Iso (-X,-Y): Full Core Stack")
    im_iso.save(os.path.join(OUT_DIR, "stage2_iso.png"))
    im_cut = render_parts(parts_data, (-4400, -5000, 3000), (0, 0, 2250), w=600, h=700, hide_shells=True, title="Cutaway: 2×780L PM + 2×470L Vikram Tanks & Bay")
    im_cut.save(os.path.join(OUT_DIR, "stage2_cutaway.png"))
    im_exp = render_parts(parts_data, (-6300, -7200, 3600), (0, 0, 2250), w=600, h=700, explode=0.95, title="Exploded: Bolts, Rings, Tanks, SHAPE, Engines")
    im_exp.save(os.path.join(OUT_DIR, "stage2_exploded.png"))
    im_under = render_parts(parts_data, (-2800, -3400, -600), (0, 0, 2100), w=600, h=700, title="Underside: 440N LAM, 8×22N, 4×800N, Sep Ring")
    im_under.save(os.path.join(OUT_DIR, "stage2_underside.png"))

    # Side-by-side comparison vs REAL ISRO photo (im_clean_02.jpg) & PM CAD (pm_main.jpg)!
    def fit_panel(im, w, h, lbl):
        c = Image.new("RGB", (w, h), (16, 20, 30))
        im2 = im.copy(); im2.thumbnail((w-8, h-34), Image.LANCZOS)
        c.paste(im2, ((w-im2.size[0])//2, 30 + (h-32-im2.size[1])//2))
        d = ImageDraw.Draw(c)
        try: fnt = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 15)
        except: fnt = ImageFont.load_default()
        d.rectangle([0, 0, w, 28], fill=(10, 14, 22))
        d.text((10, 5), lbl, fill=(240, 204, 102), font=fnt)
        return c

    real_stack = Image.open(os.path.join(ROOT, "research", "photos", "im_clean_02.jpg")).convert("RGB")
    real_pm = Image.open(os.path.join(ROOT, "research", "photos", "pm_main.jpg")).convert("RGB")
    real_dyn = Image.open(os.path.join(ROOT, "research", "photos", "im_dyn_01.jpg")).convert("RGB")

    sheet = Image.new("RGB", (600*3, 700*2), (8, 10, 16))
    sheet.paste(fit_panel(real_stack, 600, 700, "REAL ISRO Flight Stack (im_clean_02.jpg)"), (0, 0))
    sheet.paste(im_iso, (600, 0))
    sheet.paste(im_cut, (1200, 0))
    sheet.paste(fit_panel(real_dyn, 600, 700, "REAL ISRO Acoustic Underbelly (im_dyn_01.jpg)"), (0, 700))
    sheet.paste(im_under, (600, 700))
    sheet.paste(im_exp, (1200, 700))
    out_cmp = os.path.join(OUT_DIR, "stage2_comparison.png")
    sheet.save(out_cmp, "PNG")
    print("SAVED:", out_cmp)


if __name__ == "__main__":
    main()
