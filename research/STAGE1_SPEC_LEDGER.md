# Stage 1 — Chandrayaan-3 Verified Research & Engineering Spec Ledger

> **Strict Honesty Policy:** Every dimension, mass, power, thrust, colour, material, and mounting position below is explicitly labeled:
> - **`CONFIRMED`** — Published directly by ISRO / LPSC / URSC / SPL / NASA / eoPortal / peer-reviewed paper, OR directly visible on flight-hardware clean-room/lunar photos.
> - **`ESTIMATED`** — Not publicly released in millimeter blueprints by ISRO; derived photogrammetrically from official GODL-India clean-room photographs (`grid_im_clean_02.jpg`, `lm_clean_01..05.jpg`) or physics-checked from published tank volumes / solar power / payload mass.

---

## 1. Sources & Reference Archive (`research/`)

| # | Source | Type | What It Verified |
|---|---|---|---|
| S1 | **ISRO** — `isro.gov.in` Chandrayaan-3 Mission Brochure & Specs | Official | Envelope `2000×2000×1166 mm`, masses, power (`738 W` / `758 W`), sensor & payload list, MMH+MON-3 |
| S2 | **LPSC / ISRO** — `lpsc.gov.in` Chandrayaan-3 Propulsion | Official | **PM:** `1× 440 N` LAM, `8× 22 N`, **two `780 L` Ti tanks** (~1.7 t). **LM:** `4× 800 N` (**throttled down to `360 N`**!), `8× 58 N`, **two `470 L` tanks** (1.04 t) |
| S3 | **URSC / ISRO** — `ursc.gov.in` SHAPE Payload | Official | SHAPE NIR spectro-polarimeter `1.0–1.7 µm`, `2–4 nm` res., `2.6° FOV`, AOTF + InGaAs |
| S4 | **SPL / VSSC, ISRO** — `spl.gov.in` RAMBHA-LP | Official | `5 cm` spherical metallic probe on `~1 m` CFRP deployable boom, top deck |
| S5 | **ESA eoPortal** — `eoportal.org` Chandrayaan-3 | Mission Profile | PM dry mass `448.62 kg`, propellant `1696.39 kg`, LM wet `1749.86 kg`, rover `26 kg` |
| S6 | **NASA GSFC** — LRA Specifications | Official | `51.1 mm Ø × 16.5 mm` gold dome, `8 × 12.7 mm` corner-cube quartz retroreflectors |
| S7 | **ResearchGate / SHAPE Paper** | Peer-reviewed | SHAPE mass `4.8 kg`, power `24.8–25 W`, aperture `~2 mm` |
| S8 | **Wikimedia Commons (GODL-India / ISRO)** | 25 Archived Images | `im_clean_01..03`, `im_dyn_01/03`, `lm_clean_01..05`, `pm_views`, `pm_main`, `lm_views`, `lm_diag_1/5`, `rover_views`, `rover_ramp`, `rover_rollout`, `rover_deployed`, `vikram_moon_0735`, `vikram_moon_1104`, `shape_1` (CC BY-SA 4.0), `vikram_model` (CC BY 4.0) |

All 25 local files and per-file licenses/URLs are recorded in `research/photo_catalog.json`.

---

## 2. Module A — Propulsion Module (PM) + SHAPE

| Parameter / Part | Value | Status | Source / Derivation |
|---|---|---|---|
| Launch wet mass (PM) | `2,148 kg` (`2,145 kg` in flight-dynamics papers) | **`CONFIRMED`** | S1, S5 |
| Dry mass (PM, w/ pressurant) | `448.62 kg` | **`CONFIRMED`** | S5 |
| Propellant mass (PM) | `1,696.39 kg` (`MMH + MON-3`) | **`CONFIRMED`** | S1, S2, S5 |
| Bus architecture | Modified **I-3K** cuboid satellite bus | **`CONFIRMED`** | S1, Wikipedia |
| PM box dimensions (`W × D × H`) | `~1,700 × 1,700 × 1,075 mm` | **`ESTIMATED`** | Photogrammetry on `grid_im_clean_02.jpg` (`PM/Vikram` width ratio `0.89`, `21.5% × 50.04 mm/%`) |
| Intermodular Adapter Cone (IMAC) | `Ø~1,120 mm` cylinder tapering to `Ø~860 mm` top flange, `H ~1,100 mm` | **`ESTIMATED`** | `grid_im_clean_02.jpg` (`39%–61%`), `pm_views.jpg` |
| PM Power / Solar Wing | `758 W` peak; single-sided vertical wing (`~1,650 × 1,380 mm`, `2.28 m²`) | Power **`CONFIRMED`** / Size **`ESTIMATED`** | S1; `im_clean_01.jpg` + solar physics check (`2.28 × 330 ≈ 752 W`) |
| PM Main Engine | `1 × 440 N` LAM Liquid Apogee Motor (black radiative bell + white ceramic thermal collar) | Count/Thrust **`CONFIRMED`** / Bell size **`ESTIMATED`** | S2; `pm_main.jpg`, `im_dyn_01.jpg` |
| PM Attitude Thrusters | `8 × 22 N` bipropellant thrusters (4 bottom corner pairs) | Count/Thrust **`CONFIRMED`** / Pod dims **`ESTIMATED`** | S2; `im_clean_01/02.jpg`, `im_dyn_01.jpg` |
| PM Propellant Tanks | `2 × 780 L` Titanium alloy tanks (MMH & MON-3) | Count/Vol **`CONFIRMED`** / Internal packaging **`ESTIMATED`** | S2 (exact internal layout proprietary) |
| PM Aux Pressurant / Side Tanks | 2 horizontal cylindrical tanks bulging on `-Y/-P` side | Visual **`CONFIRMED`** / Exact Ø **`ESTIMATED`** | `pm_main.jpg`, `im_views.jpg` (magenta cylinders in CAD) |
| **SHAPE Payload** | `4.8 kg`, `~25 W`, `1.0–1.7 µm` NIR, `2.6° FOV`, green/black anodized enclosure (`EODS Optics + Electronics`) on `-Pitch` upper edge | Specs **`CONFIRMED`** / Box dims **`ESTIMATED`** | S3, S7; `pm_main.jpg`, `shape_1.jpg` |
| PM TTC Antennas & Star Sensors | Twin-tube side booms (`±Y`) + corner star sensor hood | Layout **`CONFIRMED`** / Exact dims **`ESTIMATED`** | `pm_main.jpg`, `im_clean_03.jpg` |
| PM Exterior Finishes | Crinkled gold Kapton MLI + L-shaped silver OSR radiator mirror + dark indigo-charcoal solar cells + gold-MLI-wrapped IMAC | **`CONFIRMED`** | `im_clean_01..03.jpg`, `im_dyn_01.jpg` |

---

## 3. Module B — Vikram Lander Module (LM)

| Parameter / Part | Value | Status | Source / Derivation |
|---|---|---|---|
| Overall body envelope | **`2,000 × 2,000 × 1,166 mm`** | **`CONFIRMED`** | S1, S5 |
| Lander Module total wet mass | **`1,749.86 kg`** (incl. `26 kg` Pragyan) | **`CONFIRMED`** | S1, S5 |
| Tapered octagonal core flats | Base `1,760 mm` → Top `1,540 mm`, corner chamfers (`~5.4°` inward batter); solar wings reach `~2,000 mm` envelope | Shape **`CONFIRMED`** / Flat split **`ESTIMATED`** | `lm_clean_01..05.jpg`, `lm_views.jpg` |
| Ground clearance (Z=0 → bottom deck) | **`~850 mm`** (nozzle exit `~375 mm` above surface) | **`ESTIMATED`** | `lm_clean_01/03.jpg` & secondary aerospace citations |
| Landing gear span | 4 reinforced legs w/ crushable cores; footpads `Ø~330 × 152 mm` at `(±1280, ±1280) mm` (`~3.95 m` outer diagonal) | Leg count **`CONFIRMED`** / Span & Ø **`ESTIMATED`** | `lm_clean_01.jpg` (37°–40° leg angle), `vikram_moon_0735.jpg` |
| Separation adapter ring | White machined cylinder `Ø~864 mm × 232 mm` with 12 lightening bays | Visual **`CONFIRMED`** / Exact dims **`ESTIMATED`** | `lm_clean_01/03.jpg` |
| Main Descent Engines | **`4 × 800 N`** throttleable (`800 N → 360 N`), MMH+MON-3, arranged in diamond (`±X, ±Y`, `R ~565 mm`) | Count/Thrust/Throttle **`CONFIRMED`** / Bell Ø **`ESTIMATED`** | S2; `lm_clean_01.jpg`, `im_dyn_01.jpg` |
| Attitude Control Thrusters | **`8 × 58 N`** bipropellant thrusters (4 lower corner pairs) | Count/Thrust **`CONFIRMED`** / Exact vector **`ESTIMATED`** | S2; `lm_diag_1.jpg` |
| Propellant Tanks | **`2 × 470 L`** Titanium alloy tanks (`1.04 t` MON-3 + MMH); central dome protrudes `~535 mm` above top deck | Count/Vol/Mass **`CONFIRMED`** / Aspect & split **`ESTIMATED`** | S2; `lm_clean_01.jpg` (`Ø~800 mm` upper MLI dome) |
| Solar Power System | **`738 W`** (WS w/ bias); **3 body wings** (`+X`, `-X`, **stepped/notched split `+Y`**!). `-Y` face is the Rover Ramp door (no main solar panel). | Power & 3-wing layout **`CONFIRMED`** / Cutout mm **`ESTIMATED`** | S1; `im_clean_02.jpg`, `lm_clean_03/04.jpg` |
| **Note on `+Y` wing notch (NEW)** | Flight photo `im_clean_02.jpg` reveals **stepped/notched lower & inner cell cutouts** around ChaSTE & lower sensors! Must model in Stage 3 FreeCAD. | **`CONFIRMED`** (visual) | `im_clean_02.jpg`, `im_clean_03.jpg` |
| **Navigation / GNC Sensors** | `LIRAP`, `KaRA`, `LASA`, `LDV` (3-beam), `LHDAC`, `LPDC`, `LHVC`, `LI-1..4`, Micro Star Sensors, Touchdown Sensors | Suite & corner layout **`CONFIRMED`** / Exact enclosure mm **`ESTIMATED`** | S1; `lm_diag_1.jpg`, `lm_diag_5.jpg`, `lm_clean_03.jpg` |
| **RAMBHA-LP** (Top deck / `-X` edge) | `Ø50 mm` metallic spherical probe on `~1,000 mm` CFRP deployable boom | **`CONFIRMED`** | S4; `lm_diag_5.jpg` |
| **ChaSTE** (`+Y` vertical channel) | Thermal probe penetration actuator, 10 RTD sensors, `~10 cm` regolith depth | Function/Sensors/Side **`CONFIRMED`** / Housing mm **`ESTIMATED`** | S1; `lm_diag_5.jpg`, `vikram_moon_0735.jpg` |
| **ILSA** (`-Y` ramp exterior stowed) | 3-axis MEMS seismometer, gold-MLI cube, drops onto Moon beside ramp | Function/Visual **`CONFIRMED`** / Cube mm **`ESTIMATED`** | S1; `lm_clean_01.jpg`, `vikram_moon_0735.jpg` |
| **NASA LRA** (Top tripod deck) | **`51.1 mm Ø × 16.5 mm`** gold dome w/ `8 × 12.7 mm` corner-cubes | **`CONFIRMED`** | S6; `lm_diag_1.jpg` |
| Top Tripod & Antennas | 3-strut gold-MLI mast holding triangular deck + 3 white vertical TTC radomes + angled copper X/S-band dishes | Layout **`CONFIRMED`** / Exact mm **`ESTIMATED`** | `lm_clean_01.jpg`, `lm_diag_1/5.jpg` |
| Exterior Finishes | Crinkled bright-gold Kapton MLI; matte-black anodized `-Y` ramp door w/ optical checkerboards & Tricolor `भारत / INDIA` plaque; dark charcoal-indigo GaAs solar cells; white top radiator deck; copper-amber honeycomb footpads; white V-brace struts; black carbon engine bells | **`CONFIRMED`** | `lm_clean_01..05.jpg`, `im_clean_01..03.jpg` |

---

## 4. Module C — Pragyan Rover

| Parameter / Part | Value | Status | Source / Derivation |
|---|---|---|---|
| Overall dimensions (`L × W × H`) | **`917 × 750 × 397 mm`** | **`CONFIRMED`** | S1, Wikipedia |
| Mass | **`26 kg`** | **`CONFIRMED`** | S1, S5 |
| Solar panel | **`50 W`**, hinges upright along rear/side edge post-egress | Power **`CONFIRMED`** / Hinge angle **`ESTIMATED`** | S1; `rover_views.jpg`, `rover_rollout.jpg` |
| Mobility | 6-wheel passive **rocker-bogie**, independent BLDC motors, `~1 cm/s`, metallic-gold spoked titanium wheels (`Ø~180 mm`) | Type/Count **`CONFIRMED`** / Wheel Ø **`ESTIMATED`** | S1; `rover_views.jpg`, `rover_deployed.jpg` |
| Payloads & Cameras | **APXS** (rear arm), **LIBS** (downward laser), **2 × 1 MP** front stereo **NavCams** | **`CONFIRMED`** | S1 |
| Exterior Finishes | Gold MLI chassis, brushed aluminum deck & rocker-bogie linkages, metallic gold wheels, deep indigo-black GaAs solar array | **`CONFIRMED`** | `rover_views.jpg`, `rover_rollout.jpg`, `rover_deployed.jpg` |

---

## 5. Known Gaps / Items Flagged `ESTIMATED` for Transparency to Students
1. Exact millimeter internal framing, bolt patterns, harness routing, and exact `470 L` / `780 L` titanium tank L/D aspect ratios are **not publicly released by ISRO** — modeled accurately to published litre volumes & mass balance and flagged `"ESTIMATED"` inside the app's part inspector!
2. Exact nozzle exit diameters & gimbal angles of the `800 N`, `440 N`, `58 N`, and `22 N` thrusters are photogrammetrically estimated from clean-room photos.
3. All `ESTIMATED` fields will carry an explicit amber badge (`ESTIMATED`) next to green badges (`CONFIRMED`) in our interactive web app's part inspector card!
