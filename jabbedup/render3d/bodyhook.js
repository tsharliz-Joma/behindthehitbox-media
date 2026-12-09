// Layers on top of Mixamo's lead hook (Boxing_3.fbx). Call apply(t) every frame after mixer.setTime(t).
//   step:   scales the forward step (1 = Mixamo's full step, 0.35 = a short step, 0 = feet planted). Hips follow, legs re-solved.
//   amount: 0 = hook to the head, 1 = hook to the body (level change, lean to the lead side,
//           punching arm angled down to liver height).
import * as THREE from 'three';
import { rig } from './rig.js';

const sstep = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };

export function makeBodyHook(obj, mixer, opts = {}) {
  const o = Object.assign({ rise: [0.10, 0.30], fall: [0.62, 0.95], drive: [0.32, 0.50], drop: 0.14, side: 0.22, fwd: 0.09, shift: 0.04, amount: 1, step: 1, lift: 0.6,
    armIn: [0.06, 0.16], armOut: [0.80, 1.05], pole: [0.25, -1, 0],
    // the rip, relative to the hips (x = lead side, y = up, z = forward), keyed by clip time:
    // swings out wide and low, accelerates in and up along a curve, stops dead on contact at the END of its
    // travel, sinks in a hair, then comes back to guard
    rip: { sink: 0.035, back: 0.70, push: [0.0, 0.035, 0.012],
           // [clip time, x, y, z]; the last key is the contact, at the end of the punch's travel
           keys: [[0.10, 'rest'], [0.22, 0.20, 0.22, 0.36], [0.30, 0.31, 0.12, 0.33], [0.37, 0.29, 0.11, 0.43],
                  [0.43, 0.20, 0.16, 0.56], [0.48, 0.07, 0.29, 0.64]] } }, opts);
  const bone = n => obj.getObjectByName('mixamorig' + n) || obj.getObjectByName('mixamorig:' + n);
  const B = {};
  for (const n of ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'LeftArm', 'LeftForeArm', 'LeftHand', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'RightUpLeg', 'RightLeg', 'RightFoot']) B[n] = bone(n);
  const v = () => new THREE.Vector3(), q = () => new THREE.Quaternion();
  const UP = new THREE.Vector3(0, 1, 0), X = new THREE.Vector3(1, 0, 0), Z = new THREE.Vector3(0, 0, 1);
  const wpos = b => b.getWorldPosition(v());
  const wquat = b => b.getWorldQuaternion(q());
  const rotWorld = (b, d) => {
    const pq = b.parent.getWorldQuaternion(q());
    b.quaternion.premultiply(pq.clone().invert().multiply(d).multiply(pq));
    b.updateMatrixWorld(true);
  };
  const setWorldQuat = (b, wq) => {
    const pq = b.parent.getWorldQuaternion(q());
    b.quaternion.copy(pq.invert().multiply(wq));
    b.updateMatrixWorld(true);
  };
  const RG = rig(obj);
  const solveLeg = (side, T, footQ) => RG.leg(side, T, footQ);
  // rest pose = first frame of the clip
  mixer.setTime(0); obj.updateMatrixWorld(true);
  const rest = { Hips: wpos(B.Hips), Left: wpos(B.LeftFoot), Right: wpos(B.RightFoot), LeftQ: wquat(B.LeftFoot), RightQ: wquat(B.RightFoot) };
  rest.hand = wpos(B.LeftHand).sub(rest.Hips);
  const R = o.rip;
  const KT = R.keys.map(k => k[0]);
  const KP = R.keys.map(k => k[1] === 'rest' ? rest.hand.clone() : new THREE.Vector3(k[1], k[2], k[3]));
  const N = KT.length, tc = KT[N - 1];
  // time-aware tangents so the fist's speed is continuous through every key; it arrives at the contact still accelerating
  const KM = KP.map((p, i) => {
    if (i === 0) return KP[1].clone().sub(p).divideScalar(KT[1] - KT[0]).multiplyScalar(0.5);
    if (i === N - 1) return p.clone().sub(KP[i - 1]).divideScalar(KT[i] - KT[i - 1]).multiplyScalar(1.3);
    return KP[i + 1].clone().sub(KP[i - 1]).divideScalar(KT[i + 1] - KT[i - 1]);
  });
  const contact = KP[N - 1], pushed = contact.clone().add(new THREE.Vector3(...R.push));
  const pathAt = t => {
    if (t <= KT[0]) return KP[0].clone();
    if (t <= tc) {
      let i = 0; while (KT[i + 1] < t) i++;
      const d = KT[i + 1] - KT[i], s = (t - KT[i]) / d, s2 = s * s, s3 = s2 * s;
      return new THREE.Vector3().addScaledVector(KP[i], 2 * s3 - 3 * s2 + 1).addScaledVector(KM[i], d * (s3 - 2 * s2 + s))
        .addScaledVector(KP[i + 1], -2 * s3 + 3 * s2).addScaledVector(KM[i + 1], d * (s3 - s2));
    }
    if (t <= tc + R.sink) { const k = (t - tc) / R.sink; return contact.clone().lerp(pushed, 1 - (1 - k) * (1 - k)); }
    const k = Math.min(1, (t - tc - R.sink) / (R.back - tc - R.sink));
    return pushed.clone().lerp(rest.hand, 1 - Math.pow(1 - k, 2.2));   // snaps straight back off the target
  };
  const solveArm = (T, pole) => RG.arm('Left', T, pole);
  const scaled = (cur, r, kxz, ky) => new THREE.Vector3(r.x + (cur.x - r.x) * kxz, r.y + (cur.y - r.y) * ky, r.z + (cur.z - r.z) * kxz);

  return function apply(t) {
    const k = o.amount * sstep(o.rise[0], o.rise[1], t) * (1 - sstep(o.fall[0], o.fall[1], t));
    if (k <= 0 && o.step === 1) return 0;
    obj.updateMatrixWorld(true);
    const ky = o.step === 1 ? 1 : o.step === 0 ? 0 : Math.max(o.step, o.lift);
    // foot targets: the clip's footwork, scaled down toward the start position
    const feet = ['Left', 'Right'].map(s => [s, scaled(wpos(B[s + 'Foot']), rest[s], o.step, ky), rest[s + 'Q'].clone().slerp(wquat(B[s + 'Foot']), o.step)]);
    // hips: forward travel scaled the same way, plus the level change for the body shot
    const dv = sstep(o.drive[0], o.drive[1], t);
    const hp = scaled(wpos(B.Hips), rest.Hips, o.step, 1);
    hp.y -= o.drop * k * (1 - 0.6 * dv); hp.x += o.shift * k;
    B.Hips.parent.worldToLocal(hp);
    B.Hips.position.copy(hp);
    B.Hips.updateMatrixWorld(true);
    for (const [s, T, fq] of feet) solveLeg(s, T, fq);
    if (k <= 0 && o.amount <= 0) return 0;
    for (const n of ['Spine', 'Spine1', 'Spine2']) {
      rotWorld(B[n], q().setFromAxisAngle(Z, -o.side * k * (1 - 0.5 * dv) / 3));
      rotWorld(B[n], q().setFromAxisAngle(X, o.fwd * k / 3));
    }
    rotWorld(B.Neck, q().setFromAxisAngle(Z, o.side * k * (1 - 0.5 * dv) * 0.7));
    // the rip: fist follows the path in, low and rising, elbow kept down by the ribs
    const wa = o.amount * sstep(o.armIn[0], o.armIn[1], t) * (1 - sstep(o.armOut[0], o.armOut[1], t));
    if (wa > 0) {
      const H = wpos(B.Hips), S = wpos(B.LeftArm);
      const T = wpos(B.LeftHand).lerp(H.clone().add(pathAt(t)), wa);
      const pole = wpos(B.LeftForeArm).lerp(S.clone().add(new THREE.Vector3(...o.pole)), wa);
      solveArm(T, pole);
    }
    return k;
  };
}
