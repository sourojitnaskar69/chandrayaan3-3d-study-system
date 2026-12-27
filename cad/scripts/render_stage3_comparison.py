"""
Ultra-fast crisp C++ OpenCV painter renderer for the 130-part FreeCAD 26.3 Stage 3 B-Rep stack.
Renders 6 high-res inspection views + side-by-side comparison sheet vs real ISRO photos in ~10s!
"""
from __future__ import annotations
import json
import math
import os
import time
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"I:\Vikram_Pragyan_3D_Study_System"
META = os.path.join(ROOT, "cad", "freecad", "stage3_manifest.json")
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


def render_fast(pd_list, eye, target, w=720, h=864, fov=32.0, up=(0, 0, 1),
                explode=0.0, hide_shells=False, max_comp="engineering",
                filter_prefix=None, title="", bg=(15, 20, 32)):
    rank = {"general": 0, "study": 1, "engineering": 2}
    mr = rank[max_comp]
    canvas = np.full((h, w, 3), bg[::-1], dtype=np.uint8)  # BGR for cv2
    view = look_at(eye, target, up).T.astype(np.float32)
    f = 0.5 * h / math.tan(math.radians(fov * 0.5))
    cx, cy = w * 0.5, h * 0.5
    eye_v = np.asarray(eye, np.float32)
    l1 = np.array([-0.52, -0.68, 0.72], np.float32); l1 /= np.linalg.norm(l1)
    l2 = np.array([0.75, 0.25, 0.35], np.float32); l2 /= np.linalg.norm(l2)
    l3 = np.array([0.20, 0.85, 0.45], np.float32); l3 /= np.linalg.norm(l3)

    all_pts2d, all_z, all_bgr = [], [], []
    for pd, v, faces, fn in pd_list:
        if hide_shells and pd["is_shell"]: continue
        if rank[pd["complexity"]] > mr: continue
        if filter_prefix and not any(pd["id"].startswith(px) for px in filter_prefix): continue
        vw = v + (np.array(pd["explode"], np.float32) * explode) if explode > 0 else v
        vc = (np.hstack([vw, np.ones((len(vw), 1), np.float32)]) @ view)[:, :3]
        depth = -vc[:, 2]
        ok = (depth[faces[:, 0]] > 25) & (depth[faces[:, 1]] > 25) & (depth[faces[:, 2]] > 25)
        if not np.any(ok): continue
        fo = faces[ok]; fno = fn[ok]
        inv_d = 1.0 / np.maximum(depth, 1e-4)
        sx = cx + vc[:, 0] * f * inv_d
        sy = cy - vc[:, 1] * f * inv_d
        p0x, p1x, p2x = sx[fo[:, 0]], sx[fo[:, 1]], sx[fo[:, 2]]
        p0y, p1y, p2y = sy[fo[:, 0]], sy[fo[:, 1]], sy[fo[:, 2]]
        vis = (np.maximum(np.maximum(p0x, p1x), p2x) >= 0) & (np.minimum(np.minimum(p0x, p1x), p2x) < w) & \
              (np.maximum(np.maximum(p0y, p1y), p2y) >= 0) & (np.minimum(np.minimum(p0y, p1y), p2y) < h)
        if not np.any(vis): continue
        fo, fno = fo[vis], fno[vis]
        # Skip sub-pixel noise on giant curved harnesses while keeping shapes solid
        pts = np.stack([
            np.stack([sx[fo[:, 0]], sy[fo[:, 0]]], axis=-1),
            np.stack([sx[fo[:, 1]], sy[fo[:, 1]]], axis=-1),
            np.stack([sx[fo[:, 2]], sy[fo[:, 2]]], axis=-1),
        ], axis=1).astype(np.int32)
        zm = (depth[fo[:, 0]] + depth[fo[:, 1]] + depth[fo[:, 2]]) * (1.0 / 3.0)
        cmid = (vw[fo[:, 0]] + vw[fo[:, 1]] + vw[fo[:, 2]]) * (1.0 / 3.0)
        vd = eye_v[None, :] - cmid
        vd /= np.maximum(np.linalg.norm(vd, axis=1, keepdims=True), 1e-8)
        dot_nv = np.sum(fno * vd, axis=1, keepdims=True)
        n = np.where(dot_nv < 0, -fno, fno)
        nd1 = np.clip(n @ l1, 0, 1)[:, None]; nd2 = np.clip(n @ l2, 0, 1)[:, None]; nd3 = np.clip(n @ l3, 0, 1)[:, None]
        h1 = l1 + vd; h1 /= np.maximum(np.linalg.norm(h1, axis=1, keepdims=True), 1e-8)
        ck = pd["color_key"]
        met = 0.86 if ck in ("gold_mli","gold_bright","titanium","alu_silver","steel_bolt","copper_lva","copper_footpad","copper_antenna","wheel_gold","spring_steel") else 0.28
        shin = 56.0 if met > 0.5 else 28.0
        ds = 1.0 - 0.50 * met
        col = np.array(pd["color"], np.float32)
        sc = col * met + (1.0 - met)
        s1 = (np.clip(np.sum(n * h1, axis=1), 0, 1) ** shin)[:, None]
        rgb = np.clip(col * (0.28 + 0.82*nd1*ds + 0.34*nd2*ds + 0.22*nd3) + sc*0.52*s1, 0, 1)
        bgr = (rgb[:, ::-1] * 255).astype(np.uint8)
        all_pts2d.append(pts); all_z.append(zm); all_bgr.append(bgr)

    if all_pts2d:
        pts_all = np.concatenate(all_pts2d, axis=0)
        z_all = np.concatenate(all_z, axis=0)
        bgr_all = np.concatenate(all_bgr, axis=0)
        order = np.argsort(-z_all)  # Far -> Near painter sort
        for idx in order:
            c = bgr_all[idx]
            cv2.fillConvexPoly(canvas, pts_all[idx], (int(c[0]), int(c[1]), int(c[2])), cv2.LINE_AA)

    pil = Image.fromarray(canvas[:, :, ::-1], "RGB")
    if title:
        d = ImageDraw.Draw(pil)
        try: fnt = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 16)
        except: fnt = ImageFont.load_default()
        d.rectangle([0, 0, w, 32], fill=(10, 14, 22))
        d.text((12, 6), title, fill=(240, 204, 102), font=fnt)
    return pil


def fit_panel(im, w, h, lbl):
    c = Image.new("RGB", (w, h), (16, 20, 30))
    im2 = im.copy(); im2.thumbnail((w - 8, h - 36), Image.LANCZOS)
    c.paste(im2, ((w - im2.size[0]) // 2, 34 + (h - 36 - im2.size[1]) // 2))
    d = ImageDraw.Draw(c)
    try: fnt = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 16)
    except: fnt = ImageFont.load_default()
    d.rectangle([0, 0, w, 32], fill=(10, 14, 22))
    d.text((12, 6), lbl, fill=(240, 204, 102), font=fnt)
    return c


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    meta = json.load(open(META, encoding="utf-8"))
    pd_list = []
    for pd in meta["parts"]:
        mj = json.load(open(pd["mesh_json"], encoding="utf-8"))
        v = np.array(mj["v"], np.float32); f = np.array(mj["f"], np.int32)
        if len(f) == 0: continue
        fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-8)
        pd_list.append((pd, v, f, fn.astype(np.float32)))
    print(f"Loaded {len(pd_list)} Stage 3 B-Rep solids.")

    t0 = time.time()
    im_py = render_fast(pd_list, (0, 8100, 2550), (0, 0, 2400), 660, 792, title="FreeCAD B-Rep +Y: Stepped Wing, ChaSTE & OSR")
    im_py.save(os.path.join(OUT_DIR, "stage3_back_plus_y.png"))
    im_ny = render_fast(pd_list, (-3400, -7800, 2750), (0, 0, 2400), 660, 792, title="FreeCAD B-Rep Iso -X/-Y: PM Wing, SHAPE & Ramp")
    im_ny.save(os.path.join(OUT_DIR, "stage3_iso_front.png"))
    im_cut = render_fast(pd_list, (-4600, -5200, 3200), (0, 0, 2400), 660, 792, hide_shells=True, title="Cutaway: 2×785L + 2×470L Tanks, Wiring & RWs")
    im_cut.save(os.path.join(OUT_DIR, "stage3_cutaway.png"))
    im_exp = render_fast(pd_list, (-6600, -7900, 4150), (0, 0, 2400), 660, 792, explode=0.90, title="Engineering Explode (130 B-Rep Parts!)")
    im_exp.save(os.path.join(OUT_DIR, "stage3_exploded.png"))
    im_leg = render_fast(pd_list, (-2350, -2550, 2650), (-1040, -1040, 2520), 660, 560, fov=28.0,
                        filter_prefix=("LEG_FL", "FP_FL"), title="Close-Up: Leg FL Coil Spring, Damper & Clevis Bolts")
    im_leg.save(os.path.join(OUT_DIR, "stage3_leg_closeup.png"))
    im_vik = render_fast(pd_list, (-1800, -5200, 3500), (0, -200, 3450), 660, 560, fov=32.0,
                        filter_prefix=("VIK_", "SENS_", "PAY_", "RAMP_", "PRAG_", "LEG_", "FP_", "IMAC_05", "IMAC_06"),
                        title="Vikram Lander + Sensors + Sep Ring + Payloads")
    im_vik.save(os.path.join(OUT_DIR, "stage3_vikram_only.png"))

    r_stack = Image.open(os.path.join(ROOT, "research", "photos", "im_clean_02.jpg")).convert("RGB")
    r_pm = Image.open(os.path.join(ROOT, "research", "photos", "im_clean_01.jpg")).convert("RGB")
    sheet = Image.new("RGB", (660 * 3, 792 * 2), (8, 10, 16))
    sheet.paste(fit_panel(r_stack, 660, 792, "REAL ISRO +Y Stack (im_clean_02.jpg)"), (0, 0))
    sheet.paste(im_py, (660, 0))
    sheet.paste(im_ny, (1320, 0))
    sheet.paste(fit_panel(r_pm, 660, 792, "REAL ISRO PM Wing & SHAPE (im_clean_01.jpg)"), (0, 792))
    sheet.paste(im_cut, (660, 792))
    sheet.paste(im_exp, (1320, 792))
    out_cmp = os.path.join(OUT_DIR, "stage3_comparison.png")
    sheet.save(out_cmp, "PNG")
    print(f"DONE in {time.time()-t0:.1f}s -> {out_cmp}")


if __name__ == "__main__":
    main()
