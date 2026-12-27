import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import './styles.css';
import { UI_STRINGS } from './i18n.js';
import { getPartKnowledge, offlineTutorReply, QUIZ_BANK } from './data/knowledge.js';
import { MoonLandingSim } from './sim.js';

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
  proxyUrl: localStorage.getItem('ch3_proxy_url') || '',
};

const COMP_RANK = { general: 1, study: 2, engineering: 3 };
const COMP_EXPLODE_SCALE = { general: 0.62, study: 1.0, engineering: 1.38 };
const GROUND_Y = 2.07; // Confirmed CAD ground plane Y in meters (Y-up)

// Exact Y-up hinge/pivot constants (from FreeCAD B-Rep bounding boxes)
const PIVOT_RAMP_INNER = new THREE.Vector3(0, 2.961, 0.895);   // Bay lip hinge
const RAMP_SLOPE_RAD = (26.4 * Math.PI) / 180;                 // Collinear 2-segment slope touching Y=2.070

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
const basePos = new Map();        // id -> THREE.Vector3 (local 0)
const animPos = new Map();        // id -> THREE.Vector3 (offset from animation)
const animRot = new Map();        // id -> THREE.Quaternion or Euler

// ── DOM Helper ────────────────────────────────────────────────────────────────
const $ = (id) => document.getElementById(id);

// ── Three.js Scene Setup ──────────────────────────────────────────────────────
const canvas = $('canvas3d');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'default' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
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
scene.environmentIntensity = 0.82;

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

// Lighting rig (balanced cleanroom / orbital solar key + cool fill + rim)
const hemiLight = new THREE.HemisphereLight(0xdbeafe, 0x334155, 0.95);
scene.add(hemiLight);

const keyLight = new THREE.DirectionalLight(0xfff7e8, 2.25);
keyLight.position.set(5.5, 9.0, 6.5);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(1024, 1024);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 25;
const sd = 4.2;
keyLight.shadow.camera.left = -sd; keyLight.shadow.camera.right = sd;
keyLight.shadow.camera.top = sd; keyLight.shadow.camera.bottom = -sd;
keyLight.shadow.bias = -0.0005;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0x93c5fd, 0.95);
fillLight.position.set(-6.0, 3.0, -4.5);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xfef08a, 0.65);
rimLight.position.set(0, 5.0, -7.0);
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
  tex.repeat.set(8, 8);
  tex.colorSpace = THREE.SRGBColorSpace;
  const mat = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.96, metalness: 0.02 });
  const mesh = new THREE.Mesh(new THREE.CircleGeometry(18, 64), mat);
  mesh.rotation.x = -Math.PI / 2;
  mesh.position.y = GROUND_Y;
  mesh.receiveShadow = true;
  return mesh;
}

function createEnginePlumes() {
  const grp = new THREE.Group();
  const nozzles = [[0.58, 2.52, 0], [-0.58, 2.52, 0], [0, 2.52, 0.58], [0, 2.52, -0.58]];
  const mat = new THREE.MeshBasicMaterial({
    color: 0x7dd3fc, transparent: true, opacity: 0.58, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide
  });
  nozzles.forEach(([x, y, z], i) => {
    const cone = new THREE.Mesh(new THREE.ConeGeometry(0.18, 1.45, 20, 1, true), mat.clone());
    cone.position.set(x, y - 0.72, z);
    cone.rotation.x = Math.PI;
    cone.name = `plume_${i}`;
    grp.add(cone);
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
    const mResp = await fetch('./data/parts_manifest.json');
    manifest = await mResp.json();
    manifest.parts.forEach((p) => partById.set(p.id, p));

    await MeshoptDecoder.ready;
    const loader = new GLTFLoader();
    loader.setMeshoptDecoder(MeshoptDecoder);
    const glbLabel = manifest.web_opt_glb_mb || manifest.web_glb_mb || '?';
    $('loadingText').textContent = `Loading FreeCAD 26.3 PBR GLB (${glbLabel} MB · ${manifest.total_parts} parts)…`;
    const gltf = await new Promise((resolve, reject) => {
      loader.load('./models/chandrayaan3_final_pbr.glb', resolve, (ev) => {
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

        // Share PBR materials across parts w/ identical finish (~18 materials instead of 134!)
        const isChrome = pd.color_key === 'alu_silver' && pd.id.includes('Chrome_Piston');
        const origKey = `${pd.color_key}|${pd.tex_role}|${isChrome ? 'chr' : ''}`;
        let m = sharedOrigCache.get(origKey);
        if (!m) {
          m = obj.material.clone();
          if (pd.tex_role === 'gold_mli') {
            m.metalness = 0.92; m.roughness = 0.23; m.envMapIntensity = 1.45;
            if (m.normalMap) m.normalScale.set(1.35, 1.35);
          } else if (pd.tex_role === 'osr_mirror') {
            m.metalness = 0.88; m.roughness = 0.14; m.envMapIntensity = 1.5;
          } else if (pd.tex_role === 'solar_gaas' || pd.tex_role === 'solar_pm') {
            m.metalness = 0.45; m.roughness = 0.18; m.envMapIntensity = 1.25;
          } else if (isChrome) {
            m.metalness = 0.98; m.roughness = 0.10; m.envMapIntensity = 1.65;
          } else if (pd.color_key === 'titanium') {
            m.metalness = 0.85; m.roughness = 0.28; m.envMapIntensity = 1.2;
          } else if (pd.color_key === 'copper_footpad') {
            m.metalness = 0.65; m.roughness = 0.36; m.envMapIntensity = 1.1;
          } else if (pd.color_key === 'spring_steel' || pd.color_key === 'steel_bolt') {
            m.metalness = 0.88; m.roughness = 0.24; m.envMapIntensity = 1.2;
          } else if (pd.color_key === 'ramp_black' && pd.tex_role === 'ramp_door') {
            m.metalness = 0.18; m.roughness = 0.45; m.envMapIntensity = 0.7;
          }
          // All 134 FreeCAD B-Rep solids verified positive signed volume -> FrontSide cuts shading in HALF!
          m.side = THREE.FrontSide;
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
    scene.background.setHex(0x090f1d);
    scene.environmentIntensity = 0.90;
    hemiLight.intensity = 0.95; keyLight.intensity = 2.25; fillLight.intensity = 0.95; rimLight.intensity = 0.72;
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

    // Keep part scale strictly fixed at 1,1,1!
    mesh.scale.set(1, 1, 1);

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
  const S = UI_STRINGS[state.lang];
  container.innerHTML = '';

  const groups = Object.keys(manifest.groups);
  groups.forEach((gkey) => {
    const items = manifest.parts.filter((p) =>
      p.group === gkey &&
      COMP_RANK[p.complexity] <= COMP_RANK[state.complexity] &&
      (!q || p.label.toLowerCase().includes(q) || p.id.toLowerCase().includes(q) || (p.description || '').toLowerCase().includes(q))
    );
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
  const accCls = pd.accuracy === 'CONFIRMED' ? 'confirmed' : 'estimated';
  const accTxt = pd.accuracy === 'CONFIRMED' ? S.confirmed : S.estimated;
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
  leg:    { pos: [-2.05, 2.42, 2.05], tgt: [-1.05, 2.48, 1.05] },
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
    animPos.get(pd.id).set(0, 0, 0);
    const mesh = meshById.get(pd.id);
    if (mesh) mesh.quaternion.copy(animRot.get(pd.id));
  });
  rootGroup.position.set(0, 0, 0);
  rootGroup.rotation.set(0, 0, 0);
  plumeGroup.visible = false;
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

function updateMissionAnimation(dt) {
  if (state.tab !== 'animate' || !manifest) return;
  if (state.animPlaying) state.animTime += dt;

  resetAnimPose();
  const clip = state.animClip;
  const t = state.animTime;

  if (clip === 'launch') {
    // Gentle orbital turntable showcase
    rootGroup.rotation.y = t * 0.25;
  } else if (clip === 'separate') {
    // 10-second loop: 0..1.5 hold, 1.5..4.5 LVA drops, 4.5..8.5 PM separates downward from Vikram
    const cyc = t % 10.5;
    const pLva = smoothstep(1.2, 4.2, cyc);
    const pPm = smoothstep(4.2, 8.2, cyc);
    manifest.parts.forEach((pd) => {
      const mesh = meshById.get(pd.id);
      if (!mesh) return;
      if (pd.group === '01_LVA_Adapter') animPos.get(pd.id).y = -pLva * 2.2;
      else if (pd.group === '02_Propulsion_Module' || pd.id === 'IMAC_01_Lower_Cylinder' || pd.id === 'IMAC_02_Upper_Cone' || pd.id === 'IMAC_03_Clampband' || pd.id === 'IMAC_04_Lower_Bolts_24x') {
        animPos.get(pd.id).y = -pPm * 1.45 - pLva * 0.05;
      } else {
        animPos.get(pd.id).y = pPm * 0.95;
      }
    });
    applyVisibilityAndTransforms();
    return;
  } else if (clip === 'descent') {
    // 9-second powered descent loop onto lunar regolith (Y = 2.070 m)
    const cyc = t % 9.5;
    const frac = smoothstep(0.0, 6.8, cyc);
    const alt = (1 - frac) * 3.8;
    const tilt = (1 - smoothstep(1.5, 5.5, cyc)) * 0.28;
    rootGroup.position.set(0, alt, 0);
    rootGroup.rotation.z = tilt;
    plumeGroup.visible = cyc < 6.85;
    plumeGroup.position.copy(rootGroup.position);
    plumeGroup.rotation.copy(rootGroup.rotation);
    const flick = 0.85 + Math.sin(t * 48) * 0.16;
    const throttle = (1 - 0.45 * frac) * flick;
    plumeGroup.children.forEach((c) => { c.scale.set(1, throttle, 1); });
    applyVisibilityAndTransforms();
    return;
  } else if (clip === 'deploy') {
    // 14-second deployment loop on lunar surface!
    const cyc = t % 14.0;
    const pRamp1 = smoothstep(0.8, 3.4, cyc);   // Inner ramp tips to 26.4°
    const pRamp2 = smoothstep(1.8, 5.2, cyc);   // Outer door flips open collinearly to touch dust!
    const pRoll  = smoothstep(5.0, 10.5, cyc);  // Pragyan rolls down ramp onto lunar surface!
    const pPanel = smoothstep(9.2, 11.4, cyc);  // 50W solar panel lifts up toward Sun!
    const pPay   = smoothstep(6.0, 10.2, cyc);  // ILSA, ChaSTE & RAMBHA-LP deploy!

    applyVisibilityAndTransforms();

    const r1 = meshById.get('RAMP_01_Seg1_Inner');
    const r2 = meshById.get('RAMP_02_Seg2_Outer_Door');
    if (r1) {
      // Slide out slightly & tilt down 26.4° toward +Z from bay lip!
      const p = PIVOT_RAMP_INNER.clone();
      const bp = basePos.get('RAMP_01_Seg1_Inner').clone().add(new THREE.Vector3(0, 0, pRamp1 * 0.72));
      rotateMeshAroundPivot(r1, bp, p, new THREE.Vector3(1, 0, 0), pRamp1 * RAMP_SLOPE_RAD);
    }
    if (r2) {
      // Unfold outward from vertical (+Y) around hinge H=(0, 2.965, 0.900) through 90° + 26.4° = 116.4°,
      // then extend linearly down the collinear 26.4° ramp past RAMP_01 to touch Y=2.070!
      const hinge = new THREE.Vector3(0, 2.965, 0.900);
      const bp = basePos.get('RAMP_02_Seg2_Outer_Door').clone();
      const rotAng = pRamp2 * (Math.PI / 2 + RAMP_SLOPE_RAD);
      rotateMeshAroundPivot(r2, bp, hinge, new THREE.Vector3(1, 0, 0), rotAng);
      // Translate along the deployed ramp direction (+Z*cos, -Y*sin) so inner edge meets RAMP_01's tip!
      const ext = pRamp2 * 0.86;
      r2.position.z += Math.cos(RAMP_SLOPE_RAD) * ext;
      r2.position.y -= Math.sin(RAMP_SLOPE_RAD) * ext;
    }

    // Pragyan rolls down ramp (0..0.72 -> ramp exit; 0.72..1.0 -> flat lunar dust!)
    const pragIds = ['PRAG_01_Chassis_Payloads', 'PRAG_02_Solar_Panel_50W', 'PRAG_03_Rocker_Bogie', 'PRAG_04_Wheels_6x'];
    const dz = pRoll <= 0.72 ? (pRoll / 0.72) * 2.18 : 2.18 + ((pRoll - 0.72) / 0.28) * 1.15;
    const dy = pRoll <= 0.72 ? -dz * Math.tan(RAMP_SLOPE_RAD) * 0.83 : -0.89;
    const pitch = pRoll <= 0.12 ? (pRoll / 0.12) * RAMP_SLOPE_RAD : (pRoll >= 0.65 ? RAMP_SLOPE_RAD * (1 - smoothstep(0.65, 0.80, pRoll)) : RAMP_SLOPE_RAD);

    pragIds.forEach((id) => {
      const m = meshById.get(id);
      if (!m) return;
      const bp = basePos.get(id).clone();
      m.position.set(bp.x, bp.y + dy + (pRoll > 0.08 ? 0.02 : 0), bp.z + dz);
      m.rotation.set(pitch, 0, 0);
      if (id === 'PRAG_02_Solar_Panel_50W' && pPanel > 0) {
        // Flip hinged 50 W solar panel up ~78° around its -X edge toward sunlight!
        const pivotX = -0.2525;
        const pW = new THREE.Vector3(pivotX, 3.34 + dy, 0.35 + dz);
        const rel = m.position.clone().sub(pW);
        const qFlip = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), pPanel * 1.32);
        const qPitch = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), pitch);
        rel.applyQuaternion(qFlip);
        m.position.copy(pW).add(rel);
        m.quaternion.copy(qPitch).multiply(qFlip);
      }
    });

    // ILSA lowers onto lunar regolith (-Y)
    const ilsa = meshById.get('PAY_03_ILSA');
    if (ilsa) {
      ilsa.position.y = basePos.get('PAY_03_ILSA').y - pPay * 1.39;
    }
    // ChaSTE thermal probe extends down into the lunar soil!
    const chaste = meshById.get('PAY_02_ChaSTE');
    if (chaste) {
      chaste.position.y = basePos.get('PAY_02_ChaSTE').y - pPay * 0.90;
    }
    // RAMBHA-LP Langmuir boom swings outward!
    const rambha = meshById.get('PAY_01_RAMBHA_LP');
    if (rambha) {
      rotateMeshAroundPivot(rambha, basePos.get('PAY_01_RAMBHA_LP'), new THREE.Vector3(-0.77, 4.04, 0.60), new THREE.Vector3(1, 0, 0), -pPay * 1.15);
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
    // Mirror live 2D simulator state directly onto the real 3D Vikram lander!
    rootGroup.position.set(st.x * 0.08, st.y * 0.06, 0);
    rootGroup.rotation.set(0, 0, -(st.tilt * Math.PI) / 180);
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

  if (tabName === 'animate') {
    state.animTime = 0;
    state.animPlaying = true;
    $('animCaption').textContent = UI_STRINGS[state.lang].animCaptions[state.animClip];
    if (state.animClip === 'deploy') {
      camera.position.set(3.8, 3.3, 4.9); controls.target.set(0, 2.7, 1.3); controls.update();
    }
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
    document.querySelectorAll('#animPanel [data-anim]').forEach((x) => x.classList.toggle('active', x === b));
    $('animCaption').textContent = UI_STRINGS[state.lang].animCaptions[state.animClip];
    if (state.animClip === 'deploy') {
      camera.position.set(3.8, 3.3, 4.9); controls.target.set(0, 2.7, 1.3); controls.update();
    } else if (state.animClip === 'descent') {
      camera.position.set(5.2, 4.1, 6.2); controls.target.set(0, 3.1, 0); controls.update();
    } else {
      setCameraPreset('iso');
    }
    applyVisibilityAndTransforms();
  });
});
$('btnAnimPlay').addEventListener('click', () => { state.animPlaying = !state.animPlaying; });
$('btnAnimReset').addEventListener('click', () => { state.animTime = 0; state.animPlaying = true; });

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
  $('btnAnimPlay').textContent = `▶ ${S.animPlay}`;
  $('btnAnimReset').textContent = `↺ ${S.animReset}`;
  $('animCaption').textContent = S.animCaptions[state.animClip];
  $('simTitle').textContent = S.simTitle;
  $('simSimplified').innerHTML = `<b>${S.simNotice.split(':')[0]}:</b> ${S.simNotice.split(':').slice(1).join(':')}`;
  $('btnSimStart').textContent = S.simStart;
  $('btnTiltL').textContent = `◄ ${S.simTiltL}`;
  $('btnTiltR').textContent = `${S.simTiltR} ►`;
  $('btnBurn').textContent = `🔥 ${S.simBurn}`;
  $('chatInput').placeholder = S.chatPlaceholder;
  $('btnChatSend').textContent = S.chatSend;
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
  state.proxyUrl = $('proxyUrl').value.trim();
  localStorage.setItem('ch3_proxy_url', state.proxyUrl);
  addChat('bot', state.proxyUrl ? `Proxy saved: ${state.proxyUrl}` : 'Proxy cleared — using offline verified FAQ mode.');
});

function addChat(role, text) {
  const el = document.createElement('div');
  el.className = `chat-msg ${role}`;
  el.textContent = text;
  $('chatLog').appendChild(el);
  $('chatLog').scrollTop = $('chatLog').scrollHeight;
}
addChat('bot', UI_STRINGS.en.chatWelcome);

async function askTutor() {
  const q = $('chatInput').value.trim();
  if (!q) return;
  $('chatInput').value = '';
  addChat('user', q);
  const pd = state.selectedId ? partById.get(state.selectedId) : null;
  if (!state.proxyUrl) {
    addChat('bot', offlineTutorReply(q, state.lang, pd));
    return;
  }
  try {
    const resp = await fetch(state.proxyUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        question: q, lang: state.lang, mode: state.complexity,
        selectedPart: pd ? `${pd.label} (${pd.id}, ${pd.accuracy})` : '',
      }),
    });
    const data = await resp.json();
    addChat('bot', data.answer || data.error || 'Empty proxy response.');
  } catch (err) {
    addChat('bot', `Proxy unreachable (${err.message}). Fallback:\n${offlineTutorReply(q, state.lang, pd)}`);
  }
}
$('btnChatSend').addEventListener('click', askTutor);
$('chatInput').addEventListener('keydown', (e) => { if (e.key === 'Enter') askTutor(); });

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

onResize();
loadAssembly();
animate();
