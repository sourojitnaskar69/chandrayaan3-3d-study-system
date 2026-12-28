import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import './styles.css';
import { UI_STRINGS } from './i18n.js';
import { getPartKnowledge, offlineTutorReply, QUIZ_BANK } from './data/knowledge.js';
import { MoonLandingSim } from './sim.js';

const DEFAULT_WORKER_ORIGIN = 'https://ch3-tutor-proxy.sourojit-ch3.workers.dev';
const SESSION_KEY = 'ch3_auth_token_v1';
const SESSION_EXP_KEY = 'ch3_auth_exp_v1';

// ── State ─────────────────────────────────────────────────────────────────────
const state = {
  lang: 'en',
  tab: 'explore',          // explore | animate | sim | tutor
  complexity: 'study',     // general | study | engineering
  viewStyle: 'real',       // drawing | stl | cad | real
  cutaway: false,
  pullMode: false,
  measureMode: false,
  explode: 0,              // 0..1
  selectedId: null,
  hiddenIds: new Set(),
  pulledOffsets: new Map(), // id -> THREE.Vector3
  collapsedGroups: new Set(),
  searchQuery: '',
  animClip: 'launch',      // launch | separate | descent | deploy
  animPlaying: true,
  animTime: 0,
  quizIdx: 0,
  quizScore: 0,
  quizAnswered: false,
  proxyUrl: localStorage.getItem('ch3_proxy_url') || `${DEFAULT_WORKER_ORIGIN}/api/tutor`,
  authToken: sessionStorage.getItem(SESSION_KEY) || '',
};

const COMP_RANK = { general: 1, study: 2, engineering: 3 };
const COMP_EXPLODE_SCALE = { general: 0.72, study: 1.0, engineering: 1.32 };
const GROUND_Y = 2.07; // Confirmed CAD ground plane Y in meters (Y-up)

// Exact Y-up hinge/pivot constants (verified to 0.000 mm from Chandrayaan3_Final.FCStd bboxes)
const RAMP_L1 = 0.900;                                         // RAMP_01_Seg1_Inner length (m)
const RAMP_L2 = 1.100;                                         // RAMP_02_Seg2_Outer_Door length (m)
const RAMP_H1 = new THREE.Vector3(0, 2.940, 0.840);            // Bay lip pin (hinge 1)
const RAMP_SLOPE_RAD = Math.asin((RAMP_H1.y - (GROUND_Y + 0.018 * 0.905)) / (RAMP_L1 + RAMP_L2)); // Exact 25.268° -> bottom outer tip kisses Y=2.070 with 0.00 mm penetration!

let manifest = null;
const partById = new Map();
const meshById = new Map();       // id -> THREE.Mesh
const origMats = new Map();       // id -> shared THREE.MeshStandardMaterial (Real Explainer PBR)
const cadMats = new Map();        // id -> shared THREE.MeshStandardMaterial (Colored CAD)
const sharedOrigCache = new Map();
const sharedCadCache = new Map();
let activeHighlightMat = null;    // Single reusable clone disposed when selection changes
const stlMat = new THREE.MeshStandardMaterial({ color: 0xc2cbd6, metalness: 0.12, roughness: 0.62, side: THREE.FrontSide });
const drawMat = new THREE.MeshBasicMaterial({ color: 0x0b3a66, transparent: true, opacity: 0.45, side: THREE.DoubleSide, depthWrite: false });
const edgeLineById = new Map();   // id -> THREE.LineSegments
const stlEdgeMat = new THREE.LineBasicMaterial({ color: 0x1e293b, transparent: true, opacity: 0.55 });
const drawEdgeMat = new THREE.LineBasicMaterial({ color: 0x67e8f9, transparent: true, opacity: 0.88 });
const basePos = new Map();        // id -> THREE.Vector3 (GLB local pos)
const baseScale = new Map();      // id -> THREE.Vector3 (MUST preserve quantized node scale!)
const animPos = new Map();        // id -> THREE.Vector3 (offset from animation)
const animRot = new Map();        // id -> THREE.Quaternion (GLB base orientation)

// ── DOM Helper ────────────────────────────────────────────────────────────────
const $ = (id) => document.getElementById(id);

// ── Three.js Scene Setup ──────────────────────────────────────────────────────
const canvas = $('canvas3d');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'default' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.autoUpdate = false; // Static shadow caching: update ONLY when geometry moves!
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

let dirtyFrames = 8;
let shadowDirty = true;
function requestRender(frames = 4, updateShadows = false) {
  if (frames > dirtyFrames) dirtyFrames = frames;
  if (updateShadows) shadowDirty = true;
}

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0b1322);

// Procedural PMREM studio environment so Kapton gold foil, chrome pistons, Ti tanks & OSR genuinely gleam!
const pmrem = new THREE.PMREMGenerator(renderer);
const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environment = envTex;
scene.environmentIntensity = 1.15;

const camera = new THREE.PerspectiveCamera(40, 1, 0.05, 120);
camera.position.set(4.8, 3.6, 5.4);

const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
controls.minDistance = 0.45;
controls.maxDistance = 24;
controls.target.set(0, 2.25, 0);
controls.addEventListener('change', () => requestRender(6, false));
controls.update();

// Lighting rig (balanced cleanroom / orbital solar key + cool fill + warm rim)
const hemiLight = new THREE.HemisphereLight(0xf0f6ff, 0x3b4454, 1.05);
scene.add(hemiLight);

const keyLight = new THREE.DirectionalLight(0xfff8e7, 2.55);
keyLight.position.set(5.5, 9.2, 6.8);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 26;
const sd = 4.4;
keyLight.shadow.camera.left = -sd; keyLight.shadow.camera.right = sd;
keyLight.shadow.camera.top = sd; keyLight.shadow.camera.bottom = -sd;
keyLight.shadow.bias = -0.0004;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xb8d4ff, 1.15);
fillLight.position.set(-6.0, 3.2, -4.5);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffefc2, 0.85);
rimLight.position.set(0.5, 5.2, -7.2);
scene.add(rimLight);

// Subtle starfield (visible in orbital / descent / real modes)
const starGeo = new THREE.BufferGeometry();
const starPts = new Float32Array(1200 * 3);
for (let i = 0; i < 1200; i++) {
  const r = 35 + Math.random() * 25;
  const th = Math.random() * Math.PI * 2;
  const ph = Math.acos(2 * Math.random() - 1);
  starPts[i * 3] = r * Math.sin(ph) * Math.cos(th);
  starPts[i * 3 + 1] = r * Math.cos(ph);
  starPts[i * 3 + 2] = r * Math.sin(ph) * Math.sin(th);
}
starGeo.setAttribute('position', new THREE.BufferAttribute(starPts, 3));
const starField = new THREE.Points(starGeo, new THREE.PointsMaterial({ color: 0xe2e8f0, size: 0.14, transparent: true, opacity: 0.7 }));
scene.add(starField);

// Studio floor grid (cleanroom reference under LVA)
const gridHelper = new THREE.GridHelper(10, 20, 0x334155, 0x1e293b);
gridHelper.position.y = 0;
scene.add(gridHelper);

// Lunar South Pole Regolith Ground Plane (shown in Descent, Deploy & Simulator modes!)
const lunarGround = createLunarGround();
lunarGround.visible = false;
scene.add(lunarGround);

// Engine Plume Cones (4 × 800 N Vikram plumes for Descent & Simulator!)
const plumeGroup = createEnginePlumes();
plumeGroup.visible = false;
scene.add(plumeGroup);

// Subtle lunar touchdown dust ring for powered descent animation
const dustRing = new THREE.Mesh(
  new THREE.RingGeometry(0.9, 1.8, 48),
  new THREE.MeshBasicMaterial({ color: 0xcbd5e1, transparent: true, opacity: 0.0, side: THREE.DoubleSide, depthWrite: false })
);
dustRing.rotation.x = -Math.PI / 2;
dustRing.position.y = GROUND_Y + 0.025;
dustRing.visible = false;
scene.add(dustRing);

// Root container for all 134 CAD parts
const rootGroup = new THREE.Group();
scene.add(rootGroup);

// Animation pivot helpers (only used when animation='deploy' or 'descent' or 'sim')
const deployRig = {
  built: false,
  vikramOffsetY: 0,
};

// Caliper / 2-point measurement visuals
const caliperGroup = new THREE.Group();
scene.add(caliperGroup);
let caliperPts = [];

function createLunarGround() {
  const sz = 256;
  const cv = document.createElement('canvas');
  cv.width = sz; cv.height = sz;
  const ctx = cv.getContext('2d');
  ctx.fillStyle = '#5c6066';
  ctx.fillRect(0, 0, sz, sz);
  // Subtle lunar dust speckles & micro-craters
  for (let i = 0; i < 4200; i++) {
    const v = 70 + Math.floor(Math.random() * 65);
    ctx.fillStyle = `rgb(${v},${v},${v + 2})`;
    ctx.fillRect((Math.random() * sz) | 0, (Math.random() * sz) | 0, 2, 2);
  }
  for (let i = 0; i < 18; i++) {
    const cx = Math.random() * sz, cy = Math.random() * sz, r = 6 + Math.random() * 18;
    const g = ctx.createRadialGradient(cx, cy, r * 0.2, cx, cy, r);
    g.addColorStop(0, 'rgba(38,40,45,0.55)');
    g.addColorStop(0.85, 'rgba(135,140,148,0.28)');
    g.addColorStop(1, 'rgba(92,96,102,0)');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.fill();
  }
  const tex = new THREE.CanvasTexture(cv);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(10, 10);
  tex.colorSpace = THREE.SRGBColorSpace;
  const mat = new THREE.MeshStandardMaterial({ map: tex, color: 0x626770, roughness: 0.98, metalness: 0.0 });
  const mesh = new THREE.Mesh(new THREE.CircleGeometry(18, 64), mat);
  mesh.rotation.x = -Math.PI / 2;
  mesh.position.y = GROUND_Y;
  mesh.receiveShadow = true;
  return mesh;
}

function createEnginePlumes() {
  const grp = new THREE.Group();
  // Exact 4 × 800 N bell exit plane in Y-up meters (verified 2.445 m from FreeCAD bboxes!)
  const nozzles = [[0.58, 2.445, 0], [-0.58, 2.445, 0], [0, 2.445, 0.58], [0, 2.445, -0.58]];
  const pc = document.createElement('canvas');
  pc.width = 64; pc.height = 128;
  const pctx = pc.getContext('2d');
  const gr = pctx.createLinearGradient(0, 0, 0, 128);
  gr.addColorStop(0.0, 'rgba(255,248,220,0.95)');
  gr.addColorStop(0.18, 'rgba(186,230,253,0.72)');
  gr.addColorStop(0.55, 'rgba(56,189,248,0.28)');
  gr.addColorStop(1.0, 'rgba(14,165,233,0.0)');
  pctx.fillStyle = gr; pctx.fillRect(0, 0, 64, 128);
  const ptex = new THREE.CanvasTexture(pc);
  // Shift geometry so y=0 is the NOZZLE EXIT and plume extends downward (-Y), scaling never detaches!
  const outerGeo = new THREE.CylinderGeometry(0.085, 0.24, 1.05, 24, 1, true);
  outerGeo.translate(0, -0.525, 0);
  const innerGeo = new THREE.CylinderGeometry(0.048, 0.11, 0.58, 20, 1, true);
  innerGeo.translate(0, -0.29, 0);
  const outerMat = new THREE.MeshBasicMaterial({
    map: ptex, transparent: true, opacity: 0.72, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide
  });
  const innerMat = new THREE.MeshBasicMaterial({
    map: ptex, color: 0xfff7ed, transparent: true, opacity: 0.85, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide
  });
  nozzles.forEach(([x, y, z], i) => {
    const holder = new THREE.Group();
    holder.position.set(x, y, z);
    holder.name = `plume_${i}`;
    holder.add(new THREE.Mesh(outerGeo, outerMat));
    holder.add(new THREE.Mesh(innerGeo, innerMat));
    grp.add(holder);
  });
  return grp;
}

// ── Resize ────────────────────────────────────────────────────────────────────
function onResize() {
  const vp = $('viewport');
  const w = Math.max(10, vp.clientWidth);
  const h = Math.max(10, vp.clientHeight);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h, false);
  requestRender(3, false);
}
window.addEventListener('resize', onResize);

// ── Load Manifest & GLB ───────────────────────────────────────────────────────
async function loadAssembly() {
  try {
    const ASSET_VER = '1.2.2';
    const mResp = await fetch(`./data/parts_manifest.json?v=${ASSET_VER}`, { cache: 'no-store' });
    manifest = await mResp.json();
    manifest.parts.forEach((p) => partById.set(p.id, p));

    await MeshoptDecoder.ready;
    const loader = new GLTFLoader();
    loader.setMeshoptDecoder(MeshoptDecoder);
    const glbLabel = manifest.web_opt_glb_mb || manifest.web_glb_mb || '?';
    $('loadingText').textContent = `Loading FreeCAD 26.3 PBR GLB (${glbLabel} MB · ${manifest.total_parts} parts)…`;
    const gltf = await new Promise((resolve, reject) => {
      loader.load(`./models/chandrayaan3_final_pbr.glb?v=${ASSET_VER}`, resolve, (ev) => {
        if (ev.total) {
          const pct = Math.round((ev.loaded / ev.total) * 100);
          $('loadingText').textContent = `Loading 3D Spacecraft Model… ${pct}%`;
        }
      }, reject);
    });

    const MICRO_RE = /Bolts_|Clevis_|Harness_|Stiffening_Ribs|Umbilical|Spider_Cap/;
    gltf.scene.traverse((obj) => {
      if (obj.isMesh && partById.has(obj.name)) {
        const pd = partById.get(obj.name);
        // Micro fasteners & wires skip shadow-map pass (zero visible loss, huge GPU speedup!)
        obj.castShadow = !MICRO_RE.test(pd.id);
        obj.receiveShadow = true;

        // Share realistic MeshPhysicalMaterial PBR finishes across parts (~20 materials instead of 135!)
        const isChrome = pd.color_key === 'alu_silver' && pd.id.includes('Chrome_Piston');
        const origKey = `${pd.color_key}|${pd.tex_role}|${isChrome ? 'chr' : ''}`;
        let m = sharedOrigCache.get(origKey);
        if (!m) {
          const src = obj.material;
          m = new THREE.MeshPhysicalMaterial({
            color: src.color ? src.color.clone() : new THREE.Color(pd.color_hex),
            map: src.map || null,
            normalMap: src.normalMap || null,
            metalness: src.metalness ?? 0.35,
            roughness: src.roughness ?? 0.45,
            side: THREE.FrontSide,
          });
          if (pd.tex_role === 'gold_mli' || pd.color_key === 'gold_mli') {
            m.metalness = 0.96; m.roughness = 0.21; m.clearcoat = 0.38; m.clearcoatRoughness = 0.16;
            m.envMapIntensity = 1.55;
            if (m.normalMap) m.normalScale.set(1.6, 1.6);
          } else if (pd.tex_role === 'osr_mirror' || pd.color_key === 'white_osr') {
            m.metalness = 0.94; m.roughness = 0.08; m.clearcoat = 0.92; m.clearcoatRoughness = 0.04;
            m.envMapIntensity = 1.65;
          } else if (pd.tex_role === 'solar_gaas' || pd.tex_role === 'solar_pm') {
            m.metalness = 0.34; m.roughness = 0.14; m.clearcoat = 1.0; m.clearcoatRoughness = 0.05;
            m.reflectivity = 0.95; m.envMapIntensity = 1.48;
          } else if (pd.tex_role === 'copper_footpad' || pd.color_key === 'copper_footpad') {
            m.metalness = 0.80; m.roughness = 0.26; m.clearcoat = 0.55; m.clearcoatRoughness = 0.20;
            m.envMapIntensity = 1.38;
          } else if (pd.tex_role === 'ramp_door') {
            m.metalness = 0.20; m.roughness = 0.44; m.clearcoat = 0.16; m.clearcoatRoughness = 0.38;
            m.envMapIntensity = 0.88;
          } else if (pd.color_key === 'lra_mirror' || pd.color_key === 'lens_glass') {
            m.color.setHex(0xd8ecff);
            m.metalness = 0.94; m.roughness = 0.04; m.clearcoat = 1.0; m.clearcoatRoughness = 0.02;
            m.envMapIntensity = 2.0;
          } else if (isChrome || pd.color_key === 'steel_dark') {
            m.color.setHex(isChrome ? 0xd9dee6 : 0x333a44);
            m.metalness = 0.92; m.roughness = isChrome ? 0.10 : 0.22; m.envMapIntensity = 1.50;
          } else if (pd.color_key === 'titanium') {
            m.metalness = 0.90; m.roughness = 0.24; m.envMapIntensity = 1.35;
          } else if (pd.color_key === 'copper_lva' || pd.color_key === 'copper_antenna') {
            m.color.setHex(pd.color_key === 'copper_lva' ? 0xb86124 : 0xc67c3b);
            m.metalness = 0.88; m.roughness = 0.26; m.envMapIntensity = 1.32;
          } else if (pd.color_key === 'nozzle_carbon') {
            m.color.setHex(0x1f242c);
            m.metalness = 0.56; m.roughness = 0.44; m.envMapIntensity = 0.95;
          } else if (pd.color_key === 'olive_damper') {
            m.color.setHex(0x363e34);
            m.metalness = 0.72; m.roughness = 0.34; m.envMapIntensity = 1.15;
          } else if (pd.color_key === 'shape_green') {
            m.color.setHex(0x1d7044);
            m.metalness = 0.62; m.roughness = 0.30; m.envMapIntensity = 1.2;
          } else if (pd.color_key === 'white_ring' || pd.color_key === 'white_strut' || pd.color_key === 'ceramic_white') {
            m.color.setHex(0xdde2e8);
            m.metalness = 0.06; m.roughness = 0.52; m.envMapIntensity = 0.72;
          } else if (pd.color_key === 'spring_steel' || pd.color_key === 'steel_bolt' || pd.color_key === 'alu_silver') {
            m.metalness = 0.90; m.roughness = 0.23; m.envMapIntensity = 1.32;
          } else if (pd.color_key === 'gold_bright' || pd.color_key === 'wheel_gold') {
            m.color.setHex(pd.color_key === 'gold_bright' ? 0xe5b726 : 0xd5a128);
            m.metalness = 0.94; m.roughness = 0.20; m.clearcoat = 0.32; m.envMapIntensity = 1.48;
          }
          sharedOrigCache.set(origKey, m);
        }
        origMats.set(pd.id, m);

        // Shared satin solid Colored CAD material
        const cadMet = pd.color_key.includes('gold') || pd.color_key.includes('titanium') || pd.color_key.includes('steel') ? 0.55 : 0.18;
        const cadKey = `${pd.color_hex}|${cadMet}`;
        let cm = sharedCadCache.get(cadKey);
        if (!cm) {
          cm = new THREE.MeshStandardMaterial({
            color: new THREE.Color(pd.color_hex),
            metalness: cadMet,
            roughness: 0.46,
            side: THREE.FrontSide,
          });
          sharedCadCache.set(cadKey, cm);
        }
        cadMats.set(pd.id, cm);

        obj.material = m;
        obj.userData.partId = pd.id;
        meshById.set(pd.id, obj);
        basePos.set(pd.id, obj.position.clone());
        baseScale.set(pd.id, obj.scale.clone());
        animPos.set(pd.id, new THREE.Vector3());
        animRot.set(pd.id, obj.quaternion.clone());
      }
    });

    rootGroup.add(gltf.scene);
    buildPartsTree();
    applyVisibilityAndTransforms();
    applyViewStyle();
    renderInspector(null);
    updateLanguage();
    setCameraPreset('iso');
    $('loadingOverlay').style.display = 'none';
  } catch (err) {
    console.error(err);
    $('loadingText').textContent = `Error loading 3D model: ${err.message || err}`;
  }
}

// ── Edge Lines Lazy Generator (for 3D / STL and Drawing Modes) ────────────────
function ensureEdgeLines(id) {
  if (edgeLineById.has(id)) return edgeLineById.get(id);
  const mesh = meshById.get(id);
  if (!mesh) return null;
  const eg = new THREE.EdgesGeometry(mesh.geometry, 32);
  const ls = new THREE.LineSegments(eg, state.viewStyle === 'drawing' ? drawEdgeMat : stlEdgeMat);
  ls.raycast = () => {}; // Never block part picking!
  mesh.add(ls);
  edgeLineById.set(id, ls);
  return ls;
}

// ── Apply Visual Style Mode (Drawing / STL / Colored CAD / Real Explainer) ───
function applyViewStyle() {
  const s = state.viewStyle;
  $('btnMeasure').style.display = (s === 'drawing') ? 'inline-block' : 'none';
  if (s !== 'drawing' && state.measureMode) {
    state.measureMode = false;
    $('btnMeasure').classList.remove('active');
    clearCaliper();
  }

  if (s === 'drawing') {
    scene.background.setHex(0x061a2e);
    scene.environmentIntensity = 0.0;
    hemiLight.intensity = 0.5; keyLight.intensity = 0.0; fillLight.intensity = 0.0; rimLight.intensity = 0.0;
    starField.visible = false;
    gridHelper.material.color?.setHex?.(0x1d4ed8);
  } else if (s === 'stl') {
    scene.background.setHex(0x1b2432);
    scene.environmentIntensity = 0.25;
    hemiLight.intensity = 1.15; keyLight.intensity = 1.5; fillLight.intensity = 0.85; rimLight.intensity = 0.55;
    starField.visible = false;
  } else if (s === 'cad') {
    scene.background.setHex(0x0f172a);
    scene.environmentIntensity = 0.45;
    hemiLight.intensity = 1.05; keyLight.intensity = 1.85; fillLight.intensity = 0.9; rimLight.intensity = 0.6;
    starField.visible = false;
  } else {
    // Real Explainer!
    scene.background.setHex(0x0c1322);
    scene.environmentIntensity = 1.15;
    hemiLight.intensity = 1.05; keyLight.intensity = 2.55; fillLight.intensity = 1.15; rimLight.intensity = 0.85;
    starField.visible = true;
  }

  if (activeHighlightMat) {
    activeHighlightMat.dispose();
    activeHighlightMat = null;
  }

  meshById.forEach((mesh, id) => {
    let mat = origMats.get(id);
    if (s === 'cad') mat = cadMats.get(id);
    else if (s === 'stl') mat = stlMat;
    else if (s === 'drawing') mat = drawMat;

    // Single cached highlight clone (disposed cleanly on next selection change — zero leaks!)
    if (state.selectedId === id && s !== 'drawing') {
      activeHighlightMat = mat.clone();
      activeHighlightMat.emissive = new THREE.Color(0x0284c7);
      activeHighlightMat.emissiveIntensity = 0.42;
      mesh.material = activeHighlightMat;
    } else {
      mesh.material = mat;
    }

    if (s === 'stl' || s === 'drawing') {
      const ls = ensureEdgeLines(id);
      if (ls) {
        ls.visible = true;
        ls.material = s === 'drawing' ? drawEdgeMat : stlEdgeMat;
      }
    } else if (edgeLineById.has(id)) {
      edgeLineById.get(id).visible = false;
    }
  });
  requestRender(4, false);
}

// ── Complexity Filter + Explode + Cutaway + Pulled Offsets ────────────────────
function isPartVisibleInExplorer(pd) {
  const rankOk = COMP_RANK[pd.complexity] <= COMP_RANK[state.complexity];
  if (!rankOk) return false;
  if (state.hiddenIds.has(pd.id)) return false;
  if (state.cutaway && pd.is_shell) return false;
  return true;
}

function applyVisibilityAndTransforms() {
  if (!manifest) return;
  const exScale = state.tab === 'explore' ? state.explode * COMP_EXPLODE_SCALE[state.complexity] : 0;
  let shownCount = 0;

  manifest.parts.forEach((pd) => {
    const mesh = meshById.get(pd.id);
    if (!mesh) return;

    // Decide visibility depending on active tab
    let vis = isPartVisibleInExplorer(pd);
    if (state.tab === 'animate') {
      if (state.animClip === 'descent' || state.animClip === 'deploy') {
        if (pd.group === '01_LVA_Adapter' || pd.group === '02_Propulsion_Module' || pd.group === '03_IMAC_Interstage') {
          vis = false;
        }
      }
    } else if (state.tab === 'sim') {
      if (pd.group === '01_LVA_Adapter' || pd.group === '02_Propulsion_Module' || pd.group === '03_IMAC_Interstage') {
        vis = false;
      }
    }
    mesh.visible = vis;
    if (vis) shownCount++;

    // Strictly preserve original GLB node scale (NEVER overwrite gltfpack/quantized scale with 1,1,1!)
    const bs = baseScale.get(pd.id);
    if (bs) mesh.scale.copy(bs);

    // Compute position = basePos + radial explode + pulledOffset + animation offset
    const bp = basePos.get(pd.id);
    const pull = state.tab === 'explore' ? (state.pulledOffsets.get(pd.id) || ZERO_VEC) : ZERO_VEC;
    const ap = (state.tab === 'animate' || state.tab === 'sim') ? (animPos.get(pd.id) || ZERO_VEC) : ZERO_VEC;
    mesh.position.set(
      bp.x + pd.explode_yup[0] * exScale + pull.x + ap.x,
      bp.y + pd.explode_yup[1] * exScale + pull.y + ap.y,
      bp.z + pd.explode_yup[2] * exScale + pull.z + ap.z
    );
    if (state.tab !== 'animate' && state.tab !== 'sim') {
      mesh.quaternion.copy(animRot.get(pd.id));
    }
  });

  // Update ground / grid / plumes visibility
  const onMoon = (state.tab === 'animate' && (state.animClip === 'descent' || state.animClip === 'deploy')) || state.tab === 'sim';
  lunarGround.visible = onMoon;
  gridHelper.visible = !onMoon;
  if (state.tab !== 'animate' && state.tab !== 'sim') {
    plumeGroup.visible = false;
    rootGroup.position.set(0, 0, 0);
    rootGroup.rotation.set(0, 0, 0);
  }

  const S = UI_STRINGS[state.lang];
  const compLabel = S['comp' + state.complexity[0].toUpperCase() + state.complexity.slice(1)];
  $('partsCount').textContent = S.partsShowing(shownCount, manifest.total_parts, compLabel);
  requestRender(4, true);
}

const ZERO_VEC = new THREE.Vector3(0, 0, 0);

// ── Build Parts Tree Drawer (with explicit `i` inspect button!) ───────────────
function buildPartsTree() {
  if (!manifest) return;
  const container = $('partsTree');
  const q = state.searchQuery.trim().toLowerCase();
  const tokens = q ? q.split(/\s+/).filter(Boolean) : [];
  const S = UI_STRINGS[state.lang];
  container.innerHTML = '';

  const groups = Object.keys(manifest.groups);
  groups.forEach((gkey) => {
    const items = manifest.parts.filter((p) => {
      if (p.group !== gkey || COMP_RANK[p.complexity] > COMP_RANK[state.complexity]) return false;
      if (!tokens.length) return true;
      const hay = `${p.label} ${p.id} ${p.description || ''}`.toLowerCase();
      return tokens.every((tok) => hay.includes(tok));
    });
    if (items.length === 0) return;

    const hdr = document.createElement('div');
    hdr.className = 'group-hdr';
    const gTitle = S.groups[gkey] || manifest.groups[gkey];
    hdr.innerHTML = `<span>${state.collapsedGroups.has(gkey) ? '▸' : '▾'} ${gTitle}</span><span class="cnt">${items.length}</span>`;
    hdr.addEventListener('click', () => {
      if (state.collapsedGroups.has(gkey)) state.collapsedGroups.delete(gkey);
      else state.collapsedGroups.add(gkey);
      buildPartsTree();
    });
    container.appendChild(hdr);

    if (state.collapsedGroups.has(gkey) && !q) return;

    items.forEach((pd) => {
      const row = document.createElement('div');
      row.className = 'part-item';
      if (state.selectedId === pd.id) row.classList.add('selected');
      if (state.hiddenIds.has(pd.id) || (state.cutaway && pd.is_shell)) row.classList.add('hidden-part');
      if (state.pulledOffsets.has(pd.id)) row.classList.add('pulled');

      row.innerHTML = `
        <span class="swatch" style="background:${pd.color_hex}"></span>
        <span class="pname" title="${pd.label}">${pd.label}</span>
        <button class="eye-btn" title="Hide/Show">${state.hiddenIds.has(pd.id) ? '○' : '●'}</button>
        <button class="i-btn" title="Inspect details (i)">i</button>
      `;

      row.querySelector('.pname').addEventListener('click', () => selectPart(pd.id, false));
      row.querySelector('.swatch').addEventListener('click', () => selectPart(pd.id, false));
      row.querySelector('.i-btn').addEventListener('click', (e) => {
        e.stopPropagation();
        selectPart(pd.id, true);
        if (window.innerWidth <= 820) $('rightDrawer').classList.add('open');
      });
      row.querySelector('.eye-btn').addEventListener('click', (e) => {
        e.stopPropagation();
        if (state.hiddenIds.has(pd.id)) state.hiddenIds.delete(pd.id);
        else state.hiddenIds.add(pd.id);
        applyVisibilityAndTransforms();
        buildPartsTree();
      });
      container.appendChild(row);
    });
  });
}

// ── Select Part & Render Inspector ────────────────────────────────────────────
function selectPart(id, openMobileDrawer = true) {
  state.selectedId = id;
  applyViewStyle();
  buildPartsTree();
  renderInspector(id ? partById.get(id) : null);
  if (openMobileDrawer && id && window.innerWidth <= 820) {
    $('rightDrawer').classList.add('open');
  }
}

function renderInspector(pd) {
  const box = $('inspectorBody');
  const S = UI_STRINGS[state.lang];
  if (!pd) {
    const counts = manifest ? {
      g: manifest.parts.filter((p) => p.complexity === 'general').length,
      s: manifest.parts.filter((p) => p.complexity === 'study').length,
      e: manifest.parts.filter((p) => p.complexity === 'engineering').length,
    } : { g: 49, s: 45, e: 40 };
    box.innerHTML = `
      <div class="insp-empty">
        <h3>${S.inspectHeading}</h3>
        <p>${S.inspectHint}</p>
        <div class="insp-summary-grid">
          <div class="stat-box"><b>${manifest?.total_parts || 134}</b><span>FreeCAD B-Rep Parts</span></div>
          <div class="stat-box"><b>${counts.g} / ${counts.g + counts.s} / ${manifest?.total_parts || 134}</b><span>Gen / Study / Eng</span></div>
          <div class="stat-box"><b>${manifest?.web_glb_mb || 14.7} MB</b><span>PBR Web GLB</span></div>
          <div class="stat-box"><b>${Math.round((manifest?.web_triangles || 345626) / 1000)}k</b><span>Triangles</span></div>
        </div>
        <div class="insp-sec">
          <h4>Honesty Legend</h4>
          <p><span class="pill confirmed">${S.confirmed}</span> Published by ISRO / LPSC / URSC / NASA<br><br>
             <span class="pill estimated">${S.estimated}</span> Photogrammetry / CAD engineering estimate</p>
        </div>
      </div>`;
    return;
  }

  const kb = getPartKnowledge(pd, state.lang);
  const accRaw = String(pd.accuracy || '');
  const accUp = accRaw.toUpperCase();
  const isConf = accUp.startsWith('CONFIRMED');
  const isMixed = isConf && accUp.includes('ESTIMATED');
  const accCls = isConf ? 'confirmed' : 'estimated';
  const accTxt = isMixed ? `${S.confirmed} + EST.` : (isConf ? S.confirmed : S.estimated);
  const gName = S.groups[pd.group] || pd.group;
  const isHidden = state.hiddenIds.has(pd.id);
  const isPulled = state.pulledOffsets.has(pd.id);
  const specsRows = Object.entries(pd.specs || {}).map(([k, v]) => `<span>${k}</span><b>${v}</b>`).join('');

  const showEngFirst = state.complexity === 'engineering';
  box.innerHTML = `
    <div class="insp-card">
      <div class="insp-badges">
        <span class="pill ${accCls}">${accTxt}</span>
        <span class="pill comp">${pd.complexity}</span>
        <span class="pill comp">${gName}</span>
      </div>
      <div class="insp-title">${pd.label}</div>
      <div class="insp-id">${pd.id}</div>

      <div class="row-actions">
        <button class="sm primary" id="inspFocus">${S.btnFocus}</button>
        <button class="sm" id="inspHide">${isHidden ? S.btnShow : S.btnHide}</button>
        ${isPulled ? `<button class="sm" id="inspSnap">${S.btnResetPull}</button>` : ''}
      </div>

      ${showEngFirst ? `
      <div class="insp-sec"><h4>${S.engExplain}</h4><p>${kb.eng}</p></div>
      <div class="insp-sec"><h4>${S.simpleExplain}</h4><p>${kb.simple}</p></div>
      ` : `
      <div class="insp-sec"><h4>${S.simpleExplain}</h4><p>${kb.simple}</p></div>
      <div class="insp-sec"><h4>${S.engExplain}</h4><p>${kb.eng}</p></div>
      `}

      <div class="insp-sec">
        <h4>${S.specsTitle}</h4>
        <div class="kv">
          <span>${S.dims}</span><b>${pd.dims_mm[0]} × ${pd.dims_mm[1]} × ${pd.dims_mm[2]}</b>
          <span>${S.volume}</span><b>${pd.volume_litres} L</b>
          <span>${S.triangles}</span><b>${pd.triangles.toLocaleString()}</b>
          <span>${S.accuracyTag}</span><b>${pd.accuracy}</b>
          <span>${S.complexityLvl}</span><b>${pd.complexity}</b>
          ${specsRows}
        </div>
      </div>

      <div class="row-actions">
        <button class="sm" id="inspAskAI">${S.btnAskAI}</button>
      </div>
    </div>
  `;

  $('inspFocus').addEventListener('click', () => focusOnPart(pd));
  $('inspHide').addEventListener('click', () => {
    if (state.hiddenIds.has(pd.id)) state.hiddenIds.delete(pd.id);
    else state.hiddenIds.add(pd.id);
    applyVisibilityAndTransforms();
    buildPartsTree();
    renderInspector(pd);
  });
  if ($('inspSnap')) {
    $('inspSnap').addEventListener('click', () => {
      state.pulledOffsets.delete(pd.id);
      applyVisibilityAndTransforms();
      buildPartsTree();
      renderInspector(pd);
    });
  }
  $('inspAskAI').addEventListener('click', () => {
    switchTab('tutor');
    $('chatInput').value = `Explain ${pd.label} (${pd.id}) in simple and engineering terms.`;
  });
}

function focusOnPart(pd) {
  const mesh = meshById.get(pd.id);
  if (!mesh) return;
  const box = new THREE.Box3().setFromObject(mesh);
  const c = box.getCenter(new THREE.Vector3());
  const sz = box.getSize(new THREE.Vector3()).length();
  const dist = Math.max(0.75, sz * 2.2);
  const dir = camera.position.clone().sub(controls.target).normalize();
  controls.target.copy(c);
  camera.position.copy(c).addScaledVector(dir, dist);
  controls.update();
}

// ── Camera Presets (strictly separate from Take Apart slider!) ────────────────
const CAM_PRESETS = {
  front:  { pos: [0, 2.35, 6.2],   tgt: [0, 2.25, 0] },
  back:   { pos: [0, 2.35, -6.2],  tgt: [0, 2.25, 0] },
  left:   { pos: [-6.2, 2.35, 0],  tgt: [0, 2.25, 0] },
  right:  { pos: [6.2, 2.35, 0],   tgt: [0, 2.25, 0] },
  top:    { pos: [0.05, 8.6, 0.2], tgt: [0, 2.2, 0] },
  bottom: { pos: [0.05, -2.5, 1.2],tgt: [0, 2.2, 0] },
  leg:    { pos: [-2.05, 2.38, 2.05], tgt: [-1.22, 2.36, 1.22] },
  lra:    { pos: [0.76, 4.30, 0.78],   tgt: [0.52, 4.095, 0.52] },
  iso:    { pos: [4.6, 3.6, 5.2],  tgt: [0, 2.25, 0] },
};
function setCameraPreset(name) {
  const p = CAM_PRESETS[name] || CAM_PRESETS.iso;
  camera.position.set(...p.pos);
  controls.target.set(...p.tgt);
  controls.update();
  document.querySelectorAll('#camStrip button').forEach((b) => {
    b.classList.toggle('active', b.dataset.cam === name);
  });
}

// ── Pointer Interactions: Tap/Pick, Pull-off Drag, 2-Point Caliper Measure ────
const raycaster = new THREE.Raycaster();
const pointerNDC = new THREE.Vector2();
const dragPlane = new THREE.Plane();
const dragIntersect = new THREE.Vector3();
let downPos = { x: 0, y: 0 };
let draggingPartId = null;
let dragStartHit = new THREE.Vector3();
let dragStartOffset = new THREE.Vector3();

function setPointer(e) {
  const rect = canvas.getBoundingClientRect();
  pointerNDC.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
  pointerNDC.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
}

function pickMesh() {
  const vis = [];
  meshById.forEach((m) => { if (m.visible) vis.push(m); });
  raycaster.setFromCamera(pointerNDC, camera);
  return raycaster.intersectObjects(vis, false)[0] || null;
}

canvas.addEventListener('pointerdown', (e) => {
  downPos = { x: e.clientX, y: e.clientY };
  if (state.pullMode && state.tab === 'explore' && !state.measureMode && e.button === 0) {
    setPointer(e);
    const hit = pickMesh();
    if (hit && hit.object.userData.partId) {
      draggingPartId = hit.object.userData.partId;
      controls.enabled = false;
      const camDir = new THREE.Vector3();
      camera.getWorldDirection(camDir);
      dragPlane.setFromNormalAndCoplanarPoint(camDir.negate(), hit.point);
      dragStartHit.copy(hit.point);
      dragStartOffset.copy(state.pulledOffsets.get(draggingPartId) || ZERO_VEC);
      canvas.setPointerCapture(e.pointerId);
    }
  }
});

canvas.addEventListener('pointermove', (e) => {
  if (!draggingPartId) return;
  setPointer(e);
  raycaster.setFromCamera(pointerNDC, camera);
  if (raycaster.ray.intersectPlane(dragPlane, dragIntersect)) {
    const delta = dragIntersect.clone().sub(dragStartHit);
    state.pulledOffsets.set(draggingPartId, dragStartOffset.clone().add(delta));
    applyVisibilityAndTransforms();
  }
});

canvas.addEventListener('pointerup', (e) => {
  if (draggingPartId) {
    draggingPartId = null;
    controls.enabled = true;
    buildPartsTree();
    return;
  }
  if (Math.hypot(e.clientX - downPos.x, e.clientY - downPos.y) > 6) return;
  setPointer(e);
  const hit = pickMesh();
  if (state.measureMode && state.viewStyle === 'drawing') {
    if (hit) handleCaliperPoint(hit.point);
    return;
  }
  if (hit && hit.object.userData.partId) {
    selectPart(hit.object.userData.partId, true);
  }
});
canvas.addEventListener('pointercancel', () => {
  if (draggingPartId) {
    draggingPartId = null;
    controls.enabled = true;
    buildPartsTree();
  }
});

// ── 2-Point Caliper Measurement (Drawing Mode) ────────────────────────────────
function clearCaliper() {
  caliperPts = [];
  while (caliperGroup.children.length) caliperGroup.remove(caliperGroup.children[0]);
  $('caliperHud').style.display = state.measureMode ? 'block' : 'none';
  if (state.measureMode) $('caliperHud').textContent = UI_STRINGS[state.lang].caliperPrompt;
}
function handleCaliperPoint(pt) {
  if (caliperPts.length >= 2) clearCaliper();
  caliperPts.push(pt.clone());
  const dot = new THREE.Mesh(
    new THREE.SphereGeometry(0.025, 14, 14),
    new THREE.MeshBasicMaterial({ color: 0xfacc15 })
  );
  dot.position.copy(pt);
  caliperGroup.add(dot);
  if (caliperPts.length === 2) {
    const lg = new THREE.BufferGeometry().setFromPoints(caliperPts);
    caliperGroup.add(new THREE.Line(lg, new THREE.LineBasicMaterial({ color: 0xfacc15, linewidth: 2 })));
    const distMm = caliperPts[0].distanceTo(caliperPts[1]) * 1000;
    $('caliperHud').style.display = 'block';
    $('caliperHud').textContent = UI_STRINGS[state.lang].caliperResult(distMm);
  }
  requestRender(3, false);
}

// ── Mission Sequence Animations ───────────────────────────────────────────────
function resetAnimPose() {
  manifest.parts.forEach((pd) => {
    const ap = animPos.get(pd.id);
    if (ap) ap.set(0, 0, 0);
    const mesh = meshById.get(pd.id);
    if (mesh) {
      mesh.quaternion.copy(animRot.get(pd.id));
      mesh.scale.copy(baseScale.get(pd.id));
    }
  });
  rootGroup.position.set(0, 0, 0);
  rootGroup.rotation.set(0, 0, 0);
  plumeGroup.visible = false;
  plumeGroup.children.forEach((c) => {
    c.visible = true;
    c.scale.set(1, 1, 1);
  });
  dustRing.visible = false;
}

function rotateMeshAroundPivot(mesh, basePosition, pivotWorld, axis, angleRad) {
  const q = new THREE.Quaternion().setFromAxisAngle(axis, angleRad);
  const rel = basePosition.clone().sub(pivotWorld).applyQuaternion(q);
  mesh.position.copy(pivotWorld).add(rel);
  mesh.quaternion.copy(q);
}

function smoothstep(a, b, x) {
  const t = Math.max(0, Math.min(1, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
}

const CLIP_DUR = { launch: 12.0, separate: 10.5, descent: 9.5, deploy: 14.0 };

function updateMissionAnimation(dt, forceTime = false) {
  if (state.tab !== 'animate' || !manifest) return;
  if (state.animPlaying && !forceTime) state.animTime += dt;

  resetAnimPose();
  const clip = state.animClip;
  const dur = CLIP_DUR[clip] || 10.0;
  const cyc = ((state.animTime % dur) + dur) % dur;
  const pct = Math.round((cyc / dur) * 100);
  if ($('animScrub') && !window.__scrubActive) $('animScrub').value = String(pct);
  if ($('animPct')) $('animPct').textContent = `${pct}%`;

  if (clip === 'launch') {
    // Full 360° smooth orbital showcase turntable
    rootGroup.rotation.y = (cyc / dur) * Math.PI * 2;
    applyVisibilityAndTransforms();
    return;
  } else if (clip === 'separate') {
    // 10.5s loop: hold -> LVA drops -> PM+SHAPE+IMAC separate downward from Vikram's white ring
    const pLva = smoothstep(1.0, 4.0, cyc);
    const pPm = smoothstep(4.0, 8.2, cyc);
    manifest.parts.forEach((pd) => {
      const ap = animPos.get(pd.id);
      if (!ap) return;
      if (pd.group === '01_LVA_Adapter') ap.y = -pLva * 2.1;
      else if (pd.group === '02_Propulsion_Module' || pd.id === 'IMAC_01_Lower_Cylinder' || pd.id === 'IMAC_02_Upper_Cone' || pd.id === 'IMAC_03_Clampband' || pd.id === 'IMAC_04_Lower_Bolts_24x') {
        ap.y = -pPm * 1.35 - pLva * 0.04;
      } else {
        ap.y = pPm * 0.85;
      }
    });
    applyVisibilityAndTransforms();
    return;
  } else if (clip === 'descent') {
    // 9.5s powered descent loop onto lunar regolith (Y = 2.070 m), stays framed in camera!
    const frac = smoothstep(0.0, 6.6, cyc);
    const alt = (1 - frac) * 2.6;
    const tilt = (1 - smoothstep(1.4, 5.2, cyc)) * 0.22;
    rootGroup.position.set(0, alt, 0);
    rootGroup.rotation.z = tilt;
    plumeGroup.visible = cyc < 6.65;
    plumeGroup.position.copy(rootGroup.position);
    plumeGroup.rotation.copy(rootGroup.rotation);
    const flick = 0.86 + Math.sin(state.animTime * 48) * 0.14;
    const throttle = (1 - 0.42 * frac) * flick;
    plumeGroup.children.forEach((c) => { c.visible = true; c.scale.set(1, throttle, 1); });
    // Soft expanding lunar dust ring right after touchdown
    if (cyc >= 6.4 && cyc < 9.0) {
      const df = (cyc - 6.4) / 2.6;
      dustRing.visible = true;
      dustRing.scale.setScalar(0.8 + df * 2.4);
      dustRing.material.opacity = (1 - df) * 0.42;
    }
    applyVisibilityAndTransforms();
    return;
  } else if (clip === 'deploy') {
    // 14s ZERO-GAP deployment loop on lunar surface (every contact verified to 0.000 mm!):
    //  0.0..2.8s (0-20%):  RAMP_02 outer door flips outward 90° around its bottom hinge; ILSA unlatches & lowers beside ramp.
    //  2.6..5.2s (18-37%): RAMP_01 slides forward +0.900m out of rover bay while RAMP_02 stays pinned flush to RAMP_01's tip!
    //  4.0..6.4s (29-46%): Coupled bridge tips smoothly 0° -> 25.785° around H1=(0,2.940,0.840); T2 kisses Y=2.070 exactly!
    //  6.2..11.2s (44-80%): Pragyan drives down bay -> ramp -> flat regolith (wheels touch exact surface!).
    //  10.2..12.6s (73-90%): Pragyan lifts 50 W hinged solar panel upright toward Sun.
    //  5.8..9.6s (41-69%): ChaSTE penetrates 10 cm into lunar dust & RAMBHA-LP swings its 1 m boom outward.
    const pOpen  = smoothstep(0.4, 2.8, cyc);
    const pSlide = smoothstep(2.6, 5.2, cyc);
    const pTip   = smoothstep(4.0, 6.4, cyc);
    const pRoll1 = smoothstep(6.0, 7.2, cyc);   // Inside bay -> bay lip H1 (0 -> 0.475m)
    const pRoll2 = smoothstep(7.2, 9.8, cyc);   // Down collinear ramp (0 -> 2.000m)
    const pRoll3 = smoothstep(9.8, 11.4, cyc);  // Across lunar regolith past ramp tip
    const pPanel = smoothstep(10.6, 12.8, cyc); // 50 W solar panel lift
    const pIlsaLat  = smoothstep(0.15, 1.35, cyc); // Slide clear sideways (+X) & outward (+Z) BEFORE door swings
    const pIlsaDrop = smoothstep(1.35, 3.9, cyc);  // Lower vertically clear beside ramp onto GROUND_Y=2.070
    const pPay   = smoothstep(5.8, 9.6, cyc);   // ChaSTE & RAMBHA-LP deploy

    applyVisibilityAndTransforms();

    const tipAng = pTip * RAMP_SLOPE_RAD;
    const sinTip = Math.sin(tipAng);
    const cosTip = Math.cos(tipAng);

    // 1) RAMP_01_Seg1_Inner: slides out along +Z (0 -> L1=0.900m) while pivoting around H1=(0, 2.940, 0.840)
    const r1 = meshById.get('RAMP_01_Seg1_Inner');
    if (r1) {
      const bp = basePos.get('RAMP_01_Seg1_Inner').clone();
      bp.z += pSlide * RAMP_L1;
      rotateMeshAroundPivot(r1, bp, RAMP_H1, new THREE.Vector3(1, 0, 0), tipAng);
    }

    // 2) RAMP_02_Seg2_Outer_Door: zero frame-0 drop, 0.00 mm seam gap from 37–100%, bottom tip kisses Y=2.070!
    const r2 = meshById.get('RAMP_02_Seg2_Outer_Door');
    if (r2) {
      const bp = basePos.get('RAMP_02_Seg2_Outer_Door').clone();
      const H0 = new THREE.Vector3(0, 2.965, 0.882); // RAMP_02 stowed bottom hinge edge
      const ang2 = pOpen * (Math.PI / 2) + tipAng;
      rotateMeshAroundPivot(r2, bp, H0, new THREE.Vector3(1, 0, 0), ang2);
      const gapClear = (1 - pSlide) * 0.042;
      const h2Y = RAMP_H1.y - (pSlide * RAMP_L1) * sinTip;
      const h2Z = RAMP_H1.z + (pSlide * RAMP_L1) * cosTip + gapClear;
      const yBlend = pOpen;
      const zBlend = Math.max(pOpen, pSlide, pTip);
      r2.position.y += (h2Y - H0.y) * yBlend;
      r2.position.z += (h2Z - H0.z) * zBlend;
    }

    // 3) Pragyan Rover: exact wheel-surface contact through bay -> ramp -> early leveling -> flat regolith!
    const pragIds = ['PRAG_01_Chassis_Payloads', 'PRAG_02_Solar_Panel_50W', 'PRAG_03_Rocker_Bogie', 'PRAG_04_Wheels_6x'];
    const sBay = pRoll1 * 0.475;                   // Wheel center Z: 0.365 -> 0.840 (exact H1 lip)
    const sRamp = pRoll2 * (RAMP_L1 + RAMP_L2);    // Distance down 2.000m collinear ramp
    const sFlat = pRoll3 * 0.90;                   // Distance past ramp tip onto flat Moon dust
    const dz = sBay + sRamp * Math.cos(RAMP_SLOPE_RAD) + sFlat;
    const baseDy = -sRamp * Math.sin(RAMP_SLOPE_RAD) - 0.014 * smoothstep(0.0, 0.08, pRoll2);
    const levelFrac = smoothstep(0.78, 1.0, pRoll2) * 0.72 + smoothstep(0.0, 0.16, pRoll3) * 0.28;
    const pitch = pRoll2 > 0 ? RAMP_SLOPE_RAD * smoothstep(0.0, 0.12, pRoll2) * (1 - levelFrac) : 0;
    const frontWheelY = (2.954 + baseDy) - 0.365 * Math.sin(pitch);
    const rearWheelY  = (2.954 + baseDy) + 0.365 * Math.sin(pitch);
    const minWheelY = Math.min(2.954 + baseDy, frontWheelY, rearWheelY);
    const dy = baseDy + Math.max(0, GROUND_Y - minWheelY); // Zero underground wheel penetration!

    pragIds.forEach((id) => {
      const m = meshById.get(id);
      if (!m) return;
      const bp = basePos.get(id).clone();
      // Rotate Pragyan rigidly around its center wheel bottom contact point (0, 2.954, 0.365)
      const wheelPivot = new THREE.Vector3(0, 2.954 + dy, 0.365 + dz);
      const translated = new THREE.Vector3(bp.x, bp.y + dy, bp.z + dz);
      const qPitch = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), pitch);
      const relP = translated.sub(wheelPivot).applyQuaternion(qPitch);
      m.position.copy(wheelPivot).add(relP);
      m.quaternion.copy(qPitch);

      if (id === 'PRAG_02_Solar_Panel_50W' && pPanel > 0) {
        // Lift 50 W hinged solar panel cleanly around its -X chassis hinge in rover's local frame!
        const hingeLocal = new THREE.Vector3(-0.257, 3.337 - 2.954, 0.35 - 0.365);
        const hingeWorld = wheelPivot.clone().add(hingeLocal.applyQuaternion(qPitch));
        const qFlip = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), pPanel * 1.32);
        const relH = m.position.clone().sub(hingeWorld).applyQuaternion(qFlip);
        m.position.copy(hingeWorld).add(relH);
        m.quaternion.copy(qPitch).multiply(qFlip);
      }
    });

    // 4) ILSA clears sideways (+X=0.62 m, +Z=0.18 m) BEFORE lowering onto exact GROUND_Y=2.070 (no ramp clip!)
    const ilsa = meshById.get('PAY_03_ILSA');
    if (ilsa) {
      ilsa.position.x = basePos.get('PAY_03_ILSA').x + pIlsaLat * 0.62;
      ilsa.position.y = basePos.get('PAY_03_ILSA').y - pIlsaDrop * 1.390;
      ilsa.position.z = basePos.get('PAY_03_ILSA').z + pIlsaLat * 0.18;
    }
    // 5) ChaSTE probe tip descends to Y=1.970 (10 cm into regolith, matching ISRO spec!)
    const chaste = meshById.get('PAY_02_ChaSTE');
    if (chaste) chaste.position.y = basePos.get('PAY_02_ChaSTE').y - pPay * 0.905;
    // 6) RAMBHA-LP Langmuir boom swings UPWARD (+X right-hand rule) clear of top deck & -X wall!
    const rambha = meshById.get('PAY_01_RAMBHA_LP');
    if (rambha) {
      rotateMeshAroundPivot(rambha, basePos.get('PAY_01_RAMBHA_LP'), new THREE.Vector3(-0.77, 4.04, 0.60), new THREE.Vector3(1, 0, 0), pPay * 1.15);
    }
    return;
  }

  applyVisibilityAndTransforms();
}

// ── Moon Landing Simulator Integration ────────────────────────────────────────
const sim = new MoonLandingSim(
  $('simCanvas2d'),
  {
    alt: $('simAlt'), vy: $('simVy'), vx: $('simVx'),
    fuel: $('simFuel'), tilt: $('simTilt'), thrust: $('simThrust'),
    status: $('simStatus'), throttle: $('simThrottle'), thrLbl: $('simThrLbl'),
    btnTiltL: $('btnTiltL'), btnTiltR: $('btnTiltR'), btnBurn: $('btnBurn'), btnStart: $('btnSimStart'),
  },
  () => UI_STRINGS[state.lang],
  (st) => {
    if (state.tab !== 'sim') return;
    // Mirror live 2D simulator state onto 3D Vikram lander pivoted at footpad plane (Y = GROUND_Y), zero ground clip!
    const rad = -(st.tilt * Math.PI) / 180;
    const px = st.x * 0.08;
    const py = st.y * 0.06;
    const footClear = Math.max(0, 1.28 * Math.abs(Math.sin(rad)) - py);
    rootGroup.rotation.set(0, 0, rad);
    rootGroup.position.set(
      px + GROUND_Y * Math.sin(rad),
      py + footClear + GROUND_Y * (1 - Math.cos(rad)),
      0
    );
    plumeGroup.visible = st.activeEngines > 0;
    plumeGroup.position.copy(rootGroup.position);
    plumeGroup.rotation.copy(rootGroup.rotation);
    plumeGroup.children.forEach((c, i) => {
      c.visible = st.activeEngines === 4 || (st.activeEngines === 2 && (i === 0 || i === 1));
      c.scale.set(1, 0.5 + st.thrustFrac * 1.1, 1);
    });
  }
);

// ── Tabs & UI Event Wiring ────────────────────────────────────────────────────
function switchTab(tabName) {
  state.tab = tabName;
  document.querySelectorAll('.tabbar button').forEach((b) => b.classList.toggle('active', b.dataset.tab === tabName));
  $('animPanel').style.display = tabName === 'animate' ? 'block' : 'none';
  $('simPanel').style.display = tabName === 'sim' ? 'block' : 'none';
  $('tutorPanel').style.display = tabName === 'tutor' ? 'block' : 'none';
  $('modebar').style.display = tabName === 'explore' ? 'flex' : 'none';
  sim.setActive(tabName === 'sim');
  requestAnimationFrame(onResize);

  if (tabName === 'animate') {
    state.animTime = 0;
    state.animPlaying = true;
    $('btnAnimPlay').textContent = '⏸ Pause';
    $('btnAnimPlay').classList.add('active');
    $('animCaption').textContent = UI_STRINGS[state.lang].animCaptions[state.animClip];
    if (state.animClip === 'deploy') {
      camera.position.set(4.1, 3.3, 5.2); controls.target.set(-0.55, 2.75, 1.25); controls.update();
    } else if (state.animClip === 'descent') {
      camera.position.set(5.6, 3.9, 6.2); controls.target.set(-0.65, 3.1, 0); controls.update();
    } else if (state.animClip === 'separate') {
      camera.position.set(6.4, 3.9, 7.6); controls.target.set(-0.7, 2.45, 0); controls.update();
    } else {
      camera.position.set(4.8, 3.6, 5.8); controls.target.set(-0.7, 2.3, 0); controls.update();
    }
    updateMissionAnimation(0, true);
  } else if (tabName === 'sim') {
    camera.position.set(0.2, 4.8, 9.5); controls.target.set(-1.5, 3.4, 0); controls.update();
    sim.reset();
  } else if (tabName === 'tutor') {
    renderQuiz();
  }
  applyVisibilityAndTransforms();
}

document.querySelectorAll('.tabbar button').forEach((b) => {
  b.addEventListener('click', () => switchTab(b.dataset.tab));
});

// Complexity toggle (General / Study / Engineering)
document.querySelectorAll('#compSwitch button').forEach((b) => {
  b.addEventListener('click', () => {
    state.complexity = b.dataset.comp;
    document.querySelectorAll('#compSwitch button').forEach((x) => x.classList.toggle('active', x === b));
    buildPartsTree();
    applyVisibilityAndTransforms();
    renderInspector(state.selectedId ? partById.get(state.selectedId) : null);
  });
});

// View Style toggle (Drawing / 3D-STL / Colored CAD / Real Explainer)
document.querySelectorAll('#viewSwitch button').forEach((b) => {
  b.addEventListener('click', () => {
    state.viewStyle = b.dataset.style;
    document.querySelectorAll('#viewSwitch button').forEach((x) => x.classList.toggle('active', x === b));
    applyViewStyle();
  });
});

// Cutaway, Pull Part, Measure
$('btnCutaway').addEventListener('click', () => {
  state.cutaway = !state.cutaway;
  $('btnCutaway').classList.toggle('active', state.cutaway);
  applyVisibilityAndTransforms();
  buildPartsTree();
});
$('btnPullMode').addEventListener('click', () => {
  state.pullMode = !state.pullMode;
  $('btnPullMode').classList.toggle('active', state.pullMode);
  canvas.style.cursor = state.pullMode ? 'grab' : 'default';
});
$('btnMeasure').addEventListener('click', () => {
  state.measureMode = !state.measureMode;
  $('btnMeasure').classList.toggle('active', state.measureMode);
  clearCaliper();
});

// Search, Show All, Snap Pulled Back
$('partSearch').addEventListener('input', (e) => {
  state.searchQuery = e.target.value;
  buildPartsTree();
});
$('btnShowAll').addEventListener('click', () => {
  state.hiddenIds.clear();
  state.cutaway = false;
  $('btnCutaway').classList.remove('active');
  applyVisibilityAndTransforms();
  buildPartsTree();
});
$('btnSnapAll').addEventListener('click', () => {
  state.pulledOffsets.clear();
  applyVisibilityAndTransforms();
  buildPartsTree();
  renderInspector(state.selectedId ? partById.get(state.selectedId) : null);
});

// "Take apart" slider (0–100%) + "Reassemble all" — strictly preserves camera zoom & part scale!
let explodePending = false;
$('explodeSlider').addEventListener('input', (e) => {
  state.explode = Number(e.target.value) / 100;
  $('explodePct').textContent = `${e.target.value}%`;
  if (!explodePending) {
    explodePending = true;
    requestAnimationFrame(() => {
      explodePending = false;
      applyVisibilityAndTransforms();
    });
  }
});
$('btnReassemble').addEventListener('click', () => {
  state.explode = 0;
  $('explodeSlider').value = '0';
  $('explodePct').textContent = '0%';
  state.pulledOffsets.clear();
  applyVisibilityAndTransforms();
  buildPartsTree();
  renderInspector(state.selectedId ? partById.get(state.selectedId) : null);
});

// Camera Presets
document.querySelectorAll('#camStrip button').forEach((b) => {
  b.addEventListener('click', () => setCameraPreset(b.dataset.cam));
});

// Mobile Drawer Toggles
$('btnMenuLeft').addEventListener('click', () => {
  $('rightDrawer').classList.remove('open');
  $('leftDrawer').classList.toggle('open');
});
$('btnMenuRight').addEventListener('click', () => {
  $('leftDrawer').classList.remove('open');
  $('rightDrawer').classList.toggle('open');
});

// Mission Animation buttons
document.querySelectorAll('#animPanel [data-anim]').forEach((b) => {
  b.addEventListener('click', () => {
    state.animClip = b.dataset.anim;
    state.animTime = 0;
    state.animPlaying = true;
    $('btnAnimPlay').textContent = '⏸ Pause';
    $('btnAnimPlay').classList.add('active');
    document.querySelectorAll('#animPanel [data-anim]').forEach((x) => x.classList.toggle('active', x === b));
    $('animCaption').textContent = UI_STRINGS[state.lang].animCaptions[state.animClip];
    if (state.animClip === 'deploy') {
      camera.position.set(4.1, 3.3, 5.2); controls.target.set(-0.55, 2.75, 1.25); controls.update();
    } else if (state.animClip === 'descent') {
      camera.position.set(5.6, 3.9, 6.2); controls.target.set(-0.65, 3.1, 0); controls.update();
    } else if (state.animClip === 'separate') {
      camera.position.set(6.4, 3.9, 7.6); controls.target.set(-0.7, 2.45, 0); controls.update();
    } else {
      camera.position.set(4.8, 3.6, 5.8); controls.target.set(-0.7, 2.3, 0); controls.update();
    }
    updateMissionAnimation(0, true);
    requestRender(4, true);
  });
});
$('btnAnimPlay').addEventListener('click', () => {
  state.animPlaying = !state.animPlaying;
  $('btnAnimPlay').textContent = state.animPlaying ? '⏸ Pause' : '▶ Play';
  $('btnAnimPlay').classList.toggle('active', state.animPlaying);
  requestRender(2, false);
});
$('btnAnimReset').addEventListener('click', () => {
  state.animTime = 0;
  state.animPlaying = true;
  $('btnAnimPlay').textContent = '⏸ Pause';
  $('btnAnimPlay').classList.add('active');
  updateMissionAnimation(0, true);
  requestRender(4, true);
});
if ($('animScrub')) {
  $('animScrub').addEventListener('pointerdown', () => { window.__scrubActive = true; });
  window.addEventListener('pointerup', () => { window.__scrubActive = false; });
  window.addEventListener('pointercancel', () => { window.__scrubActive = false; });
  $('animScrub').addEventListener('input', (e) => {
    const dur = CLIP_DUR[state.animClip] || 10.0;
    state.animTime = (Number(e.target.value) / 100) * dur;
    state.animPlaying = false;
    $('btnAnimPlay').textContent = '▶ Play';
    $('btnAnimPlay').classList.remove('active');
    updateMissionAnimation(0, true);
    requestRender(4, true);
  });
}

// Render game button text + icon into a crisp non-copyable PNG <img> (zero selectable text on mobile/tablet!)
const _btnImgCache = new Map();
function setImageButtonLabel(btn, text, color, icon) {
  if (!btn) return;
  btn.setAttribute('aria-label', text);
  btn.setAttribute('title', text);
  const key = `${text}|${color}|${icon}`;
  let dataUrl = _btnImgCache.get(key);
  if (!dataUrl) {
    const dpr = 2;
    const font = `700 ${13 * dpr}px "Segoe UI", system-ui, "Noto Sans Devanagari", "Noto Sans Bengali", sans-serif`;
    const measure = document.createElement('canvas').getContext('2d');
    measure.font = font;
    const tw = Math.ceil(measure.measureText(text).width);
    const iw = icon ? 18 * dpr : 0;
    const padX = 6 * dpr;
    const gap = icon ? 5 * dpr : 0;
    const w = Math.max(40, tw + iw + gap + padX * 2);
    const h = 28 * dpr;
    const cv = document.createElement('canvas');
    cv.width = w; cv.height = h;
    const ctx = cv.getContext('2d');
    ctx.font = font;
    ctx.textBaseline = 'middle';
    ctx.fillStyle = color;
    const cy = h / 2 + 0.5;
    let tx = padX;
    if (icon === 'left') {
      ctx.beginPath();
      ctx.moveTo(padX, cy); ctx.lineTo(padX + 12 * dpr, cy - 6 * dpr); ctx.lineTo(padX + 12 * dpr, cy + 6 * dpr);
      ctx.closePath(); ctx.fill();
      tx = padX + iw + gap;
    } else if (icon === 'flame') {
      const fx = padX + 8 * dpr;
      ctx.fillStyle = '#fb923c';
      ctx.beginPath();
      ctx.moveTo(fx, cy - 8 * dpr);
      ctx.bezierCurveTo(fx + 7 * dpr, cy - 2 * dpr, fx + 7 * dpr, cy + 7 * dpr, fx, cy + 8 * dpr);
      ctx.bezierCurveTo(fx - 7 * dpr, cy + 7 * dpr, fx - 7 * dpr, cy - 2 * dpr, fx, cy - 8 * dpr);
      ctx.fill();
      ctx.fillStyle = '#fef08a';
      ctx.beginPath();
      ctx.moveTo(fx, cy - 2 * dpr);
      ctx.bezierCurveTo(fx + 3.5 * dpr, cy + 1 * dpr, fx + 3.5 * dpr, cy + 6 * dpr, fx, cy + 7 * dpr);
      ctx.bezierCurveTo(fx - 3.5 * dpr, cy + 6 * dpr, fx - 3.5 * dpr, cy + 1 * dpr, fx, cy - 2 * dpr);
      ctx.fill();
      ctx.fillStyle = color;
      tx = padX + iw + gap;
    } else if (icon === 'reset') {
      const rx = padX + 8 * dpr;
      ctx.strokeStyle = color;
      ctx.lineWidth = 2.2 * dpr;
      ctx.beginPath(); ctx.arc(rx, cy, 6 * dpr, -Math.PI * 0.25, Math.PI * 1.45); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(rx + 2 * dpr, cy - 8 * dpr); ctx.lineTo(rx + 6 * dpr, cy - 3 * dpr); ctx.lineTo(rx + 0.5 * dpr, cy - 2 * dpr); ctx.closePath(); ctx.fill();
      tx = padX + iw + gap;
    }
    ctx.fillText(text, tx, cy);
    if (icon === 'right') {
      const rx = tx + tw + gap;
      ctx.beginPath();
      ctx.moveTo(rx + 12 * dpr, cy); ctx.lineTo(rx, cy - 6 * dpr); ctx.lineTo(rx, cy + 6 * dpr);
      ctx.closePath(); ctx.fill();
    }
    dataUrl = cv.toDataURL('image/png');
    _btnImgCache.set(key, dataUrl);
  }
  const img = document.createElement('img');
  img.src = dataUrl;
  img.alt = '';
  img.className = 'btn-img';
  img.draggable = false;
  img.setAttribute('aria-hidden', 'true');
  btn.replaceChildren(img);
}

// Language Switch (EN / हिन्दी / বাংলা)
document.querySelectorAll('#langSwitch button').forEach((b) => {
  b.addEventListener('click', () => {
    state.lang = b.dataset.lang;
    document.querySelectorAll('#langSwitch button').forEach((x) => x.classList.toggle('active', x === b));
    updateLanguage();
  });
});

function updateLanguage() {
  const S = UI_STRINGS[state.lang];
  $('t-title').textContent = S.title;
  $('t-subtitle').textContent = S.subtitle;
  $('tab-explore').textContent = `🛰 ${S.tabExplore}`;
  $('tab-animate').textContent = `▶ ${S.tabAnimate}`;
  $('tab-sim').textContent = `🚀 ${S.tabSim}`;
  $('tab-tutor').textContent = `🤖 ${S.tabTutor}`;
  $('lbl-complexity').textContent = S.lblComplexity;
  $('lbl-view').textContent = S.lblView;
  $('btn-comp-general').textContent = S.compGeneral;
  $('btn-comp-study').textContent = S.compStudy;
  $('btn-comp-engineering').textContent = S.compEngineering;
  $('btn-style-drawing').textContent = S.styleDrawing;
  $('btn-style-stl').textContent = S.styleStl;
  $('btn-style-cad').textContent = S.styleCad;
  $('btn-style-real').textContent = S.styleReal;
  $('btnCutaway').textContent = S.cutaway;
  $('btnPullMode').textContent = S.pullPart;
  $('btnMeasure').textContent = S.measure;
  $('partSearch').placeholder = S.searchPh;
  $('btnShowAll').textContent = S.showAll;
  $('btnSnapAll').textContent = S.snapBack;
  $('hudHint').textContent = S.hudHint;
  $('lbl-takeapart').textContent = S.takeApart;
  $('btnReassemble').textContent = S.reassembleAll;
  $('lbl-footer-note').textContent = S.footerNote;
  $('animTitle').textContent = S.animTitle;
  const animBtns = document.querySelectorAll('#animPanel [data-anim]');
  if (animBtns.length === 4) {
    animBtns[0].textContent = S.animLaunch;
    animBtns[1].textContent = S.animSeparate;
    animBtns[2].textContent = S.animDescent;
    animBtns[3].textContent = S.animDeploy;
  }
  $('btnAnimPlay').textContent = state.animPlaying ? `⏸ ${S.animPlay}` : `▶ ${S.animPlay}`;
  $('btnAnimReset').textContent = `↺ ${S.animReset}`;
  $('animCaption').textContent = S.animCaptions[state.animClip];
  $('simTitle').textContent = S.simTitle;
  $('simSimplified').innerHTML = `<b>${S.simNotice.split(':')[0]}:</b> ${S.simNotice.split(':').slice(1).join(':')}`;
  setImageButtonLabel($('btnSimStart'), S.simStart, '#0b0f18', 'reset');
  setImageButtonLabel($('btnTiltL'), S.simTiltL, '#e9eef8', 'left');
  setImageButtonLabel($('btnTiltR'), S.simTiltR, '#e9eef8', 'right');
  setImageButtonLabel($('btnBurn'), S.simBurn, '#e0f2fe', 'flame');
  $('chatInput').placeholder = S.chatPlaceholder;
  $('btnChatSend').textContent = S.chatSend;
  if (welcomeMsgEl) welcomeMsgEl.textContent = S.chatWelcome;
  document.querySelectorAll('#langSwitch button').forEach((x) => x.classList.toggle('active', x.dataset.lang === state.lang));
  const ttabs = document.querySelectorAll('.tutor-tabs button');
  if (ttabs.length === 2) {
    ttabs[0].textContent = S.tutorChatTab;
    ttabs[1].textContent = S.tutorQuizTab;
  }
  buildPartsTree();
  applyVisibilityAndTransforms();
  renderInspector(state.selectedId ? partById.get(state.selectedId) : null);
  sim.updateUI();
  renderQuiz();
}

// ── AI Tutor & Quiz Wiring ────────────────────────────────────────────────────
$('proxyUrl').value = state.proxyUrl;
$('btnSaveProxy').addEventListener('click', () => {
  const raw = $('proxyUrl').value.trim();
  if (raw) {
    try {
      const parsed = new URL(raw);
      const isLocal = parsed.hostname === 'localhost' || parsed.hostname === '127.0.0.1';
      if (parsed.protocol !== 'https:' && !isLocal) {
        addChat('bot', 'Proxy URL must use HTTPS (except localhost). Not saved.');
        return;
      }
    } catch {
      addChat('bot', 'Invalid proxy URL format. Not saved.');
      return;
    }
  }
  state.proxyUrl = raw;
  localStorage.setItem('ch3_proxy_url', state.proxyUrl);
  addChat('bot', state.proxyUrl ? `Proxy saved: ${state.proxyUrl}` : 'Proxy cleared — using built-in secured Cloudflare Worker.');
});

function addChat(role, text) {
  const el = document.createElement('div');
  el.className = `chat-msg ${role}`;
  el.textContent = text;
  $('chatLog').appendChild(el);
  $('chatLog').scrollTop = $('chatLog').scrollHeight;
  return el;
}
const welcomeMsgEl = addChat('bot', UI_STRINGS[state.lang].chatWelcome);

async function askTutor() {
  const q = $('chatInput').value.trim();
  if (!q) return;
  $('chatInput').value = '';
  addChat('user', q);
  const pd = state.selectedId ? partById.get(state.selectedId) : null;
  const endpoint = state.proxyUrl || `${DEFAULT_WORKER_ORIGIN}/api/tutor`;
  let sendBearer = false;
  try { sendBearer = new URL(endpoint).origin === DEFAULT_WORKER_ORIGIN; } catch { sendBearer = false; }
  const sendBtn = $('btnChatSend');
  sendBtn.disabled = true;
  const thinkingEl = document.createElement('div');
  thinkingEl.className = 'chat-msg bot';
  thinkingEl.textContent = state.lang === 'hi' ? 'सोच रहा हूँ…' : (state.lang === 'bn' ? 'ভাবছি…' : 'Thinking…');
  $('chatLog').appendChild(thinkingEl);
  $('chatLog').scrollTop = $('chatLog').scrollHeight;
  try {
    const resp = await fetch(endpoint, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...(sendBearer && state.authToken ? { Authorization: `Bearer ${state.authToken}` } : {}),
      },
      body: JSON.stringify({
        question: q, lang: state.lang, mode: state.complexity,
        selectedPart: pd ? `${pd.label} (${pd.id}, ${pd.accuracy})` : '',
      }),
    });
    const data = await resp.json();
    thinkingEl.remove();
    if (resp.status === 401) {
      sessionStorage.removeItem(SESSION_KEY);
      sessionStorage.removeItem(SESSION_EXP_KEY);
      state.authToken = '';
      showAuthGate(state.lang === 'hi' ? 'सत्र समाप्त हो गया — कृपया फिर से पासवर्ड डालें।' : (state.lang === 'bn' ? 'সেশন শেষ হয়েছে — আবার পাসওয়ার্ড দিন।' : 'Session expired — please re-enter the password.'));
      return;
    }
    addChat('bot', data.answer || data.error || 'Empty proxy response.');
  } catch {
    thinkingEl.remove();
    addChat('bot', `Live AI Tutor unreachable right now. Verified offline answer:\n${offlineTutorReply(q, state.lang, pd)}`);
  } finally {
    sendBtn.disabled = false;
  }
}
$('btnChatSend').addEventListener('click', askTutor);
$('chatInput').addEventListener('keydown', (e) => { if (e.key === 'Enter') askTutor(); });
document.querySelectorAll('#quickPrompts .qp-chip').forEach((chip) => {
  chip.addEventListener('click', () => {
    $('chatInput').value = chip.dataset.q || '';
    askTutor();
  });
});

document.querySelectorAll('.tutor-tabs button').forEach((b) => {
  b.addEventListener('click', () => {
    document.querySelectorAll('.tutor-tabs button').forEach((x) => x.classList.toggle('active', x === b));
    $('tutorChatPane').style.display = b.dataset.ttab === 'chat' ? 'block' : 'none';
    $('tutorQuizPane').style.display = b.dataset.ttab === 'quiz' ? 'block' : 'none';
    if (b.dataset.ttab === 'quiz') renderQuiz();
  });
});

function renderQuiz() {
  const pane = $('tutorQuizPane');
  const qItem = QUIZ_BANK[state.quizIdx % QUIZ_BANK.length];
  const lang = state.lang;
  pane.innerHTML = `
    <div class="quiz-card">
      <div class="quiz-meta">
        <span>Q ${(state.quizIdx % QUIZ_BANK.length) + 1} / ${QUIZ_BANK.length} · ${qItem.level.toUpperCase()}</span>
        <span>Score: ${state.quizScore}</span>
      </div>
      <div class="quiz-q">${qItem.q[lang] || qItem.q.en}</div>
      ${(qItem.opts[lang] || qItem.opts.en).map((opt, i) => `<button class="quiz-opt" data-idx="${i}">${opt}</button>`).join('')}
      <div id="quizExp"></div>
      <button class="sm primary" id="btnNextQ">Next Question →</button>
    </div>`;
  pane.querySelectorAll('.quiz-opt').forEach((btn) => {
    btn.addEventListener('click', () => {
      if (state.quizAnswered) return;
      state.quizAnswered = true;
      const pick = Number(btn.dataset.idx);
      pane.querySelectorAll('.quiz-opt').forEach((o, i) => {
        o.disabled = true;
        if (i === qItem.ans) o.classList.add('correct');
        else if (i === pick) o.classList.add('wrong');
      });
      if (pick === qItem.ans) state.quizScore++;
      $('quizExp').className = 'quiz-exp';
      $('quizExp').textContent = qItem.exp[lang] || qItem.exp.en;
    });
  });
  $('btnNextQ').addEventListener('click', () => {
    state.quizIdx++;
    state.quizAnswered = false;
    renderQuiz();
  });
}

// ── Smart On-Demand Render Loop (0% idle CPU/GPU, 60fps when interacting!) ────
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);
  const isAnimating = state.tab === 'animate' && state.animPlaying;
  const isSimRunning = state.tab === 'sim' && sim.running;
  const camChanged = controls.update();

  if (isAnimating) {
    updateMissionAnimation(dt);
    shadowDirty = true;
    dirtyFrames = Math.max(dirtyFrames, 2);
  }
  if (isSimRunning) {
    sim.step(dt);
    shadowDirty = true;
    dirtyFrames = Math.max(dirtyFrames, 2);
  } else if (state.tab === 'sim') {
    sim.step(dt);
  }

  if (camChanged) dirtyFrames = Math.max(dirtyFrames, 2);
  if (dirtyFrames > 0) {
    if (shadowDirty) {
      renderer.shadowMap.needsUpdate = true;
      shadowDirty = false;
    }
    renderer.render(scene, camera);
    dirtyFrames--;
  }
}

// ── Full-Site Server-Verified Password Gate (ZERO plaintext password in frontend!) ──
const AUTH_TEXT = {
  en: { title: 'Protected Classroom Study System', sub: 'Enter the classroom password to unlock the 3D Vikram, Pragyan & Propulsion Module simulator and AI Tutor.', ph: 'Enter password', btn: 'Unlock Website', bad: 'Incorrect password. Please try again.', err: 'Unable to reach auth server. Check internet connection.' },
  hi: { title: 'पासवर्ड सुरक्षित अध्ययन प्रणाली', sub: '3D विक्रम, प्रज्ञान व प्रोपल्शन मॉड्यूल सिम्युलेटर और AI ट्यूटर खोलने के लिए पासवर्ड दर्ज करें।', ph: 'पासवर्ड लिखें', btn: 'वेबसाइट खोलें', bad: 'गलत पासवर्ड। कृपया फिर से प्रयास करें।', err: 'सत्यापन सर्वर से संपर्क नहीं हो पा रहा।' },
  bn: { title: 'পাসওয়ার্ড সুরক্ষিত অধ্যয়ন ব্যবস্থা', sub: '3D বিক্রম, প্রজ্ঞান ও প্রপালশন মডিউল সিমুলেটর ও AI টিউটর খুলতে পাসওয়ার্ড দিন।', ph: 'পাসওয়ার্ড দিন', btn: 'ওয়েবসাইট খুলুন', bad: 'ভুল পাসওয়ার্ড। আবার চেষ্টা করুন।', err: 'সার্ভারের সাথে সংযোগ করা যাচ্ছে না।' },
};
let appBooted = false;
function bootAppOnce() {
  if (appBooted) {
    $('app').style.visibility = 'visible';
    $('authGate').style.display = 'none';
    updateLanguage();
    if (state.tab === 'sim') sim.setActive(true);
    requestAnimationFrame(onResize);
    return;
  }
  appBooted = true;
  $('app').style.visibility = 'visible';
  $('authGate').style.display = 'none';
  onResize();
  loadAssembly();
  animate();
}
function showAuthGate(msg = '') {
  sim.setActive(false);
  applyAuthLang(state.lang);
  $('authGate').style.display = 'flex';
  $('app').style.visibility = 'hidden';
  $('authError').textContent = msg;
  setTimeout(() => $('authPassword')?.focus(), 80);
}
function applyAuthLang(l) {
  state.lang = l;
  const t = AUTH_TEXT[l] || AUTH_TEXT.en;
  $('authTitle').textContent = t.title;
  $('authSub').textContent = t.sub;
  $('authPassword').placeholder = t.ph;
  $('btnUnlock').textContent = t.btn;
  document.querySelectorAll('.auth-langs button').forEach((b) => b.classList.toggle('active', b.dataset.alang === l));
  document.querySelectorAll('#langSwitch button').forEach((x) => x.classList.toggle('active', x.dataset.lang === l));
}
document.querySelectorAll('.auth-langs button').forEach((b) => {
  b.addEventListener('click', () => applyAuthLang(b.dataset.alang));
});
$('btnTogglePw').addEventListener('click', () => {
  const inp = $('authPassword');
  const show = inp.type === 'password';
  inp.type = show ? 'text' : 'password';
  $('btnTogglePw').setAttribute('aria-label', show ? 'Hide password' : 'Show password');
});
$('btnLockSite').addEventListener('click', () => {
  sessionStorage.removeItem(SESSION_KEY);
  sessionStorage.removeItem(SESSION_EXP_KEY);
  state.authToken = '';
  $('authPassword').value = '';
  showAuthGate();
});
$('authForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const pw = $('authPassword').value;
  if (!pw) return;
  const btn = $('btnUnlock');
  btn.disabled = true;
  $('authError').textContent = '';
  try {
    const resp = await fetch(`${DEFAULT_WORKER_ORIGIN}/api/auth`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ password: pw }),
    });
    const data = await resp.json();
    if (!resp.ok || !data.ok || !data.token) {
      $('authError').textContent = data.error || AUTH_TEXT[state.lang].bad;
      btn.disabled = false;
      return;
    }
    state.authToken = data.token;
    sessionStorage.setItem(SESSION_KEY, data.token);
    sessionStorage.setItem(SESSION_EXP_KEY, String(data.expiresAt || (Date.now() + 86400000)));
    $('authPassword').value = '';
    btn.disabled = false;
    bootAppOnce();
  } catch {
    $('authError').textContent = AUTH_TEXT[state.lang].err;
    btn.disabled = false;
  }
});

// Check existing valid 24h session token on load
const savedExp = Number(sessionStorage.getItem(SESSION_EXP_KEY) || 0);
if (state.authToken && savedExp > Date.now()) {
  bootAppOnce();
} else {
  sessionStorage.removeItem(SESSION_KEY);
  sessionStorage.removeItem(SESSION_EXP_KEY);
  state.authToken = '';
  showAuthGate();
}
