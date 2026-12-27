"""
Build complete structured Chandrayaan-3 educational database (JSON + CSV + Markdown Encyclopedia)
and visual Photo & 3D Render Gallery directly inside the GitHub repository.
Strictly honest: preserves CONFIRMED vs ESTIMATED labels from project sources.
"""
from __future__ import annotations
import csv
import json
import os
import re
import shutil
from collections import Counter

ROOT = r"I:\Vikram_Pragyan_3D_Study_System"
DATA_DIR = os.path.join(ROOT, "data")
WEB_DATA_DIR = os.path.join(ROOT, "web", "public", "data")
DOCS_DIR = os.path.join(ROOT, "docs")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(WEB_DATA_DIR, exist_ok=True)
os.makedirs(DOCS_DIR, exist_ok=True)

final_manifest = json.load(open(os.path.join(ROOT, "cad", "freecad", "final_manifest.json"), encoding="utf-8"))
parts_manifest = json.load(open(os.path.join(ROOT, "web", "public", "data", "parts_manifest.json"), encoding="utf-8"))
photo_catalog = json.load(open(os.path.join(ROOT, "research", "photo_catalog.json"), encoding="utf-8"))
ledger_md = open(os.path.join(ROOT, "research", "STAGE1_SPEC_LEDGER.md"), encoding="utf-8").read()
knowledge_js = open(os.path.join(ROOT, "web", "src", "data", "knowledge.js"), encoding="utf-8").read()

# Map catalog metadata by basename
cat_by_file = {}
for item in photo_catalog.get("downloaded", []):
    lf = item.get("local_file", "")
    if lf:
        cat_by_file[os.path.basename(lf).lower()] = item

# Human descriptions for all archived reference photos & diagrams (never fabricating URLs)
IMAGE_NOTES = {
    "im_clean_01.jpg": ("ISRO clean-room view of Integrated Module (Propulsion Module + Vikram) highlighting single vertical PM solar wing & L-shaped OSR mirror radiator.", "Rear/Side +Y"),
    "im_clean_02.jpg": ("Primary photogrammetry reference: full integrated stack in clean-room showing stepped/notched +Y Vikram solar wing, IMAC, OSR radiator & LVA ring.", "Rear +Y Straight-On"),
    "im_clean_03.jpg": ("Integrated stack showing +X/-X solar arrays, corner thruster pods, star sensor hoods, and gold-MLI wrapped IMAC.", "3/4 Side View"),
    "im_dyn_01.jpg": ("Dynamics test configuration showing 4×800 N Vikram engine bells, 440 N LAM bell, corner 22 N pods, and spacecraft mounting adapter.", "Dynamic Test / Underside"),
    "im_dyn_03.jpg": ("Integrated Module during vibration/dynamics testing, clearly showing gold Kapton MLI texture and structural flanges.", "Dynamic Test View"),
    "lm_clean_01.jpg": ("Vikram Lander front/ramp-side clean-room view showing rover ramp door, ILSA gold cube, landing legs, copper footpads, and top central dome.", "Lander Front (-Y)"),
    "lm_clean_02.jpg": ("Vikram Lander clean-room angle showing side GaAs solar wing, corner thruster cluster, and leg strut triangulation.", "Lander Side"),
    "lm_clean_03.jpg": ("Vikram Lander underside & leg suspension photo showing 4×800 N nozzles, white separation ring, V-brace struts, and thermal blankets.", "Lander Underside"),
    "lm_clean_04.jpg": ("Vikram Lander panel face illustrating dark indigo solar cell string layout, corner Chamfer sensors, and silver bus framing.", "Lander Solar Face"),
    "lm_clean_05.jpg": ("Vikram Lander clean-room integration view highlighting upper deck antennas, sensors, and gold MLI finish.", "Lander Upper Deck"),
    "pm_clean.jpg": ("LI-1 flight image taken 17 August 2023 immediately after Vikram separated from the Propulsion Module in lunar orbit.", "In-Orbit Flight Photo"),
    "pm_main.jpg": ("Propulsion Module studio/clean-room view showing SHAPE green/black payload, twin side pressurant cylinders, solar wing, and 440 N LAM.", "PM Hero View"),
    "rover_deployed.jpg": ("Pragyan Rover on the lunar surface captured by Vikram's imager after driving down the two-stage ramp.", "Lunar Surface Flight Photo"),
    "rover_ramp.jpg": ("Pragyan Rover descending Vikram's unfolded two-stage ramp onto the Moon.", "Lunar Ramp Descent"),
    "rover_rollout.jpg": ("Clean-room / ground rollout test showing Pragyan's 6-wheel rocker-bogie, 50 W hinged solar panel, and ramp slope.", "Rover Rollout Test"),
    "vikram_model.jpg": ("Official display/reference view of the Vikram lander illustrating leg geometry and overall proportions.", "Reference Model"),
    "vikram_moon_0735.jpg": ("Actual flight photo of Vikram on the lunar South Pole (Shiv Shakti Point) showing deployed ChaSTE, ILSA, legs & shadows.", "Lunar Surface Flight Photo"),
    "vikram_moon_1104.jpg": ("Actual flight photo of Vikram resting on lunar regolith showing footpad contact and high-contrast South Pole illumination.", "Lunar Surface Flight Photo"),
    "im_views.jpg": ("Multi-angle CAD illustration of the Integrated Module showing side pressurant tanks (magenta cylinders) and bus layout.", "Official Diagram"),
    "lm_diag_1.jpg": ("Official Vikram Lander subsystem callout diagram (engines, 8×58 N thrusters, sensors, antennas).", "Official Diagram"),
    "lm_diag_5.jpg": ("Official Vikram payload placement diagram (RAMBHA-LP boom, ChaSTE thermal probe, ILSA seismometer, NASA LRA).", "Official Diagram"),
    "lm_views.jpg": ("Official Vikram Lander orthographic views used to verify panel taper and deck clearances.", "Official Diagram"),
    "pm_views.jpg": ("Official Propulsion Module multi-view diagram showing I-3K bus, IMAC cone, OSR radiator, and solar wing.", "Official Diagram"),
    "rover_views.jpg": ("Official Pragyan Rover multi-view diagram (917×750×397 mm, APXS, LIBS, NavCams, rocker-bogie).", "Official Diagram"),
    "shape_1.jpg": ("Official SHAPE payload diagram (EODS optics + electronics box, 4.8 kg, 1.0–1.7 µm NIR, 2.6° FOV).", "Official Diagram"),
}

def collect_images(subdir, kind):
    folder = os.path.join(ROOT, "research", subdir)
    out = []
    for fn in sorted(os.listdir(folder)):
        if not fn.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            continue
        fp = os.path.join(folder, fn)
        cat = cat_by_file.get(fn.lower(), {})
        note, angle = IMAGE_NOTES.get(fn.lower(), ("Archived Chandrayaan-3 reference image.", kind))
        out.append({
            "filename": fn,
            "kind": kind,
            "angle": angle,
            "repo_path": f"research/{subdir}/{fn}",
            "size_kb": round(os.path.getsize(fp) / 1024, 1),
            "note": note,
            "license": cat.get("license", "GODL-India / Wikimedia Commons (see ATTRIBUTION.md)"),
            "artist": cat.get("artist", "Indian Space Research Organisation (ISRO)"),
            "source_url": cat.get("descriptionurl", ""),
            "width_px": cat.get("width"),
            "height_px": cat.get("height"),
        })
    return out

photos = collect_images("photos", "photo")
diagrams = collect_images("diagrams", "diagram")

# Collect comparison images
comp_dir = os.path.join(ROOT, "docs", "comparisons")
comparisons = []
for fn in sorted(os.listdir(comp_dir)):
    if not fn.lower().endswith((".jpg", ".png")):
        continue
    fp = os.path.join(comp_dir, fn)
    grp = "Stage 4 PBR Snapshot (131-part)" if fn.startswith("s4_") else (
        "Stage 3 CAD Comparison" if fn.startswith("stage3_") else (
            "Stage 2 CAD Comparison" if fn.startswith("stage2_") else "Stage 1 Reference & Photogrammetry"
        )
    )
    comparisons.append({
        "filename": fn,
        "group": grp,
        "repo_path": f"docs/comparisons/{fn}",
        "size_kb": round(os.path.getsize(fp) / 1024, 1),
    })

# Trilingual knowledge summaries (mirrors web/src/data/knowledge.js accurately)
TRILINGUAL_RULES = [
    (r"VIK_08|VIK_09|VIK_10|VIK_11", {
        "en": "One of Vikram's 4 main rocket engines (360–800 N throttleable, MMH+MON-3, CONFIRMED LPSC).",
        "hi": "विक्रम के 4 मुख्य थ्रॉटेबल रॉकेट इंजनों में से एक (360–800 N, MMH+MON-3, पुष्ट LPSC)।",
        "bn": "বিক্রমের ৪টি মূল থ্রটলযোগ্য রকেট ইঞ্জিনের একটি (৩৬০–৮০০ N, MMH+MON-3, নিশ্চিত LPSC)।",
    }),
    (r"PM_09_Engine_440N_LAM", {
        "en": "440 N Liquid Apogee Motor (LAM, CONFIRMED) pushing the stack from Earth orbit to lunar orbit.",
        "hi": "440 N लिक्विड अपोजी मोटर (LAM, पुष्ट), पृथ्वी से चाँद की कक्षा तक ले जाने वाला मुख्य इंजन।",
        "bn": "440 N লিকুইড অ্যাপোজি মোটর (LAM, নিশ্চিত), যা পৃথিবী থেকে চাঁদের কক্ষপথে নিয়ে যায়।",
    }),
    (r"PM_05|PM_06", {
        "en": "780 L Ti-6Al-4V propellant tank (2×780 L CONFIRMED, 1,696.39 kg total MMH+MON-3; internal dome ESTIMATED).",
        "hi": "780 L Ti-6Al-4V ईंधन टैंक (2×780 L पुष्ट; आंतरिक आकार अनुमानित)।",
        "bn": "780 L Ti-6Al-4V জ্বালানি ট্যাংক (2×780 L নিশ্চিত; ভেতরের নকশা আনুমানিক)।",
    }),
    (r"VIK_05|VIK_06", {
        "en": "470 L Ti-6Al-4V propellant tank (2×470 L CONFIRMED, ~1.04 t MMH+MON-3; internal geometry ESTIMATED).",
        "hi": "470 L Ti-6Al-4V ईंधन टैंक (2×470 L पुष्ट; आंतरिक माउंटिंग अनुमानित)।",
        "bn": "470 L Ti-6Al-4V জ্বালানি ট্যাংক (2×470 L নিশ্চিত; ভেতরের মাউন্টিং আনুমানিক)।",
    }),
    (r"LEG_|FP_", {
        "en": "Shock-absorbing landing gear element: MLI strut, damper, chrome piston, helical spring, V-braces, clevis or honeycomb footpad.",
        "hi": "झटका-सहन लैंडिंग गियर: MLI स्ट्रट, हाइड्रोलिक डैम्पर, क्रोम पिस्टन, कॉइल स्प्रिंग, V-ब्रेस व फुटपैड।",
        "bn": "শক-শোষণকারী ল্যান্ডিং গিয়ার: MLI স্ট্রাট, ড্যাম্পার, ক্রোম পিস্টন, কয়েল স্প্রিং, V-ব্রেস ও ফুটপ্যাড।",
    }),
    (r"Harness|Umbilical", {
        "en": "Color-coded 90° cable-tray wiring harness (Red=Power, Blue=Data, Orange=Pyro, Yellow=Sensors; path ESTIMATED).",
        "hi": "रंगीन 90° केबल-ट्रे वायरिंग (लाल=पावर, नीला=डेटा, नारंगी=पायरो, पीला=सेंसर; मार्ग अनुमानित)।",
        "bn": "রঙিন 90° কেব্‌ল-ট্রে ওয়্যারিং (লাল=পাওয়ার, নীল=ডেটা, কমলা=পাইরো, হলুদ=সেন্সর; পথ আনুমানিক)।",
    }),
    (r"PAY_02_ChaSTE", {
        "en": "ChaSTE thermal probe: 10 RTD sensors + heater probing ~10 cm lunar soil (SPL/PRL, CONFIRMED).",
        "hi": "ChaSTE थर्मल प्रोब: ~10 सेमी गहराई तक 10 RTD सेंसर व हीटर (पुष्ट)।",
        "bn": "ChaSTE থার্মাল প্রোব: ~১০ সেমি গভীরে ১০টি RTD সেন্সর ও হিটার (নিশ্চিত)।",
    }),
    (r"PAY_03_ILSA", {
        "en": "ILSA 3-axis MEMS lunar seismometer / moonquake detector (LEOS, CONFIRMED).",
        "hi": "ILSA 3-अक्ष MEMS चंद्र-कंपन डिटेक्टर (LEOS, पुष्ट)।",
        "bn": "ILSA ৩-অক্ষের MEMS চন্দ্রকম্প ডিটেক্টর (LEOS, নিশ্চিত)।",
    }),
    (r"PAY_01_RAMBHA_LP", {
        "en": "RAMBHA-LP Ø50 mm Langmuir plasma probe on ~1 m CFRP boom (SPL, CONFIRMED).",
        "hi": "RAMBHA-LP ~1 m CFRP बूम पर Ø50 mm लैंगम्यूयर प्लाज़्मा प्रोब (पुष्ट)।",
        "bn": "RAMBHA-LP ~১ মিটার CFRP বুমে Ø50 মিমি ল্যাংমুইর প্লাজমা প্রোব (নিশ্চিত)।",
    }),
    (r"PAY_04_NASA_LRA", {
        "en": "NASA Laser Retroreflector Array: Ø51.1×16.5 mm, 8 corner-cube prisms (NASA GSFC, CONFIRMED).",
        "hi": "NASA LRA: Ø51.1×16.5 mm, 8 कॉर्नर-क्यूब प्रिज्म (पुष्ट)।",
        "bn": "NASA LRA: Ø51.1×16.5 mm, ৮টি কর্নার-কিউব প্রিজম (নিশ্চিত)।",
    }),
    (r"PM_15|PM_16|PM_17", {
        "en": "SHAPE payload: 4.8 kg, ~25 W, 1.0–1.7 µm NIR, 2.6° FOV Earth spectro-polarimetry (URSC, CONFIRMED).",
        "hi": "SHAPE पेलोड: 4.8 kg, ~25 W, 1.0–1.7 µm NIR, 2.6° FOV (पुष्ट)।",
        "bn": "SHAPE পেলোড: 4.8 kg, ~25 W, 1.0–1.7 µm NIR, 2.6° FOV (নিশ্চিত)।",
    }),
    (r"PRAG_", {
        "en": "Pragyan Rover: 26 kg, 917×750×397 mm, 50 W solar, 6-wheel rocker-bogie, APXS, LIBS, NavCams (CONFIRMED).",
        "hi": "प्रज्ञान रोवर: 26 kg, 917×750×397 mm, 50 W सोलर, 6-पहिया रॉकर-बोगी, APXS, LIBS (पुष्ट)।",
        "bn": "প্রজ্ঞান রোভার: ২৬ কেজি, 917×750×397 mm, 50 W সোলার, ৬-চাকার রকার-বগি, APXS, LIBS (নিশ্চিত)।",
    }),
    (r"RAMP_", {
        "en": "2-stage folding rover deployment ramp w/ Tricolor INDIA/ISRO plaque & checkerboards (visual CONFIRMED, mm ESTIMATED).",
        "hi": "2-चरणीय फोल्डिंग रैंप, तिरंगा INDIA/ISRO पट्टिका व चेकरबोर्ड सहित (माप अनुमानित)।",
        "bn": "২-ধাপের ভাঁজ-করা র‍্যাম্প, তেরঙা INDIA/ISRO ফলক ও চেকারবোর্ডসহ (মাপ আনুমানিক)।",
    }),
    (r"MLI", {
        "en": "Multi-Layer Insulation (crinkled gold Kapton/Mylar thermal blanket, visually CONFIRMED).",
        "hi": "मल्टी-लेयर इंसुलेशन (सुनहरी Kapton/Mylar थर्मल पन्नी)।",
        "bn": "মাল্টি-লেয়ার ইনসুলেশন (সোনালী Kapton/Mylar থার্মাল ফয়েল)।",
    }),
]

def tri_summary(pid, fallback):
    for pat, d in TRILINGUAL_RULES:
        if re.search(pat, pid):
            return d
    return {"en": fallback, "hi": fallback, "bn": fallback}

pm_by_id = {p["id"]: p for p in parts_manifest["parts"]}
parts_enriched = []
for p in final_manifest["parts"]:
    pid = p["id"]
    pm_p = pm_by_id.get(pid, {})
    tri = tri_summary(pid, p.get("description", ""))
    parts_enriched.append({
        "id": pid,
        "label": p["label"],
        "subsystem_group": p["group"],
        "complexity_mode": p["complexity"],
        "accuracy_status": p["accuracy"],
        "is_confirmed_fact": "CONFIRMED" in p["accuracy"].upper(),
        "has_estimated_dims": "ESTIMATED" in p["accuracy"].upper(),
        "description_en": p.get("description", ""),
        "summary_trilingual": tri,
        "specs": p.get("specs", {}),
        "bbox_mm": p.get("bbox_mm"),
        "dims_mm": pm_p.get("dims_mm"),
        "volume_litres": p.get("volume_litres"),
        "triangles_brep_stl": p.get("triangles"),
        "triangles_web_glb": pm_p.get("tris"),
        "color_hex": pm_p.get("color_hex"),
        "color_key": p.get("color_key"),
        "tex_role": p.get("tex_role", ""),
        "is_shell": bool(pm_p.get("is_shell", False)),
        "valid_brep": bool(p.get("valid_brep", True)),
        "stl_filename": f"stl/{pid}.stl",
    })

REPO_URL = "https://github.com/sourojitnaskar69/chandrayaan3-3d-study-system"
PAGES_URL = "https://sourojitnaskar69.github.io/chandrayaan3-3d-study-system/"
RELEASE_URL = f"{REPO_URL}/releases/tag/v1.0.0"

complete_db = {
    "schema_version": "1.0.0",
    "project": "Chandrayaan-3 Interactive 3D Study System (Vikram, Pragyan & Propulsion Module)",
    "honesty_policy": "Every specification and part is tagged CONFIRMED (ISRO/LPSC/URSC/SPL/LEOS/NASA) or ESTIMATED (photogrammetry from official photos or representative CAD modeling). Never treats guesses as fact.",
    "license": {"code": "MIT", "educational_content": "CC-BY-4.0", "reference_images": "GODL-India / Wikimedia Commons (see ATTRIBUTION.md)"},
    "disclaimer": "Independent educational open-source project; not officially endorsed by ISRO.",
    "cloud_links": {
        "live_3d_app_github_pages": PAGES_URL,
        "github_repository": REPO_URL,
        "github_release_cad_downloads": RELEASE_URL,
        "web_glb_direct": f"{PAGES_URL}models/chandrayaan3_final_pbr.glb",
        "step_cad_direct": f"{PAGES_URL}cad/step/Chandrayaan3_Final.step",
        "parts_manifest_direct": f"{PAGES_URL}data/parts_manifest.json",
        "complete_database_json_direct": f"{PAGES_URL}data/chandrayaan3_complete_database.json",
        "parts_catalog_csv_direct": f"{PAGES_URL}data/chandrayaan3_parts_catalog.csv",
    },
    "mission_overview": {
        "name": "Chandrayaan-3",
        "agency": "Indian Space Research Organisation (ISRO)",
        "launch_vehicle": {"value": "LVM3-M4", "status": "CONFIRMED"},
        "launch_date_utc": {"value": "2023-07-14T09:05:17Z", "status": "CONFIRMED"},
        "launch_site": {"value": "SDSC SHAR, Sriharikota (Second Launch Pad)", "status": "CONFIRMED"},
        "pm_lm_separation_date": {"value": "2023-08-17", "status": "CONFIRMED"},
        "soft_landing_date_utc": {"value": "2023-08-23T12:33Z (18:03 IST)", "status": "CONFIRMED"},
        "landing_site": {"value": "Shiv Shakti Point (lunar south polar region, ~69.37° S, 32.32° E)", "status": "CONFIRMED"},
        "integrated_launch_mass_kg": {"value": 3900, "status": "CONFIRMED (approx; PM 2,148 + LM 1,749.86 = 3,897.86 kg)"},
        "modules": ["Propulsion Module (PM) + SHAPE", "Vikram Lander Module (LM)", "Pragyan Rover"],
    },
    "subsystems_confirmed_vs_estimated": {
        "propulsion_module": {
            "bus": {"value": "Modified I-3K cuboid satellite bus", "status": "CONFIRMED"},
            "wet_mass_kg": {"value": 2148, "note": "2,145 kg in some flight-dynamics papers", "status": "CONFIRMED"},
            "dry_mass_kg": {"value": 448.62, "status": "CONFIRMED"},
            "propellant_mass_kg": {"value": 1696.39, "propellant": "MMH + MON-3", "status": "CONFIRMED"},
            "tanks": {"value": "2 × 780 L Titanium alloy tanks", "status": "CONFIRMED (count/vol) / ESTIMATED (internal shape)"},
            "main_engine": {"value": "1 × 440 N LAM (Liquid Apogee Motor)", "status": "CONFIRMED (thrust) / ESTIMATED (bell mm)"},
            "attitude_thrusters": {"value": "8 × 22 N bipropellant thrusters", "status": "CONFIRMED (count/thrust) / ESTIMATED (pod mm)"},
            "solar_power_w": {"value": 758, "panel_dims_est_mm": "1650 × 1380 mm (single vertical wing)", "status": "CONFIRMED (power) / ESTIMATED (dims)"},
            "payload_shape": {"value": "SHAPE: 4.8 kg, ~25 W, 1.0–1.7 µm NIR, 2–4 nm res., 2.6° FOV", "status": "CONFIRMED"},
        },
        "vikram_lander": {
            "envelope_mm": {"value": "2000 × 2000 × 1166 mm", "status": "CONFIRMED"},
            "wet_mass_kg": {"value": 1749.86, "note": "Includes 26 kg Pragyan rover", "status": "CONFIRMED"},
            "main_engines": {"value": "4 × 800 N throttleable down to 360 N (MMH + MON-3)", "status": "CONFIRMED (LPSC) / ESTIMATED (bell mm)"},
            "attitude_thrusters": {"value": "8 × 58 N bipropellant thrusters", "status": "CONFIRMED (count/thrust) / ESTIMATED (exact vector)"},
            "tanks": {"value": "2 × 470 L Titanium alloy tanks (~1.04 t propellant)", "status": "CONFIRMED (count/vol/mass) / ESTIMATED (internal packaging)"},
            "solar_power_w": {"value": 738, "layout": "3 side wings (+X, -X, stepped/notched +Y); -Y is ramp door", "status": "CONFIRMED (power/layout) / ESTIMATED (cutout mm)"},
            "ground_clearance_mm": {"value": 850, "status": "ESTIMATED"},
            "landing_legs": {"value": "4 crushable-core shock-absorbing legs w/ Ø~330 mm footpads", "status": "CONFIRMED (count) / ESTIMATED (span/dims)"},
            "payloads": [
                {"name": "RAMBHA-LP", "lead": "SPL/ISRO", "spec": "Ø50 mm spherical Langmuir probe on ~1 m CFRP boom", "status": "CONFIRMED"},
                {"name": "ChaSTE", "lead": "SPL/PRL/ISRO", "spec": "Thermal probe, 10 RTD sensors + heater, ~10 cm regolith depth", "status": "CONFIRMED"},
                {"name": "ILSA", "lead": "LEOS/ISRO", "spec": "3-axis MEMS lunar seismometer", "status": "CONFIRMED"},
                {"name": "LRA", "lead": "NASA GSFC", "spec": "Ø51.1 × 16.5 mm gold housing, 8 corner-cube retroreflector prisms", "status": "CONFIRMED"},
            ],
        },
        "pragyan_rover": {
            "dimensions_mm": {"value": "917 × 750 × 397 mm", "status": "CONFIRMED"},
            "mass_kg": {"value": 26, "status": "CONFIRMED"},
            "solar_power_w": {"value": 50, "layout": "Hinged solar panel", "status": "CONFIRMED"},
            "mobility": {"value": "6-wheel passive rocker-bogie (~Ø180 mm wheels est.)", "status": "CONFIRMED (architecture) / ESTIMATED (wheel Ø)"},
            "payloads": [
                {"name": "APXS", "lead": "PRL/ISRO", "spec": "Alpha Particle X-ray Spectrometer (elemental composition)", "status": "CONFIRMED"},
                {"name": "LIBS", "lead": "LEOS/ISRO", "spec": "Laser-Induced Breakdown Spectroscope", "status": "CONFIRMED"},
                {"name": "NavCams", "lead": "LEOS/ISRO", "spec": "2 × 1 MP stereo navigation cameras", "status": "CONFIRMED"},
            ],
        },
    },
    "simulation_physics_simplifications": {
        "lunar_gravity_m_s2": 1.62,
        "throttle_per_engine_n": [360, 800],
        "engine_modes": "2-engine hover / 4-engine braking",
        "assumed_isp_s": 315,
        "simplifications": [
            "2D planar dynamics instead of full 6-DOF attitude/orbital mechanics.",
            "Uniform lunar gravity (1.62 m/s²) with no spherical harmonics/mascons.",
            "Constant estimated Isp = 315 s across throttle band.",
            "Rigid flat lunar surface; no crater slope bounce, crushable honeycomb deformation, or regolith dust ejecta.",
        ],
    },
    "cad_summary": {
        "cad_software": "FreeCAD 26.3.0 (OCCT B-Rep solids, 1:1 mm)",
        "total_parts": len(parts_enriched),
        "all_valid_brep": bool(final_manifest.get("all_valid_brep", True)),
        "complexity_counts": dict(Counter(p["complexity_mode"] for p in parts_enriched)),
        "group_counts": dict(Counter(p["subsystem_group"] for p in parts_enriched)),
        "brep_stl_triangles": final_manifest.get("total_triangles"),
        "web_glb_triangles": parts_manifest.get("web_triangles"),
        "web_glb_mb": parts_manifest.get("web_opt_glb_mb", parts_manifest.get("web_glb_mb")),
        "files": {
            "freecad_native": "cad/freecad/Chandrayaan3_Final.FCStd",
            "step_solid": "cad/step/Chandrayaan3_Final.step",
            "web_pbr_glb": "web/public/models/chandrayaan3_final_pbr.glb",
            "individual_134_stls_zip_release": f"{RELEASE_URL} (asset: Chandrayaan3_134_Individual_STLs.zip)",
        },
    },
    "sources": [
        {"id": "S1", "title": "ISRO Official Chandrayaan-3 Mission Page & Brochure", "url": "https://www.isro.gov.in/Chandrayaan3.html"},
        {"id": "S2", "title": "ISRO LPSC Propulsion Systems & Chandrayaan-3 Specs", "url": "https://www.lpsc.gov.in/"},
        {"id": "S3", "title": "ISRO URSC / SHAPE Payload Documentation", "url": "https://www.ursc.gov.in/"},
        {"id": "S4", "title": "ISRO SPL (RAMBHA-LP / ChaSTE) & LEOS (ILSA / LIBS / NavCam)", "url": "https://www.isro.gov.in/"},
        {"id": "S5", "title": "ESA eoPortal — Chandrayaan-3 Technical Profile", "url": "https://www.eoportal.org/satellite-missions/chandrayaan-3"},
        {"id": "S6", "title": "NASA GSFC — Lunar Laser Retroreflector Array (LRA) on Vikram", "url": "https://lunar.gsfc.nasa.gov/"},
        {"id": "S7", "title": "Wikimedia Commons — GODL-India ISRO Chandrayaan-3 Photography & Diagrams", "url": "https://commons.wikimedia.org/wiki/Category:Chandrayaan-3"},
    ],
    "reference_photos": photos,
    "official_diagrams": diagrams,
    "comparison_renders": comparisons,
    "parts_134": parts_enriched,
}

db_path = os.path.join(DATA_DIR, "chandrayaan3_complete_database.json")
with open(db_path, "w", encoding="utf-8") as f:
    json.dump(complete_db, f, indent=2, ensure_ascii=False)
shutil.copyfile(db_path, os.path.join(WEB_DATA_DIR, "chandrayaan3_complete_database.json"))

# Write UTF-8-BOM CSV (Excel-ready!)
csv_path = os.path.join(DATA_DIR, "chandrayaan3_parts_catalog.csv")
fieldnames = [
    "id", "label", "subsystem_group", "complexity_mode", "accuracy_status",
    "volume_litres", "dims_x_mm", "dims_y_mm", "dims_z_mm",
    "triangles_brep", "triangles_web", "color_hex", "is_shell", "valid_brep",
    "specs_json", "description_en", "summary_hi", "summary_bn", "stl_filename"
]
with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fieldnames)
    w.writeheader()
    for p in parts_enriched:
        dm = p["dims_mm"] or [None, None, None]
        w.writerow({
            "id": p["id"],
            "label": p["label"],
            "subsystem_group": p["subsystem_group"],
            "complexity_mode": p["complexity_mode"],
            "accuracy_status": p["accuracy_status"],
            "volume_litres": p["volume_litres"],
            "dims_x_mm": dm[0], "dims_y_mm": dm[1], "dims_z_mm": dm[2],
            "triangles_brep": p["triangles_brep_stl"],
            "triangles_web": p["triangles_web_glb"],
            "color_hex": p["color_hex"],
            "is_shell": p["is_shell"],
            "valid_brep": p["valid_brep"],
            "specs_json": json.dumps(p["specs"], ensure_ascii=False),
            "description_en": p["description_en"],
            "summary_hi": p["summary_trilingual"]["hi"],
            "summary_bn": p["summary_trilingual"]["bn"],
            "stl_filename": p["stl_filename"],
        })
shutil.copyfile(csv_path, os.path.join(WEB_DATA_DIR, "chandrayaan3_parts_catalog.csv"))

# Build docs/GALLERY.md (ALL pictures rendered inline on GitHub!)
gal_lines = [
    "# Chandrayaan-3 Photo, Official Diagram & 3D Render Gallery",
    "",
    f"> **Live Interactive 3D Cloud App:** [{PAGES_URL}]({PAGES_URL})  ",
    f"> **Complete Master Data:** [COMPLETE_INFORMATION_GUIDE.md](../data/COMPLETE_INFORMATION_GUIDE.md) · [JSON Database](../data/chandrayaan3_complete_database.json) · [CSV Spreadsheet](../data/chandrayaan3_parts_catalog.csv)",
    "",
    "Every real ISRO photograph and official diagram archived in this repository is displayed below with captions and attribution (`GODL-India` / Wikimedia Commons — see [ATTRIBUTION.md](../ATTRIBUTION.md)).",
    "",
    "---",
    "",
    f"## 1. Real ISRO Photographs ({len(photos)} images)",
    "",
]
for ph in photos:
    src_link = f" · [Source]({ph['source_url']})" if ph["source_url"] else ""
    res = f" · {ph['width_px']}×{ph['height_px']} px" if ph["width_px"] else ""
    gal_lines += [
        f"### `{ph['filename']}` — {ph['angle']}",
        f"![{ph['filename']}](../{ph['repo_path']})",
        f"*{ph['note']}*  ",
        f"**Credit:** {ph['artist']} ({ph['license']}{res}){src_link}",
        "",
    ]

gal_lines += [
    "---",
    "",
    f"## 2. Official Engineering Diagrams ({len(diagrams)} images)",
    "",
]
for dg in diagrams:
    src_link = f" · [Source]({dg['source_url']})" if dg["source_url"] else ""
    gal_lines += [
        f"### `{dg['filename']}` — {dg['angle']}",
        f"![{dg['filename']}](../{dg['repo_path']})",
        f"*{dg['note']}*  ",
        f"**Credit:** {dg['artist']} ({dg['license']}){src_link}",
        "",
    ]

gal_lines += [
    "---",
    "",
    "## 3. Stage 4 Real-Time Three.js WebGL PBR Renders",
    "",
    "> **Honesty Note on Provenance:** The 8 `s4_*.png` WebGL PBR screenshots below were captured from our 131-part Stage 4 `chandrayaan3_web.glb` verification snapshot (featuring `PM_31_Junction_Blocks` and `makeHelix` continuous coil springs). The **live cloud app** and **`v1.0.0` CAD release** use the 134-part build which also separates the 4 gleaming chrome telescoping damper pistons (`LEG_*_02b_Chrome_Piston`).",
    "",
]
for c in comparisons:
    if c["filename"].startswith("s4_"):
        gal_lines += [
            f"### `{c['filename']}`",
            f"![{c['filename']}](comparisons/{c['filename']})",
            "",
        ]

gal_lines += [
    "---",
    "",
    "## 4. Stage 1–3 Photogrammetry & FreeCAD Comparison Sheets",
    "",
]
for c in comparisons:
    if not c["filename"].startswith("s4_"):
        gal_lines += [
            f"### `{c['filename']}` ({c['group']})",
            f"![{c['filename']}](comparisons/{c['filename']})",
            "",
        ]

with open(os.path.join(DOCS_DIR, "GALLERY.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(gal_lines))

# Build data/COMPLETE_INFORMATION_GUIDE.md (complete encyclopedia!)
guide = [
    "# Chandrayaan-3 Complete Engineering & Educational Information Guide",
    "",
    f"> **Live 3D Cloud Simulator:** [{PAGES_URL}]({PAGES_URL})  ",
    f"> **Download All 134 STLs + FCStd + STEP + GLB:** [GitHub Release v1.0.0]({RELEASE_URL})  ",
    "> **Machine-Readable Data:** [chandrayaan3_complete_database.json](chandrayaan3_complete_database.json) · [chandrayaan3_parts_catalog.csv](chandrayaan3_parts_catalog.csv)  ",
    "> **Visual Photo Gallery (all 25 ISRO photos & diagrams + 3D renders):** [docs/GALLERY.md](../docs/GALLERY.md)",
    "",
    "![Chandrayaan-3 Integrated Module in ISRO Clean-Room](../research/photos/im_clean_02.jpg)",
    "*Real ISRO clean-room photograph of Chandrayaan-3 Integrated Module (GODL-India). Used as primary photogrammetry reference.*",
    "",
    "> **Strict Honesty Policy:** Every dimension, mass, power, thrust, colour, and part in this guide is explicitly tagged **`CONFIRMED`** (published by ISRO / LPSC / URSC / SPL / LEOS / NASA) or **`ESTIMATED`** (derived by photogrammetry from official photos or representative aerospace CAD modeling). We never present a guess as fact.",
    "",
    "---",
    "",
    "## 1. Mission Overview (`CONFIRMED`)",
    "",
    "| Field | Value | Status |",
    "|---|---|---|",
    "| Mission | Chandrayaan-3 (India's lunar soft-landing & roving mission) | `CONFIRMED` |",
    "| Launch Vehicle | LVM3-M4 | `CONFIRMED` |",
    "| Launch Date | 14 July 2023, 09:05:17 UTC (SDSC SHAR, Sriharikota) | `CONFIRMED` |",
    "| PM–Vikram Separation | 17 August 2023 (lunar orbit) | `CONFIRMED` |",
    "| Soft Touchdown | 23 August 2023, 12:33 UTC / 18:03 IST | `CONFIRMED` |",
    "| Landing Site | Shiv Shakti Point (~69.37° S, 32.32° E, South Polar region) | `CONFIRMED` |",
    "| Integrated Wet Mass | ~3,898 kg (PM 2,148 kg + LM/Rover 1,749.86 kg) | `CONFIRMED` |",
    "",
    "![Stage 1 Reference Board](../docs/comparisons/stage1_reference_board.png)",
    "",
    "---",
    "",
    "## 2. Propulsion Module (PM) & SHAPE Payload",
    "",
    "| Parameter | Value | Status |",
    "|---|---|---|",
    "| Bus | Modified I-3K cuboid satellite bus | `CONFIRMED` |",
    "| Wet / Dry / Propellant Mass | 2,148 kg wet / 448.62 kg dry / 1,696.39 kg (MMH + MON-3) | `CONFIRMED` |",
    "| Main Engine | 1 × 440 N LAM (Liquid Apogee Motor) | `CONFIRMED` (thrust) / `ESTIMATED` (bell mm) |",
    "| Attitude Thrusters | 8 × 22 N bipropellant thrusters | `CONFIRMED` |",
    "| Propellant Tanks | 2 × 780 L Titanium alloy tanks | `CONFIRMED` (vol/count) / `ESTIMATED` (internal shape) |",
    "| Solar Wing | 758 W peak, single vertical wing (~1,650 × 1,380 mm est.) | `CONFIRMED` (power) / `ESTIMATED` (dims) |",
    "| **SHAPE Payload** | 4.8 kg, ~25 W, 1.0–1.7 µm NIR, 2–4 nm res., 2.6° FOV | `CONFIRMED` |",
    "",
    "| Real Photo (Clean-Room) | In-Orbit After Separation (LI-1) | SHAPE Diagram |",
    "|---|---|---|",
    "| ![PM Main](../research/photos/pm_main.jpg) | ![PM Orbit](../research/photos/pm_clean.jpg) | ![SHAPE](../research/diagrams/shape_1.jpg) |",
    "",
    "---",
    "",
    "## 3. Vikram Lander Module (LM)",
    "",
    "| Parameter | Value | Status |",
    "|---|---|---|",
    "| Overall Envelope | 2,000 × 2,000 × 1,166 mm | `CONFIRMED` |",
    "| Wet Mass | 1,749.86 kg (including 26 kg Pragyan rover) | `CONFIRMED` |",
    "| Main Descent Engines | 4 × 800 N throttleable down to 360 N (MMH + MON-3, LPSC) | `CONFIRMED` (thrust) / `ESTIMATED` (bell mm) |",
    "| RCS Attitude Thrusters | 8 × 58 N bipropellant thrusters | `CONFIRMED` |",
    "| Propellant Tanks | 2 × 470 L Titanium tanks (~1.04 t propellant) | `CONFIRMED` (vol/count) / `ESTIMATED` (internal shape) |",
    "| Solar Power | 738 W across 3 wings (+X, −X, stepped/notched +Y); −Y is ramp door | `CONFIRMED` (power/layout) / `ESTIMATED` (cutout mm) |",
    "| Ground Clearance | ~850 mm bottom deck above lunar ground | `ESTIMATED` |",
    "| Landing Gear | 4 shock-absorbing legs, Ø~330 mm copper honeycomb footpads | `CONFIRMED` (4 legs) / `ESTIMATED` (dims) |",
    "| **RAMBHA-LP** | Ø50 mm Langmuir sphere on ~1 m CFRP boom (SPL) | `CONFIRMED` |",
    "| **ChaSTE** | Thermal probe, 10 RTD sensors + heater, ~10 cm soil depth (SPL/PRL) | `CONFIRMED` |",
    "| **ILSA** | 3-axis MEMS moonquake seismometer (LEOS) | `CONFIRMED` |",
    "| **NASA LRA** | Ø51.1 × 16.5 mm gold dome w/ 8 corner-cube prisms (NASA GSFC) | `CONFIRMED` |",
    "",
    "| Vikram Front (-Y Ramp) | Vikram on Moon (Shiv Shakti Point) | Payloads Diagram |",
    "|---|---|---|",
    "| ![Vikram Front](../research/photos/lm_clean_01.jpg) | ![Vikram Moon](../research/photos/vikram_moon_0735.jpg) | ![LM Diagram](../research/diagrams/lm_diag_5.jpg) |",
    "",
    "---",
    "",
    "## 4. Pragyan Rover",
    "",
    "| Parameter | Value | Status |",
    "|---|---|---|",
    "| Dimensions | 917 × 750 × 397 mm | `CONFIRMED` |",
    "| Mass | 26 kg | `CONFIRMED` |",
    "| Power | 50 W hinged GaAs solar panel | `CONFIRMED` |",
    "| Mobility | 6-wheel passive rocker-bogie (~Ø180 mm spoked wheels est.) | `CONFIRMED` (architecture) / `ESTIMATED` (wheel Ø) |",
    "| Scientific Instruments | APXS (X-ray), LIBS (laser), 2 × 1 MP stereo NavCams | `CONFIRMED` |",
    "",
    "| Pragyan Rollout on Ramp | Pragyan on Lunar Surface | Rover Multi-View Diagram |",
    "|---|---|---|",
    "| ![Rover Ramp](../research/photos/rover_ramp.jpg) | ![Rover Moon](../research/photos/rover_deployed.jpg) | ![Rover Views](../research/diagrams/rover_views.jpg) |",
    "",
    "---",
    "",
    "## 5. Moon Landing Simulator Physics & Explicit Simplifications",
    "",
    "- **Surface Gravity:** `g = 1.62 m/s²` (~1/6 of Earth's `9.81 m/s²`).",
    "- **Throttle Band:** `360–800 N` per engine (`CONFIRMED` LPSC) — auto-switches between 2-engine hover (`720–1,600 N`) and 4-engine braking (`1,440–3,200 N`).",
    "- **Fuel Burn Rate:** `m_dot = F_total / (Isp × 9.80665)` with constant estimated `Isp = 315 s`.",
    "- **Explicit Simplifications:** 2D planar dynamics (not full 6-DOF), uniform gravity (no mascons), constant `Isp`, rigid terrain (no bounce deformation or regolith dust ejecta).",
    "",
    "---",
    "",
    "## 6. Complete 134-Part FreeCAD 26.3 B-Rep Catalog",
    "",
    "| # | Part ID | Label | Group | Mode | Accuracy | Vol (L) | Tris |",
    "|---:|---|---|---|---|---|---:|---:|",
]
for i, p in enumerate(parts_enriched, 1):
    lbl = p["label"].replace("|", "/")
    acc = p["accuracy_status"].replace("|", "/")
    guide.append(f"| {i} | `{p['id']}` | {lbl} | `{p['subsystem_group']}` | `{p['complexity_mode']}` | {acc} | {p['volume_litres']} | {p['triangles_brep_stl']} |")

guide += [
    "",
    "---",
    "",
    "## 7. Sources & Attribution",
    "",
]
for s in complete_db["sources"]:
    guide.append(f"- **{s['id']}:** [{s['title']}]({s['url']})")
guide += [
    "",
    "See also [research/STAGE1_SPEC_LEDGER.md](../research/STAGE1_SPEC_LEDGER.md) and [ATTRIBUTION.md](../ATTRIBUTION.md).",
    "",
]

with open(os.path.join(DATA_DIR, "COMPLETE_INFORMATION_GUIDE.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(guide))

print(f"GENERATED: {db_path} ({os.path.getsize(db_path)/1024:.1f} KB)")
print(f"GENERATED: {csv_path} ({os.path.getsize(csv_path)/1024:.1f} KB)")
print(f"GENERATED: data/COMPLETE_INFORMATION_GUIDE.md ({os.path.getsize(os.path.join(DATA_DIR,'COMPLETE_INFORMATION_GUIDE.md'))/1024:.1f} KB)")
print(f"GENERATED: docs/GALLERY.md ({os.path.getsize(os.path.join(DOCS_DIR,'GALLERY.md'))/1024:.1f} KB)")
print(f"INDEXED: {len(photos)} photos, {len(diagrams)} diagrams, {len(comparisons)} comparisons, {len(parts_enriched)} parts")
