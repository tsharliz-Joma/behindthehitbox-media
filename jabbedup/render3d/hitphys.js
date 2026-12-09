// Collision detection against the real skinned body mesh, plus a small spring physics model for hit reactions.
import * as THREE from 'three';

// Samples the skinned surface of a character: unique vertices (1 cm grid in the FBX's own units),
// limited to bones whose names match `keep`. Returns a function that fills world positions.
export function makeSkinSampler(obj, keep = /Spine|Hips|Neck|Head|Shoulder|Arm|Hand/) {
  const meshes = [];
  obj.traverse(o => { if (o.isSkinnedMesh) meshes.push(o); });
  const sets = meshes.map(m => {
    const g = m.geometry, pos = g.attributes.position, si = g.attributes.skinIndex, sw = g.attributes.skinWeight;
    const seen = new Set(), idx = [], ws = [], bs = [], P = [];
    for (let i = 0; i < pos.count; i++) {
      let best = 0, bw = -1;
      for (let k = 0; k < 4; k++) { const w = sw.getComponent(i, k); if (w > bw) { bw = w; best = si.getComponent(i, k); } }
      if (!keep.test(m.skeleton.bones[best].name)) continue;
      const key = Math.round(pos.getX(i)) + ',' + Math.round(pos.getY(i)) + ',' + Math.round(pos.getZ(i));
      if (seen.has(key)) continue;
      seen.add(key); idx.push(best);
      P.push(pos.getX(i), pos.getY(i), pos.getZ(i));
      for (let k = 0; k < 4; k++) { ws.push(sw.getComponent(i, k)); bs.push(si.getComponent(i, k)); }
    }
    // bind space positions
    const bp = new Float32Array(P.length), v = new THREE.Vector3();
    for (let i = 0; i < P.length; i += 3) { v.set(P[i], P[i + 1], P[i + 2]).applyMatrix4(m.bindMatrix); bp[i] = v.x; bp[i + 1] = v.y; bp[i + 2] = v.z; }
    return { m, bp, ws: new Float32Array(ws), bs: new Uint16Array(bs), dom: idx, n: P.length / 3 };
  });
  const total = sets.reduce((a, s) => a + s.n, 0);
  const out = new Float32Array(total * 3), dom = new Array(total);
  const M = new THREE.Matrix4(), tmp = new THREE.Matrix4();
  // fills `out` with world positions of every sampled vertex
  const sample = () => {
    let o = 0;
    for (const s of sets) {
      const bones = s.m.skeleton.bones, inv = s.m.skeleton.boneInverses;
      const pre = new THREE.Matrix4().multiplyMatrices(s.m.matrixWorld, s.m.bindMatrixInverse);
      const mats = bones.map((b, i) => tmp.multiplyMatrices(b.matrixWorld, inv[i]).clone().premultiply(pre).elements);
      for (let i = 0; i < s.n; i++) {
        const x = s.bp[3 * i], y = s.bp[3 * i + 1], z = s.bp[3 * i + 2];
        let X = 0, Y = 0, Z = 0;
        for (let k = 0; k < 4; k++) {
          const w = s.ws[4 * i + k]; if (w === 0) continue;
          const e = mats[s.bs[4 * i + k]];
          X += w * (e[0] * x + e[4] * y + e[8] * z + e[12]);
          Y += w * (e[1] * x + e[5] * y + e[9] * z + e[13]);
          Z += w * (e[2] * x + e[6] * y + e[10] * z + e[14]);
        }
        out[o * 3] = X; out[o * 3 + 1] = Y; out[o * 3 + 2] = Z; dom[o] = bones[s.dom[i]].name; o++;
      }
    }
    return out;
  };
  return { sample, out, dom, total };
}

// Tests an ellipsoid glove (glove3d's main sphere) against sampled points.
// Returns { depth, point, normal, bone } or null. depth is in world units.
const _inv = new THREE.Matrix4(), _p = new THREE.Vector3();
export function gloveContact(glove, sampler, radii = [0.62, 0.52, 0.55], centre = [0.15, 0, 0], pts = null) {
  glove.updateMatrixWorld(true);
  _inv.copy(glove.matrixWorld).invert();
  const sc = new THREE.Vector3(); glove.matrixWorld.decompose(new THREE.Vector3(), new THREE.Quaternion(), sc);
  const rWorld = Math.min(...radii) * sc.x;
  pts = pts || sampler.sample();
  let best = 0, sum = new THREE.Vector3(), n = 0; const votes = {};
  for (let i = 0; i < sampler.total; i++) {
    _p.set(pts[3 * i], pts[3 * i + 1], pts[3 * i + 2]).applyMatrix4(_inv);
    const dx = (_p.x - centre[0]) / radii[0], dy = (_p.y - centre[1]) / radii[1], dz = (_p.z - centre[2]) / radii[2];
    const d2 = dx * dx + dy * dy + dz * dz;
    if (d2 < 1) {
      const depth = (1 - Math.sqrt(d2)) * rWorld;
      if (depth > best) best = depth;
      sum.x += pts[3 * i]; sum.y += pts[3 * i + 1]; sum.z += pts[3 * i + 2]; n++;
      const b = sampler.dom[i].replace('mixamorig', ''); votes[b] = (votes[b] || 0) + 1;
    }
  }
  if (!n) return null;
  const point = sum.divideScalar(n);
  const c = glove.localToWorld(new THREE.Vector3(...centre));
  const bone = Object.entries(votes).sort((a, b) => b[1] - a[1])[0][0];
  return { depth: best, point, normal: point.clone().sub(c).normalize(), bone, count: n };
}

// Sphere (e.g. a head) against sampled points. Returns { depth, point, normal, bone } or null.
export function sphereContact(centre, radius, sampler, pts = null) {
  pts = pts || sampler.sample();
  let best = 0, n = 0; const sum = new THREE.Vector3(); const votes = {};
  const r2 = radius * radius;
  for (let i = 0; i < sampler.total; i++) {
    const dx = pts[3 * i] - centre.x, dy = pts[3 * i + 1] - centre.y, dz = pts[3 * i + 2] - centre.z;
    const d2 = dx * dx + dy * dy + dz * dz;
    if (d2 < r2) {
      const depth = radius - Math.sqrt(d2); if (depth > best) best = depth;
      sum.x += pts[3 * i]; sum.y += pts[3 * i + 1]; sum.z += pts[3 * i + 2]; n++;
      const b = sampler.dom[i].replace('mixamorig', ''); votes[b] = (votes[b] || 0) + 1;
    }
  }
  if (!n) return null;
  const point = sum.divideScalar(n);
  return { depth: best, point, normal: point.clone().sub(centre).normalize(), bone: Object.entries(votes).sort((a, b) => b[1] - a[1])[0][0], count: n };
}
