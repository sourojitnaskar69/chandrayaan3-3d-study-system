# Chandrayaan-3 Complete Engineering & Educational Information Guide

> **Live 3D Cloud Simulator:** [https://sourojitnaskar69.github.io/chandrayaan3-3d-study-system/](https://sourojitnaskar69.github.io/chandrayaan3-3d-study-system/)  
> **Download All 134 STLs + FCStd + STEP + GLB:** [GitHub Release v1.0.0](https://github.com/sourojitnaskar69/chandrayaan3-3d-study-system/releases/tag/v1.1.0)  
> **Machine-Readable Data:** [chandrayaan3_complete_database.json](chandrayaan3_complete_database.json) · [chandrayaan3_parts_catalog.csv](chandrayaan3_parts_catalog.csv)  
> **Visual Photo Gallery (all 25 ISRO photos & diagrams + 3D renders):** [docs/GALLERY.md](../docs/GALLERY.md)

![Chandrayaan-3 Integrated Module in ISRO Clean-Room](../research/photos/im_clean_02.jpg)
*Real ISRO clean-room photograph of Chandrayaan-3 Integrated Module (GODL-India). Used as primary photogrammetry reference.*

> **Strict Honesty Policy:** Every dimension, mass, power, thrust, colour, and part in this guide is explicitly tagged **`CONFIRMED`** (published by ISRO / LPSC / URSC / SPL / LEOS / NASA) or **`ESTIMATED`** (derived by photogrammetry from official photos or representative aerospace CAD modeling). We never present a guess as fact.

---

## 1. Mission Overview (`CONFIRMED`)

| Field | Value | Status |
|---|---|---|
| Mission | Chandrayaan-3 (India's lunar soft-landing & roving mission) | `CONFIRMED` |
| Launch Vehicle | LVM3-M4 | `CONFIRMED` |
| Launch Date | 14 July 2023, 09:05:17 UTC (SDSC SHAR, Sriharikota) | `CONFIRMED` |
| PM–Vikram Separation | 17 August 2023 (lunar orbit) | `CONFIRMED` |
| Soft Touchdown | 23 August 2023, 12:33 UTC / 18:03 IST | `CONFIRMED` |
| Landing Site | Shiv Shakti Point (~69.37° S, 32.32° E, South Polar region) | `CONFIRMED` |
| Integrated Wet Mass | ~3,898 kg (PM 2,148 kg + LM/Rover 1,749.86 kg) | `CONFIRMED` |

![Stage 1 Reference Board](../docs/comparisons/stage1_reference_board.png)

---

## 2. Propulsion Module (PM) & SHAPE Payload

| Parameter | Value | Status |
|---|---|---|
| Bus | Modified I-3K cuboid satellite bus | `CONFIRMED` |
| Wet / Dry / Propellant Mass | 2,148 kg wet / 448.62 kg dry / 1,696.39 kg (MMH + MON-3) | `CONFIRMED` |
| Main Engine | 1 × 440 N LAM (Liquid Apogee Motor) | `CONFIRMED` (thrust) / `ESTIMATED` (bell mm) |
| Attitude Thrusters | 8 × 22 N bipropellant thrusters | `CONFIRMED` |
| Propellant Tanks | 2 × 780 L Titanium alloy tanks | `CONFIRMED` (vol/count) / `ESTIMATED` (internal shape) |
| Solar Wing | 758 W peak, single vertical wing (~1,650 × 1,380 mm est.) | `CONFIRMED` (power) / `ESTIMATED` (dims) |
| **SHAPE Payload** | 4.8 kg, ~25 W, 1.0–1.7 µm NIR, 2–4 nm res., 2.6° FOV | `CONFIRMED` |

| Real Photo (Clean-Room) | In-Orbit After Separation (LI-1) | SHAPE Diagram |
|---|---|---|
| ![PM Main](../research/photos/pm_main.jpg) | ![PM Orbit](../research/photos/pm_clean.jpg) | ![SHAPE](../research/diagrams/shape_1.jpg) |

---

## 3. Vikram Lander Module (LM)

| Parameter | Value | Status |
|---|---|---|
| Overall Envelope | 2,000 × 2,000 × 1,166 mm | `CONFIRMED` |
| Wet Mass | 1,749.86 kg (including 26 kg Pragyan rover) | `CONFIRMED` |
| Main Descent Engines | 4 × 800 N throttleable down to 360 N (MMH + MON-3, LPSC) | `CONFIRMED` (thrust) / `ESTIMATED` (bell mm) |
| RCS Attitude Thrusters | 8 × 58 N bipropellant thrusters | `CONFIRMED` |
| Propellant Tanks | 2 × 470 L Titanium tanks (~1.04 t propellant) | `CONFIRMED` (vol/count) / `ESTIMATED` (internal shape) |
| Solar Power | 738 W across 3 wings (+X, −X, stepped/notched +Y); −Y is ramp door | `CONFIRMED` (power/layout) / `ESTIMATED` (cutout mm) |
| Ground Clearance | ~850 mm bottom deck above lunar ground | `ESTIMATED` |
| Landing Gear | 4 shock-absorbing legs, Ø~330 mm copper honeycomb footpads | `CONFIRMED` (4 legs) / `ESTIMATED` (dims) |
| **RAMBHA-LP** | Ø50 mm Langmuir sphere on ~1 m CFRP boom (SPL) | `CONFIRMED` |
| **ChaSTE** | Thermal probe, 10 RTD sensors + heater, ~10 cm soil depth (SPL/PRL) | `CONFIRMED` |
| **ILSA** | 3-axis MEMS moonquake seismometer (LEOS) | `CONFIRMED` |
| **NASA LRA** | Ø51.1 × 16.5 mm gold dome w/ 8 corner-cube prisms (NASA GSFC) | `CONFIRMED` |

| Vikram Front (-Y Ramp) | Vikram on Moon (Shiv Shakti Point) | Payloads Diagram |
|---|---|---|
| ![Vikram Front](../research/photos/lm_clean_01.jpg) | ![Vikram Moon](../research/photos/vikram_moon_0735.jpg) | ![LM Diagram](../research/diagrams/lm_diag_5.jpg) |

---

## 4. Pragyan Rover

| Parameter | Value | Status |
|---|---|---|
| Dimensions | 917 × 750 × 397 mm | `CONFIRMED` |
| Mass | 26 kg | `CONFIRMED` |
| Power | 50 W hinged GaAs solar panel | `CONFIRMED` |
| Mobility | 6-wheel passive rocker-bogie (~Ø180 mm spoked wheels est.) | `CONFIRMED` (architecture) / `ESTIMATED` (wheel Ø) |
| Scientific Instruments | APXS (X-ray), LIBS (laser), 2 × 1 MP stereo NavCams | `CONFIRMED` |

| Pragyan Rollout on Ramp | Pragyan on Lunar Surface | Rover Multi-View Diagram |
|---|---|---|
| ![Rover Ramp](../research/photos/rover_ramp.jpg) | ![Rover Moon](../research/photos/rover_deployed.jpg) | ![Rover Views](../research/diagrams/rover_views.jpg) |

---

## 5. Moon Landing Simulator Physics & Explicit Simplifications

- **Surface Gravity:** `g = 1.62 m/s²` (~1/6 of Earth's `9.81 m/s²`).
- **Throttle Band:** `360–800 N` per engine (`CONFIRMED` LPSC) — auto-switches between 2-engine hover (`720–1,600 N`) and 4-engine braking (`1,440–3,200 N`).
- **Fuel Burn Rate:** `m_dot = F_total / (Isp × 9.80665)` with constant estimated `Isp = 315 s`.
- **Explicit Simplifications:** 2D planar dynamics (not full 6-DOF), uniform gravity (no mascons), constant `Isp`, rigid terrain (no bounce deformation or regolith dust ejecta).

---

## 6. Complete 135-Part FreeCAD 26.3 B-Rep Catalog

| # | Part ID | Label | Group | Mode | Accuracy | Vol (L) | Tris |
|---:|---|---|---|---|---|---:|---:|
| 1 | `LVA_01_Lower_White_Ring` | LVA Lower White Test Flange Ring | `01_LVA_Adapter` | `general` | ESTIMATED | 33.921 | 2016 |
| 2 | `LVA_02_Copper_Barrel` | LVA Copper-Anodized Payload Adapter Cylinder | `01_LVA_Adapter` | `general` | ESTIMATED | 28.398 | 1764 |
| 3 | `LVA_03_Stiffening_Ribs_18x` | LVA 18× Vertical Stiffening Ribs | `01_LVA_Adapter` | `engineering` | ESTIMATED | 2.385 | 216 |
| 4 | `LVA_04_Upper_Clampband_Ring` | LVA Upper Separation Clampband Ring | `01_LVA_Adapter` | `study` | ESTIMATED | 12.345 | 1008 |
| 5 | `LVA_05_Lower_Bolts_24x` | LVA Lower Flange Hex Bolts & Washers (24×) | `01_LVA_Adapter` | `engineering` | ESTIMATED | 0.159 | 4224 |
| 6 | `LVA_06_Upper_Bolts_24x` | LVA Upper Radial Hex Fasteners (24×) | `01_LVA_Adapter` | `engineering` | ESTIMATED | 0.069 | 480 |
| 7 | `LVA_07_Umbilical_Harness` | LVA Braided Umbilical Cable Loop | `01_LVA_Adapter` | `engineering` | ESTIMATED | 0.455 | 16188 |
| 8 | `PM_01_Bottom_Deck` | PM Bottom Honeycomb Structural Deck | `02_Propulsion_Module` | `study` | ESTIMATED | 108.339 | 12 |
| 9 | `PM_02_Top_Deck` | PM Top Honeycomb Deck (IMAC Aperture) | `02_Propulsion_Module` | `study` | ESTIMATED | 81.364 | 520 |
| 10 | `PM_03_Corner_Longerons` | PM 4× Aluminum Corner Longerons | `02_Propulsion_Module` | `study` | ESTIMATED | 16.646 | 48 |
| 11 | `PM_04_Central_Thrust_Cylinder` | PM Central Thrust Cylinder | `02_Propulsion_Module` | `study` | ESTIMATED | 60.25 | 1008 |
| 12 | `PM_05_Tank_780L_MMH` | PM 780 L Titanium Fuel Tank (MMH) | `02_Propulsion_Module` | `study` | CONFIRMED (780 L, LPSC) / ESTIMATED (Shape) | 784.676 | 9788 |
| 13 | `PM_06_Tank_780L_MON3` | PM 780 L Titanium Oxidizer Tank (MON-3) | `02_Propulsion_Module` | `study` | CONFIRMED (780 L, LPSC) / ESTIMATED (Shape) | 784.676 | 9788 |
| 14 | `PM_23_Tank_Saddle_Mounts` | PM Titanium Tank Saddle Cradles & Straps | `02_Propulsion_Module` | `engineering` | ESTIMATED | 12.128 | 4080 |
| 15 | `PM_07_Aux_COPV_Lower` | PM Side Pressurant Cylinder (Lower) | `02_Propulsion_Module` | `study` | ESTIMATED (from magenta cylinders in pm_main.jpg) | 21.568 | 9324 |
| 16 | `PM_08_Aux_COPV_Upper` | PM Side Pressurant Cylinder (Upper) | `02_Propulsion_Module` | `study` | ESTIMATED (from magenta cylinders in pm_main.jpg) | 21.568 | 9324 |
| 17 | `PM_24_Aux_COPV_Brackets` | PM Aux Tank Cradles & Strap Clamps | `02_Propulsion_Module` | `engineering` | ESTIMATED | 1.301 | 4080 |
| 18 | `PM_25_MLI_Wall_PY` | PM +Y Gold MLI Thermal Wall (OSR Cutout) | `02_Propulsion_Module` | `general` | CONFIRMED (Visual) / ESTIMATED (Cutout mm) | 39.96 | 128 |
| 19 | `PM_26_MLI_Wall_NY` | PM -Y Gold MLI Thermal Wall (SHAPE Face) | `02_Propulsion_Module` | `general` | CONFIRMED (Visual) / ESTIMATED (Cutout mm) | 48.039 | 108 |
| 20 | `PM_27_MLI_Wall_PX` | PM +X Gold MLI Thermal Wall | `02_Propulsion_Module` | `general` | CONFIRMED (Visual) / ESTIMATED (Cutout mm) | 48.039 | 108 |
| 21 | `PM_28_MLI_Wall_NX` | PM -X Gold MLI Thermal Wall (Solar Wing Side) | `02_Propulsion_Module` | `general` | CONFIRMED (Visual) / ESTIMATED (Cutout mm) | 48.039 | 108 |
| 22 | `PM_29_Solar_Wing_758W` | PM 758 W Deployable Solar Panel Wing | `02_Propulsion_Module` | `general` | CONFIRMED (758 W, single wing) / ESTIMATED (Dims) | 57.737 | 348 |
| 23 | `PM_30_Solar_Hinges_Frame` | PM Solar Wing Hinges & Frame Standoffs | `02_Propulsion_Module` | `engineering` | ESTIMATED | 2.954 | 720 |
| 24 | `PM_09_Engine_440N_LAM` | PM 440 N LAM Main Engine Bell | `02_Propulsion_Module` | `general` | CONFIRMED (440 N, LPSC) / ESTIMATED (Dims) | 0.806 | 8604 |
| 25 | `PM_10_LAM_Heatshield` | PM 440 N Ceramic Thermal Shield Cone | `02_Propulsion_Module` | `study` | ESTIMATED | 1.473 | 2268 |
| 26 | `PM_11_Thruster_Pods_4x` | PM 4× Corner Thruster Mount Pods | `02_Propulsion_Module` | `study` | ESTIMATED | 16.082 | 48 |
| 27 | `PM_12_Thrusters_22N_8x` | PM 8× 22 N AOCS Attitude Thrusters | `02_Propulsion_Module` | `study` | CONFIRMED (8×22 N, LPSC) / ESTIMATED (Dims) | 0.221 | 47568 |
| 28 | `PM_13_Thrusters_22N_Heads` | PM 22 N Injector & Valve Bodies (8×) | `02_Propulsion_Module` | `engineering` | ESTIMATED | 0.189 | 2304 |
| 29 | `PM_14_Propellant_Piping` | PM Stainless Propellant Feed Manifold | `02_Propulsion_Module` | `engineering` | ESTIMATED | 1.114 | 28600 |
| 30 | `PM_15_SHAPE_Electronics` | SHAPE Payload — EODS Electronics Unit | `02_Propulsion_Module` | `general` | CONFIRMED (4.8 kg, ~25 W) / ESTIMATED (Dims) | 4.077 | 448 |
| 31 | `PM_16_SHAPE_Optics` | SHAPE Payload — EODS Optics Housing | `02_Propulsion_Module` | `study` | CONFIRMED (2.6° FOV) / ESTIMATED (Dims) | 3.159 | 516 |
| 32 | `PM_17_SHAPE_Lens` | SHAPE NIR Optical Entrance Window | `02_Propulsion_Module` | `engineering` | ESTIMATED | 0.018 | 428 |
| 33 | `PM_18_TTC_Antennas` | PM Twin-Tube S-Band TTC Antennas (×2) | `02_Propulsion_Module` | `study` | ESTIMATED | 5.72 | 1304 |
| 34 | `PM_19_Star_Sensor` | PM Corner Micro Star Sensor | `02_Propulsion_Module` | `study` | ESTIMATED | 2.13 | 1238 |
| 35 | `PM_20_Avionics_Rack` | PM OBC & AOCS Avionics Stack | `02_Propulsion_Module` | `study` | ESTIMATED | 13.011 | 872 |
| 36 | `PM_20b_LiIon_Battery` | PM Li-ion Battery Bank | `02_Propulsion_Module` | `study` | ESTIMATED | 9.869 | 428 |
| 37 | `PM_21_OSR_Radiator` | PM L-Shaped Silver OSR Thermal Radiator | `02_Propulsion_Module` | `general` | CONFIRMED (Visual im_clean_02) / ESTIMATED (Dims) | 6.486 | 32 |
| 38 | `PM_22a_Power_Harness_Red` | PM Red Power Bus Wiring Harness | `02_Propulsion_Module` | `engineering` | ESTIMATED | 0.297 | 6928 |
| 39 | `PM_22b_Data_Harness_Blue` | PM Blue Telemetry/Data Bus Harness | `02_Propulsion_Module` | `engineering` | ESTIMATED | 0.486 | 6560 |
| 40 | `PM_22c_Pyro_Harness_Orange` | PM Orange Separation/Pyro Harness | `02_Propulsion_Module` | `engineering` | ESTIMATED | 0.231 | 5228 |
| 41 | `IMAC_01_Lower_Cylinder` | IMAC Gold-MLI Structural Cylinder | `03_IMAC_Interstage` | `general` | ESTIMATED | 75.323 | 1008 |
| 42 | `IMAC_02_Upper_Cone` | IMAC Tapered Upper Adapter Cone | `03_IMAC_Interstage` | `general` | ESTIMATED | 27.178 | 1764 |
| 43 | `IMAC_03_Clampband` | IMAC Circumferential Clampband Seam | `03_IMAC_Interstage` | `engineering` | ESTIMATED | 2.571 | 1008 |
| 44 | `IMAC_04_Lower_Bolts_24x` | IMAC Base Hex Bolts & Washers (24×) | `03_IMAC_Interstage` | `engineering` | ESTIMATED | 0.119 | 4032 |
| 45 | `IMAC_05_Vikram_White_Sep_Ring` | Vikram White Separation Ring (12 Boolean Holes) | `03_IMAC_Interstage` | `general` | CONFIRMED (Visual lm_clean_01) / ESTIMATED (Dims) | 26.123 | 7948 |
| 46 | `IMAC_06_Sep_Bolts_24x` | Vikram Separation Ring Bolts (24×) | `03_IMAC_Interstage` | `engineering` | ESTIMATED | 0.059 | 3168 |
| 47 | `VIK_01_Bottom_Deck` | Vikram Bottom Structural Thrust Deck | `04_Vikram_Structure_MLI` | `study` | ESTIMATED (from 2000×2000 envelope) | 107.796 | 156 |
| 48 | `VIK_02_Top_Deck` | Vikram Top Radiator Deck (Ø804 mm Bore) | `04_Vikram_Structure_MLI` | `general` | CONFIRMED (Visual) / ESTIMATED (Dims) | 51.415 | 536 |
| 49 | `VIK_03_Longerons` | Vikram 4× Vertical Structural Longerons | `04_Vikram_Structure_MLI` | `study` | ESTIMATED | 8.034 | 1712 |
| 50 | `VIK_04_Rover_Bay` | Vikram Internal Hollow Rover Bay | `04_Vikram_Structure_MLI` | `study` | CONFIRMED (Holds 917×750×397 mm) / ESTIMATED (Wall t) | 58.323 | 60 |
| 51 | `VIK_MLI_Wall_PX` | Vikram +X Gold MLI Thermal Wall | `04_Vikram_Structure_MLI` | `general` | CONFIRMED | 38.368 | 12 |
| 52 | `VIK_MLI_Wall_PY` | Vikram +Y Gold MLI Thermal Wall | `04_Vikram_Structure_MLI` | `general` | CONFIRMED | 38.368 | 12 |
| 53 | `VIK_MLI_Wall_NX` | Vikram -X Gold MLI Thermal Wall | `04_Vikram_Structure_MLI` | `general` | CONFIRMED | 38.368 | 12 |
| 54 | `VIK_MLI_Cheek_NY_Left` | Vikram -Y Left Gold MLI Cheek | `04_Vikram_Structure_MLI` | `general` | CONFIRMED | 5.903 | 12 |
| 55 | `VIK_MLI_Cheek_NY_Right` | Vikram -Y Right Gold MLI Cheek | `04_Vikram_Structure_MLI` | `general` | CONFIRMED | 5.903 | 12 |
| 56 | `VIK_MLI_Bay_Header` | Vikram -Y Upper Rover Bay Header | `04_Vikram_Structure_MLI` | `study` | CONFIRMED | 14.194 | 12 |
| 57 | `VIK_MLI_Chamfers_4x` | Vikram 4× Diagonal Gold MLI Corner Panels | `04_Vikram_Structure_MLI` | `general` | CONFIRMED | 44.588 | 48 |
| 58 | `VIK_MLI_Central_Dome` | Vikram Central Gold-MLI Tank Dome & Arch | `04_Vikram_Structure_MLI` | `general` | CONFIRMED (Visual lm_clean_01) / ESTIMATED (Dims) | 163.441 | 17022 |
| 59 | `VIK_05_Tank_470L_MMH` | Vikram 470 L Titanium Fuel Tank (MMH, Central) | `05_Vikram_Propulsion` | `study` | CONFIRMED (470 L, LPSC) / ESTIMATED (Shape) | 469.981 | 9788 |
| 60 | `VIK_06_Tank_470L_MON3` | Vikram 470 L Titanium Oxidizer Tank (MON-3, Aft) | `05_Vikram_Propulsion` | `study` | CONFIRMED (470 L, LPSC) / ESTIMATED (Packaging) | 474.16 | 9788 |
| 61 | `VIK_07_COPV_Helium_2x` | Vikram Helium Pressurant Spheres (COPV ×2) | `05_Vikram_Propulsion` | `study` | ESTIMATED | 19.381 | 16132 |
| 62 | `VIK_08_Engine_800N_PX` | 800 N Throttleable Engine #1 (+X) | `05_Vikram_Propulsion` | `general` | CONFIRMED (800→360 N, LPSC) / ESTIMATED (Bell mm) | 1.159 | 12474 |
| 63 | `VIK_08_Engine_800N_PX_Head` | 800 N Throttleable Engine #1 (+X) — Chamber, Gimbal & 8 Bolts | `05_Vikram_Propulsion` | `engineering` | ESTIMATED | 1.318 | 3218 |
| 64 | `VIK_09_Engine_800N_NX` | 800 N Throttleable Engine #2 (-X) | `05_Vikram_Propulsion` | `general` | CONFIRMED (800→360 N, LPSC) / ESTIMATED (Bell mm) | 1.159 | 12474 |
| 65 | `VIK_09_Engine_800N_NX_Head` | 800 N Throttleable Engine #2 (-X) — Chamber, Gimbal & 8 Bolts | `05_Vikram_Propulsion` | `engineering` | ESTIMATED | 1.318 | 3218 |
| 66 | `VIK_10_Engine_800N_PY` | 800 N Throttleable Engine #3 (+Y) | `05_Vikram_Propulsion` | `general` | CONFIRMED (800→360 N, LPSC) / ESTIMATED (Bell mm) | 1.159 | 12474 |
| 67 | `VIK_10_Engine_800N_PY_Head` | 800 N Throttleable Engine #3 (+Y) — Chamber, Gimbal & 8 Bolts | `05_Vikram_Propulsion` | `engineering` | ESTIMATED | 1.318 | 3218 |
| 68 | `VIK_11_Engine_800N_NY` | 800 N Throttleable Engine #4 (-Y) | `05_Vikram_Propulsion` | `general` | CONFIRMED (800→360 N, LPSC) / ESTIMATED (Bell mm) | 1.159 | 12474 |
| 69 | `VIK_11_Engine_800N_NY_Head` | 800 N Throttleable Engine #4 (-Y) — Chamber, Gimbal & 8 Bolts | `05_Vikram_Propulsion` | `engineering` | ESTIMATED | 1.318 | 3218 |
| 70 | `VIK_12_Thrusters_58N_8x` | Vikram 8× 58 N Attitude Thrusters | `05_Vikram_Propulsion` | `study` | CONFIRMED (8×58 N, LPSC) / ESTIMATED (Dims) | 0.36 | 54224 |
| 71 | `VIK_13_Thrusters_58N_Heads` | Vikram 58 N Valve Heads (8×) | `05_Vikram_Propulsion` | `engineering` | ESTIMATED | 0.308 | 2720 |
| 72 | `VIK_14_Feed_Manifold` | Vikram SS-316L Feed Manifold & Pipes | `05_Vikram_Propulsion` | `engineering` | ESTIMATED | 2.685 | 22096 |
| 73 | `VIK_15_TFCV_Block` | TFCV Flow Control Valve Block | `05_Vikram_Propulsion` | `engineering` | CONFIRMED (Component) / ESTIMATED (Dims) | 2.53 | 1036 |
| 74 | `VIK_SP_PX` | Vikram +Pitch (+X) Solar Panel Wing | `06_Vikram_Power_Avionics` | `general` | CONFIRMED (738 W total, 3 wings) / ESTIMATED (Cutout mm) | 41.14 | 32 |
| 75 | `VIK_SP_NX` | Vikram -Pitch (-X) Solar Panel Wing | `06_Vikram_Power_Avionics` | `general` | CONFIRMED (3 wings) / ESTIMATED (Dims) | 39.67 | 12 |
| 76 | `VIK_SP_PY_Stepped` | Vikram +Yaw (+Y) Stepped/Notched Solar Wing | `06_Vikram_Power_Avionics` | `general` | CONFIRMED (Cutout pattern im_clean_02.jpg) / ESTIMATED (mm) | 32.32 | 56 |
| 77 | `VIK_SP_Standoffs` | Solar Wing Aluminum Standoff Struts | `06_Vikram_Power_Avionics` | `engineering` | ESTIMATED | 0.52 | 2352 |
| 78 | `VIK_16_Avionics_OBC` | Vikram Avionics (OBC, LIRAP, TECE, RF) | `06_Vikram_Power_Avionics` | `study` | CONFIRMED (Systems) / ESTIMATED (Packaging) | 25.671 | 1160 |
| 79 | `VIK_17_LiIon_Batteries` | Vikram Li-ion Battery Modules (×2) | `06_Vikram_Power_Avionics` | `study` | CONFIRMED (Type) / ESTIMATED (Packaging) | 20.738 | 816 |
| 80 | `VIK_18_Reaction_Wheels` | Vikram 4× Pyramidal Reaction Wheels | `06_Vikram_Power_Avionics` | `study` | CONFIRMED (CAD label) / ESTIMATED (Dims) | 10.553 | 2000 |
| 81 | `VIK_19_RW_Stators` | Reaction Wheel Copper Stators (4×) | `06_Vikram_Power_Avionics` | `engineering` | ESTIMATED | 1.481 | 4032 |
| 82 | `VIK_20a_Harness_Power_Red` | Vikram Red Power Bus Harness | `06_Vikram_Power_Avionics` | `engineering` | ESTIMATED | 0.29 | 6560 |
| 83 | `VIK_20b_Harness_Data_Blue` | Vikram Blue Data/MIL-STD Bus Harness | `06_Vikram_Power_Avionics` | `engineering` | ESTIMATED | 0.29 | 6560 |
| 84 | `VIK_20c_Harness_Sensor_Yellow` | Vikram Yellow Sensor/RF Coax Harness | `06_Vikram_Power_Avionics` | `engineering` | ESTIMATED | 0.191 | 3066 |
| 85 | `LEG_FL_01_Upper_Strut` | Landing Leg FL — Primary Strut & Boot | `07_Vikram_Landing_Gear` | `general` | CONFIRMED (4 legs) / ESTIMATED (Dims) | 5.594 | 516 |
| 86 | `LEG_FL_02_Damper_Hydraulic` | Landing Leg FL — Damper Collar & Absorber Housing | `07_Vikram_Landing_Gear` | `study` | ESTIMATED | 1.6 | 1508 |
| 87 | `LEG_FL_02b_Chrome_Piston` | Landing Leg FL — Telescoping Piston Shaft | `07_Vikram_Landing_Gear` | `study` | ESTIMATED | 0.636 | 756 |
| 88 | `LEG_FL_03_Coil_Spring` | Landing Leg FL — Honeycomb Cartridge & Retainer Rings | `07_Vikram_Landing_Gear` | `engineering` | CONFIRMED (Honeycomb Type, URSC) / ESTIMATED (External Sleeve Dims) | 0.56 | 2000 |
| 89 | `LEG_FL_04_VBraces` | Landing Leg FL — White V-Brace Struts | `07_Vikram_Landing_Gear` | `general` | CONFIRMED (Visual) / ESTIMATED (Dims) | 3.497 | 1392 |
| 90 | `LEG_FL_05_Clevis_Fasteners` | Landing Leg FL — Clevis Pins & Hex Bolts | `07_Vikram_Landing_Gear` | `engineering` | ESTIMATED (Engineering Detail) | 0.433 | 32328 |
| 91 | `FP_FL_01_Drum` | Footpad FL — Crushable Honeycomb Drum | `07_Vikram_Landing_Gear` | `general` | CONFIRMED (Visual) / ESTIMATED (Ø330×140 mm) | 11.933 | 752 |
| 92 | `FP_FL_02_Spider_Cap` | Footpad FL — Machined Top Cap & Ball-Joint Swivel | `07_Vikram_Landing_Gear` | `study` | CONFIRMED (Visual) / ESTIMATED (Dims) | 1.268 | 7072 |
| 93 | `LEG_FR_01_Upper_Strut` | Landing Leg FR — Primary Strut & Boot | `07_Vikram_Landing_Gear` | `general` | CONFIRMED (4 legs) / ESTIMATED (Dims) | 5.594 | 516 |
| 94 | `LEG_FR_02_Damper_Hydraulic` | Landing Leg FR — Damper Collar & Absorber Housing | `07_Vikram_Landing_Gear` | `study` | ESTIMATED | 1.6 | 1508 |
| 95 | `LEG_FR_02b_Chrome_Piston` | Landing Leg FR — Telescoping Piston Shaft | `07_Vikram_Landing_Gear` | `study` | ESTIMATED | 0.636 | 756 |
| 96 | `LEG_FR_03_Coil_Spring` | Landing Leg FR — Honeycomb Cartridge & Retainer Rings | `07_Vikram_Landing_Gear` | `engineering` | CONFIRMED (Honeycomb Type, URSC) / ESTIMATED (External Sleeve Dims) | 0.56 | 2000 |
| 97 | `LEG_FR_04_VBraces` | Landing Leg FR — White V-Brace Struts | `07_Vikram_Landing_Gear` | `general` | CONFIRMED (Visual) / ESTIMATED (Dims) | 3.344 | 1392 |
| 98 | `LEG_FR_05_Clevis_Fasteners` | Landing Leg FR — Clevis Pins & Hex Bolts | `07_Vikram_Landing_Gear` | `engineering` | ESTIMATED (Engineering Detail) | 0.433 | 32328 |
| 99 | `FP_FR_01_Drum` | Footpad FR — Crushable Honeycomb Drum | `07_Vikram_Landing_Gear` | `general` | CONFIRMED (Visual) / ESTIMATED (Ø330×140 mm) | 11.933 | 752 |
| 100 | `FP_FR_02_Spider_Cap` | Footpad FR — Machined Top Cap & Ball-Joint Swivel | `07_Vikram_Landing_Gear` | `study` | CONFIRMED (Visual) / ESTIMATED (Dims) | 1.268 | 7072 |
| 101 | `LEG_RL_01_Upper_Strut` | Landing Leg RL — Primary Strut & Boot | `07_Vikram_Landing_Gear` | `general` | CONFIRMED (4 legs) / ESTIMATED (Dims) | 5.594 | 516 |
| 102 | `LEG_RL_02_Damper_Hydraulic` | Landing Leg RL — Damper Collar & Absorber Housing | `07_Vikram_Landing_Gear` | `study` | ESTIMATED | 1.6 | 1508 |
| 103 | `LEG_RL_02b_Chrome_Piston` | Landing Leg RL — Telescoping Piston Shaft | `07_Vikram_Landing_Gear` | `study` | ESTIMATED | 0.636 | 756 |
| 104 | `LEG_RL_03_Coil_Spring` | Landing Leg RL — Honeycomb Cartridge & Retainer Rings | `07_Vikram_Landing_Gear` | `engineering` | CONFIRMED (Honeycomb Type, URSC) / ESTIMATED (External Sleeve Dims) | 0.56 | 2000 |
| 105 | `LEG_RL_04_VBraces` | Landing Leg RL — White V-Brace Struts | `07_Vikram_Landing_Gear` | `general` | CONFIRMED (Visual) / ESTIMATED (Dims) | 3.344 | 1392 |
| 106 | `LEG_RL_05_Clevis_Fasteners` | Landing Leg RL — Clevis Pins & Hex Bolts | `07_Vikram_Landing_Gear` | `engineering` | ESTIMATED (Engineering Detail) | 0.433 | 32328 |
| 107 | `FP_RL_01_Drum` | Footpad RL — Crushable Honeycomb Drum | `07_Vikram_Landing_Gear` | `general` | CONFIRMED (Visual) / ESTIMATED (Ø330×140 mm) | 11.933 | 752 |
| 108 | `FP_RL_02_Spider_Cap` | Footpad RL — Machined Top Cap & Ball-Joint Swivel | `07_Vikram_Landing_Gear` | `study` | CONFIRMED (Visual) / ESTIMATED (Dims) | 1.268 | 7072 |
| 109 | `LEG_RR_01_Upper_Strut` | Landing Leg RR — Primary Strut & Boot | `07_Vikram_Landing_Gear` | `general` | CONFIRMED (4 legs) / ESTIMATED (Dims) | 5.594 | 518 |
| 110 | `LEG_RR_02_Damper_Hydraulic` | Landing Leg RR — Damper Collar & Absorber Housing | `07_Vikram_Landing_Gear` | `study` | ESTIMATED | 1.6 | 1508 |
| 111 | `LEG_RR_02b_Chrome_Piston` | Landing Leg RR — Telescoping Piston Shaft | `07_Vikram_Landing_Gear` | `study` | ESTIMATED | 0.636 | 756 |
| 112 | `LEG_RR_03_Coil_Spring` | Landing Leg RR — Honeycomb Cartridge & Retainer Rings | `07_Vikram_Landing_Gear` | `engineering` | CONFIRMED (Honeycomb Type, URSC) / ESTIMATED (External Sleeve Dims) | 0.56 | 2000 |
| 113 | `LEG_RR_04_VBraces` | Landing Leg RR — White V-Brace Struts | `07_Vikram_Landing_Gear` | `general` | CONFIRMED (Visual) / ESTIMATED (Dims) | 3.497 | 1392 |
| 114 | `LEG_RR_05_Clevis_Fasteners` | Landing Leg RR — Clevis Pins & Hex Bolts | `07_Vikram_Landing_Gear` | `engineering` | ESTIMATED (Engineering Detail) | 0.433 | 32328 |
| 115 | `FP_RR_01_Drum` | Footpad RR — Crushable Honeycomb Drum | `07_Vikram_Landing_Gear` | `general` | CONFIRMED (Visual) / ESTIMATED (Ø330×140 mm) | 11.933 | 752 |
| 116 | `FP_RR_02_Spider_Cap` | Footpad RR — Machined Top Cap & Ball-Joint Swivel | `07_Vikram_Landing_Gear` | `study` | CONFIRMED (Visual) / ESTIMATED (Dims) | 1.268 | 7072 |
| 117 | `SENS_01_Tripod_Mast` | Top Tripod Mast & Elevated RF Platform | `08_Vikram_Sensors_Payloads` | `general` | CONFIRMED (Visual) / ESTIMATED (Dims) | 2.24 | 880 |
| 118 | `SENS_02_Omni_Antennas_3x` | 3× White Cylindrical S-Band/TTC Radomes | `08_Vikram_Sensors_Payloads` | `study` | CONFIRMED (Visual lm_clean_01) / ESTIMATED (Dims) | 0.95 | 1284 |
| 119 | `SENS_03_MGA_Dishes_3x` | X/S-Band Medium-Gain Dish Antennas (×3) | `08_Vikram_Sensors_Payloads` | `study` | CONFIRMED (Visual) / ESTIMATED (Dims) | 1.324 | 24834 |
| 120 | `SENS_04_LDV` | Laser Doppler Velocimeter (LDV) | `08_Vikram_Sensors_Payloads` | `study` | CONFIRMED (New Ch-3 sensor, ISRO) / ESTIMATED (Dims) | 4.316 | 1732 |
| 121 | `SENS_05_LASA` | Laser Altimeter (LASA) | `08_Vikram_Sensors_Payloads` | `study` | CONFIRMED (ISRO) / ESTIMATED (Dims) | 6.435 | 284 |
| 122 | `SENS_06_KaRA` | Ka-Band Radar Altimeter (KaRA) | `08_Vikram_Sensors_Payloads` | `study` | CONFIRMED (ISRO) / ESTIMATED (Dims) | 5.543 | 1342 |
| 123 | `SENS_07_LHDAC_Cameras` | LHDAC Hazard Avoidance & LI Cameras | `08_Vikram_Sensors_Payloads` | `study` | CONFIRMED (ISRO) / ESTIMATED (Dims) | 4.641 | 1036 |
| 124 | `SENS_08_LHVC_Star_Sensors` | LHVC Mast, LPDC & Dual Star Sensors | `08_Vikram_Sensors_Payloads` | `study` | CONFIRMED (ISRO) / ESTIMATED (Dims) | 9.759 | 3476 |
| 125 | `PAY_01_RAMBHA_LP` | RAMBHA-LP Langmuir Probe & 1 m Boom | `08_Vikram_Sensors_Payloads` | `general` | CONFIRMED (Ø50 mm, 1 m boom, SPL/ISRO) | 1.135 | 8150 |
| 126 | `PAY_02_ChaSTE` | ChaSTE Thermal Conductivity Probe | `08_Vikram_Sensors_Payloads` | `general` | CONFIRMED (10 RTDs, ~10 cm depth, ISRO) | 6.226 | 2256 |
| 127 | `PAY_03_ILSA` | ILSA Lunar MEMS Seismometer | `08_Vikram_Sensors_Payloads` | `general` | CONFIRMED (3-axis MEMS, LEOS/ISRO) / ESTIMATED (Dims) | 7.06 | 1020 |
| 128 | `PAY_04_NASA_LRA` | NASA Laser Retroreflector Array (LRA Base Dome) | `08_Vikram_Sensors_Payloads` | `study` | CONFIRMED (51.1×16.5 mm, top deck, NASA GSFC) / ESTIMATED (Corner XY) | 0.022 | 3958 |
| 129 | `PAY_04b_LRA_Prisms_8x` | NASA LRA — 8× Quartz Corner-Cube Prisms | `08_Vikram_Sensors_Payloads` | `study` | CONFIRMED (8 × Ø12.7 mm quartz prisms, NASA GSFC) | 0.004 | 896 |
| 130 | `RAMP_01_Seg1_Inner` | Rover Ramp Segment 1 (Cutout Bridge Deck) | `09_Ramp_Pragyan_Rover` | `general` | CONFIRMED (Visual rover_views.jpg) / ESTIMATED (mm) | 16.834 | 100 |
| 131 | `RAMP_02_Seg2_Outer_Door` | Rover Ramp Segment 2 (Outer India/ISRO Door) | `09_Ramp_Pragyan_Rover` | `general` | CONFIRMED (Visual lm_clean_01.jpg) / ESTIMATED (mm) | 25.438 | 80 |
| 132 | `PRAG_01_Chassis_Payloads` | Pragyan Rover Chassis, NavCams, APXS & LIBS | `09_Ramp_Pragyan_Rover` | `general` | CONFIRMED (917×750×397 mm, 26 kg, ISRO) | 90.393 | 566 |
| 133 | `PRAG_02_Solar_Panel_50W` | Pragyan 50 W Deployable Solar Panel | `09_Ramp_Pragyan_Rover` | `general` | CONFIRMED (50 W, ISRO) | 5.18 | 140 |
| 134 | `PRAG_03_Rocker_Bogie` | Pragyan Rocker-Bogie Suspension Linkage | `09_Ramp_Pragyan_Rover` | `study` | CONFIRMED (Type, ISRO) / ESTIMATED (Dims) | 0.966 | 33452 |
| 135 | `PRAG_04_Wheels_6x` | Pragyan 6× Spoked Gold Titanium Wheels | `09_Ramp_Pragyan_Rover` | `general` | CONFIRMED (6 wheels, ISRO) / ESTIMATED (Ø180 mm) | 3.542 | 12504 |

---

## 7. Sources & Attribution

- **S1:** [ISRO Official Chandrayaan-3 Mission Page & Brochure](https://www.isro.gov.in/Chandrayaan3.html)
- **S2:** [ISRO LPSC Propulsion Systems & Chandrayaan-3 Specs](https://www.lpsc.gov.in/)
- **S3:** [ISRO URSC / SHAPE Payload Documentation](https://www.ursc.gov.in/)
- **S4:** [ISRO SPL (RAMBHA-LP / ChaSTE) & LEOS (ILSA / LIBS / NavCam)](https://www.isro.gov.in/)
- **S5:** [ESA eoPortal — Chandrayaan-3 Technical Profile](https://www.eoportal.org/satellite-missions/chandrayaan-3)
- **S6:** [NASA GSFC — Lunar Laser Retroreflector Array (LRA) on Vikram](https://lunar.gsfc.nasa.gov/)
- **S7:** [Wikimedia Commons — GODL-India ISRO Chandrayaan-3 Photography & Diagrams](https://commons.wikimedia.org/wiki/Category:Chandrayaan-3)

See also [research/STAGE1_SPEC_LEDGER.md](../research/STAGE1_SPEC_LEDGER.md) and [ATTRIBUTION.md](../ATTRIBUTION.md).
