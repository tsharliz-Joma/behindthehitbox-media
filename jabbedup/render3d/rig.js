// Small helpers for layering procedural motion on a Mixamo rig in three.js.
import * as THREE from 'three';

export const sstep = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };

export function rig(obj) {
  const v = () => new THREE.Vector3(), q = () => new THREE.Quaternion();
  const bone = n => obj.getObjectByName('mixamorig' + n) || obj.getObjectByName('mixamorig:' + n);
  const wpos = b => b.getWorldPosition(v());
  const wquat = b => b.getWorldQuaternion(q());
  const rotWorld = (b, d) => {
    const pq = b.parent.getWorldQuaternion(q());
    b.quaternion.premultiply(pq.clone().invert().multiply(d).multiply(pq));
    b.updateMatrixWorld(true);
  };
  const rotAxis = (b, axis, ang) => rotWorld(b, q().setFromAxisAngle(axis, ang));
  const setWorldQuat = (b, wq) => {
    const pq = b.parent.getWorldQuaternion(q());
    b.quaternion.copy(pq.invert().multiply(wq));
    b.updateMatrixWorld(true);
  };
  const setWorldPos = (b, p) => { const l = b.parent.worldToLocal(p.clone()); b.position.copy(l); b.updateMatrixWorld(true); };
  // analytic two bone IK: root -> mid -> end reaches T, with the middle joint (knee/elbow) placed in the
  // plane of the pole. Solved from scratch each call, so it can't flip or jitter when the limb is near straight.
  const twoBone = (root, mid, end, T, pole) => {
    const S = wpos(root), M = wpos(mid), E = wpos(end);
    const a = S.distanceTo(M), b = M.distanceTo(E);
    const toT = T.clone().sub(S); const len = toT.length() || 1e-6; const dir = toT.divideScalar(len);
    const d = THREE.MathUtils.clamp(len, Math.abs(a - b) + 1e-4, a + b - 1e-4);
    const x = (a * a - b * b + d * d) / (2 * d), h = Math.sqrt(Math.max(0, a * a - x * x));
    const pv = (pole || M).clone().sub(S); pv.addScaledVector(dir, -pv.dot(dir));
    if (pv.lengthSq() < 1e-10) pv.copy(Math.abs(dir.y) < 0.9 ? new THREE.Vector3(0, 1, 0) : new THREE.Vector3(1, 0, 0)).addScaledVector(dir, -dir.y);
    pv.normalize();
    const K = S.clone().addScaledVector(dir, x).addScaledVector(pv, h);
    rotWorld(root, q().setFromUnitVectors(M.clone().sub(S).normalize(), K.clone().sub(S).normalize()));
    const M2 = wpos(mid), E2 = wpos(end), Tc = S.clone().addScaledVector(dir, d);
    rotWorld(mid, q().setFromUnitVectors(E2.sub(M2).normalize(), Tc.sub(M2).normalize()));
  };
  // knees: keep the clip's knee direction, nudged forward so a straight leg still has a clear bend plane
  const facing = () => new THREE.Vector3(0, 0, 1).applyQuaternion(obj.getWorldQuaternion(q())).setY(0).normalize();
  const leg = (side, T, footQ, pole) => {
    const kp = pole || wpos(bone(side + 'Leg')).addScaledVector(facing(), 0.04);
    twoBone(bone(side + 'UpLeg'), bone(side + 'Leg'), bone(side + 'Foot'), T, kp);
    if (footQ) setWorldQuat(bone(side + 'Foot'), footQ);
  };
  const arm = (side, T, pole) => twoBone(bone(side + 'Arm'), bone(side + 'ForeArm'), bone(side + 'Hand'), T, pole);
  return { bone, wpos, wquat, rotWorld, rotAxis, setWorldQuat, setWorldPos, twoBone, leg, arm, v, q };
}

// Plays a clip by sampling its tracks straight onto the bones every call.
// (AnimationMixer skips writing values that haven't changed since its last write, so any procedural
// layer applied on top would stack up when the same time is set twice. This always writes.)
export function clipPlayer(obj, clip) {
  const binds = clip.tracks.map(tr => {
    const dot = tr.name.lastIndexOf('.');
    const node = obj.getObjectByName(tr.name.slice(0, dot));
    return node ? { node, prop: tr.name.slice(dot + 1), it: tr.createInterpolant() } : null;
  }).filter(Boolean);
  const setTime = t => {
    for (const b of binds) {
      const v = b.it.evaluate(t);
      if (b.prop === 'quaternion') b.node.quaternion.set(v[0], v[1], v[2], v[3]);
      else if (b.prop === 'position') b.node.position.set(v[0], v[1], v[2]);
      else if (b.prop === 'scale') b.node.scale.set(v[0], v[1], v[2]);
    }
    obj.updateMatrixWorld(true);
  };
  return { setTime, duration: clip.duration };
}

// Blends several clips on one rig. layers = [[clipIndex, time, weight], ...]; the first layer is the base.
// Each later layer is mixed over the result so far by its weight (position lerp, rotation slerp).
export function poseMixer(obj, clips) {
  const players = clips.map(c => clipPlayer(obj, c));
  const nodes = []; obj.traverse(o => { if (o.isBone) nodes.push(o); });
  const P = nodes.map(() => new THREE.Vector3()), Q = nodes.map(() => new THREE.Quaternion());
  const p2 = new THREE.Vector3(), q2 = new THREE.Quaternion();
  return function pose(layers) {
    players[layers[0][0]].setTime(layers[0][1]);
    nodes.forEach((n, i) => { P[i].copy(n.position); Q[i].copy(n.quaternion); });
    for (let l = 1; l < layers.length; l++) {
      const [ci, t, w] = layers[l];
      if (w <= 0) continue;
      players[ci].setTime(t);
      nodes.forEach((n, i) => { P[i].lerp(p2.copy(n.position), w); Q[i].slerp(q2.copy(n.quaternion), w); });
    }
    nodes.forEach((n, i) => { n.position.copy(P[i]); n.quaternion.copy(Q[i]); });
    obj.updateMatrixWorld(true);
  };
}
