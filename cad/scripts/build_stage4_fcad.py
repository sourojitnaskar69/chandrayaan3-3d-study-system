"""
STAGE 4 v2 — Precision FreeCAD 26.3 B-Rep Build (135 Valid Named Solids):
Applies ALL Stage 3 fixes + verified NASA LRA + realistic ISRO footpads/legs:
  1. Expanded VIK_MLI_Central_Dome (R=418 mm, +45 mm tall) — zero MMH tank poke-through!
  2. Solar wings nudged outward +24 mm (±934 mm) — zero wall corner grazing!
  3. Orthogonal 90° aerospace cable-tray wiring looms — PM_22b routed cleanly ABOVE OSR mirror!
  4. PM_30 hinge line flush; ChaSTE raised +55 mm; ILSA seated cleanly!
  5. REALISTIC NASA LRA (per NASA GSFC & ISRO publications):
     - Relocated from antenna tripod mast → unobstructed +X/-Y corner of Vikram's TOP DECK (Z=4086 mm)!
     - Exact CONFIRMED dimensions: Ø51.1 mm × 16.5 mm hemispherical gold-anodized dome + Ø60 mm flange!
     - Added separate crystal-quartz glass part PAY_04b_LRA_Prisms_8x (8× Ø12.7 mm corner-cube prisms:
       1 zenith + 7 ring tilted at 40°)!
  6. REALISTIC VIKRAM FOOTPAD & LANDING LEG (matched directly to im_clean_01.jpg & lm_clean_01.jpg!):
     - Solid closed burnished amber-bronze drum (Ø330 × 140 mm, beveled rim — NO hollow soup can!)
     - Closed machined aluminum top cap w/ flush radial stiffener ribs + center ball-joint swivel dome
       (eliminates weird skeletal bicycle-wheel spider gaps!)
     - Sleek dark-gunmetal-olive damper barrel + hardened chrome telescoping piston shaft
     - Realistic concentric crushable honeycomb cartridge sleeve & titanium preload collars
       (replaces oversized motorcycle coil spring; honestly tagged as internal cartridge cutaway detail!)

Outputs:
  - cad/freecad/Chandrayaan3_Final.FCStd     (135 valid named B-Rep solids!)
  - cad/step/Chandrayaan3_Final.step         (ISO 10303-21 solid CAD!)
  - cad/stl/*.stl                            (135 individual 1:1 mm binary STLs!)
  - cad/freecad/final_manifest.json          (Complete metadata, confirmed/estimated, complexity!)
"""
from __future__ import annotations
import json
import math
import os

ROOT = r"I:\Vikram_Pragyan_3D_Study_System"
S3_SCRIPT = os.path.join(ROOT, "cad", "scripts", "build_stage3_fcad.py")


def patch_and_build():
    src = open(S3_SCRIPT, encoding="utf-8").read()

    # 1. Redirect outputs cleanly to Stage 4 final folders
    src = src.replace("Chandrayaan3_Full_Stack.FCStd", "Chandrayaan3_Final.FCStd")
    src = src.replace("Chandrayaan3_Full_Stack.step", "Chandrayaan3_Final.step")
    src = src.replace("stage3_manifest.json", "final_manifest.json")
    src = src.replace("stage3_meshes", "final_meshes")
    src = src.replace('"stage": 3', '"stage": 4')

    # 2. Expand VIK_MLI_Central_Dome (zero MMH tank poke-through!)
    src = src.replace(
        'dome = HC(398, 376, 142, Z_VIK_TOP).fuse(Part.makeSphere(398, V(0, 0, Z_VIK_TOP + 140)).cut(B(900, 900, 500, 0, 0, Z_VIK_TOP - 110)))',
        'dome = HC(418, 396, 168, Z_VIK_TOP).fuse(Part.makeSphere(418, V(0, 0, Z_VIK_TOP + 165)).cut(B(920, 920, 520, 0, 0, Z_VIK_TOP - 95)))'
    )
    src = src.replace(
        'arch_pts = [(-425 * math.cos(math.radians(15 + k * 12.5)), 0, Z_VIK_TOP + 118 + 432 * math.sin(math.radians(15 + k * 12.5))) for k in range(13)]',
        'arch_pts = [(-442 * math.cos(math.radians(12 + k * 13.0)), 0, Z_VIK_TOP + 150 + 448 * math.sin(math.radians(12 + k * 13.0))) for k in range(13)]'
    )

    # 3. Nudge solar wings outward +24 mm (±934 mm) -> zero corner grazing!
    src = src.replace("sp_px.translate(V(910, 0, Z_VIK_BOT + 585))", "sp_px.translate(V(934, 0, Z_VIK_BOT + 585))")
    src = src.replace("sp_nx.translate(V(-910, 0, Z_VIK_BOT + 555))", "sp_nx.translate(V(-934, 0, Z_VIK_BOT + 555))")
    src = src.replace("sp_py.translate(V(0, 910, Z_VIK_BOT + 585))", "sp_py.translate(V(0, 934, Z_VIK_BOT + 585))")
    src = src.replace("(810, sy_s, sz_s), (900, sy_s, sz_s)", "(810, sy_s, sz_s), (924, sy_s, sz_s)")
    src = src.replace("(-810, sy_s, sz_s), (-900, sy_s, sz_s)", "(-810, sy_s, sz_s), (-924, sy_s, sz_s)")

    # 4. Align PM solar hinge tube cleanly
    src = src.replace(
        "HC(24, 14, 1390, 585).translated(V(-PM_HW - 220, -830, 0))",
        "HC(24, 14, 1360, 600).translated(V(-PM_HW - 110, -825, 0))"
    )

    # 5. Orthogonal 90° cable-tray wiring looms — PM_22b skirts cleanly ABOVE the OSR mirror radiator!
    src = src.replace(
        "make_wire_bundle([(0, -PM_HW + 50, 950), (-260, -PM_HW - 28, 950), (-430, -PM_HW - 28, 1280), (-820, -PM_HW - 28, 1280)], 9)",
        "make_wire_bundle([(-165, -PM_HW - 28, 840), (-430, -PM_HW - 28, 840), (-430, -PM_HW - 28, 1280), (-845, -PM_HW - 28, 1280)], 9)"
    )
    src = src.replace(
        "make_wire_bundle([(0, PM_HW - 50, 950), (310, PM_HW + 34, 950), (540, PM_HW + 34, 1490), (PM_HW + 30, 340, 1490)], 8)",
        "make_wire_bundle([(-860, PM_HW + 28, 1555), (0, PM_HW + 28, 1555), (860, PM_HW + 28, 1555), (PM_HW + 28, 860, 1555), (PM_HW + 28, 340, 1555)], 8)"
    )
    src = src.replace(
        "make_wire_bundle([(-575, -280, Z_VIK_BOT + 310), (-575, 45, Z_VIK_BOT + 310), (-455, 355, Z_VIK_TOP - 220)], 8)",
        "make_wire_bundle([(-575, -280, Z_VIK_BOT + 310), (-575, 45, Z_VIK_BOT + 310), (-575, 355, Z_VIK_BOT + 310), (-575, 355, Z_VIK_TOP - 220), (-455, 355, Z_VIK_TOP - 220)], 8)"
    )
    src = src.replace(
        "make_wire_bundle([(575, -280, Z_VIK_BOT + 310), (575, 45, Z_VIK_BOT + 310), (455, 355, Z_VIK_TOP - 220)], 8)",
        "make_wire_bundle([(575, -280, Z_VIK_BOT + 310), (575, 45, Z_VIK_BOT + 310), (575, 355, Z_VIK_BOT + 310), (575, 355, Z_VIK_TOP - 220), (455, 355, Z_VIK_TOP - 220)], 8)"
    )

    # 6. ChaSTE +55 mm clearance; ILSA seated cleanly on ramp recess
    src = src.replace(
        "B(130, 118, 340, 0, 912, Z_VIK_BOT + 490).fuse(Part.makeCylinder(34, 490, V(0, 920, Z_VIK_BOT + 45))).fuse(\n        Part.makeCone(2.5, 10.5, 260, V(0, 920, Z_VIK_BOT - 110)))",
        "B(130, 118, 340, 0, 938, Z_VIK_BOT + 545).fuse(Part.makeCylinder(34, 490, V(0, 946, Z_VIK_BOT + 100))).fuse(\n        Part.makeCone(2.5, 10.5, 250, V(0, 946, Z_VIK_BOT - 45)))"
    )
    src = src.replace("B(260, 102, 260, 0, -942, Z_VIK_BOT + 670)", "B(260, 102, 260, 0, -928, Z_VIK_BOT + 670)")

    # 7. Subtle precision landing-leg geometry: dark olive barrel, chrome piston, compact honeycomb retainer sleeve
    #    (Honest to ISRO URSC hardware — real Vikram legs use internal crushable Al honeycomb cartridges!)
    old_leg_damper = """        add("07_Vikram_Landing_Gear", f"LEG_{code}_02_Damper_Hydraulic", f"Landing Leg {code} — Hydraulic Damper & Piston",
            Part.makeCompound([
                make_tube(lerp(0.53), lerp(0.64), 56),
                make_tube(lerp(0.64), lerp(0.81), 27),
                make_tube(lerp(0.80), lerp(1.00), 21),
            ]), "olive_damper", "ESTIMATED", "study",
            "Stepped hydraulic damper collar, crushable aluminum core cylinder & chrome piston shaft.", explode=(sx*740, sy*740, 320))
        # TRUE 3D HELICAL COIL SPRING + CLEVIS PINS + HEX BOLTS! (Comment 6!)
        add("07_Vikram_Landing_Gear", f"LEG_{code}_03_Coil_Spring", f"Landing Leg {code} — Helical Shock Spring",
            make_coil_spring(lerp(0.64), lerp(0.80), coil_r=38.0, turns=6.0, wire_r=6.0),
            "spring_steel", "ESTIMATED (Engineering Detail)", "engineering",
            "Representative helical shock-absorbing spring assembly illustrating energy dissipation around the piston rod.",
            explode=(sx*860, sy*860, 260), defl=18.0)"""

    new_leg_damper = """        add("07_Vikram_Landing_Gear", f"LEG_{code}_02_Damper_Hydraulic", f"Landing Leg {code} — Damper Collar & Absorber Housing",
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
            explode=(sx*860, sy*860, 270), defl=12.0)"""
    assert old_leg_damper in src, "old_leg_damper not found"
    src = src.replace(old_leg_damper, new_leg_damper)

    # Clevis yoke bar + hex lock nuts
    src = src.replace(
        "pins.append(make_hex(11, 28, c1, (perp.x, perp.y, 0)))\n        pins.append(make_hex(11, 28, c2, (perp.x, perp.y, 0)))",
        "pins.append(make_tube(c1, c2, 16))\n        pins.append(make_hex(14, 18, c1, (-perp.x, -perp.y, 0)))\n        pins.append(make_hex(14, 18, c2, (perp.x, perp.y, 0)))"
    )

    # 8. REALISTIC CLOSED ANODIZED COPPER-BRONZE FOOTPAD DRUMS + FLUSH TOP CAP & BALL-JOINT SWIVEL!
    #    (Eliminates the open skeletal bicycle-wheel spider; matches im_clean_01.jpg & lm_clean_01.jpg!)
    old_fp = """        # Crushable honeycomb footpad (Ø330×152 mm)
        fx, fy = sx * FOOT_XY, sy * FOOT_XY
        drum = HC(FOOT_R, FOOT_R - 14, FOOT_H, Z_VIK_GROUND).fuse(
            Part.makeCylinder(FOOT_R, 14, V(0, 0, Z_VIK_GROUND))).fuse(
            Part.makeCylinder(FOOT_R - 36, FOOT_H - 22, V(0, 0, Z_VIK_GROUND + 10))).translated(V(fx, fy, 0))
        add("07_Vikram_Landing_Gear", f"FP_{code}_01_Drum", f"Footpad {code} — Crushable Honeycomb Drum",
            drum, "copper_footpad", "CONFIRMED (Visual) / ESTIMATED (Ø330 mm)", "general",
            "Cylindrical copper-amber crushable honeycomb footpad absorbing terminal lunar impact.", explode=(sx*920, sy*920, 40), tex_role="copper_footpad")
        sp = [HC(FOOT_R + 4, FOOT_R - 12, 14, Z_VIK_GROUND + FOOT_H - 2)]
        for k in range(6):
            r = B(FOOT_R * 1.94, 14, 18, 0, 0, Z_VIK_GROUND + FOOT_H + 4); r.rotate(V(0,0,0), V(0,0,1), k * 30)
            sp.append(r)
        sp.append(Part.makeCone(54, 38, 32, V(0, 0, Z_VIK_GROUND + FOOT_H + 2)))
        sp_cmp = Part.makeCompound(sp).translated(V(fx, fy, 0))
        add("07_Vikram_Landing_Gear", f"FP_{code}_02_Spider_Cap", f"Footpad {code} — Steel Spider-Rib Cap & Swivel",
            sp_cmp.fuse(Part.makeSphere(26, V(fx, fy, LEG_SWIVEL_Z))), "steel_dark", "ESTIMATED", "engineering",
            "Radial stiffening spider-web cap, ball-socket swivel knuckle & touchdown sensor stud.", explode=(sx*920, sy*920, 120))"""

    new_fp = """        # Closed burnished amber-bronze honeycomb footpad drum (Ø330×140 mm, matched to im_clean_01/lm_clean_01!)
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
            explode=(sx*920, sy*920, 125))"""
    assert old_fp in src, "old_fp not found"
    src = src.replace(old_fp, new_fp)

    # 9. Update tripod mast caption (LRA is on top deck, NOT perched on mast!)
    src = src.replace(
        '"Elevated triangular mast supporting 3 omni TTC antennas and NASA\'s LRA."',
        '"Elevated triangular mast supporting 3 vertical omni S-Band/TTC radome antennas."'
    )

    # 10. REALISTIC NASA LRA — Top Deck Corner (unobstructed sky view), exact Ø51.1×16.5 mm + 8 quartz prisms!
    old_lra = """    lra_c = (pc.x + 6, pc.y - 58, pc.z + 12)
    lra_s = Part.makeSphere(26.0, V(*lra_c)).cut(B(80, 80, 40, lra_c[0], lra_c[1], lra_c[2] - 20))
    add("08_Vikram_Sensors_Payloads", "PAY_04_NASA_LRA", "NASA Laser Retroreflector Array (LRA)",
        lra_s, "gold_bright", "CONFIRMED (51.1×16.5 mm, 8 corner-cubes, NASA GSFC)", "study",
        "Passive NASA gold hemispherical dome housing eight 1.27 cm corner-cube prisms for decades of laser ranging.",
        {"Diameter": "51.1 mm", "Height": "16.5 mm"}, (160, -340, 2060))"""

    new_lra = """    # NASA LRA (GSFC, CONFIRMED Ø51.1 × 16.5 mm, 20 g, 8 × Ø12.7 mm quartz corner-cubes)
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
        {"Count": "8 prisms", "Aperture": "12.7 mm each", "Useful Angle": "±20°/prism"}, (520, -520, 1560))"""
    assert old_lra in src, "old_lra not found"
    src = src.replace(old_lra, new_lra)

    # 10b. DE-MATCHBOX FLAT BOXES (preserve exact outer dimensions, IDs & colors!)
    #  - PM_29_Solar_Wing_758W: perimeter bezel frame + 3 rear stiffener cross-ribs!
    old_pm29 = 'pm_sp_frame = B(32, 1650, 1380, -PM_HW - 240, 0, 1280)'
    new_pm29 = '''pm_sp_frame = B(24, 1620, 1350, -PM_HW - 240, 0, 1280)
    for rz_sp in (615, 1280, 1945):
        pm_sp_frame = pm_sp_frame.fuse(B(36, 1650, 32, -PM_HW - 238, 0, rz_sp))
    for ry_sp in (-810, -270, 270, 810):
        pm_sp_frame = pm_sp_frame.fuse(B(36, 30, 1380, -PM_HW - 238, ry_sp, 1280))'''
    assert old_pm29 in src, "old_pm29 not found"
    src = src.replace(old_pm29, new_pm29)

    #  - PM_25..28_MLI_Wall_*: add subtle framed blanket edge seam trims & vertical quilted ribs!
    old_pmskin = 'for sid, slbl, sshp, sev in pm_skins:'
    new_pmskin = '''pm_skins_framed = []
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
    for sid, slbl, sshp, sev in pm_skins_framed:'''
    assert old_pmskin in src, "old_pmskin not found"
    src = src.replace(old_pmskin, new_pmskin)

    #  - PM_15_SHAPE_Electronics: mounting flange + heatsink cooling fins + side connector bosses!
    old_shape = 'B(220, 145, 118, -430, -PM_HW - 90, 1340)'
    new_shape = '''(B(220, 145, 118, -430, -PM_HW - 90, 1340)
        .fuse(B(248, 20, 142, -430, -PM_HW - 26, 1340))
        .fuse(Part.makeCompound([B(12, 152, 108, -510 + k * 32, -PM_HW - 94, 1340) for k in range(6)]))
        .fuse(Part.makeCylinder(18, 30, V(-540, -PM_HW - 90, 1340), V(-1, 0, 0))))'''
    assert old_shape in src, "old_shape not found"
    src = src.replace(old_shape, new_shape)

    #  - PM_20_Avionics_Rack & PM_20b_LiIon_Battery: flanged mounts + finned heatsinks + connectors!
    old_pmav = 'B(380, 120, 260, 0, PM_HW - 110, 840)'
    new_pmav = '''(B(380, 120, 260, 0, PM_HW - 110, 840)
        .fuse(B(424, 18, 286, 0, PM_HW - 56, 840))
        .fuse(Part.makeCompound([B(14, 138, 236, -155 + k * 52, PM_HW - 118, 840) for k in range(7)]))
        .fuse(Part.makeCylinder(20, 28, V(-120, PM_HW - 170, 920), V(0, -1, 0)))
        .fuse(Part.makeCylinder(20, 28, V(120, PM_HW - 170, 920), V(0, -1, 0))))'''
    assert old_pmav in src, "old_pmav not found"
    src = src.replace(old_pmav, new_pmav)

    old_pmbat = 'B(340, 120, 220, 0, -PM_HW + 110, 840)'
    new_pmbat = '''(B(340, 120, 220, 0, -PM_HW + 110, 840)
        .fuse(B(376, 18, 244, 0, -PM_HW + 56, 840))
        .fuse(Part.makeCompound([B(54, 128, 198, -110 + k * 74, -PM_HW + 114, 840) for k in range(4)]))
        .fuse(Part.makeCylinder(18, 24, V(0, -PM_HW + 170, 910), V(0, 1, 0))))'''
    assert old_pmbat in src, "old_pmbat not found"
    src = src.replace(old_pmbat, new_pmbat)

    #  - VIK_15_TFCV_Block: cylindrical valve solenoids & flange manifold!
    old_tfcv = 'B(165, 165, 92, 0, 230, 3045)'
    new_tfcv = '''(B(165, 165, 68, 0, 230, 3032)
        .fuse(Part.makeCylinder(34, 62, V(-44, 230, 3066)))
        .fuse(Part.makeCylinder(34, 62, V(44, 230, 3066)))
        .fuse(B(196, 196, 18, 0, 230, 3006)))'''
    assert old_tfcv in src, "old_tfcv not found"
    src = src.replace(old_tfcv, new_tfcv)

    #  - VIK_16_Avionics_OBC & VIK_17_LiIon_Batteries: heatsink fins, mounting ears, bus plugs!
    old_vikav = 'Part.makeCompound([B(215, 310, 205, -575, 45, Z_VIK_BOT + 280), B(215, 310, 205, 575, 45, Z_VIK_BOT + 280)])'
    new_vikav = '''Part.makeCompound([
        (B(205, 300, 195, sx * 575, 45, Z_VIK_BOT + 280)
         .fuse(B(236, 336, 18, sx * 575, 45, Z_VIK_BOT + 188))
         .fuse(Part.makeCompound([B(226, 14, 178, sx * 575, -75 + k * 60, Z_VIK_BOT + 282) for k in range(5)]))
         .fuse(Part.makeCylinder(22, 34, V(sx * 575, 45, Z_VIK_BOT + 378))))
        for sx in (-1, 1)
    ])'''
    assert old_vikav in src, "old_vikav not found"
    src = src.replace(old_vikav, new_vikav)

    old_vikbat = 'Part.makeCompound([B(205, 290, 185, sx * 575, -420, Z_VIK_BOT + 240) for sx in (-1, 1)])'
    new_vikbat = '''Part.makeCompound([
        (B(198, 280, 175, sx * 575, -420, Z_VIK_BOT + 240)
         .fuse(B(224, 308, 18, sx * 575, -420, Z_VIK_BOT + 158))
         .fuse(Part.makeCompound([B(206, 56, 160, sx * 575, -504 + k * 84, Z_VIK_BOT + 242) for k in range(3)]))
         .fuse(Part.makeCylinder(16, 26, V(sx * 575, -350, Z_VIK_BOT + 328))))
        for sx in (-1, 1)
    ])'''
    assert old_vikbat in src, "old_vikbat not found"
    src = src.replace(old_vikbat, new_vikbat)

    #  - SENS_04_LDV & SENS_06_KaRA: replace giant 40 cm white Lego cubes w/ compact sculpted pods!
    old_ldv = '''    ldv = B(245, 225, 250).fuse(B(195, 26, 195, 0, 118, 0))
    ldv.rotate(V(0,0,0), V(1,0,0), -22); ldv.rotate(V(0,0,0), V(0,0,1), 45); ldv.translate(V(-770, 770, Z_VIK_BOT + 955))'''
    new_ldv = '''    ldv = B(162, 148, 142).fuse(Part.makeCone(72, 54, 46, V(0, 74, 0), V(0, 1, 0)))
    for ox_l, oz_l in [(-32, 18), (32, 18), (0, -24)]:
        ldv = ldv.fuse(Part.makeCylinder(15, 24, V(ox_l, 114, oz_l), V(0, 1, 0)))
    ldv = ldv.fuse(B(188, 22, 166, 0, -68, 0))
    ldv.rotate(V(0,0,0), V(1,0,0), -24); ldv.rotate(V(0,0,0), V(0,0,1), 45); ldv.translate(V(-725, 725, Z_VIK_BOT + 945))'''
    assert old_ldv in src, "old_ldv not found"
    src = src.replace(old_ldv, new_ldv)

    old_kara = '''    kara = B(280, 240, 260).fuse(B(235, 32, 220, 0, 128, 0))
    kara.rotate(V(0,0,0), V(1,0,0), -20); kara.rotate(V(0,0,0), V(0,0,1), -45); kara.translate(V(780, 780, Z_VIK_BOT + 935))'''
    new_kara = '''    kara = B(182, 152, 158).fuse(Part.makeCone(84, 58, 54, V(0, 76, 0), V(0, 1, 0)))
    kara = kara.fuse(Part.makeCylinder(24, 28, V(0, 118, 0), V(0, 1, 0))).fuse(B(206, 22, 182, 0, -68, 0))
    kara.rotate(V(0,0,0), V(1,0,0), -22); kara.rotate(V(0,0,0), V(0,0,1), -45); kara.translate(V(735, 735, Z_VIK_BOT + 925))'''
    assert old_kara in src, "old_kara not found"
    src = src.replace(old_kara, new_kara)

    #  - PRAG_02_Solar_Panel_50W: slim aluminum perimeter bezel + rear cross-rib!
    old_prsp = 'B(505, 650, 18, cx_r, cy_r + 15, bz_t + 26)'
    new_prsp = '''(B(490, 634, 14, cx_r, cy_r + 15, bz_t + 26)
        .fuse(B(508, 22, 22, cx_r, cy_r + 15 - 316, bz_t + 26))
        .fuse(B(508, 22, 22, cx_r, cy_r + 15 + 316, bz_t + 26))
        .fuse(B(22, 652, 22, cx_r - 246, cy_r + 15, bz_t + 26))
        .fuse(B(22, 652, 22, cx_r + 246, cy_r + 15, bz_t + 26))
        .fuse(B(496, 18, 12, cx_r, cy_r + 15, bz_t + 16)))'''
    assert old_prsp in src, "old_prsp not found"
    src = src.replace(old_prsp, new_prsp)

    src = src.replace("STAGE 3 COMPLETE:", "STAGE 4 v2 CAD COMPLETE:")

    final_py = os.path.join(ROOT, "cad", "scripts", "_run_stage4_final.py")
    with open(final_py, "w", encoding="utf-8") as f:
        f.write(src)
    print(f"Generated {final_py} ({len(src)} chars)")


if __name__ == "__main__":
    patch_and_build()
