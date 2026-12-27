"""
STAGE 3 — ISRO Chandrayaan-3 COMPLETE INTEGRATED STACK (FreeCAD 26.3 Native B-Rep CAD)
Includes ALL Stage 2 fixes + full exterior, landing gear springs/hydraulics/clevises/bolts,
stepped +Y Vikram solar wing, PM 758W wing, multi-color electronics wiring harnesses,
sensors, payloads, 2-segment precision ramp w/ cutouts, and Pragyan 6-wheel rocker-bogie rover!

Complexity tags stored on every FreeCAD solid:
  - "general"     : Major spacecraft modules, outer panels, solar wings, legs, engines, rover
  - "study"       : Adds internal tanks, avionics, batteries, RWs, saddles, pipes, sensors, payloads
  - "engineering" : Adds individual hex bolt rings, nuts, washers, helical springs, clevis pins,
                    wiring harness looms, connector blocks, cooling ribs, and valve manifolds
"""
from __future__ import annotations
import json
import math
import os

import FreeCAD
from FreeCAD import Base
import Part
import Import

ROOT = r"I:\Vikram_Pragyan_3D_Study_System"
OUT_FCSTD = os.path.join(ROOT, "cad", "freecad", "Chandrayaan3_Final.FCStd")
OUT_STEP = os.path.join(ROOT, "cad", "step", "Chandrayaan3_Final.step")
OUT_META = os.path.join(ROOT, "cad", "freecad", "final_manifest.json")
OUT_TESS_DIR = os.path.join(ROOT, "cad", "final_meshes")

# ---- Verified & Fixed Datums (mm, 1:1 scale, Right-Handed Z-up) ----
Z_LVA_BOT = 0.0
Z_LVA_TOP = 520.0
Z_PM_BOT = 520.0
Z_PM_TOP = 1600.0            # PM height = 1080 mm (ESTIMATED from grid_im_clean_02)
PM_W = 1840.0                # Widened slightly from 1700 so 2x780L tanks + saddles clear walls cleanly!
PM_HW = PM_W * 0.5           # 920 mm
Z_IMAC_BOT = 1600.0
Z_IMAC_TOP = 2660.0
Z_SEP_BOT = 2660.0
Z_SEP_TOP = 2892.0
Z_VIK_BOT = 2920.0
H_VIK = 1166.0               # CONFIRMED ISRO Vikram body height!
Z_VIK_TOP = Z_VIK_BOT + H_VIK  # 4086 mm

W_BOT = 880.0                # Vikram core flats bottom (1760 mm; ~2000 mm w/ solar wings!)
CH_BOT = 260.0
W_TOP = 770.0                # Top flats (1540 mm, ~5.4° inward batter)
CH_TOP = 220.0
ENG_R = 580.0                # Nudged to 580 mm -> clean 14 mm radial gap outside IMAC top flange!

FOOT_XY = 1280.0             # Landing footpad centers (outer diagonal span ~3.95 m)
FOOT_R = 165.0               # Ø330 mm honeycomb footpad drum
FOOT_H = 152.0
LEG_SWIVEL_Z = Z_VIK_BOT - 850.0 + 182.0  # Landed datum Z_ground_vik = Z_VIK_BOT - 850 = 2070 mm!
Z_VIK_GROUND = Z_VIK_BOT - 850.0          # 2070 mm (in full stack coords, feet hang above PM)

BAY_HX = 405.0
BAY_Y_MIN = -860.0
BAY_Y_MAX = 135.0
BAY_Z_BOT = Z_VIK_BOT + 32.0   # 2952 mm
BAY_Z_TOP = Z_VIK_BOT + 495.0  # 3415 mm

# Accurate Material Color Palette (matching real ISRO clean-room photos — Comment 5 & 9!)
COL = {
    "copper_lva": (0.64, 0.31, 0.11),
    "white_ring": (0.91, 0.92, 0.94),
    "white_osr": (0.88, 0.90, 0.94),
    "white_strut": (0.91, 0.92, 0.94),
    "alu_silver": (0.76, 0.78, 0.82),
    "steel_bolt": (0.62, 0.65, 0.70),
    "steel_dark": (0.20, 0.22, 0.25),
    "titanium": (0.72, 0.70, 0.66),
    "gold_mli": (0.94, 0.73, 0.13),
    "gold_bright": (0.98, 0.80, 0.18),
    "solar_gaas": (0.11, 0.08, 0.33),     # Real deep midnight indigo-violet GaAs (lm_clean_03!)
    "solar_pm": (0.13, 0.11, 0.22),       # Real dark charcoal-indigo PM wing (im_clean_01!)
    "ramp_black": (0.10, 0.11, 0.13),
    "nozzle_carbon": (0.13, 0.13, 0.15),
    "ceramic_white": (0.95, 0.95, 0.92),
    "shape_green": (0.14, 0.56, 0.22),
    "shape_black": (0.11, 0.12, 0.14),
    "copv_amber": (0.84, 0.60, 0.22),
    "avionics_blue": (0.16, 0.36, 0.62),
    "battery_green": (0.15, 0.48, 0.31),
    "copper_footpad": (0.58, 0.26, 0.11),
    "copper_antenna": (0.80, 0.42, 0.14),
    "olive_damper": (0.28, 0.38, 0.24),
    "cfrp_dark": (0.16, 0.18, 0.21),
    "lens_glass": (0.08, 0.26, 0.48),
    "wheel_gold": (0.86, 0.64, 0.16),
    "lra_mirror": (0.68, 0.84, 0.96),
    "harness_red": (0.78, 0.15, 0.13),
    "harness_blue": (0.15, 0.42, 0.82),
    "harness_orange": (0.90, 0.45, 0.09),
    "harness_yellow": (0.92, 0.78, 0.12),
    "harness_blk": (0.10, 0.10, 0.12),
    "valves_red": (0.80, 0.18, 0.16),
    "spring_steel": (0.52, 0.56, 0.62),
    "honeycomb_deck": (0.83, 0.85, 0.88),
}


def V(x, y, z): return Base.Vector(float(x), float(y), float(z))
def B(sx, sy, sz, cx=0.0, cy=0.0, cz=0.0): return Part.makeBox(sx, sy, sz, V(cx - sx*0.5, cy - sy*0.5, cz - sz*0.5))
def HC(ro, ri, h, z0=0.0): return Part.makeCylinder(ro, h, V(0, 0, z0)).cut(Part.makeCylinder(ri, h + 2.0, V(0, 0, z0 - 1.0)))
def HCONE(rbo, rto, wt, h, z0=0.0): return Part.makeCone(rbo, rto, h, V(0, 0, z0)).cut(Part.makeCone(rbo - wt, rto - wt, h + 2.0, V(0, 0, z0 - 1.0)))


def make_hex(flat_r, h, pos=(0, 0, 0), axis=(0, 0, 1)):
    R = flat_r / math.cos(math.pi / 6.0)
    pts = [V(R * math.cos(math.radians(60 * k)), R * math.sin(math.radians(60 * k)), 0) for k in range(6)]
    pts.append(pts[0])
    s = Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, h))
    s.Placement = Base.Placement(V(*pos), Base.Rotation(V(0, 0, 1), V(*axis)))
    return s


def make_bolt_ring(radius, z, count=24, hr=9.0, hh=11.0, wr=13.5, wh=3.5, up=True):
    solids = []
    for k in range(count):
        a = 2.0 * math.pi * k / count
        bx, by = radius * math.cos(a), radius * math.sin(a)
        solids.append(Part.makeCylinder(wr, wh, V(bx, by, z if up else z - wh)))
        solids.append(make_hex(hr, hh, (bx, by, z + wh if up else z - wh - hh)))
    return Part.makeCompound(solids)


def make_radial_bolt_ring(radius, z, count=24, hr=8.0, hh=12.0):
    solids = []
    for k in range(count):
        a = 2.0 * math.pi * k / count
        dx, dy = math.cos(a), math.sin(a)
        solids.append(make_hex(hr, hh, (radius * dx, radius * dy, z), (dx, dy, 0)))
    return Part.makeCompound(solids)


def make_coil_spring(p0, p1, coil_r=38.0, turns=6.5, wire_r=6.5):
    """TRUE smooth 3D helical B-Rep coil spring along line p0->p1!"""
    a, b = V(*p0), V(*p1)
    d = b.sub(a)
    L = d.Length
    pts = []
    steps = max(40, int(turns * 10))
    for i in range(steps + 1):
        t = i / steps
        ang = 2.0 * math.pi * turns * t
        pts.append(V(coil_r * math.cos(ang), coil_r * math.sin(ang), t * L))
    # Build smooth segmented tube along helix (fast, reliable OCCT solid!)
    segs = []
    for i in range(len(pts) - 1):
        sd = pts[i + 1].sub(pts[i])
        segs.append(Part.makeCylinder(wire_r, sd.Length, pts[i], sd))
        if i % 2 == 0:
            segs.append(Part.makeSphere(wire_r, pts[i]))
    cmp = Part.makeCompound(segs)
    cmp.Placement = Base.Placement(a, Base.Rotation(V(0, 0, 1), d))
    return cmp


def make_tube(p0, p1, r):
    a, b = V(*p0), V(*p1)
    d = b.sub(a)
    return Part.makeCylinder(r, max(d.Length, 0.5), a, d)


def make_wire_bundle(points, radius):
    """Smooth continuous segmented harness tube (renders solidly with ZERO striding glitches!)."""
    pts = [V(*p) for p in points]
    segs = []
    for i in range(len(pts) - 1):
        d = pts[i + 1].sub(pts[i])
        if d.Length > 0.5:
            segs.append(Part.makeCylinder(radius, d.Length, pts[i], d))
        segs.append(Part.makeSphere(radius, pts[i]))
    segs.append(Part.makeSphere(radius, pts[-1]))
    return Part.makeCompound(segs)


def make_revolved(prof_rz, z_off=0.0):
    pts = [V(r, 0, z + z_off) for r, z in prof_rz]
    pts.append(pts[0])
    return Part.Face(Part.makePolygon(pts)).revolve(V(0, 0, 0), V(0, 0, 1), 360)


def make_capsule(r, cyl_len, center=(0, 0, 0), axis="Z", with_bosses=True):
    h2 = cyl_len * 0.5
    shp = Part.makeCylinder(r, cyl_len, V(0, 0, -h2)).fuse(Part.makeSphere(r, V(0, 0, -h2))).fuse(Part.makeSphere(r, V(0, 0, h2)))
    if with_bosses:
        # Equatorial weld girth band + twin polar valve boss necks!
        shp = shp.fuse(HC(r + 8, r - 4, 22, -11))
        shp = shp.fuse(Part.makeCylinder(r * 0.14, 48, V(0, 0, h2 + r - 18)))
        shp = shp.fuse(Part.makeCylinder(r * 0.14, 48, V(0, 0, -h2 - r - 30)))
    if axis == "X": shp.rotate(V(0, 0, 0), V(0, 1, 0), 90)
    elif axis == "Y": shp.rotate(V(0, 0, 0), V(1, 0, 0), -90)
    shp.translate(V(*center))
    return shp


def make_oct_wire(hw, ch, z):
    c, w = hw - ch, hw
    pts = [V(c, -w, z), V(w, -c, z), V(w, c, z), V(c, w, z), V(-c, w, z), V(-w, c, z), V(-w, -c, z), V(-c, -w, z), V(c, -w, z)]
    return Part.makePolygon(pts)


def make_sloped_wall(p0, p1, p2, p3, thickness):
    """Exact thick B-Rep quad slab from 4 CCW front corners, extruded inward."""
    a, b, c, d = V(*p0), V(*p1), V(*p2), V(*p3)
    n = b.sub(a).cross(d.sub(a))
    n.normalize()
    face = Part.Face(Part.makePolygon([a, b, c, d, a]))
    return face.extrude(n.multiply(-thickness))


def make_engine_800n(ex, ey, z_top):
    prof = [(46, -120), (38, -148), (44, -172), (62, -210), (82, -262), (100, -320),
            (114, -382), (124, -440), (128, -455), (122, -455), (118, -440), (108, -382),
            (94, -320), (76, -262), (56, -210), (38, -172), (32, -148), (40, -120)]
    bell = make_revolved(prof, z_top)
    for rz, rr in [(-262, 87), (-380, 118), (-448, 132)]:
        bell = bell.fuse(HC(rr, rr - 9, 11, z_top + rz - 5.5))
    bell.translate(V(ex, ey, 0))
    ch = Part.makeCone(46, 58, 72, V(ex, ey, z_top - 116)).fuse(Part.makeCylinder(64, 24, V(ex, ey, z_top - 52))).fuse(
        HC(72, 56, 12, z_top - 28).translated(V(ex, ey, 0)))
    mnt = Part.makeCylinder(78, 22, V(ex, ey, z_top - 22)).fuse(B(18, 96, 40, ex, ey, z_top - 20)).fuse(B(96, 18, 40, ex, ey, z_top - 20))
    bolts = make_bolt_ring(66, z_top - 2, count=8, hr=5.5, hh=7.0, wr=8.0, wh=2.0, up=False).translated(V(ex, ey, 0))
    return bell, ch, mnt, bolts


def make_thruster(pos, aim_dir, sc=1.0):
    prof = [(14*sc, 0), (10*sc, -18*sc), (16*sc, -42*sc), (26*sc, -78*sc), (30*sc, -96*sc),
            (25*sc, -96*sc), (21*sc, -78*sc), (11*sc, -42*sc), (6*sc, -18*sc), (14*sc, 0)]
    nz = make_revolved(prof)
    hd = Part.makeCylinder(19*sc, 34*sc, V(0, 0, 0))
    pl = Base.Placement(V(*pos), Base.Rotation(V(0, 0, -1), V(*aim_dir)))
    nz.Placement = pl; hd.Placement = pl
    return nz, hd


def build_all():
    for d in (os.path.dirname(OUT_FCSTD), os.path.dirname(OUT_STEP), OUT_TESS_DIR):
        os.makedirs(d, exist_ok=True)
    doc = FreeCAD.newDocument("Chandrayaan3_Full_Stack")
    groups = {}
    for g in ["01_LVA_Adapter", "02_Propulsion_Module", "03_IMAC_Interstage",
              "04_Vikram_Structure_MLI", "05_Vikram_Propulsion", "06_Vikram_Power_Avionics",
              "07_Vikram_Landing_Gear", "08_Vikram_Sensors_Payloads", "09_Ramp_Pragyan_Rover"]:
        groups[g] = doc.addObject("App::DocumentObjectGroup", g)

    registry = []

    def add(grp, pid, label, shape, ckey, acc, comp, desc, specs=None, explode=(0,0,0),
            shell=False, tex_role="", dep_tf=None, defl=14.0):
        o = doc.addObject("Part::Feature", pid)
        o.Label = label
        o.Shape = shape
        for prop, val in [("Subsystem", grp), ("Accuracy", acc), ("Complexity", comp),
                          ("Description", desc), ("ColorKey", ckey)]:
            o.addProperty("App::PropertyString", prop, "Education")
            setattr(o, prop, val)
        groups[grp].addObject(o)
        verts, tris = shape.tessellate(defl)
        if len(tris) > 16000:
            verts, tris = shape.tessellate(defl * 1.8)
        fp = os.path.join(OUT_TESS_DIR, f"{pid}.json")
        with open(fp, "w", encoding="utf-8") as tf:
            json.dump({"v": [[round(p.x, 2), round(p.y, 2), round(p.z, 2)] for p in verts],
                       "f": [[int(a), int(b), int(c)] for a, b, c in tris]}, tf, separators=(",", ":"))
        bb = shape.BoundBox
        item = {
            "id": pid, "label": label, "group": grp,
            "color": list(COL[ckey]), "color_key": ckey, "tex_role": tex_role,
            "accuracy": acc, "complexity": comp, "description": desc, "specs": specs or {},
            "valid_brep": bool(shape.isValid()), "volume_litres": round(shape.Volume / 1e6, 3),
            "triangles": len(tris), "explode": list(explode), "is_shell": shell,
            "bbox_mm": [round(bb.XMin, 1), round(bb.YMin, 1), round(bb.ZMin, 1),
                        round(bb.XMax, 1), round(bb.YMax, 1), round(bb.ZMax, 1)],
            "mesh_json": fp, "dep_tf": dep_tf,
        }
        registry.append(item)
        print(f"  [{comp:11s}] {pid}: valid={item['valid_brep']} tris={len(tris)} vol={item['volume_litres']}L")
        return o

    # =========================================================================
    # 01_LVA_ADAPTER (Comment 0 — ribs, bolt flanges, umbilical)
    # =========================================================================
    add("01_LVA_Adapter", "LVA_01_Lower_White_Ring", "LVA Lower White Test Flange Ring",
        HC(635, 560, 108, 0.0).fuse(HC(668, 560, 26, 0.0)), "white_ring", "ESTIMATED", "general",
        "Machined lower interface flange supporting the LVM3 Payload Adapter.", {"Outer Ø": "1336 mm"}, (0, 0, -680))
    add("01_LVA_Adapter", "LVA_02_Copper_Barrel", "LVA Copper-Anodized Payload Adapter Cylinder",
        HCONE(592, 565, 22, 362, 108.0), "copper_lva", "ESTIMATED", "general",
        "Copper-anodized LVM3 Launch Vehicle Adapter cylinder carrying structural loads to the Propulsion Module.", {"Height": "362 mm"}, (0, 0, -480))
    ribs = []
    for k in range(18):
        rb = B(28, 14, 338, 580, 0, 289)
        rb.rotate(V(0, 0, 0), V(0, 0, 1), k * 20.0)
        ribs.append(rb)
    add("01_LVA_Adapter", "LVA_03_Stiffening_Ribs_18x", "LVA 18× Vertical Stiffening Ribs",
        Part.makeCompound(ribs), "copper_lva", "ESTIMATED", "engineering",
        "18 external axial ribs reinforcing the payload adapter against launch buckling.", explode=(0, 0, -420))
    add("01_LVA_Adapter", "LVA_04_Upper_Clampband_Ring", "LVA Upper Separation Clampband Ring",
        HC(604, 535, 50, 470.0), "white_ring", "ESTIMATED", "study",
        "Upper machined clampband flange mating LVM3 adapter to Propulsion Module.", explode=(0, 0, -280))
    add("01_LVA_Adapter", "LVA_05_Lower_Bolts_24x", "LVA Lower Flange Hex Bolts & Washers (24×)",
        make_bolt_ring(644, 26.0, 24, 10, 12, 14, 4, True), "steel_bolt", "ESTIMATED", "engineering",
        "24 aerospace hex bolts and flat washers securing the lower LVA flange.", explode=(0, 0, -760), defl=22.0)
    add("01_LVA_Adapter", "LVA_06_Upper_Bolts_24x", "LVA Upper Radial Hex Fasteners (24×)",
        make_radial_bolt_ring(604, 495.0, 24, 8, 13), "steel_bolt", "ESTIMATED", "engineering",
        "24 radial clamp fasteners joining LVA upper flange to PM.", explode=(0, 0, -240), defl=22.0)
    add("01_LVA_Adapter", "LVA_07_Umbilical_Harness", "LVA Braided Umbilical Cable Loop",
        make_wire_bundle([(-560, -260, 560), (-670, -320, 360), (-715, -260, 130), (-625, -120, 45)], 14.0),
        "harness_blk", "ESTIMATED", "engineering",
        "External launch-pad umbilical power/data cable loop visible in im_clean_02.jpg.", explode=(-340, -180, -360), defl=20.0)

    # =========================================================================
    # 02_PROPULSION_MODULE (Fixed 1840×1840 bus, EXACT 781 L tanks, ZERO overlap!)
    # =========================================================================
    add("02_Propulsion_Module", "PM_01_Bottom_Deck", "PM Bottom Honeycomb Structural Deck",
        B(PM_W, PM_W, 32, 0, 0, Z_PM_BOT + 16), "honeycomb_deck", "ESTIMATED", "study",
        "Lower load-bearing deck of modified I-3K Propulsion Module bus.", {"Size": "1840 × 1840 × 32 mm"}, (0, 0, -280))
    add("02_Propulsion_Module", "PM_02_Top_Deck", "PM Top Honeycomb Deck (IMAC Aperture)",
        B(PM_W, PM_W, 32, 0, 0, Z_PM_TOP - 16).cut(Part.makeCylinder(518, 60, V(0, 0, Z_PM_TOP - 45))),
        "honeycomb_deck", "ESTIMATED", "study", "Upper deck with real Ø1036 mm aperture supporting IMAC.", explode=(0, 0, 220), shell=True)
    posts = [B(64, 64, Z_PM_TOP - Z_PM_BOT - 64, sx * (PM_HW - 36), sy * (PM_HW - 36), (Z_PM_BOT + Z_PM_TOP) * 0.5)
             for sx in (-1, 1) for sy in (-1, 1)]
    add("02_Propulsion_Module", "PM_03_Corner_Longerons", "PM 4× Aluminum Corner Longerons",
        Part.makeCompound(posts), "alu_silver", "ESTIMATED", "study", "Primary corner pillars of I-3K bus.", explode=(0, 0, 0))
    add("02_Propulsion_Module", "PM_04_Central_Thrust_Cylinder", "PM Central Thrust Cylinder",
        HC(440, 418, 1016, Z_PM_BOT + 32), "alu_silver", "ESTIMATED", "study",
        "Internal thrust cylinder carrying 440 N LAM & IMAC launch loads.", explode=(0, 0, 60), shell=True)

    # TWO 780 L Titanium Propellant Tanks (FIXED volume: R=412, L_cyl=920 => ~781.5 L EXACT!)
    # Positioned at X=±458, Y=0, Z=1060 -> span X ∈ [-870, +870] ⊂ [-920, +920]! (50 mm wall clearance!)
    saddles = []
    for sx, tid, tname in [(-1, "PM_05_Tank_780L_MMH", "PM 780 L Titanium Fuel Tank (MMH)"),
                           (1, "PM_06_Tank_780L_MON3", "PM 780 L Titanium Oxidizer Tank (MON-3)")]:
        add("02_Propulsion_Module", tid, tname,
            make_capsule(412.0, 920.0, (sx * 458.0, 0.0, 1060.0), axis="Y", with_bosses=True),
            "titanium", "CONFIRMED (780 L, LPSC) / ESTIMATED (Shape)", "study",
            "One of two 780-litre Ti-6Al-4V tanks confirmed by ISRO/LPSC storing 1,696.39 kg total MMH + MON-3 propellant. Modeled w/ weld girth ring & polar valve bosses.",
            {"Volume": "~782 L (Target 780 L CONFIRMED)", "Material": "Ti-6Al-4V"}, (sx * 520, 0, 90))
        # Real curved titanium mounting saddle brackets bolted to PM floor deck!
        for sy_s in (-310.0, 310.0):
            saddles.append(B(480, 36, 120, sx * 458.0, sy_s, Z_PM_BOT + 92))
            saddles.append(HC(426, 412, 26, -13).rotated(V(0, 0, 0), V(1, 0, 0), 90).translated(V(sx * 458.0, sy_s, 1060.0)))
    add("02_Propulsion_Module", "PM_23_Tank_Saddle_Mounts", "PM Titanium Tank Saddle Cradles & Straps",
        Part.makeCompound(saddles), "alu_silver", "ESTIMATED", "engineering",
        "Structural floor saddles and equatorial clamping straps securing both 780 L propellant tanks.", explode=(0, 0, -60))

    # Auxiliary COPV Pressurant Cylinders (FIXED outside -X/-Y longeron on real aluminum brackets!)
    aux_solids, aux_brackets = [], []
    for iz, pid in [(850.0, "PM_07_Aux_COPV_Lower"), (1250.0, "PM_08_Aux_COPV_Upper")]:
        add("02_Propulsion_Module", pid, f"PM Side Pressurant Cylinder ({'Lower' if iz<1000 else 'Upper'})",
            make_capsule(108.0, 440.0, (-1045.0, -455.0, iz), axis="Y", with_bosses=True),
            "copv_amber", "ESTIMATED (from magenta cylinders in pm_main.jpg)", "study",
            "Side-mounted auxiliary pressurant bottle observed on the -Pitch/-Yaw face in ISRO's PM CAD view (pm_main.jpg); wrapped in MLI on flight hardware.",
            {"Mounting": "External side cradle (-X)"}, (-520, -260, 0))
        for dy in (-145.0, 145.0):
            aux_brackets.append(B(135, 28, 36, -965.0, -455.0 + dy, iz))
            aux_brackets.append(HC(120, 108, 22, -11).rotated(V(0, 0, 0), V(1, 0, 0), 90).translated(V(-1045.0, -455.0 + dy, iz)))
    add("02_Propulsion_Module", "PM_24_Aux_COPV_Brackets", "PM Aux Tank Cradles & Strap Clamps",
        Part.makeCompound(aux_brackets), "alu_silver", "ESTIMATED", "engineering",
        "Bolted aluminum cradles securing the two external side pressurant cylinders.", explode=(-440, -220, 0))

    # PM Exterior Gold-MLI Skins (4 vertical faces — outer shell hideable in Cutaway!)
    pm_skins = [
        ("PM_25_MLI_Wall_PY", "PM +Y Gold MLI Thermal Wall (OSR Cutout)",
         B(PM_W, 24, 1020, 0, PM_HW + 10, 1060).cut(B(620, 60, 560, 260, PM_HW + 10, 1280)), (0, 520, 0)),
        ("PM_26_MLI_Wall_NY", "PM -Y Gold MLI Thermal Wall (SHAPE Face)",
         B(PM_W, 24, 1020, 0, -PM_HW - 10, 1060), (0, -520, 0)),
        ("PM_27_MLI_Wall_PX", "PM +X Gold MLI Thermal Wall",
         B(24, PM_W, 1020, PM_HW + 10, 0, 1060), (520, 0, 0)),
        ("PM_28_MLI_Wall_NX", "PM -X Gold MLI Thermal Wall (Solar Wing Side)",
         B(24, PM_W, 1020, -PM_HW - 10, 0, 1060), (-520, 0, 0)),
    ]
    pm_skins_framed = []
    for sid, slbl, sshp, sev in pm_skins:
        if sid in ("PM_25_MLI_Wall_PY", "PM_26_MLI_Wall_NY"):
            yy = PM_HW + 10 if "PY" in sid else -PM_HW - 10
            sshp = sshp.fuse(B(PM_W + 10, 32, 34, 0, yy, 560)).fuse(B(PM_W + 10, 32, 34, 0, yy, 1560))
            sshp = sshp.fuse(B(34, 32, 1020, -PM_HW, yy, 1060)).fuse(B(34, 32, 1020, PM_HW, yy, 1060))
        else:
            xx = PM_HW + 10 if "PX" in sid else -PM_HW - 10
            sshp = sshp.fuse(B(32, PM_W + 10, 34, xx, 0, 560)).fuse(B(32, PM_W + 10, 34, xx, 0, 1560))
            sshp = sshp.fuse(B(32, 34, 1020, xx, -PM_HW, 1060)).fuse(B(32, 34, 1020, xx, PM_HW, 1060))
        pm_skins_framed.append((sid, slbl, sshp, sev))
    for sid, slbl, sshp, sev in pm_skins_framed:
        add("02_Propulsion_Module", sid, slbl, sshp, "gold_mli", "CONFIRMED (Visual) / ESTIMATED (Cutout mm)",
            "general", "Crinkled gold Kapton multi-layer thermal insulation blanket wrapping the Propulsion Module bus.",
            explode=sev, shell=True, tex_role="gold_mli", defl=24.0)

    # PM GIANT 758 W SINGLE-SIDED SOLAR WING (im_clean_01.jpg!)
    pm_sp_frame = B(24, 1620, 1350, -PM_HW - 240, 0, 1280)
    for rz_sp in (615, 1280, 1945):
        pm_sp_frame = pm_sp_frame.fuse(B(36, 1650, 32, -PM_HW - 238, 0, rz_sp))
    for ry_sp in (-810, -270, 270, 810):
        pm_sp_frame = pm_sp_frame.fuse(B(36, 30, 1380, -PM_HW - 238, ry_sp, 1280))
    pm_sp_hinges = [B(220, 48, 42, -PM_HW - 120, sy, 1020) for sy in (-520, 0, 520)]
    add("02_Propulsion_Module", "PM_29_Solar_Wing_758W", "PM 758 W Deployable Solar Panel Wing",
        pm_sp_frame, "solar_pm", "CONFIRMED (758 W, single wing) / ESTIMATED (Dims)", "general",
        "Large single-sided GaAs solar wing generating 758 W to power PM cruise avionics and the SHAPE payload.",
        {"Power": "758 W (CONFIRMED, ISRO)", "Size": "1650 × 1380 mm (2.28 m²)"}, (-880, 0, 140),
        shell=False, tex_role="solar_pm", defl=24.0)
    add("02_Propulsion_Module", "PM_30_Solar_Hinges_Frame", "PM Solar Wing Hinges & Frame Standoffs",
        Part.makeCompound(pm_sp_hinges + [HC(24, 14, 1360, 600).translated(V(-PM_HW - 110, -825, 0))]),
        "alu_silver", "ESTIMATED", "engineering", "Deployment hinge knuckles, torsion springs & standoff brackets.", explode=(-660, 0, 140))

    # 440 N LAM Engine + White Ceramic Collar + 8 x 22 N Attitude Thrusters
    lam_bell = make_revolved([(36,0),(26,-34),(44,-85),(76,-160),(108,-240),(126,-305),
                              (120,-305),(102,-240),(70,-160),(38,-85),(20,-34),(30,0)], 395.0)
    add("02_Propulsion_Module", "PM_09_Engine_440N_LAM", "PM 440 N LAM Main Engine Bell",
        lam_bell, "nozzle_carbon", "CONFIRMED (440 N, LPSC) / ESTIMATED (Dims)", "general",
        "Primary 440 N Liquid Apogee Motor performing Earth orbit raising and Lunar Orbit Insertion.", {"Thrust": "440 N (CONFIRMED)"}, (0, 0, -840))
    add("02_Propulsion_Module", "PM_10_LAM_Heatshield", "PM 440 N Ceramic Thermal Shield Cone",
        HCONE(168, 72, 16, 130, 395.0), "ceramic_white", "ESTIMATED", "study",
        "White ceramic radiation shield cone protecting PM bottom deck from LAM plume heating.", explode=(0, 0, -680))

    pm_pods, pm_nz, pm_hd = [], [], []
    for sx in (-1, 1):
        for sy in (-1, 1):
            pm_pods.append(B(230, 230, 76, sx * 765, sy * 765, Z_PM_BOT - 38))
            for ox, oy, ax, ay in [(sx*695, sy*795, sx*0.2, sy*0.4), (sx*795, sy*695, sx*0.4, sy*0.2)]:
                nz, hd = make_thruster((ox, oy, Z_PM_BOT - 72), (ax, ay, -0.88), 0.85)
                pm_nz.append(nz); pm_hd.append(hd)
    add("02_Propulsion_Module", "PM_11_Thruster_Pods_4x", "PM 4× Corner Thruster Mount Pods",
        Part.makeCompound(pm_pods), "white_ring", "ESTIMATED", "study", "Protective white mounting pods for 22 N corner thrusters.", explode=(0, 0, -340))
    add("02_Propulsion_Module", "PM_12_Thrusters_22N_8x", "PM 8× 22 N AOCS Attitude Thrusters",
        Part.makeCompound(pm_nz), "nozzle_carbon", "CONFIRMED (8×22 N, LPSC) / ESTIMATED (Dims)", "study",
        "Eight 22 N attitude-control thrusters confirmed by LPSC.", {"Thrust": "22 N each"}, explode=(0, 0, -440))
    add("02_Propulsion_Module", "PM_13_Thrusters_22N_Heads", "PM 22 N Injector & Valve Bodies (8×)",
        Part.makeCompound(pm_hd), "titanium", "ESTIMATED", "engineering", "Injector heads & solenoid valves.", explode=(0, 0, -390))

    # PM Stainless Piping + Fixed Avionics (relocated clear of tanks!) + SHAPE + TTC + Star Sensor + OSR + Multi-color Wiring!
    pm_pipes = [
        make_wire_bundle([(-458, -400, 635), (-320, -280, 565), (0, -90, 495)], 14),
        make_wire_bundle([(458, -400, 635), (320, -280, 565), (0, 90, 495)], 14),
        make_wire_bundle([(-458, 420, 635), (-690, 690, 560), (-765, 765, 495)], 9),
        make_wire_bundle([(458, 420, 635), (690, 690, 560), (765, 765, 495)], 9),
    ]
    add("02_Propulsion_Module", "PM_14_Propellant_Piping", "PM Stainless Propellant Feed Manifold",
        Part.makeCompound(pm_pipes), "alu_silver", "ESTIMATED", "engineering",
        "High-pressure SS-316L propellant feedlines routing MMH/MON-3 from 780 L tanks to 440 N LAM & 22 N thrusters.", explode=(0, 0, -180), defl=22.0)

    # SHAPE Payload mounted cleanly on -Y exterior wall outside gold MLI
    add("02_Propulsion_Module", "PM_15_SHAPE_Electronics", "SHAPE Payload — EODS Electronics Unit",
        (B(220, 145, 118, -430, -PM_HW - 90, 1340)
        .fuse(B(248, 20, 142, -430, -PM_HW - 26, 1340))
        .fuse(Part.makeCompound([B(12, 152, 108, -510 + k * 32, -PM_HW - 94, 1340) for k in range(6)]))
        .fuse(Part.makeCylinder(18, 30, V(-540, -PM_HW - 90, 1340), V(-1, 0, 0)))), "shape_green", "CONFIRMED (4.8 kg, ~25 W) / ESTIMATED (Dims)", "general",
        "Spectro-polarimetry of HAbitable Planet Earth (SHAPE) AOTF electronics unit studying Earth as an exoplanet proxy.",
        {"Mass": "4.8 kg total", "Power": "~25 W", "Range": "1.0–1.7 µm NIR"}, (-280, -560, 80))
    add("02_Propulsion_Module", "PM_16_SHAPE_Optics", "SHAPE Payload — EODS Optics Housing",
        B(170, 128, 138, -235, -PM_HW - 85, 1340).fuse(Part.makeCylinder(34, 52, V(-235, -PM_HW - 140, 1340), V(0, -1, 0))),
        "shape_black", "CONFIRMED (2.6° FOV) / ESTIMATED (Dims)", "study",
        "Compact NIR optical assembly (2–4 nm spectral resolution, 2.6° FOV).", explode=(-200, -610, 80))
    add("02_Propulsion_Module", "PM_17_SHAPE_Lens", "SHAPE NIR Optical Entrance Window",
        Part.makeCylinder(24, 10, V(-235, -PM_HW - 192, 1340), V(0, -1, 0)), "lens_glass", "ESTIMATED", "engineering",
        "Optical entrance window facing Earth from 100 km lunar orbit.", explode=(-200, -660, 80))

    ttc = []
    for sx in (-1, 1):
        ttc.append(B(285, 76, 120, sx * (PM_HW + 145), -420, 1490))
        ttc.append(Part.makeCylinder(18, 128, V(sx * (PM_HW + 285), -445, 1490), V(sx, 0, 0)))
        ttc.append(Part.makeCylinder(18, 128, V(sx * (PM_HW + 285), -395, 1490), V(sx, 0, 0)))
    add("02_Propulsion_Module", "PM_18_TTC_Antennas", "PM Twin-Tube S-Band TTC Antennas (×2)",
        Part.makeCompound(ttc), "white_ring", "ESTIMATED", "study", "Side-mounted S-band telemetry & tracking booms.", explode=(0, -340, 220))
    add("02_Propulsion_Module", "PM_19_Star_Sensor", "PM Corner Micro Star Sensor",
        B(118, 118, 112, PM_HW + 58, -740, 930).fuse(Part.makeCone(36, 56, 95, V(PM_HW + 110, -740, 930), V(0.7, -0.5, 0.45))),
        "steel_dark", "ESTIMATED", "study", "Star tracker maintaining inertial attitude during cruise.", explode=(420, -260, 0))

    # Relocated PM Avionics & Batteries cleanly centered at X=0 in narrow Y pockets (zero tank collision!)
    add("02_Propulsion_Module", "PM_20_Avionics_Rack", "PM OBC & AOCS Avionics Stack",
        (B(380, 120, 260, 0, PM_HW - 110, 840)
        .fuse(B(424, 18, 286, 0, PM_HW - 56, 840))
        .fuse(Part.makeCompound([B(14, 138, 236, -155 + k * 52, PM_HW - 118, 840) for k in range(7)]))
        .fuse(Part.makeCylinder(20, 28, V(-120, PM_HW - 170, 920), V(0, -1, 0)))
        .fuse(Part.makeCylinder(20, 28, V(120, PM_HW - 170, 920), V(0, -1, 0)))), "avionics_blue", "ESTIMATED", "study",
        "PM On-Board Computer, star-tracker interface, and power distribution electronics.", explode=(0, 380, 0))
    add("02_Propulsion_Module", "PM_20b_LiIon_Battery", "PM Li-ion Battery Bank",
        (B(340, 120, 220, 0, -PM_HW + 110, 840)
        .fuse(B(376, 18, 244, 0, -PM_HW + 56, 840))
        .fuse(Part.makeCompound([B(54, 128, 198, -110 + k * 74, -PM_HW + 114, 840) for k in range(4)]))
        .fuse(Part.makeCylinder(18, 24, V(0, -PM_HW + 170, 910), V(0, 1, 0)))), "battery_green", "ESTIMATED", "study",
        "Rechargeable Li-ion battery bank supporting PM during eclipses.", explode=(0, -380, 0))
    add("02_Propulsion_Module", "PM_21_OSR_Radiator", "PM L-Shaped Silver OSR Thermal Radiator",
        B(290, 16, 860, 110, PM_HW + 24, 1110).fuse(B(380, 16, 480, 390, PM_HW + 24, 1300)),
        "white_osr", "CONFIRMED (Visual im_clean_02) / ESTIMATED (Dims)", "general",
        "Signature L-shaped mirror radiator rejecting heat from internal PM avionics.", explode=(0, 620, 0))

    # Multi-color PM electronics wiring harnesses (power red, data blue, pyro orange!)
    add("02_Propulsion_Module", "PM_22a_Power_Harness_Red", "PM Red Power Bus Wiring Harness",
        make_wire_bundle([(-165, -PM_HW - 28, 840), (-430, -PM_HW - 28, 840), (-430, -PM_HW - 28, 1280), (-845, -PM_HW - 28, 1280)], 9),
        "harness_red", "ESTIMATED", "engineering", "Primary DC power bus harness linking PM battery to SHAPE and solar array.", explode=(0, -420, 0), defl=20.0)
    add("02_Propulsion_Module", "PM_22b_Data_Harness_Blue", "PM Blue Telemetry/Data Bus Harness",
        make_wire_bundle([(-860, PM_HW + 28, 1555), (0, PM_HW + 28, 1555), (860, PM_HW + 28, 1555), (PM_HW + 28, 860, 1555), (PM_HW + 28, 340, 1555)], 8),
        "harness_blue", "ESTIMATED", "engineering", "Redundant MIL-STD-1553B telemetry/command harness linking OBC & TTC booms.", explode=(0, 440, 0), defl=20.0)
    add("02_Propulsion_Module", "PM_22c_Pyro_Harness_Orange", "PM Orange Separation/Pyro Harness",
        make_wire_bundle([(-430, -PM_HW - 36, 1240), (-680, -PM_HW - 36, 1240), (-680, -PM_HW - 36, 610), (-765, -765, 530)], 8),
        "harness_orange", "ESTIMATED", "engineering", "Pyro/valve actuation cables routing to corner 22 N thrusters & IMAC separation.", explode=(-220, -400, -100), defl=20.0)

    # =========================================================================
    # 03_IMAC_INTERSTAGE (12 TRUE boolean holes + hex bolts!)
    # =========================================================================
    add("03_IMAC_Interstage", "IMAC_01_Lower_Cylinder", "IMAC Gold-MLI Structural Cylinder",
        HC(555, 525, 740, Z_IMAC_BOT), "gold_mli", "ESTIMATED", "general",
        "Intermodular Adapter Cone lower cylinder wrapped in gold Kapton MLI.", explode=(0, 0, 260), shell=True, tex_role="gold_mli", defl=20.0)
    add("03_IMAC_Interstage", "IMAC_02_Upper_Cone", "IMAC Tapered Upper Adapter Cone",
        HCONE(555, 438, 28, 320, Z_IMAC_BOT + 740), "gold_mli", "ESTIMATED", "general",
        "Upper tapered cone mating PM adapter to Vikram white separation ring.", explode=(0, 0, 360), shell=True, tex_role="gold_mli", defl=20.0)
    add("03_IMAC_Interstage", "IMAC_03_Clampband", "IMAC Circumferential Clampband Seam",
        HC(576, 548, 26, Z_IMAC_BOT + 732), "alu_silver", "ESTIMATED", "engineering",
        "Separation clampband seam clearly visible in acoustic-chamber photo (im_dyn_01.jpg).", explode=(0, 0, 310))
    add("03_IMAC_Interstage", "IMAC_04_Lower_Bolts_24x", "IMAC Base Hex Bolts & Washers (24×)",
        make_bolt_ring(576, Z_IMAC_BOT, 24, 9, 11, 13, 3.5, True), "steel_bolt", "ESTIMATED", "engineering",
        "24 hex flange bolts securing IMAC to PM upper deck.", explode=(0, 0, 200), defl=22.0)
    sep_ring = HC(435, 392, 232, Z_SEP_BOT).fuse(HC(458, 392, 26, Z_SEP_BOT)).fuse(HC(456, 392, 26, Z_SEP_TOP - 26))
    for k in range(12):
        a = 2.0 * math.pi * k / 12.0
        sep_ring = sep_ring.cut(Part.makeCylinder(43.0, 120.0, V(365*math.cos(a), 365*math.sin(a), Z_SEP_BOT + 116), V(math.cos(a), math.sin(a), 0)))
    add("03_IMAC_Interstage", "IMAC_05_Vikram_White_Sep_Ring", "Vikram White Separation Ring (12 Boolean Holes)",
        sep_ring, "white_ring", "CONFIRMED (Visual lm_clean_01) / ESTIMATED (Dims)", "general",
        "Machined aluminum separation ring with 12 true circular lightening cutouts.", {"Outer Ø": "870 mm", "Holes": "12 boolean bores"}, (0, 0, 440))
    add("03_IMAC_Interstage", "IMAC_06_Sep_Bolts_24x", "Vikram Separation Ring Bolts (24×)",
        make_bolt_ring(446, Z_SEP_BOT + 26, 24, 7, 9, 10, 3, True), "steel_bolt", "ESTIMATED", "engineering",
        "24 hex bolts around Vikram separation flange.", explode=(0, 0, 470), defl=22.0)

    # =========================================================================
    # 04_VIKRAM_STRUCTURE_MLI (Exact 1166 mm, hollow Rover Bay, stepped solar wings!)
    # =========================================================================
    bot_deck = Part.Face(make_oct_wire(W_BOT, CH_BOT, Z_VIK_BOT - 30)).extrude(V(0, 0, 36))
    for k in range(8):
        rb = B(380, 18, 22, 500, 0, Z_VIK_BOT - 40); rb.rotate(V(0, 0, 0), V(0, 0, 1), k * 45.0)
        bot_deck = bot_deck.fuse(rb)
    add("04_Vikram_Structure_MLI", "VIK_01_Bottom_Deck", "Vikram Bottom Structural Thrust Deck",
        bot_deck, "white_ring", "ESTIMATED (from 2000×2000 envelope)", "study",
        "Octagonal lower thrust deck transferring landing impact & 4×800 N engine loads.", explode=(0, 0, 480))
    top_deck = Part.Face(make_oct_wire(W_TOP + 12, CH_TOP + 6, Z_VIK_TOP - 28)).extrude(V(0, 0, 28)).cut(
        Part.makeCylinder(402, 60, V(0, 0, Z_VIK_TOP - 45)))
    add("04_Vikram_Structure_MLI", "VIK_02_Top_Deck", "Vikram Top Radiator Deck (Ø804 mm Bore)",
        top_deck, "white_osr", "CONFIRMED (Visual) / ESTIMATED (Dims)", "general",
        "White OSR-coated upper equipment deck with real Ø804 mm central tank aperture.", explode=(0, 0, 1180), shell=True, tex_role="white_osr")
    add("04_Vikram_Structure_MLI", "VIK_03_Longerons", "Vikram 4× Vertical Structural Longerons",
        Part.makeCompound([Part.makeCylinder(24, H_VIK - 56, V(sx * 610, sy * 610, Z_VIK_BOT + 28)) for sx in (-1, 1) for sy in (-1, 1)]),
        "alu_silver", "ESTIMATED", "study", "Internal aluminum corner pillars.", explode=(0, 0, 720))
    bay_solids = [
        B(BAY_HX * 2 + 28, BAY_Y_MAX - BAY_Y_MIN, 18, 0, (BAY_Y_MIN + BAY_Y_MAX) * 0.5, BAY_Z_BOT - 9),
        B(BAY_HX * 2 + 28, BAY_Y_MAX - BAY_Y_MIN, 20, 0, (BAY_Y_MIN + BAY_Y_MAX) * 0.5, BAY_Z_TOP + 10),
        B(20, BAY_Y_MAX - BAY_Y_MIN, BAY_Z_TOP - BAY_Z_BOT, -BAY_HX - 10, (BAY_Y_MIN + BAY_Y_MAX) * 0.5, (BAY_Z_BOT + BAY_Z_TOP) * 0.5),
        B(20, BAY_Y_MAX - BAY_Y_MIN, BAY_Z_TOP - BAY_Z_BOT, BAY_HX + 10, (BAY_Y_MIN + BAY_Y_MAX) * 0.5, (BAY_Z_BOT + BAY_Z_TOP) * 0.5),
        B(BAY_HX * 2 + 40, 20, BAY_Z_TOP - BAY_Z_BOT + 20, 0, BAY_Y_MAX + 10, (BAY_Z_BOT + BAY_Z_TOP) * 0.5),
    ]
    add("04_Vikram_Structure_MLI", "VIK_04_Rover_Bay", "Vikram Internal Hollow Rover Bay",
        Part.makeCompound(bay_solids), "alu_silver", "CONFIRMED (Holds 917×750×397 mm) / ESTIMATED (Wall t)", "study",
        "Shielded rover bay inside the -Y wall protecting Pragyan during launch, cruise & touchdown.", explode=(0, -240, 680))

    # Sloped octagonal Gold-MLI outer walls
    pb_pts = [(W_BOT - CH_BOT, -W_BOT), (W_BOT, -W_BOT + CH_BOT), (W_BOT, W_BOT - CH_BOT), (W_BOT - CH_BOT, W_BOT),
              (-(W_BOT - CH_BOT), W_BOT), (-W_BOT, W_BOT - CH_BOT), (-W_BOT, -(W_BOT - CH_BOT)), (-(W_BOT - CH_BOT), -W_BOT)]
    pt_pts = [(W_TOP - CH_TOP, -W_TOP), (W_TOP, -W_TOP + CH_TOP), (W_TOP, W_TOP - CH_TOP), (W_TOP - CH_TOP, W_TOP),
              (-(W_TOP - CH_TOP), W_TOP), (-W_TOP, W_TOP - CH_TOP), (-W_TOP, -(W_TOP - CH_TOP)), (-(W_TOP - CH_TOP), -W_TOP)]
    for ei, wid, wlbl, wev in [
        (1, "VIK_MLI_Wall_PX", "Vikram +X Gold MLI Thermal Wall", (580, 0, 740)),
        (3, "VIK_MLI_Wall_PY", "Vikram +Y Gold MLI Thermal Wall", (0, 580, 740)),
        (5, "VIK_MLI_Wall_NX", "Vikram -X Gold MLI Thermal Wall", (-580, 0, 740)),
    ]:
        ej = (ei + 1) % 8
        add("04_Vikram_Structure_MLI", wid, wlbl,
            make_sloped_wall((pb_pts[ei][0], pb_pts[ei][1], Z_VIK_BOT), (pb_pts[ej][0], pb_pts[ej][1], Z_VIK_BOT),
                             (pt_pts[ej][0], pt_pts[ej][1], Z_VIK_TOP), (pt_pts[ei][0], pt_pts[ei][1], Z_VIK_TOP), 28.0),
            "gold_mli", "CONFIRMED", "general", "Aluminized Kapton MLI blanket shielding Vikram hull against lunar extremes.",
            explode=wev, shell=True, tex_role="gold_mli", defl=22.0)

    # Front (-Y) left/right gold cheeks + upper header above Rover Bay opening
    add("04_Vikram_Structure_MLI", "VIK_MLI_Cheek_NY_Left", "Vikram -Y Left Gold MLI Cheek",
        make_sloped_wall((-W_BOT + CH_BOT, -W_BOT, Z_VIK_BOT), (-BAY_HX, -W_BOT, Z_VIK_BOT),
                         (-BAY_HX, -W_TOP, Z_VIK_TOP), (-W_TOP + CH_TOP, -W_TOP, Z_VIK_TOP), 28.0),
        "gold_mli", "CONFIRMED", "general", "Front-left Kapton MLI blanket carrying LHDAC camera pods.", explode=(-360, -480, 700), shell=True, tex_role="gold_mli")
    add("04_Vikram_Structure_MLI", "VIK_MLI_Cheek_NY_Right", "Vikram -Y Right Gold MLI Cheek",
        make_sloped_wall((BAY_HX, -W_BOT, Z_VIK_BOT), (W_BOT - CH_BOT, -W_BOT, Z_VIK_BOT),
                         (W_TOP - CH_TOP, -W_TOP, Z_VIK_TOP), (BAY_HX, -W_TOP, Z_VIK_TOP), 28.0),
        "gold_mli", "CONFIRMED", "general", "Front-right Kapton MLI blanket carrying twin optical baffles.", explode=(360, -480, 700), shell=True, tex_role="gold_mli")
    t_hdr = (BAY_Z_TOP - Z_VIK_BOT) / H_VIK
    y_hb = -W_BOT + (W_BOT - W_TOP) * t_hdr
    add("04_Vikram_Structure_MLI", "VIK_MLI_Bay_Header", "Vikram -Y Upper Rover Bay Header",
        make_sloped_wall((-BAY_HX, y_hb, BAY_Z_TOP), (BAY_HX, y_hb, BAY_Z_TOP), (BAY_HX, -W_TOP, Z_VIK_TOP), (-BAY_HX, -W_TOP, Z_VIK_TOP), 26.0),
        "gold_mli", "CONFIRMED", "study", "Upper thermal panel sealing rover bay above Pragyan hatch.", explode=(0, -460, 860), shell=True, tex_role="gold_mli")

    chamfs = [make_sloped_wall((pb_pts[ei][0], pb_pts[ei][1], Z_VIK_BOT), (pb_pts[(ei+1)%8][0], pb_pts[(ei+1)%8][1], Z_VIK_BOT),
                               (pt_pts[(ei+1)%8][0], pt_pts[(ei+1)%8][1], Z_VIK_TOP), (pt_pts[ei][0], pt_pts[ei][1], Z_VIK_TOP), 28.0)
              for ei in (0, 2, 4, 6)]
    add("04_Vikram_Structure_MLI", "VIK_MLI_Chamfers_4x", "Vikram 4× Diagonal Gold MLI Corner Panels",
        Part.makeCompound(chamfs), "gold_mli", "CONFIRMED", "general", "Four 45° chamfered corner walls mounting legs & sensors.",
        explode=(0, 0, 620), shell=True, tex_role="gold_mli")

    dome = HC(418, 396, 168, Z_VIK_TOP).fuse(Part.makeSphere(418, V(0, 0, Z_VIK_TOP + 165)).cut(B(920, 920, 520, 0, 0, Z_VIK_TOP - 95)))
    arch_pts = [(-442 * math.cos(math.radians(12 + k * 13.0)), 0, Z_VIK_TOP + 150 + 448 * math.sin(math.radians(12 + k * 13.0))) for k in range(13)]
    add("04_Vikram_Structure_MLI", "VIK_MLI_Central_Dome", "Vikram Central Gold-MLI Tank Dome & Arch",
        dome.fuse(make_wire_bundle(arch_pts, 18.0)), "gold_mli", "CONFIRMED (Visual lm_clean_01) / ESTIMATED (Dims)", "general",
        "Insulated dome cap & curved rollover arch covering the protruding upper 470 L MMH titanium tank.",
        explode=(0, 0, 1520), shell=True, tex_role="gold_mli", defl=20.0)

    # =========================================================================
    # 05_VIKRAM_PROPULSION (2×470L Ti tanks, ENG_R=580 -> clean 14 mm IMAC gap!)
    # =========================================================================
    add("05_Vikram_Propulsion", "VIK_05_Tank_470L_MMH", "Vikram 470 L Titanium Fuel Tank (MMH, Central)",
        make_capsule(395.0, 430.0, (0, 0, 4035.0), "Z", with_bosses=True), "titanium",
        "CONFIRMED (470 L, LPSC) / ESTIMATED (Shape)", "study",
        "469.6 L Ti-6Al-4V tank storing MMH fuel; upper dome protrudes above top deck.", {"Volume": "469.6 L (Target 470 L)"}, (0, 0, 1080))
    add("05_Vikram_Propulsion", "VIK_06_Tank_470L_MON3", "Vikram 470 L Titanium Oxidizer Tank (MON-3, Aft)",
        make_capsule(340.0, 850.0, (0, 505.0, 3440.0), "X", with_bosses=True), "titanium",
        "CONFIRMED (470 L, LPSC) / ESTIMATED (Packaging)", "study",
        "473.3 L Ti-6Al-4V tank storing MON-3 oxidizer symmetrically aft of the rover bay.", {"Volume": "473.3 L (Target 470 L)"}, (0, 480, 820))
    add("05_Vikram_Propulsion", "VIK_07_COPV_Helium_2x", "Vikram Helium Pressurant Spheres (COPV ×2)",
        Part.makeCompound([Part.makeSphere(132, V(sx * 555, -240, 3700)).fuse(Part.makeCylinder(24, 38, V(sx * 555, -240, 3538))) for sx in (-1, 1)]),
        "copv_amber", "ESTIMATED", "study", "Two composite-wrapped Helium spheres pressurizing the two 470 L tanks.", explode=(0, -160, 960))

    for eid, elbl, ex, ey, ev in [
        ("VIK_08_Engine_800N_PX", "800 N Throttleable Engine #1 (+X)", ENG_R, 0, (460, 0, 140)),
        ("VIK_09_Engine_800N_NX", "800 N Throttleable Engine #2 (-X)", -ENG_R, 0, (-460, 0, 140)),
        ("VIK_10_Engine_800N_PY", "800 N Throttleable Engine #3 (+Y)", 0, ENG_R, (0, 460, 140)),
        ("VIK_11_Engine_800N_NY", "800 N Throttleable Engine #4 (-Y)", 0, -ENG_R, (0, -460, 140)),
    ]:
        bell, ch, mnt, blt = make_engine_800n(ex, ey, Z_VIK_BOT - 20.0)
        add("05_Vikram_Propulsion", eid, elbl, bell, "nozzle_carbon", "CONFIRMED (800→360 N, LPSC) / ESTIMATED (Bell mm)", "general",
            "Variable-thrust bipropellant engine throttling smoothly from 800 N down to 360 N during powered lunar descent.",
            {"Thrust": "360–800 N (CONFIRMED)", "Radial Clearance": "14 mm clear of IMAC"}, ev)
        add("05_Vikram_Propulsion", f"{eid}_Head", f"{elbl} — Chamber, Gimbal & 8 Bolts",
            ch.fuse(mnt).fuse(blt), "titanium", "ESTIMATED", "engineering",
            "Combustion chamber, injector head, thrust gimbal collar, and 8 mounting hex bolts.", (ev[0], ev[1], ev[2] + 100))

    rcs_nz, rcs_hd = [], []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for ox, oy, ax, ay in [(sx*645, sy*795, sx*0.25, sy*0.30), (sx*795, sy*645, sx*0.32, sy*0.25)]:
                nz, hd = make_thruster((ox, oy, Z_VIK_BOT - 35), (ax, ay, -0.91), 1.0)
                rcs_nz.append(nz); rcs_hd.append(hd)
    add("05_Vikram_Propulsion", "VIK_12_Thrusters_58N_8x", "Vikram 8× 58 N Attitude Thrusters",
        Part.makeCompound(rcs_nz), "nozzle_carbon", "CONFIRMED (8×58 N, LPSC) / ESTIMATED (Dims)", "study",
        "Eight 58 N reaction-control thrusters maintaining pitch/roll/yaw stability.", {"Thrust": "58 N each"}, (0, 0, 260))
    add("05_Vikram_Propulsion", "VIK_13_Thrusters_58N_Heads", "Vikram 58 N Valve Heads (8×)",
        Part.makeCompound(rcs_hd), "titanium", "ESTIMATED", "engineering", "Titanium injector/solenoid valve heads.", explode=(0, 0, 320))
    vp = [make_wire_bundle([(0, 0, 3440), (0, 200, 3180), (0, 200, 3005)], 18),
          make_wire_bundle([(0, 505, 3100), (0, 300, 3040), (0, 200, 3005)], 18)]
    for ex, ey in [(ENG_R, 0), (-ENG_R, 0), (0, ENG_R), (0, -ENG_R)]:
        a = math.atan2(ey, ex)
        vp.append(make_wire_bundle([(220*math.cos(a), 220*math.sin(a), 3005), (ex, ey, 2885)], 15))
    add("05_Vikram_Propulsion", "VIK_14_Feed_Manifold", "Vikram SS-316L Feed Manifold & Pipes",
        Part.makeCompound(vp).fuse(HC(235, 212, 24, 2993)), "alu_silver", "ESTIMATED", "engineering",
        "Swept stainless feedlines routing MMH/MON-3 to all 4 × 800 N engines.", explode=(0, 0, 520), defl=22.0)
    add("05_Vikram_Propulsion", "VIK_15_TFCV_Block", "TFCV Flow Control Valve Block",
        (B(165, 165, 68, 0, 230, 3032)
        .fuse(Part.makeCylinder(34, 62, V(-44, 230, 3066)))
        .fuse(Part.makeCylinder(34, 62, V(44, 230, 3066)))
        .fuse(B(196, 196, 18, 0, 230, 3006))), "valves_red", "CONFIRMED (Component) / ESTIMATED (Dims)", "engineering",
        "Throttleable Flow Control Valve modulating thrust from 800 N down to 360 N.", explode=(0, 220, 480))

    # =========================================================================
    # 06_VIKRAM_POWER_AVIONICS (Stepped +Y wing! Full multi-color wiring looms!)
    # =========================================================================
    # +X solar wing w/ authentic small upper sensor cutout (lm_clean_03.jpg!)
    sp_px = B(28, 1540, 980, 0, 0, 0).cut(B(60, 190, 210, 0, -490, 290))
    sp_px.rotate(V(0, 0, 0), V(0, 1, 0), -5.4); sp_px.translate(V(934, 0, Z_VIK_BOT + 585))
    add("06_Vikram_Power_Avionics", "VIK_SP_PX", "Vikram +Pitch (+X) Solar Panel Wing",
        sp_px, "solar_gaas", "CONFIRMED (738 W total, 3 wings) / ESTIMATED (Cutout mm)", "general",
        "Side-mounted deep-indigo GaAs solar panel (+Pitch face in lm_clean_03.jpg).", {"Power": "738 W combined"}, (820, 0, 740),
        shell=True, tex_role="solar_gaas", defl=20.0)

    # -X solar wing
    sp_nx = B(28, 1540, 920, 0, 0, 0)
    sp_nx.rotate(V(0, 0, 0), V(0, 1, 0), 5.4); sp_nx.translate(V(-934, 0, Z_VIK_BOT + 555))
    add("06_Vikram_Power_Avionics", "VIK_SP_NX", "Vikram -Pitch (-X) Solar Panel Wing",
        sp_nx, "solar_gaas", "CONFIRMED (3 wings) / ESTIMATED (Dims)", "general",
        "Side-mounted GaAs solar panel recessed beneath the RAMBHA-LP stowed boom.", explode=(-820, 0, 740),
        shell=True, tex_role="solar_gaas", defl=20.0)

    # +Y STEPPED/NOTCHED SPLIT SOLAR WING (EXACTLY matching flight photo im_clean_02.jpg!!)
    # Left wing (higher on left, notched at bottom-center + center slot for ChaSTE)
    sp_py_l = B(680, 28, 980, -430, 0, 0).cut(B(220, 60, 260, -200, 0, -370))
    # Right wing (stepped down on lower right matching im_clean_02.jpg!)
    sp_py_r = B(680, 28, 980, 430, 0, 0).cut(B(260, 60, 310, 650, 0, 340)).cut(B(210, 60, 230, 210, 0, -380))
    sp_py = sp_py_l.fuse(sp_py_r)
    sp_py.rotate(V(0, 0, 0), V(1, 0, 0), -5.4); sp_py.translate(V(0, 934, Z_VIK_BOT + 585))
    add("06_Vikram_Power_Avionics", "VIK_SP_PY_Stepped", "Vikram +Yaw (+Y) Stepped/Notched Solar Wing",
        sp_py, "solar_gaas", "CONFIRMED (Cutout pattern im_clean_02.jpg) / ESTIMATED (mm)", "general",
        "Authentic stepped & split +Yaw GaAs solar array contoured around ChaSTE vertical channel and lower corner sensors.",
        explode=(0, 820, 740), shell=True, tex_role="solar_gaas", defl=20.0)

    # Solar standoff struts (engineering detail)
    st_solids = []
    for sy_s in (-560, 0, 560):
        for sz_s in (Z_VIK_BOT + 210, Z_VIK_BOT + 900):
            st_solids.append(make_tube((810, sy_s, sz_s), (924, sy_s, sz_s), 11))
            st_solids.append(make_tube((-810, sy_s, sz_s), (-924, sy_s, sz_s), 11))
    add("06_Vikram_Power_Avionics", "VIK_SP_Standoffs", "Solar Wing Aluminum Standoff Struts",
        Part.makeCompound(st_solids), "alu_silver", "ESTIMATED", "engineering",
        "Stand-off brackets mounting all solar panels off the gold MLI blankets.", explode=(0, 0, 680))

    add("06_Vikram_Power_Avionics", "VIK_16_Avionics_OBC", "Vikram Avionics (OBC, LIRAP, TECE, RF)",
        Part.makeCompound([
        (B(205, 300, 195, sx * 575, 45, Z_VIK_BOT + 280)
         .fuse(B(236, 336, 18, sx * 575, 45, Z_VIK_BOT + 188))
         .fuse(Part.makeCompound([B(226, 14, 178, sx * 575, -75 + k * 60, Z_VIK_BOT + 282) for k in range(5)]))
         .fuse(Part.makeCylinder(22, 34, V(sx * 575, 45, Z_VIK_BOT + 378))))
        for sx in (-1, 1)
    ]),
        "avionics_blue", "CONFIRMED (Systems) / ESTIMATED (Packaging)", "study",
        "Dual-redundant OBC, LIRAP laser gyro package, TECE throttle control, and X/S-band transponders.", explode=(0, 0, 660))
    add("06_Vikram_Power_Avionics", "VIK_17_LiIon_Batteries", "Vikram Li-ion Battery Modules (×2)",
        Part.makeCompound([
        (B(198, 280, 175, sx * 575, -420, Z_VIK_BOT + 240)
         .fuse(B(224, 308, 18, sx * 575, -420, Z_VIK_BOT + 158))
         .fuse(Part.makeCompound([B(206, 56, 160, sx * 575, -504 + k * 84, Z_VIK_BOT + 242) for k in range(3)]))
         .fuse(Part.makeCylinder(16, 26, V(sx * 575, -350, Z_VIK_BOT + 328))))
        for sx in (-1, 1)
    ]),
        "battery_green", "CONFIRMED (Type) / ESTIMATED (Packaging)", "study",
        "Space-grade Lithium-ion batteries powering descent & surface ops.", explode=(0, -240, 620))
    rw_b, rw_r = [], []
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = Part.makeCylinder(108, 72, V(0, 0, -36))
            r = HC(114, 92, 26, -13)
            pl = Base.Placement(V(sx * 455, sy * 355, Z_VIK_TOP - 175), Base.Rotation(sy * 32, -sx * 26, 0))
            c.Placement = pl; r.Placement = pl
            rw_b.append(c); rw_r.append(r)
    add("06_Vikram_Power_Avionics", "VIK_18_Reaction_Wheels", "Vikram 4× Pyramidal Reaction Wheels",
        Part.makeCompound(rw_b), "alu_silver", "CONFIRMED (CAD label) / ESTIMATED (Dims)", "study",
        "Four reaction wheels for fine-pointing attitude stabilization.", explode=(0, 0, 960))
    add("06_Vikram_Power_Avionics", "VIK_19_RW_Stators", "Reaction Wheel Copper Stators (4×)",
        Part.makeCompound(rw_r), "copper_antenna", "ESTIMATED", "engineering", "Brushless-DC stator coils.", explode=(0, 0, 990))

    # Multi-color Vikram internal electronics wiring harnesses!
    add("06_Vikram_Power_Avionics", "VIK_20a_Harness_Power_Red", "Vikram Red Power Bus Harness",
        make_wire_bundle([(-575, -280, Z_VIK_BOT + 310), (-575, 45, Z_VIK_BOT + 310), (-575, 355, Z_VIK_BOT + 310), (-575, 355, Z_VIK_TOP - 220), (-455, 355, Z_VIK_TOP - 220)], 8),
        "harness_red", "ESTIMATED", "engineering", "High-current DC power cables linking Li-ion batteries to OBC & RWs.", explode=(-180, 0, 740), defl=20.0)
    add("06_Vikram_Power_Avionics", "VIK_20b_Harness_Data_Blue", "Vikram Blue Data/MIL-STD Bus Harness",
        make_wire_bundle([(575, -280, Z_VIK_BOT + 310), (575, 45, Z_VIK_BOT + 310), (575, 355, Z_VIK_BOT + 310), (575, 355, Z_VIK_TOP - 220), (455, 355, Z_VIK_TOP - 220)], 8),
        "harness_blue", "ESTIMATED", "engineering", "Redundant telemetry & command bus linking OBC to sensors & star trackers.", explode=(180, 0, 740), defl=20.0)
    add("06_Vikram_Power_Avionics", "VIK_20c_Harness_Sensor_Yellow", "Vikram Yellow Sensor/RF Coax Harness",
        make_wire_bundle([(575, 160, Z_VIK_BOT + 340), (0, 260, Z_VIK_BOT + 180), (-575, 160, Z_VIK_BOT + 340)], 7),
        "harness_yellow", "ESTIMATED", "engineering", "Shielded RF coax & sensor signal harness across equipment bays.", explode=(0, 180, 620), defl=20.0)

    # =========================================================================
    # 07_VIKRAM_LANDING_GEAR (Comment 6: Hydraulics, HELICAL SPRINGS, clevises, hex bolts!)
    # =========================================================================
    for code, lbl, sx, sy in [("FL", "Front-Left (-X,-Y)", -1, -1), ("FR", "Front-Right (+X,-Y)", 1, -1),
                              ("RL", "Rear-Left (-X,+Y)", -1, 1), ("RR", "Rear-Right (+X,+Y)", 1, 1)]:
        pt = V(sx * 755, sy * 755, Z_VIK_BOT + 115)
        pb = V(sx * FOOT_XY, sy * FOOT_XY, LEG_SWIVEL_Z)
        d = pb.sub(pt)
        lerp = lambda t: (pt.x + d.x*t, pt.y + d.y*t, pt.z + d.z*t)
        pm = lerp(0.60); pm_hi = lerp(0.45)

        # Main strut + upper MLI boot + olive damper + hydraulic shaft + gusset
        leg_outer = make_tube(lerp(0.0), lerp(0.55), 46).fuse(B(125, 125, 118).rotated(V(0,0,0), V(0,0,1), 45).translated(V(sx*725, sy*725, Z_VIK_BOT+105)))
        add("07_Vikram_Landing_Gear", f"LEG_{code}_01_Upper_Strut", f"Landing Leg {code} — Primary Strut & Boot",
            leg_outer, "gold_mli", "CONFIRMED (4 legs) / ESTIMATED (Dims)", "general",
            f"Reinforced telescoping main shock leg ({lbl}) wrapped in gold MLI boot.", explode=(sx*620, sy*620, 420), tex_role="gold_mli")
        add("07_Vikram_Landing_Gear", f"LEG_{code}_02_Damper_Hydraulic", f"Landing Leg {code} — Damper Collar & Absorber Housing",
            make_tube(lerp(0.50), lerp(0.64), 52).fuse(make_tube(lerp(0.49), lerp(0.53), 58)).fuse(make_tube(lerp(0.61), lerp(0.65), 55)),
            "olive_damper", "ESTIMATED", "study",
            "Anodized gunmetal-olive lower strut barrel enclosing the single-use crushable aluminum honeycomb energy absorber (URSC design).",
            explode=(sx*740, sy*740, 340))
        add("07_Vikram_Landing_Gear", f"LEG_{code}_02b_Chrome_Piston", f"Landing Leg {code} — Telescoping Piston Shaft",
            make_tube(lerp(0.62), lerp(0.92), 23).fuse(make_tube(lerp(0.91), lerp(1.00), 19)),
            "steel_dark", "ESTIMATED", "study",
            "Hardened metallic telescoping shaft connecting the crushable energy absorber cleanly to the footpad ball-joint swivel.",
            explode=(sx*800, sy*800, 240))
        # Slim machined preload collar + anodized honeycomb retainer sleeve (accurate to im_clean_01/lm_clean_01!)
        add("07_Vikram_Landing_Gear", f"LEG_{code}_03_Coil_Spring", f"Landing Leg {code} — Honeycomb Cartridge & Retainer Rings",
            Part.makeCompound([
                make_tube(lerp(0.64), lerp(0.69), 34),
                make_tube(lerp(0.69), lerp(0.71), 40),
                make_tube(lerp(0.71), lerp(0.76), 31),
                make_tube(lerp(0.76), lerp(0.78), 37),
            ]),
            "alu_silver", "CONFIRMED (Honeycomb Type, URSC) / ESTIMATED (External Sleeve Dims)", "engineering",
            "Machined retainer collars & cutaway representation of the crushable aluminum honeycomb cartridge inside Vikram's leg (real cartridge is enclosed inside the barrel).",
            explode=(sx*860, sy*860, 270), defl=12.0)

        a1 = (sx*510, sy*840, Z_VIK_BOT - 5); a2 = (sx*840, sy*510, Z_VIK_BOT - 5)
        b1 = (sx*435, sy*815, Z_VIK_BOT - 12); b2 = (sx*815, sy*435, Z_VIK_BOT - 12)
        perp = V(-sy, sx, 0); perp.normalize()
        c1 = (pm[0]-perp.x*44, pm[1]-perp.y*44, pm[2]); c2 = (pm[0]+perp.x*44, pm[1]+perp.y*44, pm[2])
        add("07_Vikram_Landing_Gear", f"LEG_{code}_04_VBraces", f"Landing Leg {code} — White V-Brace Struts",
            Part.makeCompound([make_tube(a1, c1, 24), make_tube(a2, c2, 24),
                               make_tube(b1, (pm_hi[0]-perp.x*38, pm_hi[1]-perp.y*38, pm_hi[2]), 15),
                               make_tube(b2, (pm_hi[0]+perp.x*38, pm_hi[1]+perp.y*38, pm_hi[2]), 15)]),
            "white_strut", "CONFIRMED (Visual) / ESTIMATED (Dims)", "general",
            "Triangulated twin white tubular V-braces absorbing lateral touchdown loads.", explode=(sx*560, sy*560, 280))
        # Clevis pins & hex fasteners at gusset & V-brace anchors!
        pins = [Part.makeSphere(27, V(*p)) for p in (a1, a2, b1, b2)]
        pins.append(make_hex(12, 16, (sx*755, sy*755, Z_VIK_BOT + 130)))
        pins.append(make_tube(c1, c2, 16))
        pins.append(make_hex(14, 18, c1, (-perp.x, -perp.y, 0)))
        pins.append(make_hex(14, 18, c2, (perp.x, perp.y, 0)))
        add("07_Vikram_Landing_Gear", f"LEG_{code}_05_Clevis_Fasteners", f"Landing Leg {code} — Clevis Pins & Hex Bolts",
            Part.makeCompound(pins), "steel_bolt", "ESTIMATED (Engineering Detail)", "engineering",
            "Machined pivot joints, clevis pins, and hex locking nuts securing leg struts.", explode=(sx*660, sy*660, 380))

        # Closed burnished amber-bronze honeycomb footpad drum (Ø330×140 mm, matched to im_clean_01/lm_clean_01!)
        fx, fy = sx * FOOT_XY, sy * FOOT_XY
        fp_h = 140.0
        drum = Part.makeCylinder(FOOT_R, fp_h - 10.0, V(0, 0, Z_VIK_GROUND)).fuse(
            Part.makeCone(FOOT_R, FOOT_R - 8.0, 10.0, V(0, 0, Z_VIK_GROUND + fp_h - 10.0))
        ).translated(V(fx, fy, 0))
        add("07_Vikram_Landing_Gear", f"FP_{code}_01_Drum", f"Footpad {code} — Crushable Honeycomb Drum",
            drum, "copper_footpad", "CONFIRMED (Visual) / ESTIMATED (Ø330×140 mm)", "general",
            "Closed amber-bronze anodized aluminum crushable honeycomb drum spreading landing load across lunar regolith.",
            explode=(sx*920, sy*920, 40), tex_role="copper_footpad")
        # Closed machined top cap + low-profile radial stiffener ribs + ball-joint socket boot (NO gaping open wheel!)
        cap_parts = [
            Part.makeCylinder(FOOT_R - 4.0, 10.0, V(0, 0, Z_VIK_GROUND + fp_h - 2.0)),
            HC(FOOT_R + 3.0, FOOT_R - 14.0, 12.0, Z_VIK_GROUND + fp_h - 6.0),
            Part.makeCylinder(58.0, 14.0, V(0, 0, Z_VIK_GROUND + fp_h + 6.0)),
            Part.makeCone(48.0, 30.0, 26.0, V(0, 0, Z_VIK_GROUND + fp_h + 18.0)),
        ]
        for k in range(4):
            rib = B(FOOT_R * 1.88, 12.0, 9.0, 0, 0, Z_VIK_GROUND + fp_h + 9.0)
            rib.rotate(V(0, 0, 0), V(0, 0, 1), k * 45)
            cap_parts.append(rib)
        cap_cmp = Part.makeCompound(cap_parts).translated(V(fx, fy, 0))
        add("07_Vikram_Landing_Gear", f"FP_{code}_02_Spider_Cap", f"Footpad {code} — Machined Top Cap & Ball-Joint Swivel",
            cap_cmp.fuse(Part.makeSphere(27.0, V(fx, fy, LEG_SWIVEL_Z))), "steel_dark", "CONFIRMED (Visual) / ESTIMATED (Dims)", "study",
            "Closed machined footpad top cover with flush radial stiffening ribs & central ball-joint swivel housing.",
            explode=(sx*920, sy*920, 125))

    # =========================================================================
    # 08_VIKRAM_SENSORS_PAYLOADS (All sensors & 4 scientific payloads separated!)
    # =========================================================================
    pc = V(120.0, -560.0, Z_VIK_TOP + 522.0)
    tri_pts = [V(pc.x + 195, pc.y + 55, pc.z - 12), V(pc.x - 195, pc.y + 55, pc.z - 12), V(pc.x, pc.y - 140, pc.z - 12), V(pc.x + 195, pc.y + 55, pc.z - 12)]
    trip_plate = Part.Face(Part.makePolygon(tri_pts)).extrude(V(0, 0, 24))
    trip_legs = [make_tube(a, b, 16) for a, b in zip(
        [(430, -340, Z_VIK_TOP), (-260, -340, Z_VIK_TOP), (120, -735, Z_VIK_TOP)],
        [(pc.x + 170, pc.y + 38, pc.z - 12), (pc.x - 170, pc.y + 38, pc.z - 12), (pc.x, pc.y - 118, pc.z - 12)])]
    add("08_Vikram_Sensors_Payloads", "SENS_01_Tripod_Mast", "Top Tripod Mast & Elevated RF Platform",
        trip_plate.fuse(Part.makeCompound(trip_legs)), "gold_bright", "CONFIRMED (Visual) / ESTIMATED (Dims)", "general",
        "Elevated triangular mast supporting 3 vertical omni S-Band/TTC radome antennas.", explode=(120, -240, 1680))
    ant_solids = [Part.makeCylinder(24, ah, V(ax, ay, pc.z + 12)) for (ax, ay), ah in
                  [((pc.x - 95, pc.y + 12), 145), ((pc.x + 8, pc.y + 18), 165), ((pc.x + 108, pc.y - 18), 215)]]
    add("08_Vikram_Sensors_Payloads", "SENS_02_Omni_Antennas_3x", "3× White Cylindrical S-Band/TTC Radomes",
        Part.makeCompound(ant_solids), "ceramic_white", "CONFIRMED (Visual lm_clean_01) / ESTIMATED (Dims)", "study",
        "Three vertical omnidirectional RF antennas providing redundant Earth/Orbiter relay links.", explode=(120, -240, 1920))

    # 3× Angled Copper MGA Parabolic Dishes
    dishes = []
    for dx, dy, rz in [(-490, -280, -35), (490, 280, 145), (-490, 310, 45)]:
        dsh = Part.makeCone(108, 12, 42, V(0, 0, -42)).cut(Part.makeCone(98, 4, 42, V(0, 0, -34)))
        dsh = dsh.fuse(Part.makeCylinder(7, 86, V(0, 0, -32))).fuse(Part.makeSphere(15, V(0, 0, 56)))
        dsh.rotate(V(0, 0, 0), V(1, 0, 0), 38); dsh.rotate(V(0, 0, 0), V(0, 0, 1), rz)
        dsh.translate(V(dx, dy, Z_VIK_TOP + 108))
        dishes.append(dsh.fuse(Part.makeCylinder(25, 98, V(dx, dy, Z_VIK_TOP))))
    add("08_Vikram_Sensors_Payloads", "SENS_03_MGA_Dishes_3x", "X/S-Band Medium-Gain Dish Antennas (×3)",
        Part.makeCompound(dishes), "copper_antenna", "CONFIRMED (Visual) / ESTIMATED (Dims)", "study",
        "Three angled parabolic dishes flanking the central dome for direct-to-Earth telemetry.", explode=(-180, 180, 1520))

    # LDV, LASA, KaRA, LHDAC, LHVC + Star Sensors
    ldv = B(162, 148, 142).fuse(Part.makeCone(72, 54, 46, V(0, 74, 0), V(0, 1, 0)))
    for ox_l, oz_l in [(-32, 18), (32, 18), (0, -24)]:
        ldv = ldv.fuse(Part.makeCylinder(15, 24, V(ox_l, 114, oz_l), V(0, 1, 0)))
    ldv = ldv.fuse(B(188, 22, 166, 0, -68, 0))
    ldv.rotate(V(0,0,0), V(1,0,0), -24); ldv.rotate(V(0,0,0), V(0,0,1), 45); ldv.translate(V(-725, 725, Z_VIK_BOT + 945))
    add("08_Vikram_Sensors_Payloads", "SENS_04_LDV", "Laser Doppler Velocimeter (LDV)",
        ldv, "ceramic_white", "CONFIRMED (New Ch-3 sensor, ISRO) / ESTIMATED (Dims)", "study",
        "3-beam laser sensor measuring real-time 3-axis velocity relative to lunar terrain during descent.", explode=(-780, 780, 920))
    lasa = B(190, 180, 185); lasa.rotate(V(0,0,0), V(1,0,0), -30); lasa.rotate(V(0,0,0), V(0,0,1), 45); lasa.translate(V(-815, 815, Z_VIK_BOT + 290))
    add("08_Vikram_Sensors_Payloads", "SENS_05_LASA", "Laser Altimeter (LASA)",
        lasa.fuse(Part.makeCylinder(40, 48, V(-855, 855, Z_VIK_BOT + 190))), "gold_mli", "CONFIRMED (ISRO) / ESTIMATED (Dims)", "study",
        "Downward laser altimeter measuring precise height above the Moon during terminal descent.", explode=(-780, 780, 460), tex_role="gold_mli")
    kara = B(182, 152, 158).fuse(Part.makeCone(84, 58, 54, V(0, 76, 0), V(0, 1, 0)))
    kara = kara.fuse(Part.makeCylinder(24, 28, V(0, 118, 0), V(0, 1, 0))).fuse(B(206, 22, 182, 0, -68, 0))
    kara.rotate(V(0,0,0), V(1,0,0), -22); kara.rotate(V(0,0,0), V(0,0,1), -45); kara.translate(V(735, 735, Z_VIK_BOT + 925))
    add("08_Vikram_Sensors_Payloads", "SENS_06_KaRA", "Ka-Band Radar Altimeter (KaRA)",
        kara, "ceramic_white", "CONFIRMED (ISRO) / ESTIMATED (Dims)", "study",
        "Ka-band radar altimeter measuring slant range and altitude from orbit through braking.", explode=(780, 780, 920))
    cams = [Part.makeCylinder(42, 110, V(dx, -955, Z_VIK_BOT + 495), V(0, 1, 0)) for dx in (525, 650)]
    for dz, ra in [(880, -18), (645, -28), (405, -22)]:
        cb = B(88, 120, 108); cb.rotate(V(0,0,0), V(1,0,0), ra); cb.translate(V(-575, -860, Z_VIK_BOT + dz)); cams.append(cb)
    add("08_Vikram_Sensors_Payloads", "SENS_07_LHDAC_Cameras", "LHDAC Hazard Avoidance & LI Cameras",
        Part.makeCompound(cams), "alu_silver", "CONFIRMED (ISRO) / ESTIMATED (Dims)", "study",
        "Optical cameras scanning craters/boulders in real time for autonomous hazard avoidance.", explode=(0, -760, 760))
    lhvc_s = [B(160, 290, 96, 555, 815, Z_VIK_BOT + 1055),
              Part.makeCylinder(26, 200, V(520, 895, Z_VIK_BOT + 1055), V(0, 1, 0)),
              Part.makeCylinder(26, 200, V(595, 895, Z_VIK_BOT + 1055), V(0, 1, 0))]
    for sx, sy, rz in [(-420, 80, 25), (380, -120, -145)]:
        lhvc_s.append(B(118, 118, 122, sx, sy, Z_VIK_TOP + 62))
        lhvc_s.append(Part.makeCone(36, 52, 86, V(sx, sy, Z_VIK_TOP + 123)))
    add("08_Vikram_Sensors_Payloads", "SENS_08_LHVC_Star_Sensors", "LHVC Mast, LPDC & Dual Star Sensors",
        Part.makeCompound(lhvc_s), "ceramic_white", "CONFIRMED (ISRO) / ESTIMATED (Dims)", "study",
        "Horizontal velocity camera boom & micro star trackers providing inertial orientation.", explode=(420, 180, 1220))

    # 4 Scientific Payloads on Vikram
    rh = (-765.0, -560.0, Z_VIK_TOP - 45.0)
    add("08_Vikram_Sensors_Payloads", "PAY_01_RAMBHA_LP", "RAMBHA-LP Langmuir Probe & 1 m Boom",
        B(78, 88, 92, *rh).fuse(make_tube(rh, (rh[0]-25, rh[1]+995, rh[2]), 12)).fuse(Part.makeSphere(26, V(rh[0]-25, rh[1]+1020, rh[2]))),
        "cfrp_dark", "CONFIRMED (Ø50 mm, 1 m boom, SPL/ISRO)", "general",
        "Plasma density sensor on deployable 1-meter CFRP boom clearing the lander's plasma sheath.",
        {"Probe": "Ø50 mm metallic sphere", "Boom": "~1000 mm CFRP"}, (-980, -240, 1120))
    ch_sh = B(130, 118, 340, 0, 938, Z_VIK_BOT + 545).fuse(Part.makeCylinder(34, 490, V(0, 946, Z_VIK_BOT + 100))).fuse(
        Part.makeCone(2.5, 10.5, 250, V(0, 946, Z_VIK_BOT - 45)))
    add("08_Vikram_Sensors_Payloads", "PAY_02_ChaSTE", "ChaSTE Thermal Conductivity Probe",
        ch_sh, "copper_antenna", "CONFIRMED (10 RTDs, ~10 cm depth, ISRO)", "general",
        "Controlled penetration probe measuring temperature profile & thermal conductivity of South Polar lunar regolith.",
        {"Sensors": "10 RTD bands", "Penetration": "~10 cm"}, (0, 940, 420))
    add("08_Vikram_Sensors_Payloads", "PAY_03_ILSA", "ILSA Lunar MEMS Seismometer",
        B(260, 102, 260, 0, -928, Z_VIK_BOT + 670).fuse(HC(100, 82, 16, -8).rotated(V(0,0,0), V(1,0,0), 90).translated(V(0, -990, Z_VIK_BOT + 670))),
        "gold_mli", "CONFIRMED (3-axis MEMS, LEOS/ISRO) / ESTIMATED (Dims)", "general",
        "Triple-axis MEMS seismometer dropped onto lunar regolith beside the ramp to measure moonquakes.", explode=(0, -1080, 740), tex_role="gold_mli")
    # NASA LRA (GSFC, CONFIRMED Ø51.1 × 16.5 mm, 20 g, 8 × Ø12.7 mm quartz corner-cubes)
    # Mounted unobstructed on Vikram's TOP DECK corner (Z_VIK_TOP=4086 mm; exact XY corner ESTIMATED)
    lra_x, lra_y, lra_z = 520.0, -520.0, Z_VIK_TOP + 2.0
    # Thin circular aluminum mounting flange (Ø60×3.5 mm) + 4 tiny screw tabs + Ø51.1×16.5 mm dome
    lra_flange = Part.makeCylinder(30.0, 3.5, V(lra_x, lra_y, lra_z))
    lra_dome = Part.makeSphere(25.55, V(lra_x, lra_y, lra_z - 9.05)).cut(
        B(80, 80, 60, lra_x, lra_y, lra_z - 30.0))
    lra_base = lra_flange.fuse(lra_dome)
    for ang_deg in (45, 135, 225, 315):
        ar = math.radians(ang_deg)
        lra_base = lra_base.fuse(Part.makeCylinder(4.0, 3.5, V(lra_x + 31.0 * math.cos(ar), lra_y + 31.0 * math.sin(ar), lra_z)))
    add("08_Vikram_Sensors_Payloads", "PAY_04_NASA_LRA", "NASA Laser Retroreflector Array (LRA Base Dome)",
        lra_base, "gold_bright", "CONFIRMED (51.1×16.5 mm, top deck, NASA GSFC) / ESTIMATED (Corner XY)", "study",
        "Passive NASA 'Oreo-sized' gold-anodized hemispherical mount (~20 g) mounted on Vikram's top deck corner facing upward (>30° elevation) for lunar laser ranging.",
        {"Diameter": "51.1 mm", "Height": "16.5 mm", "Mass": "~20 g", "Position": "Top deck corner (est. XY)"}, (520, -520, 1480))
    # 8 Separate Quartz Corner-Cube Retroreflector Prisms (Ø12.7 mm: 1 zenith + 7 ring at ~40° tilt!)
    prisms = [Part.makeCylinder(6.35, 3.2, V(lra_x, lra_y, lra_z + 14.2), V(0, 0, 1))]
    for k in range(7):
        az = math.radians(k * (360.0 / 7.0))
        tilt = math.radians(40.0)
        nx, ny, nz = math.sin(tilt) * math.cos(az), math.sin(tilt) * math.sin(az), math.cos(tilt)
        px = lra_x + 17.5 * math.cos(az) * math.sin(tilt)
        py = lra_y + 17.5 * math.sin(az) * math.sin(tilt)
        pz = lra_z + 16.5 * math.cos(tilt) - 3.2
        prisms.append(Part.makeCylinder(6.35, 3.5, V(px, py, pz), V(nx, ny, nz)))
    add("08_Vikram_Sensors_Payloads", "PAY_04b_LRA_Prisms_8x", "NASA LRA — 8× Quartz Corner-Cube Prisms",
        Part.makeCompound(prisms), "lra_mirror", "CONFIRMED (8 × Ø12.7 mm quartz prisms, NASA GSFC)", "study",
        "Eight precision fused-silica corner-cube retroreflectors arranged around the dome hemisphere to bounce orbiter laser pulses straight back to their source.",
        {"Count": "8 prisms", "Aperture": "12.7 mm each", "Useful Angle": "±20°/prism"}, (520, -520, 1560))

    # =========================================================================
    # 09_RAMP_PRAGYAN_ROVER (Exact cutouts, hinge knuckles, 917×750×397 mm!)
    # =========================================================================
    r1 = B(760, 900, 24, 0, -390, BAY_Z_BOT - 12)
    # Real weight-saving cutouts matching ISRO rover_views.jpg! (Comment 3 & 4!)
    r1 = r1.cut(B(260, 240, 60, 0, -560, BAY_Z_BOT - 12)).cut(B(210, 170, 60, 0, -240, BAY_Z_BOT - 12))
    r1 = r1.fuse(B(32, 900, 56, -378, -390, BAY_Z_BOT + 14)).fuse(B(32, 900, 56, 378, -390, BAY_Z_BOT + 14))
    add("09_Ramp_Pragyan_Rover", "RAMP_01_Seg1_Inner", "Rover Ramp Segment 1 (Cutout Bridge Deck)",
        r1, "alu_silver", "CONFIRMED (Visual rover_views.jpg) / ESTIMATED (mm)", "general",
        "Inner deployable bridge ramp with wheel guide rails and weight-saving cutouts.", explode=(0, -680, 460))
    r2_len = 1100.0
    r2 = B(785, 30, r2_len, 0, -882, Z_VIK_BOT + 45 + r2_len * 0.5).cut(B(240, 60, 240, 0, -882, Z_VIK_BOT + 670))
    # Side rails + perimeter hinge knuckles
    r2 = r2.fuse(B(28, 36, r2_len, -392, -882, Z_VIK_BOT + 45 + r2_len * 0.5)).fuse(B(28, 36, r2_len, 392, -882, Z_VIK_BOT + 45 + r2_len * 0.5))
    add("09_Ramp_Pragyan_Rover", "RAMP_02_Seg2_Outer_Door", "Rover Ramp Segment 2 (Outer India/ISRO Door)",
        r2, "ramp_black", "CONFIRMED (Visual lm_clean_01.jpg) / ESTIMATED (mm)", "general",
        "Outer hinged door displaying optical calibration checkerboards, Tricolor national plaque & ISRO emblem.",
        explode=(0, -860, 620), shell=True, tex_role="ramp_door")

    # Pragyan Rover (exact 917×750×397 mm inside bay!)
    cx_r, cy_r, z0_r = 0.0, -365.0, BAY_Z_BOT + 2.0
    bz_b, bz_t = z0_r + 170.0, z0_r + 360.0
    pch = B(560, 760, 190, cx_r, cy_r, bz_b + 95).fuse(B(578, 780, 18, cx_r, cy_r, bz_t + 6)).fuse(
        B(220, 82, 92, cx_r, cy_r - 412, bz_b + 100))
    for sx in (-1, 1):
        pch = pch.fuse(B(58, 62, 54, cx_r + sx * 125, cy_r - 348, bz_t + 38))
    pch = pch.fuse(B(130, 88, 72, cx_r - 90, cy_r + 416, bz_b + 65)).fuse(Part.makeCylinder(26, 68, V(cx_r - 90, cy_r + 436, bz_b - 20)))
    add("09_Ramp_Pragyan_Rover", "PRAG_01_Chassis_Payloads", "Pragyan Rover Chassis, NavCams, APXS & LIBS",
        pch, "gold_mli", "CONFIRMED (917×750×397 mm, 26 kg, ISRO)", "general",
        "Six-wheeled 26 kg robotic rover housing twin 1 MP stereo NavCams, APXS, and LIBS spectrometers.",
        {"Dimensions": "917 × 750 × 397 mm", "Mass": "26 kg"}, (0, -980, 560), tex_role="gold_mli")
    add("09_Ramp_Pragyan_Rover", "PRAG_02_Solar_Panel_50W", "Pragyan 50 W Deployable Solar Panel",
        (B(490, 634, 14, cx_r, cy_r + 15, bz_t + 26)
        .fuse(B(508, 22, 22, cx_r, cy_r + 15 - 316, bz_t + 26))
        .fuse(B(508, 22, 22, cx_r, cy_r + 15 + 316, bz_t + 26))
        .fuse(B(22, 652, 22, cx_r - 246, cy_r + 15, bz_t + 26))
        .fuse(B(22, 652, 22, cx_r + 246, cy_r + 15, bz_t + 26))
        .fuse(B(496, 18, 12, cx_r, cy_r + 15, bz_t + 16))), "solar_gaas", "CONFIRMED (50 W, ISRO)", "general",
        "Single-wing 50 W GaAs solar panel hinging upright after egress to catch low South Polar sunlight.",
        {"Power": "50 W peak"}, (0, -980, 840), tex_role="solar_gaas")
    rb_parts, wh_parts = [], []
    for sx in (-1, 1):
        wx = cx_r + sx * 342.0
        hip = (cx_r + sx * 294, cy_r - 30, bz_b + 95); bp = (cx_r + sx * 328, cy_r + 175, z0_r + 185)
        wyl = [cy_r - 365, cy_r - 10, cy_r + 365]; wz = z0_r + 90
        rb_parts.extend([make_tube(hip, (wx - sx * 28, wyl[0], wz), 12), make_tube(hip, bp, 12),
                         make_tube(bp, (wx - sx * 28, wyl[1], wz), 11), make_tube(bp, (wx - sx * 28, wyl[2], wz), 11),
                         Part.makeSphere(20, V(*hip)), Part.makeSphere(16, V(*bp))])
        for wy in wyl:
            rim = HC(90, 78, 62, -31).rotated(V(0,0,0), V(0,1,0), 90).translated(V(wx, wy, wz))
            hub = Part.makeCylinder(22, 52, V(wx - 26, wy, wz), V(1, 0, 0))
            spks = []
            for k in range(6):
                sp = B(16, 162, 11, 0, 0, 0); sp.rotate(V(0,0,0), V(1,0,0), k * 30); sp.translate(V(wx, wy, wz)); spks.append(sp)
            wh_parts.append(rim.fuse(hub).fuse(Part.makeCompound(spks)))
    add("09_Ramp_Pragyan_Rover", "PRAG_03_Rocker_Bogie", "Pragyan Rocker-Bogie Suspension Linkage",
        Part.makeCompound(rb_parts), "alu_silver", "CONFIRMED (Type, ISRO) / ESTIMATED (Dims)", "study",
        "Passive rocker-bogie differential suspension keeping all 6 wheels grounded over lunar rocks.", explode=(0, -980, 420))
    add("09_Ramp_Pragyan_Rover", "PRAG_04_Wheels_6x", "Pragyan 6× Spoked Gold Titanium Wheels",
        Part.makeCompound(wh_parts), "wheel_gold", "CONFIRMED (6 wheels, ISRO) / ESTIMATED (Ø180 mm)", "general",
        "Six independently driven BLDC spoked metallic-gold lunar wheels.", {"Wheel Ø": "~180 mm (EST.)"}, (0, -980, 320))

    doc.recompute()
    doc.saveAs(OUT_FCSTD)
    print(f"SAVED FCStd: {OUT_FCSTD} ({os.path.getsize(OUT_FCSTD)/1024:.1f} KB)")

    export_objs = [o for o in doc.Objects if o.isDerivedFrom("Part::Feature")]
    Import.export(export_objs, OUT_STEP)
    print(f"SAVED STEP:  {OUT_STEP} ({os.path.getsize(OUT_STEP)/1024:.1f} KB)")

    all_ok = all(x["valid_brep"] for x in registry)
    t_tot = sum(x["triangles"] for x in registry)
    counts = {k: sum(1 for x in registry if x["complexity"] == k) for k in ("general", "study", "engineering")}
    with open(OUT_META, "w", encoding="utf-8") as mf:
        json.dump({"stage": 4, "parts_count": len(registry), "all_valid_brep": all_ok,
                   "total_triangles": t_tot, "complexity_counts": counts, "parts": registry}, mf, indent=2)
    print(f"STAGE 4 v2 CAD COMPLETE: {len(registry)} B-Rep solids, valid={all_ok}, tris={t_tot:,}, complexity={counts}")


build_all()
