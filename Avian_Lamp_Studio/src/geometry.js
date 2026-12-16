import * as THREE from 'three';

// Universal Ø98 mm Flush Bayonet Interface (exact match to Nest_FlushBase_E14!)
export const R_BOT = 49.0;
export const SHADE_BORE_R = 32.60;
export const SHADE_TAB_INNER_R = 30.05;
export const SHADE_TAB_THICK = 2.20;
export const LUGS_COUNT = 3;
export const TAB_START_DEG = 5.40;
export const TAB_WIDTH_DEG = 21.60;
export const FLOWER_WALL_THICK = 0.72;

const TWO_PI = Math.PI * 2.0;

function smoothstep(e0, e1, x) {
  const t = Math.max(0.0, Math.min(1.0, (x - e0) / (e1 - e0)));
  return t * t * (3.0 - 2.0 * t);
}

function modPos(a, b) {
  return ((a % b) + b) % b;
}

// Deterministic Mulberry32 PRNG for reproducible organic rib heights
export function makeRibHeights(nRibs, aMin, aMax, seed) {
  let a = (seed | 0) + 0x6d2b79f5;
  const arr = new Float32Array(nRibs);
  for (let i = 0; i < nRibs; i++) {
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    const u = ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    a = (a + 0x6d2b79f5) | 0;
    arr[i] = aMin + u * (aMax - aMin);
  }
  return arr;
}

function catmullRomEval(pts, u) {
  if (u <= pts[0][0]) return pts[0][1];
  if (u >= pts[pts.length - 1][0]) return pts[pts.length - 1][1];
  let i = 0;
  while (i < pts.length - 2 && u > pts[i + 1][0]) i++;
  const p0 = pts[Math.max(0, i - 1)];
  const p1 = pts[i];
  const p2 = pts[i + 1];
  const p3 = pts[Math.min(pts.length - 1, i + 2)];
  const t = (u - p1[0]) / Math.max(1e-9, p2[0] - p1[0]);
  const t2 = t * t;
  const t3 = t2 * t;
  return 0.5 * (
    (2.0 * p1[1]) +
    (-p0[1] + p2[1]) * t +
    (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * t2 +
    (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * t3
  );
}

function evalOrganicRibs(alphaMod, t, ribHeights, aOrganic, topKeep = 0.45) {
  const nRibs = ribHeights.length;
  const u = (alphaMod / TWO_PI) * nRibs;
  const k = Math.floor(u) % nRibs;
  const f = u - Math.floor(u);
  const ribEnv = smoothstep(0.0, 0.065, t) * (topKeep + (1.0 - topKeep) * Math.pow(Math.sin(Math.PI * t), 0.75));
  const rRibs = ribEnv * ribHeights[k] * 0.5 * (1.0 - Math.cos(TWO_PI * f));
  const rOrg = ribEnv * aOrganic * (
    0.55 * Math.cos(23.0 * alphaMod + 0.3) +
    0.30 * Math.cos(47.0 * alphaMod + 1.7) +
    0.15 * Math.cos(71.0 * alphaMod + 2.5)
  );
  return rRibs + rOrg;
}

const SWIFT_CTRL = [
  [0.00, R_BOT], [0.05, R_BOT + 3.0], [0.16, 61.0], [0.32, 60.0],
  [0.55, 57.8], [0.75, 62.0], [0.86, 64.0], [0.94, 60.8], [1.00, 56.5],
];

/**
 * Evaluate outer surface (r, z) in mm for any of the 3 engines at (theta, t in [0, 1]).
 */
export function evalSurface(engine, theta, t, p, ribHeights) {
  if (engine === 'louver') {
    const H = p.height;
    const tB = Math.pow(t, p.bellyShift);
    const rBase = R_BOT + (p.rTop - R_BOT) * t + p.rBelly * Math.pow(Math.sin(Math.PI * tB), 1.05) * smoothstep(0.0, 0.22, t);
    const env = Math.pow(Math.sin(Math.PI * t), 0.9);
    const phi = (p.twistDeg * Math.PI / 180.0) * t;
    const alpha = modPos(theta - phi, TWO_PI);

    const c3 = Math.cos(p.nMacro * alpha);
    const c3Eff = 2.0 * Math.pow(0.5 * (1.0 + c3), p.lobeAsymmetry) - 1.0;
    const rMacro = p.aMacro * env * c3Eff;

    const bulbBand = Math.exp(-Math.pow((t - 0.35) / 0.24, 2));
    const troughW = Math.max(0.0, -c3);
    const locBoost = 1.0 + p.bulbBandBoost * bulbBand + p.troughBoost * troughW * (0.35 + 0.65 * bulbBand);

    const nRibs = ribHeights.length;
    const u = (alpha / TWO_PI) * nRibs;
    const k = Math.floor(u) % nRibs;
    const f = u - Math.floor(u);
    const prof = Math.pow(0.5 * (1.0 - Math.cos(TWO_PI * f)), p.ribSharp);
    const rRibsVar = locBoost * ribHeights[k] * prof;
    const rOrganic = p.aOrganic * (
      0.55 * Math.cos(23.0 * alpha + 0.3) +
      0.30 * Math.cos(47.0 * alpha + 1.7) +
      0.15 * Math.cos(71.0 * alpha + 2.5)
    );
    const ribEnv = smoothstep(0.0, 0.055, t);
    return [rBase + rMacro + ribEnv * (rRibsVar + rOrganic), t * H];
  }

  if (engine === 'flower') {
    const nP = Math.round(p.nPetals);
    const kPer = p.kPerPetal;
    const thP = modPos(theta + Math.PI / 6.0, TWO_PI);
    const uP = (thP / TWO_PI) * nP;
    const fracP = uP - Math.floor(uP);
    const phiP = (fracP - 0.5) * TWO_PI;
    const cP = 0.5 * (1.0 + Math.cos(phiP));

    const bS1 = p.bellyS1 ?? 0.20;
    const bPow = p.bellyPow ?? 0.78;
    const pS1 = p.petalS1 ?? 0.16;
    const wS1 = p.wrinkS1 ?? 0.06;

    const rBase =
      R_BOT +
      (p.rTop - R_BOT) * Math.pow(t, 1.05) * smoothstep(0.0, pS1, t) +
      p.rBelly * Math.pow(Math.sin(Math.PI * Math.pow(t, bPow)), 1.15) * smoothstep(0.0, bS1, t) +
      p.tipCurl * Math.pow(smoothstep(0.55, 1.0, t), 1.35);

    const petalEnv = smoothstep(0.0, pS1, t) * (0.40 + 0.60 * Math.pow(t, 0.75));
    const wrinkEnv = smoothstep(0.0, wS1, t) * (1.0 - 0.75 * smoothstep(0.95, 1.0, t));
    const rPetal = p.aPetal * petalEnv * (Math.pow(cP, 0.65) * 2.0 - 1.0);

    const absPhi = Math.abs(phiP);
    const wGrade = 1.0 + 1.8 * (0.30 + 0.70 * Math.pow(cP, 0.75));
    const sAbs = Math.sqrt(absPhi * absPhi + 0.015) - Math.sqrt(0.015);
    const phase = kPer * sAbs - p.chevron * Math.PI * Math.pow(t, 1.05);
    const rWrinkle = wrinkEnv * wGrade * (0.5 * (1.0 - Math.cos(phase)) + 0.08 * (1.0 - Math.cos(2.0 * phase)));

    const hLocal = p.hValley + (p.hTip - p.hValley) * Math.pow(cP, p.tipPow);
    const z = t * (p.hValley + (hLocal - p.hValley) * smoothstep(0.14, 1.0, t));
    return [rBase + rPetal + rWrinkle, z];
  }

  // Engine 1: Spiral & Organic Silk (all 7 bird subtypes + fully live parametric sliders)
  const H = p.height;
  const z = t * H;
  const sub = p.subType || 'owl';
  const twistRad = p.twistDeg * Math.PI / 180.0;
  const s = t * t * (3.0 - 2.0 * t);

  if (sub === 'swift') {
    const rBaseCtrl = catmullRomEval(SWIFT_CTRL, t);
    const rEnv = rBaseCtrl + (p.rTop - 56.5) * t + (p.rBelly - 12.0) * Math.sin(Math.PI * t) * smoothstep(0.0, 0.25, t);
    const phi = twistRad * (0.42 * t + 0.58 * s);
    const alpha = modPos(theta - phi, TWO_PI);
    const fadeIn = smoothstep(0.0, 0.12, t);
    const topFade = 1.0 - 0.70 * smoothstep(0.86, 1.0, t);
    const rMacro = p.aMacro * fadeIn * topFade * (
      0.82 * Math.cos(p.nMacro * alpha) + 0.18 * Math.cos(2.0 * p.nMacro * alpha - 0.25)
    );
    return [rEnv + rMacro + evalOrganicRibs(alpha, t, ribHeights, p.aOrganic, 0.45), z];
  }

  if (sub === 'heron') {
    let rEnv = R_BOT + (p.rBelly * Math.sin(Math.PI * Math.pow(t, 0.90)) + (p.rTop - R_BOT) * t) * smoothstep(0.0, 0.24, t);
    const taper = smoothstep(0.76, 1.0, t);
    rEnv = rEnv * (1.0 - 0.12 * taper) + p.rTop * (0.12 * taper);
    const ampEnv = smoothstep(0.0, 0.24, t) * (1.0 - 0.72 * smoothstep(0.82, 1.0, t));
    const phi = twistRad * (0.38 * t + 0.62 * s);
    const alpha = modPos(theta - phi, TWO_PI);
    const aN = p.nMacro * alpha;
    const wave = p.aMacro * ampEnv * (0.82 * Math.cos(aN) + 0.14 * Math.cos(2 * aN - 0.30) + 0.04 * Math.cos(3 * aN - 0.60));
    return [rEnv + wave + evalOrganicRibs(alpha, t, ribHeights, p.aOrganic, 0.45), z];
  }

  if (sub === 'albatross') {
    const rEnv = R_BOT +
      p.rBelly * Math.sin(Math.PI * Math.pow(t, 0.86)) * smoothstep(0.0, 0.26, t) +
      (p.rTop - R_BOT) * smoothstep(0.0, 0.38, t) * (1.0 - 0.35 * smoothstep(0.76, 1.0, t));
    const ampEnv = smoothstep(0.0, 0.22, t) * (1.0 - 0.55 * smoothstep(0.86, 1.0, t));
    const sway = 0.50 * Math.sin(1.65 * Math.PI * t - 0.35) + (twistRad / 2.6) * t;
    const alpha = modPos(theta - sway, TWO_PI);
    const lobe = p.aMacro * ampEnv * Math.cos(p.nMacro * alpha);
    const ripple = 1.9 * ampEnv * Math.sin(2.5 * Math.PI * t + 0.85 * Math.cos(2.0 * theta - 0.7 * t));
    return [rEnv + lobe + ripple + evalOrganicRibs(alpha, t, ribHeights, p.aOrganic, 0.45), z];
  }

  if (sub === 'swan') {
    const rEnv = R_BOT + p.rBelly * Math.sin(Math.PI * Math.pow(t, 0.78)) * smoothstep(0.0, 0.26, t) + (p.rTop - R_BOT) * smoothstep(0.0, 0.32, t);
    const ampEnv = smoothstep(0.0, 0.22, t) * (1.0 - 0.40 * smoothstep(0.86, 1.0, t));
    const phi = twistRad * Math.pow(t, 1.20);
    const alpha = modPos(theta - phi, TWO_PI);
    const aN = p.nMacro * alpha;
    const petals = p.aMacro * ampEnv * (0.70 * Math.cos(aN) + 0.23 * Math.cos(2 * aN - 0.62) + 0.07 * Math.cos(3 * aN - 1.24));
    return [rEnv + petals + evalOrganicRibs(alpha, t, ribHeights, p.aOrganic, 0.45), z];
  }

  if (sub === 'crane') {
    const rEnv = R_BOT +
      (p.rBelly * smoothstep(0.0, 0.26, t) + 3.0 * Math.sin(Math.PI * t) + (p.rTop - 60.0) * t) *
      (1.0 - 0.10 * smoothstep(0.82, 1.0, t));
    const ampEnv = smoothstep(0.0, 0.22, t) * (1.0 - 0.35 * smoothstep(0.90, 1.0, t));
    const phi = twistRad * (0.32 * t + 0.68 * s);
    const trilobe = p.aMacro * ampEnv * (0.86 * Math.cos(p.nMacro * (theta - phi)) + 0.14 * Math.cos(2 * p.nMacro * (theta - phi)));
    const alphaRibs = modPos(theta + (12.0 * Math.PI / 180.0) * t, TWO_PI);
    return [rEnv + trilobe + evalOrganicRibs(alphaRibs, t, ribHeights, p.aOrganic, 0.50), z];
  }

  if (sub === 'osprey') {
    const rEnv = R_BOT + (p.rTop - R_BOT) * smoothstep(0.0, 0.58, t) + (p.rBelly - 12.5) * Math.sin(Math.PI * t) * smoothstep(0.0, 0.30, t);
    const phi = twistRad * (0.86 * t + 0.14 * s);
    const ampEnv = smoothstep(0.0, 0.34, t) * (1.0 - 0.88 * smoothstep(0.70, 1.0, t));
    const wave1 = p.aMacro * ampEnv * Math.cos(p.nMacro * (theta - phi));
    const wave2 = 0.21 * p.aMacro * ampEnv * Math.cos(2.0 * (theta - 0.55 * phi));
    const alphaRibs = modPos(theta - Math.PI * t, TWO_PI);
    return [rEnv + wave1 + wave2 + evalOrganicRibs(alphaRibs, t, ribHeights, p.aOrganic, 0.45), z];
  }

  // Default / Owl 5-coil plump rope barrel
  const rBase = R_BOT + (p.rTop - R_BOT) * t + p.rBelly * Math.pow(Math.sin(Math.PI * t), 1.15);
  const env = Math.pow(Math.sin(Math.PI * t), 1.30);
  const phi = twistRad * t;
  const alpha = modPos(theta - phi, TWO_PI);
  const c01 = 0.5 * (1.0 + Math.cos(p.nMacro * alpha));
  const cuspEps = 0.03;
  const pShape = p.pShape ?? 0.68;
  const epsT = Math.pow(cuspEps / (1.0 + cuspEps), pShape);
  const cPlump = (Math.pow((c01 + cuspEps) / (1.0 + cuspEps), pShape) - epsT) / (1.0 - epsT);
  const rMacro = p.aMacro * env * (2.0 * cPlump - 1.0);

  const nRibs = ribHeights.length;
  const u = (alpha / TWO_PI) * nRibs;
  const k = Math.floor(u) % nRibs;
  const f = u - Math.floor(u);
  const ribEnv = Math.min(1.0, t / 0.08) * (0.35 + 0.65 * Math.pow(Math.sin(Math.PI * t), 0.7));
  const rRibs = ribEnv * ribHeights[k] * 0.5 * (1.0 - Math.cos(TWO_PI * f));
  const rOrg = ribEnv * p.aOrganic * (
    0.55 * Math.cos(29.0 * alpha + 0.4) +
    0.30 * Math.cos(53.0 * alpha + 1.3) +
    0.15 * Math.cos(83.0 * alpha + 2.1)
  );
  return [rBase + rMacro + rRibs + rOrg, z];
}

/**
 * Build interactive Three.js preview geometry (Y-up in Three.js, mapped from Z-up CAD) +
 * exact printability & Beer-Lambert optical metrics.
 */
export function buildPreviewData(engine, params, cutaway = false, layers = 110, segments = 288) {
  const nRibs = Math.max(12, Math.round(params.nRibs || 60));
  const ribHeights = makeRibHeights(nRibs, params.ribMin ?? 0.7, params.ribMax ?? 2.2, params.ribSeed ?? 17);

  // Evaluate grid [layers+1][segments]
  const rGrid = new Float32Array((layers + 1) * segments);
  const zGrid = new Float32Array((layers + 1) * segments);
  const cosT = new Float32Array(segments);
  const sinT = new Float32Array(segments);
  for (let j = 0; j < segments; j++) {
    const th = (TWO_PI * j) / segments;
    cosT[j] = Math.cos(th);
    sinT[j] = Math.sin(th);
  }

  let minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9, maxZ = 0;
  let minBulbR = 1e9;
  for (let i = 0; i <= layers; i++) {
    const t = i / layers;
    const rowOff = i * segments;
    for (let j = 0; j < segments; j++) {
      const th = (TWO_PI * j) / segments;
      const [r, z] = evalSurface(engine, th, t, params, ribHeights);
      rGrid[rowOff + j] = r;
      zGrid[rowOff + j] = z;
      const x = r * cosT[j];
      const y = r * sinT[j];
      if (x < minX) minX = x;
      if (x > maxX) maxX = x;
      if (y < minY) minY = y;
      if (y > maxY) maxY = y;
      if (z > maxZ) maxZ = z;
      if (z >= 65.0 && z <= 125.0 && r < minBulbR) minBulbR = r;
    }
  }

  // Compute true outward overhang angle per vertex + Beer-Lambert optical samples
  const ovhDeg = new Float32Array((layers + 1) * segments);
  let maxOverhang = 0.0;
  let maxOverhangZ = 0.0;
  const ovhSamples = [];
  const lumSamples = [];
  const bulbZ = 88.0;

  for (let i = 0; i <= layers; i++) {
    const rowOff = i * segments;
    const iPrev = Math.max(0, i - 1);
    const iNext = Math.min(layers, i + 1);
    for (let j = 0; j < segments; j++) {
      const r = rGrid[rowOff + j];
      const z = zGrid[rowOff + j];
      const r0 = rGrid[iPrev * segments + j];
      const z0 = zGrid[iPrev * segments + j];
      const r1 = rGrid[iNext * segments + j];
      const z1 = zGrid[iNext * segments + j];
      const dr = r1 - r0;
      const dz = Math.max(1e-4, z1 - z0);
      // Outward flare only (dr > 0) is an overhang on single-wall shades; steep inward > 58 also tracked
      const ang = dr > 0 ? Math.atan2(dr, dz) * (180.0 / Math.PI) : 0.0;
      ovhDeg[rowOff + j] = ang;
      if (z >= 4.0 && z <= maxZ - 3.0) {
        if (ang > maxOverhang) {
          maxOverhang = ang;
          maxOverhangZ = z;
        }
        if ((i & 1) === 0 && (j & 1) === 0) ovhSamples.push(ang);
      }

      // Fast Beer-Lambert optical sampling (every 3rd row/col, mid-body)
      if (i > 4 && i < layers - 2 && (i % 3 === 0) && (j % 3 === 0)) {
        const jPrev = (j + segments - 1) % segments;
        const jNext = (j + 1) % segments;
        const dth = (2.0 * TWO_PI) / segments;
        const drDth = (rGrid[rowOff + jNext] - rGrid[rowOff + jPrev]) / dth;
        const drDz = dr / dz;
        // Normal in cylindrical coords ~(1, -dr/(r*dth), -dr/dz)
        const nLen = Math.sqrt(1.0 + Math.pow(drDth / Math.max(10, r), 2) + drDz * drDz);
        const nr = 1.0 / nLen;
        const nz = -drDz / nLen;
        const dzb = z - bulbZ;
        const dist = Math.sqrt(r * r + dzb * dzb);
        const cosInc = Math.abs((nr * r + nz * dzb) / Math.max(1.0, dist));
        const pathEff = 0.68 / Math.max(0.24, cosInc);
        const lum = (1.0 / (dist * dist)) * Math.exp(-0.55 * pathEff) * (0.35 + 0.65 * cosInc);
        lumSamples.push(lum);
      }
    }
  }

  ovhSamples.sort((a, b) => a - b);
  const p99Overhang = ovhSamples[Math.floor(0.99 * ovhSamples.length)] || 0;
  lumSamples.sort((a, b) => a - b);
  const p50 = lumSamples[Math.floor(0.50 * lumSamples.length)] || 1e-6;
  const p99 = lumSamples[Math.floor(0.99 * lumSamples.length)] || p50;
  const p99OverP50 = p99 / Math.max(1e-9, p50);

  // Build Three.js BufferGeometry (CAD X -> Three X, CAD Z -> Three Y, CAD Y -> Three -Z)
  // Cutaway hides the front half (sin(theta) < 0 in CAD => +Z in Three.js)
  const segCount = cutaway ? Math.floor(segments / 2) : segments;
  const jStart = cutaway ? 0 : 0;
  const vertCount = (layers + 1) * (segCount + 1);
  const positions = new Float32Array(vertCount * 3);
  const overhangAttr = new Float32Array(vertCount);
  const uvs = new Float32Array(vertCount * 2);

  let vi = 0;
  for (let i = 0; i <= layers; i++) {
    const rowOff = i * segments;
    const vCoord = i / layers;
    for (let s = 0; s <= segCount; s++) {
      const j = (jStart + s) % segments;
      const r = rGrid[rowOff + j];
      const z = zGrid[rowOff + j];
      const x = r * cosT[j];
      const y = r * sinT[j];
      positions[vi * 3 + 0] = x;
      positions[vi * 3 + 1] = z;     // Three Y = CAD Z (up)
      positions[vi * 3 + 2] = -y;    // Right-handed mapping
      overhangAttr[vi] = ovhDeg[rowOff + j];
      uvs[vi * 2 + 0] = s / segCount;
      uvs[vi * 2 + 1] = vCoord;
      vi++;
    }
  }

  const indices = [];
  const stride = segCount + 1;
  for (let i = 0; i < layers; i++) {
    for (let s = 0; s < segCount; s++) {
      const a = i * stride + s;
      const b = a + 1;
      const c = (i + 1) * stride + s;
      const d = c + 1;
      indices.push(a, b, d, a, d, c);
    }
  }

  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geometry.setAttribute('uv', new THREE.BufferAttribute(uvs, 2));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();

  // Compute EXACT true surface-normal outward overhang angle = asin(max(0, -normal.y))
  // Matches audit_shade_gcode.py 1:1 even on strongly twisted 200°-360° spiral surfaces!
  const normArr = geometry.getAttribute('normal').array;
  let trueMaxOvh = 0.0;
  let trueMaxOvhZ = 0.0;
  const trueOvhSamples = [];
  for (let v = 0; v < vertCount; v++) {
    const ny = normArr[v * 3 + 1];
    const py = positions[v * 3 + 1];
    const ang = ny < 0 ? Math.asin(Math.min(1.0, -ny)) * (180.0 / Math.PI) : 0.0;
    overhangAttr[v] = ang;
    if (py >= 6.0 && py <= maxZ - 3.0) {
      if (ang > trueMaxOvh) {
        trueMaxOvh = ang;
        trueMaxOvhZ = py;
      }
      if ((v & 3) === 0) trueOvhSamples.push(ang);
    }
  }
  trueOvhSamples.sort((a, b) => a - b);
  const trueP99Ovh = trueOvhSamples[Math.floor(0.99 * trueOvhSamples.length)] || 0;
  geometry.setAttribute('aOverhang', new THREE.BufferAttribute(overhangAttr, 1));

  return {
    geometry,
    metrics: {
      dx: maxX - minX,
      dy: maxY - minY,
      dz: maxZ,
      throatDia: Math.max(0, (minBulbR - 0.72) * 2.0),
      maxOverhang: trueMaxOvh,
      p99Overhang: trueP99Ovh,
      maxOverhangZ: trueMaxOvhZ,
      p99OverP50,
    },
  };
}

function isBayonetTab(thetaDeg) {
  const sector = modPos(thetaDeg, 360.0 / LUGS_COUNT);
  return sector >= TAB_START_DEG && sector <= (TAB_START_DEG + TAB_WIDTH_DEG);
}

/**
 * Generate a 100% watertight binary STL ArrayBuffer directly in the browser!
 * mode = 'clicklock' (hidden Ø98 mm 3-lug bayonet bore at z=0..2.2 mm) or 'vase' (pure closed solid).
 */
export function buildWatertightSTL(engine, params, mode = 'clicklock', resKey = 'standard') {
  const resMap = {
    fast: { layers: 120, segments: 300 },
    standard: { layers: 180, segments: 480 },
    ultra: { layers: 200, segments: 576 },
  };
  let { layers, segments } = resMap[resKey] || resMap.standard;
  // Ensure segments divisible by 3 for exact 3-lug bayonet symmetry
  segments = Math.round(segments / 3) * 3;

  const nRibs = Math.max(12, Math.round(params.nRibs || 60));
  const ribHeights = makeRibHeights(nRibs, params.ribMin ?? 0.7, params.ribMax ?? 2.2, params.ribSeed ?? 17);

  const cosT = new Float32Array(segments);
  const sinT = new Float32Array(segments);
  for (let j = 0; j < segments; j++) {
    const th = (TWO_PI * j) / segments;
    cosT[j] = Math.cos(th);
    sinT[j] = Math.sin(th);
  }

  // Evaluate outer rings
  const rOut = new Float32Array((layers + 1) * segments);
  const zOut = new Float32Array((layers + 1) * segments);
  for (let i = 0; i <= layers; i++) {
    const t = i / layers;
    const rowOff = i * segments;
    for (let j = 0; j < segments; j++) {
      const th = (TWO_PI * j) / segments;
      const [r, z] = evalSurface(engine, th, t, params, ribHeights);
      rOut[rowOff + j] = r;
      zOut[rowOff + j] = z;
    }
  }

  // Collect triangles as flat float array [x0,y0,z0, x1,y1,z1, x2,y2,z2, ...]
  const tris = [];
  const pushTri = (ax, ay, az, bx, by, bz, cx, cy, cz) => {
    tris.push(ax, ay, az, bx, by, bz, cx, cy, cz);
  };
  const ptOut = (i, j) => {
    const r = rOut[i * segments + j];
    return [r * cosT[j], r * sinT[j], zOut[i * segments + j]];
  };

  // 1. Outer side wall (always outward normal)
  for (let i = 0; i < layers; i++) {
    for (let j = 0; j < segments; j++) {
      const jn = (j + 1) % segments;
      const p00 = ptOut(i, j);
      const p01 = ptOut(i, jn);
      const p10 = ptOut(i + 1, j);
      const p11 = ptOut(i + 1, jn);
      pushTri(p00[0], p00[1], p00[2], p01[0], p01[1], p01[2], p11[0], p11[1], p11[2]);
      pushTri(p00[0], p00[1], p00[2], p11[0], p11[1], p11[2], p10[0], p10[1], p10[2]);
    }
  }

  if (mode === 'vase' && engine !== 'flower') {
    // Pure closed solid for Spiral Vase Mode: flat bottom z=0 + flat top z=H
    const topZ = zOut[layers * segments];
    for (let j = 0; j < segments; j++) {
      const jn = (j + 1) % segments;
      const b0 = ptOut(0, j);
      const b1 = ptOut(0, jn);
      pushTri(0, 0, 0, b1[0], b1[1], b1[2], b0[0], b0[1], b0[2]); // -Z normal
      const t0 = ptOut(layers, j);
      const t1 = ptOut(layers, jn);
      pushTri(0, 0, topZ, t0[0], t0[1], t0[2], t1[0], t1[1], t1[2]); // +Z normal
    }
  } else if (engine === 'flower') {
    // Scalloped Flower ClickLock: hollow 0.72 mm normal-compensated shell above z=2.20 mm + solid 3-lug bayonet flange
    const zFlange = SHADE_TAB_THICK;
    const tFlange = zFlange / params.hValley;
    const iFlange = Math.max(2, Math.round(tFlange * layers));

    // Build inner bayonet profile r_inner(j) at z=0 and z=zFlange
    const rBay = new Float32Array(segments);
    for (let j = 0; j < segments; j++) {
      const deg = (360.0 * j) / segments;
      rBay[j] = isBayonetTab(deg) ? SHADE_TAB_INNER_R : SHADE_BORE_R;
    }

    // Bottom annular ring (z=0): rBay -> rOut(0), -Z normal
    for (let j = 0; j < segments; j++) {
      const jn = (j + 1) % segments;
      const o0 = ptOut(0, j), o1 = ptOut(0, jn);
      const i0x = rBay[j] * cosT[j], i0y = rBay[j] * sinT[j];
      const i1x = rBay[jn] * cosT[jn], i1y = rBay[jn] * sinT[jn];
      pushTri(i0x, i0y, 0, o1[0], o1[1], 0, o0[0], o0[1], 0);
      pushTri(i0x, i0y, 0, i1x, i1y, 0, o1[0], o1[1], 0);
      // Inner vertical bayonet bore wall (z=0..zFlange, inward normal)
      pushTri(i0x, i0y, 0, i0x, i0y, zFlange, i1x, i1y, zFlange);
      pushTri(i0x, i0y, 0, i1x, i1y, zFlange, i1x, i1y, 0);
    }

    // Inner hollow shell from i = iFlange .. layers (normal-compensated radial wall thickness)
    const rIn = new Float32Array((layers + 1) * segments);
    const zIn = new Float32Array((layers + 1) * segments);
    const dth = TWO_PI / segments;
    for (let i = iFlange; i <= layers; i++) {
      const rowOff = i * segments;
      for (let j = 0; j < segments; j++) {
        const jP = (j + segments - 1) % segments;
        const jN = (j + 1) % segments;
        const r = rOut[rowOff + j];
        const drDth = (rOut[rowOff + jN] - rOut[rowOff + jP]) / (2.0 * dth);
        const comp = Math.min(1.35, Math.sqrt(1.0 + Math.pow(drDth / Math.max(15.0, r), 2)));
        rIn[rowOff + j] = Math.max(SHADE_BORE_R + 1.0, r - FLOWER_WALL_THICK * comp);
        zIn[rowOff + j] = i === iFlange ? zFlange : zOut[rowOff + j];
      }
    }

    // Horizontal bayonet shelf top at z = zFlange (rBay -> rIn[iFlange], +Z normal)
    for (let j = 0; j < segments; j++) {
      const jn = (j + 1) % segments;
      const bx0 = rBay[j] * cosT[j], by0 = rBay[j] * sinT[j];
      const bx1 = rBay[jn] * cosT[jn], by1 = rBay[jn] * sinT[jn];
      const ix0 = rIn[iFlange * segments + j] * cosT[j], iy0 = rIn[iFlange * segments + j] * sinT[j];
      const ix1 = rIn[iFlange * segments + jn] * cosT[jn], iy1 = rIn[iFlange * segments + jn] * sinT[jn];
      pushTri(bx0, by0, zFlange, ix0, iy0, zFlange, ix1, iy1, zFlange);
      pushTri(bx0, by0, zFlange, ix1, iy1, zFlange, bx1, by1, zFlange);
    }

    // Inner hollow wall (inward normal!)
    for (let i = iFlange; i < layers; i++) {
      for (let j = 0; j < segments; j++) {
        const jn = (j + 1) % segments;
        const a0x = rIn[i * segments + j] * cosT[j], a0y = rIn[i * segments + j] * sinT[j], a0z = zIn[i * segments + j];
        const a1x = rIn[i * segments + jn] * cosT[jn], a1y = rIn[i * segments + jn] * sinT[jn], a1z = zIn[i * segments + jn];
        const b0x = rIn[(i + 1) * segments + j] * cosT[j], b0y = rIn[(i + 1) * segments + j] * sinT[j], b0z = zIn[(i + 1) * segments + j];
        const b1x = rIn[(i + 1) * segments + jn] * cosT[jn], b1y = rIn[(i + 1) * segments + jn] * sinT[jn], b1z = zIn[(i + 1) * segments + jn];
        pushTri(a0x, a0y, a0z, b1x, b1y, b1z, a1x, a1y, a1z);
        pushTri(a0x, a0y, a0z, b0x, b0y, b0z, b1x, b1y, b1z);
      }
    }

    // Scalloped top petal rim cap connecting outer(layers) -> inner(layers) (+Z normal)
    for (let j = 0; j < segments; j++) {
      const jn = (j + 1) % segments;
      const o0 = ptOut(layers, j), o1 = ptOut(layers, jn);
      const ix0 = rIn[layers * segments + j] * cosT[j], iy0 = rIn[layers * segments + j] * sinT[j], iz0 = zIn[layers * segments + j];
      const ix1 = rIn[layers * segments + jn] * cosT[jn], iy1 = rIn[layers * segments + jn] * sinT[jn], iz1 = zIn[layers * segments + jn];
      pushTri(ix0, iy0, iz0, o0[0], o0[1], o0[2], o1[0], o1[1], o1[2]);
      pushTri(ix0, iy0, iz0, o1[0], o1[1], o1[2], ix1, iy1, iz1);
    }
  } else {
    // Solid-body Spiral/Louver ClickLock: solid body with carved 3-lug bayonet pocket at z = 0..2.20 mm!
    const zCeil = SHADE_TAB_THICK;
    const topZ = zOut[layers * segments];
    const rBay = new Float32Array(segments);
    for (let j = 0; j < segments; j++) {
      const deg = (360.0 * j) / segments;
      rBay[j] = isBayonetTab(deg) ? SHADE_TAB_INNER_R : SHADE_BORE_R;
    }

    for (let j = 0; j < segments; j++) {
      const jn = (j + 1) % segments;
      const o0 = ptOut(0, j), o1 = ptOut(0, jn);
      const i0x = rBay[j] * cosT[j], i0y = rBay[j] * sinT[j];
      const i1x = rBay[jn] * cosT[jn], i1y = rBay[jn] * sinT[jn];
      // Bottom annular face (z = 0, -Z normal)
      pushTri(i0x, i0y, 0, o1[0], o1[1], 0, o0[0], o0[1], 0);
      pushTri(i0x, i0y, 0, i1x, i1y, 0, o1[0], o1[1], 0);
      // Inner vertical bayonet bore wall (z = 0..zCeil, inward normal)
      pushTri(i0x, i0y, 0, i0x, i0y, zCeil, i1x, i1y, zCeil);
      pushTri(i0x, i0y, 0, i1x, i1y, zCeil, i1x, i1y, 0);
      // Flat bore ceiling (z = zCeil, -Z normal)
      pushTri(0, 0, zCeil, i1x, i1y, zCeil, i0x, i0y, zCeil);
      // Flat top cap (z = topZ, +Z normal)
      const t0 = ptOut(layers, j), t1 = ptOut(layers, jn);
      pushTri(0, 0, topZ, t0[0], t0[1], t0[2], t1[0], t1[1], t1[2]);
    }
  }

  // Pack standard binary STL
  const triCount = tris.length / 9;
  const buf = new ArrayBuffer(84 + triCount * 50);
  const view = new DataView(buf);
  const hdr = `Avian Lamp Studio (${engine} ${mode}) - Universal Nest Ø98mm`;
  for (let i = 0; i < Math.min(80, hdr.length); i++) view.setUint8(i, hdr.charCodeAt(i));
  view.setUint32(80, triCount, true);

  let offset = 84;
  for (let t = 0; t < triCount; t++) {
    const k = t * 9;
    const ax = tris[k], ay = tris[k + 1], az = tris[k + 2];
    const bx = tris[k + 3], by = tris[k + 4], bz = tris[k + 5];
    const cx = tris[k + 6], cy = tris[k + 7], cz = tris[k + 8];
    const ux = bx - ax, uy = by - ay, uz = bz - az;
    const vx = cx - ax, vy = cy - ay, vz = cz - az;
    let nx = uy * vz - uz * vy;
    let ny = uz * vx - ux * vz;
    let nz = ux * vy - uy * vx;
    const nl = Math.hypot(nx, ny, nz);
    if (nl > 1e-12) { nx /= nl; ny /= nl; nz /= nl; } else { nx = ny = nz = 0; }

    view.setFloat32(offset + 0, nx, true);
    view.setFloat32(offset + 4, ny, true);
    view.setFloat32(offset + 8, nz, true);
    view.setFloat32(offset + 12, ax, true);
    view.setFloat32(offset + 16, ay, true);
    view.setFloat32(offset + 20, az, true);
    view.setFloat32(offset + 24, bx, true);
    view.setFloat32(offset + 28, by, true);
    view.setFloat32(offset + 32, bz, true);
    view.setFloat32(offset + 36, cx, true);
    view.setFloat32(offset + 40, cy, true);
    view.setFloat32(offset + 44, cz, true);
    view.setUint16(offset + 48, 0, true);
    offset += 50;
  }

  return { buffer: buf, triCount };
}
