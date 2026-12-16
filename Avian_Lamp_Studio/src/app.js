import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { PRESETS, SLIDER_SPECS } from './presets.js';
import { buildPreviewData, buildWatertightSTL, R_BOT } from './geometry.js';
import { buildSpiralHybridGcode } from './gcode.js';

// === Custom Beer-Lambert Backlit Translucent PETG Shader ===
const PETG_VERT = /* glsl */`
  attribute float aOverhang;
  varying vec3 vWorldPos;
  varying vec3 vWorldNormal;
  varying float vOverhang;

  void main() {
    vec4 wp = modelMatrix * vec4(position, 1.0);
    vWorldPos = wp.xyz;
    vWorldNormal = normalize(mat3(modelMatrix) * normal);
    vOverhang = aOverhang;
    gl_Position = projectionMatrix * viewMatrix * wp;
  }
`;

const PETG_FRAG = /* glsl */`
  uniform int uMode;           // 0=lit, 1=clay, 2=overhang
  uniform vec3 uBulbPos;       // Three Y-up (0, 88, 0)
  uniform vec3 uBulbColor;     // Kelvin color
  uniform vec3 uWallTint;      // Warm translucent PETG absorption tint
  uniform float uWallThick;    // mm

  varying vec3 vWorldPos;
  varying vec3 vWorldNormal;
  varying float vOverhang;

  void main() {
    vec3 N = normalize(vWorldNormal);
    vec3 V = normalize(cameraPosition - vWorldPos);
    bool isBack = !gl_FrontFacing;
    vec3 Nf = isBack ? -N : N;

    // Mode 2: Overhang Audit Heatmap (<=50 green, 50-55 amber, 55-62 orange 0.82mm, >62 red)
    if (uMode == 2) {
      vec3 cSafe = vec3(0.22, 0.79, 0.51);
      vec3 cWarn = vec3(0.94, 0.71, 0.30);
      vec3 cWide = vec3(0.95, 0.48, 0.22);
      vec3 cBad  = vec3(0.90, 0.30, 0.30);
      vec3 col = cSafe;
      if (vOverhang > 62.0) col = cBad;
      else if (vOverhang > 55.0) col = mix(cWide, cBad, (vOverhang - 55.0) / 7.0);
      else if (vOverhang > 50.0) col = mix(cWarn, cWide, (vOverhang - 50.0) / 5.0);
      else if (vOverhang > 44.0) col = mix(cSafe, cWarn, (vOverhang - 44.0) / 6.0);

      vec3 L1 = normalize(vec3(0.6, 0.8, 0.7));
      vec3 L2 = normalize(vec3(-0.7, 0.3, -0.5));
      float diff = 0.42 + 0.48 * max(dot(Nf, L1), 0.0) + 0.18 * max(dot(Nf, L2), 0.0);
      gl_FragColor = vec4(col * diff, 1.0);
      return;
    }

    // Mode 1: High-Contrast Studio Clay
    if (uMode == 1) {
      vec3 L1 = normalize(vec3(0.55, 0.75, 0.65));
      vec3 L2 = normalize(vec3(-0.65, 0.35, -0.5));
      vec3 L3 = normalize(vec3(0.0, -0.4, 0.8));
      float d1 = max(dot(Nf, L1), 0.0);
      float d2 = max(dot(Nf, L2), 0.0);
      float d3 = max(dot(Nf, L3), 0.0);
      float fres = pow(1.0 - max(dot(Nf, V), 0.0), 3.0);
      vec3 baseCol = vec3(0.84, 0.82, 0.79);
      vec3 col = baseCol * (0.22 + 0.66 * d1 + 0.24 * d2 + 0.10 * d3) + vec3(0.08) * fres;
      gl_FragColor = vec4(col, 1.0);
      return;
    }

    // Mode 0: Physically-based Beer-Lambert Backlit Translucent White PETG
    vec3 toBulb = uBulbPos - vWorldPos;
    float dist = max(25.0, length(toBulb));
    vec3 Lbulb = toBulb / dist;

    // Cosine incidence against outward wall normal determines oblique optical path through PETG rib!
    float cosInc = abs(dot(N, Lbulb));
    float pathLen = uWallThick / max(0.24, cosInc);

    // Beer-Lambert wavelength-dependent attenuation (warmer amber through thicker oblique ribs)
    vec3 sigma = vec3(0.42, 0.66, 1.08);
    vec3 transmittance = exp(-sigma * pathLen);

    // Inverse-square irradiance from internal E14 LED bulb + soft internal bounce scatter
    float invSq = (12500.0) / (dist * dist + 700.0);
    float innerBounce = 0.24 + 0.76 * smoothstep(0.0, 220.0, vWorldPos.y);
    vec3 backlit = uBulbColor * transmittance * (invSq * (0.24 + 0.76 * cosInc) + 0.22 * innerBounce);

    // Inside faces (visible through top opening or cutaway) receive direct bright bulb illumination!
    if (isBack) {
      float directIn = max(dot(Nf, Lbulb), 0.0);
      backlit = uBulbColor * (0.45 + 1.55 * invSq * (0.35 + 0.65 * directIn));
    }

    // Subtle warm ambient studio reflection so rib geometry reads crisply even in dark creases
    vec3 Lkey = normalize(vec3(0.5, 0.85, 0.6));
    float keyDiff = max(dot(Nf, Lkey), 0.0);
    float rim = pow(1.0 - max(dot(Nf, V), 0.0), 2.5);
    vec3 ambient = uWallTint * (0.06 + 0.11 * keyDiff + 0.06 * rim);

    vec3 col = backlit + ambient;
    // ACES-like gentle highlight rolloff
    col = col / (col + vec3(0.58));
    col = pow(col, vec3(1.0 / 1.12));
    gl_FragColor = vec4(col, 1.0);
  }
`;

// === App State ===
const state = {
  presetId: 'falcon',
  engine: 'louver',
  params: {},
  viewMode: 'lit2700',
  cutaway: false,
  spin: true,
  lastMaxOverhang: 55.4,
};

const KELVIN_RGB = {
  lit2200: new THREE.Vector3(1.00, 0.62, 0.24),
  lit2700: new THREE.Vector3(1.00, 0.79, 0.48),
  lit4000: new THREE.Vector3(0.96, 0.96, 1.00),
};

// === Three.js Setup ===
const container = document.getElementById('viewport');
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(34, container.clientWidth / container.clientHeight, 1, 2000);
camera.position.set(0, 170, 520);

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(container.clientWidth, container.clientHeight);
container.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.target.set(0, 98, 0);
controls.minDistance = 160;
controls.maxDistance = 850;
controls.maxPolarAngle = Math.PI * 0.56;

// Studio Lights (for base, socket, bulb, floor)
scene.add(new THREE.AmbientLight(0xffffff, 0.55));
const keyLight = new THREE.DirectionalLight(0xfff1dc, 1.2);
keyLight.position.set(180, 320, 220);
scene.add(keyLight);
const fillLight = new THREE.DirectionalLight(0xa8c0ff, 0.45);
fillLight.position.set(-200, 120, -180);
scene.add(fillLight);

// Subtle dark studio floor + warm glow pool underneath lamp
const floorGeo = new THREE.CircleGeometry(260, 64);
floorGeo.rotateX(-Math.PI / 2);
const floorMat = new THREE.MeshStandardMaterial({ color: 0x15161a, roughness: 0.88, metalness: 0.05 });
const floorMesh = new THREE.Mesh(floorGeo, floorMat);
floorMesh.position.y = -17.4;
scene.add(floorMesh);

const glowPoolLight = new THREE.PointLight(0xffb866, 35, 380, 1.6);
glowPoolLight.position.set(0, 88, 0);
scene.add(glowPoolLight);

// Root group for turntable rotation
const lampGroup = new THREE.Group();
scene.add(lampGroup);

// === Universal Nest_FlushBase_E14 + Internal E14 Socket & LED Bulb ===
const baseGroup = new THREE.Group();
lampGroup.add(baseGroup);

// Seamless Ø98 x 17.4 mm flush dark PETG base cylinder (sits from Y = -17.4 .. 0.0)
const baseMat = new THREE.MeshStandardMaterial({ color: 0x22252b, roughness: 0.48, metalness: 0.12 });
const baseCyl = new THREE.Mesh(new THREE.CylinderGeometry(R_BOT, R_BOT, 17.4, 72), baseMat);
baseCyl.position.y = -8.7;
baseGroup.add(baseCyl);

// Hidden bayonet hub + E14 pedestal (visible in cutaway & top view!)
const hubMat = new THREE.MeshStandardMaterial({ color: 0x2c3038, roughness: 0.5 });
const hubMesh = new THREE.Mesh(new THREE.CylinderGeometry(32.0, 29.4, 8.0, 48), hubMat);
hubMesh.position.y = 4.0;
baseGroup.add(hubMesh);

const socketMat = new THREE.MeshStandardMaterial({ color: 0xddddda, roughness: 0.35 });
const socketMesh = new THREE.Mesh(new THREE.CylinderGeometry(14.5, 16.0, 46.0, 32), socketMat);
socketMesh.position.y = 26.0;
baseGroup.add(socketMesh);

// E14 P45 LED Bulb (Ø45 mm sphere centered at Y = 88 mm!)
const bulbMat = new THREE.MeshBasicMaterial({ color: 0xffe4b5 });
const bulbMesh = new THREE.Mesh(new THREE.SphereGeometry(22.5, 32, 24), bulbMat);
bulbMesh.position.y = 88.0;
baseGroup.add(bulbMesh);

// === Procedural Shade Mesh + Custom Shader Material ===
const shadeUniforms = {
  uMode: { value: 0 },
  uBulbPos: { value: new THREE.Vector3(0, 88, 0) },
  uBulbColor: { value: KELVIN_RGB.lit2700.clone() },
  uWallTint: { value: new THREE.Vector3(0.95, 0.90, 0.82) },
  uWallThick: { value: 0.68 },
};

const shadeMat = new THREE.ShaderMaterial({
  vertexShader: PETG_VERT,
  fragmentShader: PETG_FRAG,
  uniforms: shadeUniforms,
  side: THREE.DoubleSide,
});

let shadeMesh = null;

// === UI Elements ===
const presetGrid = document.getElementById('preset-grid');
const slidersContainer = document.getElementById('sliders-container');
const overhangLegend = document.getElementById('overhang-legend');
const toastEl = document.getElementById('toast');
const btnExportVase = document.getElementById('btn-export-vase');

function showToast(msg) {
  toastEl.textContent = msg;
  toastEl.classList.remove('hidden');
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => toastEl.classList.add('hidden'), 2600);
}

function updateShaderMode() {
  const m = state.viewMode;
  overhangLegend.classList.toggle('hidden', m !== 'overhang');
  if (m === 'clay') {
    shadeUniforms.uMode.value = 1;
    glowPoolLight.intensity = 0;
    bulbMat.color.setHex(0x888888);
  } else if (m === 'overhang') {
    shadeUniforms.uMode.value = 2;
    glowPoolLight.intensity = 0;
    bulbMat.color.setHex(0x888888);
  } else {
    shadeUniforms.uMode.value = 0;
    const rgb = KELVIN_RGB[m] || KELVIN_RGB.lit2700;
    shadeUniforms.uBulbColor.value.copy(rgb);
    glowPoolLight.color.setRGB(rgb.x, rgb.y, rgb.z);
    glowPoolLight.intensity = 42;
    bulbMat.color.setRGB(rgb.x, rgb.y, rgb.z);
  }
}

function rebuildShade() {
  const { geometry, metrics } = buildPreviewData(state.engine, state.params, state.cutaway);
  if (shadeMesh) {
    shadeMesh.geometry.dispose();
    shadeMesh.geometry = geometry;
  } else {
    shadeMesh = new THREE.Mesh(geometry, shadeMat);
    lampGroup.add(shadeMesh);
  }

  // Update Engineering HUD
  document.getElementById('m-dims').textContent =
    `${metrics.dx.toFixed(0)} × ${metrics.dy.toFixed(0)} × ${metrics.dz.toFixed(0)} mm`;

  const ovhEl = document.getElementById('m-overhang');
  const ovhSub = document.getElementById('m-overhang-sub');
  const ovh = metrics.maxOverhang;
  state.lastMaxOverhang = ovh;
  ovhEl.textContent = `${ovh.toFixed(1)}°`;
  ovhEl.className = 'metric-value ' + (ovh <= 50 ? 'status-ok' : ovh <= 55 ? 'status-warn' : ovh <= 62 ? 'status-wide' : 'status-bad');

  const ov68 = Math.max(0, 100 * (1 - 0.20 * Math.tan(ovh * Math.PI / 180) / 0.68));
  const ov82 = Math.max(0, 100 * (1 - 0.20 * Math.tan(ovh * Math.PI / 180) / 0.82));
  ovhSub.textContent = `Peak @ Z=${metrics.maxOverhangZ.toFixed(0)} mm · P99=${metrics.p99Overhang.toFixed(1)}° · Overlap ${ov68.toFixed(0)}% (0.68) / ${ov82.toFixed(0)}% (0.82)`;

  const thEl = document.getElementById('m-throat');
  thEl.textContent = `Ø ${metrics.throatDia.toFixed(1)} mm`;
  thEl.className = 'metric-value ' + (metrics.throatDia >= 85 ? 'status-ok' : metrics.throatDia >= 68 ? 'status-warn' : 'status-bad');
  document.getElementById('m-throat-sub').textContent =
    metrics.throatDia >= 85 ? 'Roomy hand & E14 LED clearance' : 'Tight around Ø45 mm E14 bulb';

  const gEl = document.getElementById('m-glow');
  gEl.textContent = `${metrics.p99OverP50.toFixed(2)}×`;
  gEl.className = 'metric-value ' + (metrics.p99OverP50 <= 2.5 ? 'status-ok' : metrics.p99OverP50 <= 3.1 ? 'status-warn' : 'status-wide');
  document.getElementById('m-glow-sub').textContent =
    metrics.p99OverP50 <= 2.5 ? 'Ultra-even anti-hotspot diffusion' : 'Dramatic warm bulb glow';

  // Slicer recommendation
  const adviceEl = document.getElementById('slicer-advice');
  if (state.engine === 'flower') {
    adviceEl.innerHTML =
      `<strong>Hollow 0.72 mm Scalloped Shell:</strong> ClickLock bayonet (0–2.2 mm) + single unbroken wall at uniform 22–24 mm/s. Use <strong>1.2 mm PETG retract</strong>, vertical 0.4 mm Z-hop (no ramping lift), and <code>avoid_crossing_perimeters=1</code> for whisper-free petal tips.`;
    btnExportVase.disabled = true;
    btnExportVase.textContent = 'SpiralVase N/A (Scalloped Flower Rim)';
  } else if (ovh > 55) {
    adviceEl.innerHTML =
      `<strong>Wide-Bead Rescue (0.82 mm):</strong> Steep localized flare (${ovh.toFixed(1)}°). Keep exact silhouette and slice at <strong>0.82 mm extrusion width</strong> on 0.6 mm nozzle (0.20 mm LH) → jumps overlap to <strong>${ov82.toFixed(0)}%</strong>!`;
    btnExportVase.disabled = false;
    btnExportVase.textContent = 'Download SpiralVase STL (Pure Vase Mode)';
  } else {
    adviceEl.innerHTML =
      `<strong>Standard Photo-Validated PETG:</strong> 0.6 mm nozzle, <strong>0.68 mm width</strong>, 0.20 mm LH, 240/236 °C, 0.94 flow, 20–30% fan, 30 mm/s. Zero overhangs (${ov68.toFixed(0)}% overlap)!`;
    btnExportVase.disabled = false;
    btnExportVase.textContent = 'Download SpiralVase STL (Pure Vase Mode)';
  }

  // Show bulb & socket nicely in cutaway mode
  bulbMesh.visible = true;
  socketMesh.visible = true;
}

function renderPresets() {
  presetGrid.innerHTML = '';
  const visible = PRESETS.filter((pr) => pr.engine === state.engine);
  document.getElementById('preset-count').textContent = `${visible.length} / ${PRESETS.length}`;
  for (const pr of visible) {
    const btn = document.createElement('button');
    btn.className = 'preset-btn' + (pr.id === state.presetId ? ' active' : '');
    btn.innerHTML = `<span class="preset-name">${pr.name}</span><span class="preset-tag">${pr.tag}</span>`;
    btn.addEventListener('click', () => loadPreset(pr.id));
    presetGrid.appendChild(btn);
  }
}

function renderSliders() {
  slidersContainer.innerHTML = '';
  const specs = SLIDER_SPECS[state.engine] || [];
  for (const sp of specs) {
    const val = state.params[sp.key];
    const row = document.createElement('div');
    row.className = 'slider-row';
    const valFmt = (v) => (sp.step < 1 ? Number(v).toFixed(sp.step < 0.1 ? 2 : 1) : Math.round(v)) + sp.unit;
    row.innerHTML = `
      <div class="slider-head">
        <span>${sp.label}</span>
        <span class="slider-val">${valFmt(val)}</span>
      </div>
      <input type="range" min="${sp.min}" max="${sp.max}" step="${sp.step}" value="${val}" />
    `;
    const inp = row.querySelector('input');
    const valEl = row.querySelector('.slider-val');
    inp.addEventListener('input', () => {
      const nv = parseFloat(inp.value);
      state.params[sp.key] = nv;
      valEl.textContent = valFmt(nv);
      rebuildShade();
    });
    slidersContainer.appendChild(row);
  }
}

function loadPreset(id, skipUrl = false) {
  const pr = PRESETS.find((p) => p.id === id) || PRESETS[0];
  state.presetId = pr.id;
  state.engine = pr.engine;
  state.params = { ...pr.params };
  document.querySelectorAll('.engine-tab').forEach((t) => t.classList.toggle('active', t.dataset.engine === state.engine));
  document.getElementById('preset-note').textContent = pr.note;
  renderPresets();
  renderSliders();
  rebuildShade();
  if (!skipUrl && location.hash) history.replaceState(null, '', location.pathname);
}

// === Event Wiring ===
document.querySelectorAll('.engine-tab').forEach((tab) => {
  tab.addEventListener('click', () => {
    const eng = tab.dataset.engine;
    const first = PRESETS.find((p) => p.engine === eng);
    if (first) loadPreset(first.id);
  });
});

document.querySelectorAll('.view-pills .pill').forEach((pill) => {
  pill.addEventListener('click', () => {
    document.querySelectorAll('.view-pills .pill').forEach((p) => p.classList.remove('active'));
    pill.classList.add('active');
    state.viewMode = pill.dataset.mode;
    updateShaderMode();
  });
});

document.getElementById('btn-cutaway').addEventListener('click', (e) => {
  state.cutaway = !state.cutaway;
  e.currentTarget.classList.toggle('active', state.cutaway);
  rebuildShade();
});

document.getElementById('btn-spin').addEventListener('click', (e) => {
  state.spin = !state.spin;
  e.currentTarget.classList.toggle('active', state.spin);
});

document.getElementById('btn-reset').addEventListener('click', () => loadPreset(state.presetId));

document.getElementById('btn-randomize').addEventListener('click', () => {
  const specs = SLIDER_SPECS[state.engine];
  for (const sp of specs) {
    if (sp.key === 'height' || sp.key === 'hValley' || sp.key === 'hTip') continue;
    const u = Math.random();
    const raw = sp.min + u * (sp.max - sp.min);
    state.params[sp.key] = Math.round(raw / sp.step) * sp.step;
  }
  renderSliders();
  rebuildShade();
  showToast('Randomized parameters — check Overhang Audit!');
});

document.getElementById('btn-share').addEventListener('click', async () => {
  const payload = btoa(unescape(encodeURIComponent(JSON.stringify({
    presetId: state.presetId, engine: state.engine, params: state.params,
  }))));
  const url = `${location.origin}${location.pathname}#cfg=${payload}`;
  history.replaceState(null, '', `#cfg=${payload}`);
  try {
    await navigator.clipboard.writeText(url);
    showToast('Design share link copied to clipboard!');
  } catch {
    showToast('Design link updated in URL bar!');
  }
});

function triggerSTLDownload(mode) {
  const resKey = document.getElementById('export-res').value;
  showToast(`Generating watertight ${mode === 'clicklock' ? 'ClickLock' : 'SpiralVase'} STL…`);
  setTimeout(() => {
    const t0 = performance.now();
    const { buffer, triCount } = buildWatertightSTL(state.engine, state.params, mode, resKey);
    const blob = new Blob([buffer], { type: 'application/octet-stream' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    const suffix = mode === 'clicklock' ? 'ClickLock' : 'SpiralVase';
    a.download = `Avian_${state.presetId}_${suffix}.stl`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
    const dt = ((performance.now() - t0) / 1000).toFixed(2);
    showToast(`Exported ${(buffer.byteLength / 1e6).toFixed(1)} MB (${triCount.toLocaleString()} tris) in ${dt}s`);
  }, 40);
}

document.getElementById('btn-export-clicklock').addEventListener('click', () => triggerSTLDownload('clicklock'));
document.getElementById('btn-export-vase').addEventListener('click', () => triggerSTLDownload('vase'));

document.getElementById('btn-export-gcode').addEventListener('click', () => {
  const nozzle = document.getElementById('gc-nozzle').value;
  const widthMode = document.getElementById('gc-width').value;
  showToast('Generating verified CORE One SpiralHybrid G-code…');
  setTimeout(() => {
    try {
      const t0 = performance.now();
      const { gcode, stats } = buildSpiralHybridGcode(state.engine, state.params, {
        nozzle,
        widthMode,
        maxOverhang: state.lastMaxOverhang,
      });
      const blob = new Blob([gcode], { type: 'text/plain;charset=utf-8' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `Avian_${state.presetId}_SpiralHybrid_PETG_COREONE_${stats.nozzle}.gcode`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 5000);
      const dt = ((performance.now() - t0) / 1000).toFixed(2);
      showToast(
        `G-code ready: ${stats.timeStr} · ${stats.grams.toFixed(0)} g · W=${stats.width.toFixed(2)}mm (${(stats.bytes / 1e6).toFixed(1)} MB in ${dt}s)`
      );
    } catch (err) {
      showToast(`G-code blocked: ${err.message}`);
    }
  }, 40);
});

// === Load from URL hash if shared ===
function initFromHashOrDefault() {
  if (location.hash.startsWith('#cfg=')) {
    try {
      const obj = JSON.parse(decodeURIComponent(escape(atob(location.hash.slice(5)))));
      if (obj && obj.engine && obj.params) {
        state.presetId = obj.presetId || 'falcon';
        state.engine = obj.engine;
        state.params = obj.params;
        document.querySelectorAll('.engine-tab').forEach((t) => t.classList.toggle('active', t.dataset.engine === state.engine));
        renderPresets();
        renderSliders();
        rebuildShade();
        return;
      }
    } catch { /* fall through */ }
  }
  loadPreset('falcon', true);
}

updateShaderMode();
initFromHashOrDefault();

// === Resize & Render Loop ===
window.addEventListener('resize', () => {
  camera.aspect = container.clientWidth / container.clientHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(container.clientWidth, container.clientHeight);
});

function animate() {
  requestAnimationFrame(animate);
  if (state.spin) lampGroup.rotation.y += 0.0045;
  controls.update();
  renderer.render(scene, camera);
}
animate();
