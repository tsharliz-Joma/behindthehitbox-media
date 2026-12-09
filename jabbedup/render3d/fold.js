// Liver shot fold, layered over any guard clip (Idle.fbx). Driven by the hit physics:
//   kf  = fold amount (0 guard, 1 folded; a spring, so it can overshoot a little)
//   kj  = impact compression (spring kicked by the punch, adds extra crunch for a moment)
//   hip = world offset of the hips from being pushed by the fist
// He folds over the hit side and stays on his feet: knees give, hips sit back, right elbow clamps
// down over the liver, guard drops, head goes down, chest heaves.
import * as THREE from 'three';
import { rig } from './rig.js';

export function makeFold(obj, opts = {}) {
  const o = Object.assign({ forward: new THREE.Vector3(0, 0, -1),
    drop: 0.14, back: 0.24, flex: 0.55, crunch: 0.25, head: 0.15, twist: 0.35, kick: 0.30, flare: 1 }, opts);
  const R = rig(obj);
  const UP = new THREE.Vector3(0, 1, 0);
  const f = o.forward.clone().normalize();
  const r = f.clone().cross(UP).normalize();                 // his right
  const flexAxis = UP.clone().cross(f).normalize();          // + bends the top of him toward f
  const toRight = UP.clone().cross(r).normalize();           // + bends the top of him toward his right
  const turnAway = r.clone().cross(f).negate().normalize();  // + turns his right side away from the punch
  const B = {};
  for (const n of ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'LeftFoot', 'RightFoot', 'LeftHand', 'RightHand', 'LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm']) B[n] = R.bone(n);
  return function apply({ kf = 0, kj = 0, hip = null, heaveT = 0 }) {
    obj.updateMatrixWorld(true);
    // guard: right elbow flared off the ribs, which is what leaves the liver open
    if (o.flare > 0) {
      const sh = R.wpos(B.RightArm), hand = R.wpos(B.RightHand).addScaledVector(UP, 0.04 * o.flare);
      const pole = sh.clone().addScaledVector(r, 1).addScaledVector(UP, -0.35).addScaledVector(f, 0.1);
      R.arm('Right', hand, R.wpos(B.RightForeArm).lerp(pole, o.flare));
    }
    if (kf === 0 && kj === 0 && (!hip || hip.lengthSq() === 0)) return;
    const heave = Math.max(0, kf) * Math.sin(heaveT * Math.PI * 2 * 1.2) * 0.035;
    const feet = ['Left', 'Right'].map(s => [s, R.wpos(B[s + 'Foot']), R.wquat(B[s + 'Foot'])]);
    const hp = R.wpos(B.Hips);
    hp.y -= o.drop * kf; hp.addScaledVector(f, -o.back * kf);
    if (hip) hp.add(hip);
    R.setWorldPos(B.Hips, hp);
    for (const [s, T, fq] of feet) R.leg(s, T, fq);
    const w = { Spine: 0.38, Spine1: 0.34, Spine2: 0.28 };
    for (const n in w) {
      R.rotAxis(B[n], toRight, (o.crunch * kf + 0.5 * o.kick * kj) * w[n]);
      R.rotAxis(B[n], flexAxis, (o.flex * kf + o.kick * kj + heave) * w[n]);
      R.rotAxis(B[n], turnAway, o.twist * kf * w[n]);
    }
    R.rotAxis(B.Neck, flexAxis, o.head * kf);
    const kc = THREE.MathUtils.clamp(kf, 0, 1), ka = kc * kc * (3 - 2 * kc);   // arms ease in, no snapping
    if (ka > 0) {
      const sp = R.wpos(B.Spine1), sp2 = R.wpos(B.Spine2);
      const rT = sp.clone().addScaledVector(r, 0.06).addScaledVector(f, 0.20).addScaledVector(UP, 0.10);
      const rPole = R.wpos(B.RightArm).addScaledVector(UP, -1).addScaledVector(r, 0.5).addScaledVector(f, 0.15);
      R.arm('Right', R.wpos(B.RightHand).lerp(rT, ka), R.wpos(B.RightForeArm).lerp(rPole, ka));
      const lT = sp2.clone().addScaledVector(r, -0.16).addScaledVector(f, 0.30).addScaledVector(UP, -0.02);
      const lPole = R.wpos(B.LeftArm).addScaledVector(UP, -1).addScaledVector(r, -0.6);
      R.arm('Left', R.wpos(B.LeftHand).lerp(lT, ka * 0.85), R.wpos(B.LeftForeArm).lerp(lPole, ka * 0.85));
    }
  };
}
