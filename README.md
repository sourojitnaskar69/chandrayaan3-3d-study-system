# Chandrayaan-3 Interactive 3D Study System (Vikram, Pragyan & Propulsion Module)

A free, open-source, trilingual (**English, हिन्दी, বাংলা**) interactive 3D engineering study system for students and educators exploring **ISRO's Chandrayaan-3** integrated spacecraft stack — built from **135 separated FreeCAD 26.3 B-Rep solids** and a responsive **Three.js + Vite** web application.

## Live Cloud Links & Downloads

| Resource | Cloud Link |
|---|---|
| **Live 3D Cloud App (Phones, Tablets & PCs)** | **https://sourojitnaskar69.github.io/chandrayaan3-3d-study-system/** |
| **All CAD Downloads (135 STLs ZIP + FCStd + STEP + GLB)** | [GitHub Release v1.1.0](https://github.com/sourojitnaskar69/chandrayaan3-3d-study-system/releases/tag/v1.1.0) |
| **Complete Information Guide (Encyclopedia + Pics)** | [data/COMPLETE_INFORMATION_GUIDE.md](data/COMPLETE_INFORMATION_GUIDE.md) |
| **Photo, Official Diagram & 3D Render Gallery (All Pics)** | [docs/GALLERY.md](docs/GALLERY.md) |
| **Master Database (JSON — All Specs, Pics & 135 Parts)** | [data/chandrayaan3_complete_database.json](data/chandrayaan3_complete_database.json) · [Live JSON](https://sourojitnaskar69.github.io/chandrayaan3-3d-study-system/data/chandrayaan3_complete_database.json) |
| **135-Part Catalog Spreadsheet (CSV / Excel)** | [data/chandrayaan3_parts_catalog.csv](data/chandrayaan3_parts_catalog.csv) · [Live CSV](https://sourojitnaskar69.github.io/chandrayaan3-3d-study-system/data/chandrayaan3_parts_catalog.csv) |
| **Verified Research & Honesty Ledger** | [research/STAGE1_SPEC_LEDGER.md](research/STAGE1_SPEC_LEDGER.md) |
| **Direct STEP CAD File (`7.07 MB`)** | [Chandrayaan3_Final.step](https://sourojitnaskar69.github.io/chandrayaan3-3d-study-system/cad/step/Chandrayaan3_Final.step) |
| **Direct Web PBR GLB (`6.06 MB`, meshopt)** | [chandrayaan3_final_pbr.glb](https://sourojitnaskar69.github.io/chandrayaan3-3d-study-system/models/chandrayaan3_final_pbr.glb) |

| Real ISRO Clean-Room Photo | Official Landing Surface Photo | 3D PBR Exploded View (Stage 4 Preview) |
|---|---|---|
| ![ISRO Clean-Room](research/photos/im_clean_02.jpg) | ![Vikram on Moon](research/photos/vikram_moon_0735.jpg) | ![Exploded Engineering View](docs/comparisons/s4_exploded_eng.png) |

> **Browse ALL 18 real ISRO photos, 7 official engineering diagrams, and 3D comparison renders in [docs/GALLERY.md](docs/GALLERY.md).**

> **Honesty & Accuracy Policy:** Every part and specification is explicitly tagged **`CONFIRMED`** (published by ISRO / LPSC / URSC / SPL / LEOS / NASA) or **`ESTIMATED`** (photogrammetry from official photos or CAD engineering modeling). Internal tank shapes, fastener counts, spring coil pitches, and exact harness routing are proprietary to ISRO and are never presented as exact flight blueprints.

---

## Features

- **3 Complexity Modes** (controls visible parts, radial separation, and explanation depth):
  - **General (49 parts):** Clean outer spacecraft silhouette and Simple Mode explanations (Classes 6–12).
  - **Study (99 parts):** Adds internal titanium propellant tanks (`2×780 L` PM + `2×470 L` Vikram), top-deck NASA LRA + 8 quartz corner-cube prisms, closed footpad caps & ball-joint swivels, avionics, batteries, sensors, damper barrels, chrome pistons, and rocker-bogie.
  - **Engineering (135 parts):** Adds all hex bolt rings, washers, lock nuts, honeycomb cartridge cutaway collars, clevis yokes/pins, valves, tank saddles, hinges, and **all multi-color orthogonal 90° electronics wiring looms** (`Red`=power, `Blue`=data, `Orange`=pyro, `Yellow`=sensors).
- **4 Visual Style Modes** nested beneath Complexity:
  - **Drawing:** Cyan-on-navy blueprint shading with crisp edges and an interactive **2-point `mm` caliper measurement tool**.
  - **3D / STL:** Monochrome CAD/slicer shading with sharp crease lines.
  - **Colored CAD:** Clean solid subsystem colors for classroom teaching.
  - **Real Explainer:** Full photorealistic PBR materials (`gold_mli` crinkled Kapton normal map, deep purple-indigo GaAs solar cells, charcoal-indigo PM solar wing, silver OSR mirror radiator tile grid, Tricolor `ISRO/INDIA` ramp checkerboards, copper honeycomb footpads, brushed titanium tanks, gleaming chrome damper pistons) illuminated by procedural `RoomEnvironment` PMREM reflections.
- **`Take apart` Slider (0–100%) + `Reassemble all`:** Radially separates every individual part outward from the spacecraft center while keeping **camera zoom and part scales strictly fixed**.
- **Pull Parts Off & Snap Back**, **Cutaway**, **Search**, **Per-Part Visibility**, **Tap / `i` Inspector** (`CONFIRMED` / `ESTIMATED` badges, Simple vs Engineering text, bounding box `mm`, volume `L`, triangles).
- **4 Mission Animations:** Launch Stack · LVA Drop & PM–Vikram Separation · Powered Descent & Touchdown · 2-Stage Ramp Unfold + Pragyan Rollout (lifting its 50 W solar panel) + ILSA + ChaSTE + RAMBHA-LP.
- **Moon Landing Simulator:** `g = 1.62 m/s²`, real LPSC `360–800 N` per-engine throttle band (auto-switches between **2-engine hover** and **4-engine braking**!), fuel burn, tilt RCS, lunar pad, live 2D trajectory canvas synced to the 3D Vikram lander, touch + keyboard controls, and explicit **Simplified Physics Notice**.
- **Trilingual (`EN / हिन्दी / বাংলা`) UI, Inspector, Quiz & AI Tutor:** Live LLM tutor connects to your own **serverless proxy** (`GEMINI_API_KEY` stored only in server env vars — **zero API keys in this repo or frontend!**). Includes an offline verified FAQ fallback when no proxy URL is configured.

---

## Project Layout

```text
Vikram_Pragyan_3D_Study_System/
├── data/
│   ├── chandrayaan3_complete_database.json  # Master database (mission, specs, pics, all 134 parts, EN/HI/BN)
│   ├── chandrayaan3_parts_catalog.csv       # Excel/Sheets spreadsheet of all 134 separated parts
│   └── COMPLETE_INFORMATION_GUIDE.md        # Full encyclopedia with embedded photos & diagrams
├── docs/
│   ├── GALLERY.md                           # All 18 ISRO photos, 7 diagrams & 3D comparison renders
│   └── comparisons/                         # Stage 1–4 photogrammetry & PBR verification images
├── research/
│   ├── photos/                              # 18 archived GODL-India / ISRO spacecraft photographs
│   ├── diagrams/                            # 7 official multi-view & payload diagrams
│   ├── photo_catalog.json                   # Source URLs, licenses & dimensions
│   └── STAGE1_SPEC_LEDGER.md                # Confirmed vs Estimated engineering ledger
├── cad/
│   ├── freecad/Chandrayaan3_Final.FCStd     # Native FreeCAD 26.3 parametric assembly (134 valid solids)
│   ├── freecad/apply_colors.FCMacro         # GUI color macro for FreeCAD
│   ├── step/Chandrayaan3_Final.step         # Archival ISO 10303 STEP exchange file (7.07 MB)
│   ├── textures/                            # Generated PBR albedo + normal map PNGs
│   └── scripts/                             # FreeCAD builder, texture generator & compact web GLB exporter
├── web/
│   ├── index.html                           # Responsive mobile/tablet/desktop UI shell
│   ├── src/                                 # Three.js engine, Moon simulator, i18n, knowledge base
│   └── public/
│       ├── models/chandrayaan3_final_pbr.glb # Lossless meshopt web GLB (6.06 MB, 345k tris)
│       ├── cad/step/Chandrayaan3_Final.step  # Direct download copy
│       └── data/                            # parts_manifest.json, complete_database.json, parts_catalog.csv
├── proxy/
│   ├── cloudflare-worker.js                 # Zero-key Cloudflare Worker proxy (GEMINI_API_KEY secret)
│   └── api/tutor.js                         # Vercel serverless alternative
└── .github/workflows/deploy.yml             # Automatic GitHub Pages deployment
```

---

## Run Locally

```bash
cd web
npm install
npm run dev      # Opens http://localhost:5173
npm run build    # Builds static bundle into web/dist
npm run preview  # Serves web/dist at http://localhost:4173
```

---

## Optional: Enable Live AI Tutor (Zero Exposed API Keys)

Never put a Gemini API key in `web/`. Instead deploy one of the included serverless proxies:

### Cloudflare Worker
```bash
npx wrangler secret put GEMINI_API_KEY
npx wrangler deploy proxy/cloudflare-worker.js --name ch3-tutor-proxy
```
Then open the app's **AI Tutor & Quiz → Serverless Proxy Settings** and paste your `https://ch3-tutor-proxy.<subdomain>.workers.dev` URL.

### Vercel Serverless Function
Deploy `proxy/api/tutor.js` with `GEMINI_API_KEY` set in **Project Settings → Environment Variables**.

---

## Known Limitations & Honest Engineering Caveats

- **Proprietary flight internals (`ESTIMATED`):** Exact tank dome profiles, baffle/PMD layouts, bolt counts/torques, spring wire diameters/stiffness, exact cable-tray paths, and internal avionics PCB layouts are not publicly released by ISRO and are modeled from engineering principles and reference photos.
- **Headless STEP export colors:** FreeCAD headless OCCT export writes clean solid B-Rep geometry (`142,952` entities) without embedded per-face color styling; run `cad/freecad/apply_colors.FCMacro` inside FreeCAD GUI to apply full subsystem colors.
- **Stage 4 `s4_*.png` gallery snapshots:** The 8 `docs/comparisons/s4_*.png` PBR renders were captured from a 131-part Stage 4 verification build (with `PM_31_Junction_Blocks`); the live cloud app and `v1.0.0` CAD/STL release use the 134-part build which also separates the 4 chrome damper pistons (`LEG_*_02b_Chrome_Piston`).
- **Moon Landing Simulator:** Uses simplified 2D planar dynamics, uniform gravity (`1.62 m/s²`), constant estimated `Isp = 315 s`, rigid terrain, and no lunar regolith dust-ejecta modeling.

---

## License & Attribution

- **Source code:** MIT License (see `LICENSE`)
- **Educational content, specs ledger & documentation:** CC-BY-4.0
- **Reference imagery & public facts:** Attributed to **ISRO / LPSC / URSC / SPL / LEOS / SAC / NASA** under GODL-India / public domain / Wikimedia Commons licenses (see `ATTRIBUTION.md`). This is an independent educational project and is **not officially endorsed by ISRO**.
