// Jabbed Up, video 2: the jab. Jabs (Boxing.fbx) and a 1-2 (cross from Boxing_4.fbx) blended on one rig with the
// stance locked, real contact checks against the other fighter (body mesh + gloves), a spring head snap on every
// landed shot and the Head Hit clip layered on the cross.
import { FBXLoader } from 'three/addons/loaders/FBXLoader.js';
import { makeSkinSampler, gloveContact } from '../hitphys.js';
import { rig, sstep, poseMixer } from '../rig.js';

export async function init(THREE, K, ctx, q) {
  const { scene, cam } = ctx;
  const V = THREE.Vector3;
  const W = ctx.r.domElement.width, H = ctx.r.domElement.height;
  K.floor(scene, '#3A2B4B');
  const JAB_HITS = (q.get('jabs') || '1.6,4.0,5.3,6.6,10.2,11.9,14.6,16.9,19.4,20.1,20.8,21.5,22.2,22.9').split(',').map(Number);
  const CROSS_HITS = (q.get('crosses') || '15.0,17.3').split(',').map(Number);
  // long=1: the 63 second TikTok cut. Output time t maps to scene time (tau): a x0.25 replay of the start of the
  // flurry from 23.5 to 31.5, then the scene runs on 8 s behind the output clock with new combos.
  const LONG = q.get('long') === '1';
  const tauOf = t => !LONG ? t : (t < 23.5 ? t : t < 31.5 ? 19.0 + (t - 23.5) * 0.25 : t - 8.0);
  const loader = new FBXLoader();
  const loadRig = async (files, body, glove, gloveD) => {
    const objs = await Promise.all(files.map(f => loader.loadAsync('./assets/anims/' + f)));
    const obj = objs[0];
    const box = new THREE.Box3().setFromObject(obj);
    const s = 2.4 / box.getSize(new V()).y;
    obj.scale.setScalar(s); obj.position.y = -box.min.y * s;
    obj.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true;
      o.material = o.name.includes('Joints') ? K.mat(K.PAL.gold, 0.35, { metalness: 0.3 }) : K.mat(body, 0.4, { clearcoat: 0.6 }); } });
    const gl = {};
    for (const side of ['Left', 'Right']) {
      const g = K.glove3d(glove, gloveD); g.scale.setScalar(13); g.rotation.set(0, 0, Math.PI / 2); g.position.set(0, 9, 2);
      obj.getObjectByName('mixamorig' + side + 'Hand').add(g); gl[side] = g;
    }
    scene.add(obj);
    const clips = objs.map(o => o.animations.find(c => c.duration > 0));
    return { obj, clips, mix: poseMixer(obj, clips), gl, R: rig(obj) };
  };
  // attacker: 0 = jab clip (also the guard), 1 = cross clip. opponent: 0 = idle, 1 = head hit
  const A = await loadRig(['47942b26-Boxing.fbx', 'b5d47f35-Boxing_4.fbx'], '#4C3A5C', K.PAL.glove, K.PAL.gloveD);
  const O = await loadRig(['d947920c-Idle.fbx', '0f8f295c-Head_Hit.fbx'], '#7A8296', K.PAL.teal, K.PAL.tealD);
  const bA = n => A.obj.getObjectByName('mixamorig' + n), bO = n => O.obj.getObjectByName('mixamorig' + n);

  // attacker actions: [clip, segment start, segment end, offset of the impact into the segment]
  // JAB2: the second jab of a double. It starts late in the wind up, so the arm goes back out from half way
  const JAB = [0, 0.12, 0.98, 0.28], JAB2 = [0, 0.28, 0.98, 0.12], CROSS = [1, 0.40, 1.10, 0.30];
  const JAB2_HITS = (q.get('jabs2') || '').split(',').filter(Boolean).map(Number);
  const actions = [...JAB_HITS.map(h => ({ hit: h, c: JAB, glove: 'Left' })), ...JAB2_HITS.map(h => ({ hit: h, c: JAB2, glove: 'Left' })),
    ...CROSS_HITS.map(h => ({ hit: h, c: CROSS, glove: 'Right' }))]
    .map(a => ({ ...a, start: a.hit - a.c[3], end: a.hit - a.c[3] + (a.c[2] - a.c[1]) })).sort((x, y) => x.start - y.start);
  // each clip's own guard (its first frame): feet and hips, so every clip stands in the jab clip's stance
  const rests = A.clips.map((_, i) => { A.mix([[i, 0, 1]]); return { L: A.R.wpos(bA('LeftFoot')), R: A.R.wpos(bA('RightFoot')), H: A.R.wpos(bA('Hips')) }; });
  const layersA = t => {
    const L = [[0, 0, 1]]; const ws = [[0, 1]];
    for (const a of actions) {
      if (t < a.start || t >= a.end) continue;
      const u = a.c[1] + (t - a.start);
      const w = sstep(a.start, a.start + (a.c === CROSS ? 0.2 : 0.1), t) * (1 - sstep(a.end - 0.22, a.end, t));
      L.push([a.c[0], u, w]); ws.push([a.c[0], w]);
    }
    return [L, ws];
  };
  // aim: as a punch extends, swing the whole arm about the shoulder so it finishes on his face
  const aimAt = { point: null };
  const aimArm = (t) => {
    if (!aimAt.point) return;
    for (const a of actions) {
      if (t < a.start || t >= a.end) continue;
      const side = a.glove, S = A.R.wpos(bA(side + 'Arm')), hand = A.R.wpos(bA(side + 'Hand'));
      const reach = hand.distanceTo(S), r0 = a.c === CROSS ? 0.40 : 0.42, r1 = a.c === CROSS ? 0.73 : 0.74;
      const ext = Math.min(1, Math.max(0, (reach - r0) / (r1 - r0)));
      const e = ext * ext * (3 - 2 * ext);
      if (e <= 0) continue;
      const q = new THREE.Quaternion().setFromUnitVectors(hand.clone().sub(S).normalize(), aimAt.point.clone().sub(S).normalize());
      A.R.rotWorld(bA(side + 'Arm'), new THREE.Quaternion().slerp(q, e));
    }
  };
  // right hand home: while a jab is out, hold the right glove where the guard keeps it (long cut, or home=1)
  const HOME_ON = LONG || q.get('home') === '1';
  A.mix([[0, 0, 1]]); A.obj.updateMatrixWorld(true);
  const homeRH = bA('Spine2').worldToLocal(A.R.wpos(bA('RightHand'))), homeRE = bA('Spine2').worldToLocal(A.R.wpos(bA('RightForeArm')));
  const holdHome = t => {
    if (!HOME_ON) return;
    let w = 0;
    for (const a of actions) if (a.c !== CROSS && t >= a.start && t < a.end) w = Math.max(w, sstep(a.start, a.start + 0.12, t) * (1 - sstep(a.end - 0.25, a.end, t)));
    let wx = 0;   // never while the right hand is throwing the cross
    for (const a of actions) if (a.c === CROSS) wx = Math.max(wx, sstep(a.start - 0.06, a.start + 0.06, t) * (1 - sstep(a.end - 0.25, a.end, t)));
    w *= 1 - wx;
    if (w <= 0) return;
    const HM = (q.get('hm') || '-9,-12,9').split(',').map(Number);
    const tgt = bA('Head').localToWorld(new V(...HM)), pole = A.R.wpos(bA('RightForeArm')).add(new V(0, -0.35, 0));
    A.R.arm('Right', A.R.wpos(bA('RightHand')).lerp(tgt, w), pole);
    A.obj.updateMatrixWorld(true);
  };
  const busy = t => actions.reduce((m, a) => Math.max(m, sstep(a.start - 0.2, a.start, t) * (1 - sstep(a.end - 0.3, a.end, t))), 0);
  const poseA = t => {
    const [L, ws] = layersA(t);
    A.mix(L);
    // stance lock: blend the clips' own guards the same way, and move the result onto the jab clip's guard
    const mixV = key => { const v = rests[ws[0][0]][key].clone(); for (let i = 1; i < ws.length; i++) v.lerp(rests[ws[i][0]][key], ws[i][1]); return v; };
    const ref = rests[0];
    const feet = ['Left', 'Right'].map(sd => {
      const k = sd[0];
      return [sd, A.R.wpos(bA(sd + 'Foot')).sub(mixV(k)).add(ref[k]), A.R.wquat(bA(sd + 'Foot'))];
    });
    const hp = A.R.wpos(bA('Hips')).add(ref.H.clone().sub(mixV('H')).setY(0));
    // breathing guard between shots
    const k = 1 - busy(t), ph = t * Math.PI * 2 * 0.9;
    hp.y += k * 0.014 * (Math.cos(ph) - 1); hp.x += k * 0.012 * Math.sin(ph * 0.5);
    A.R.setWorldPos(bA('Hips'), hp);
    for (const [sd, T, fq] of feet) A.R.leg(sd, T, fq);
    if (k > 0) bA('Spine1').rotateX(k * 0.02 * Math.sin(ph));
    A.obj.updateMatrixWorld(true);
    aimArm(t);
    A.obj.updateMatrixWorld(true);
    holdHome(t);
  };

  O.obj.rotation.y = Math.PI;
  const f = new V(0, 0, -1);                       // his forward, toward the attacker
  const sampler = makeSkinSampler(O.obj);
  const S0 = () => ({ t: 0, hits: [], snap: 0, snapV: 0, hip: new V(), hipV: new V(), hh: null, prev: { Left: null, Right: null } });
  const UP = new V(0, 1, 0), backAxis = UP.clone().cross(f.clone().negate()).normalize();   // + tips his top backwards
  const poseO = (t, S) => {
    const L = [[0, t % O.clips[0].duration, 1]];
    if (S.hh !== null && t >= S.hh && t < S.hh + O.clips[1].duration) {
      const u = t - S.hh; L.push([1, u, 0.5 * sstep(0, 0.06, u) * (1 - sstep(O.clips[1].duration - 0.45, O.clips[1].duration, u))]);
    }
    O.mix(L);
    for (const [sd, dx] of [['Left', -0.07], ['Right', 0.06]]) {
      const hand = O.R.wpos(bO(sd + 'Hand')).add(new V(dx, -0.13, 0.02));
      O.R.arm(sd, hand, O.R.wpos(bO(sd + 'ForeArm')).add(new V(dx * 2, -0.1, 0)));
    }
    if (S.hip.lengthSq() > 0) {
      const feet = ['Left', 'Right'].map(sd => [sd, O.R.wpos(bO(sd + 'Foot')), O.R.wquat(bO(sd + 'Foot'))]);
      O.R.setWorldPos(bO('Hips'), O.R.wpos(bO('Hips')).add(S.hip));
      for (const [sd, T, fq] of feet) O.R.leg(sd, T, fq);
    }
    if (S.snap !== 0) { O.R.rotAxis(bO('Spine2'), backAxis, S.snap * 0.35); O.R.rotAxis(bO('Neck'), backAxis, S.snap * 0.65); }
    O.obj.updateMatrixWorld(true);
  };
  const gloveC = g => g.localToWorld(new V(0.15, 0, 0));
  const face = () => bO('Head').localToWorld(new V(0, 6, 9));
  const gloveR = (() => { const sc = new V(); A.gl.Left.updateMatrixWorld(true); A.gl.Left.matrixWorld.decompose(new V(), new THREE.Quaternion(), sc); return 0.48 * sc.x; })();
  // contact: attacker glove against his body mesh and his gloves
  const contact = (g, pts) => {
    const c = gloveContact(A.gl[g], sampler, undefined, undefined, pts);
    let best = c ? { depth: c.depth, normal: c.normal, point: c.point, part: c.bone } : null;
    const gc = gloveC(A.gl[g]);
    for (const og of ['Left', 'Right']) {
      const oc = gloveC(O.gl[og]); const d = gc.distanceTo(oc), depth = 2 * gloveR - d;
      if (depth > 0 && (!best || depth > best.depth)) best = { depth, normal: oc.clone().sub(gc).normalize(), point: gc.clone().lerp(oc, 0.5), part: 'guard' };
    }
    return best;
  };

  const stopGlove = (side, c) => {
    if (!c || c.depth <= 0) return;
    const hand = A.R.wpos(bA(side + 'Hand')).addScaledVector(c.normal, -c.depth);
    A.R.arm(side, hand, A.R.wpos(bA(side + 'ForeArm')));
    A.obj.updateMatrixWorld(true);
  };
  const activeGloves = t => actions.filter(a => t >= a.hit - 0.2 && t <= a.hit + 0.25).map(a => a.glove);
  const settleA = (t, pts) => {   // after posing both: no glove ends up inside him
    for (const g of new Set(activeGloves(t))) { stopGlove(g, contact(g, pts)); }
  };
  // place him: square in front, then walk him in until the aimed jab just reaches (guard or face)
  const jab0 = actions.find(a => a.c === JAB);
  O.mix([[0, jab0.hit % O.clips[0].duration, 1]]);
  A.mix([[0, JAB[1] + JAB[3], 1]]);
  const sh0 = A.R.wpos(bA('LeftArm'));
  O.obj.position.x += sh0.x - face().x;
  O.obj.position.z += sh0.z + 2.2 - face().z;
  let placed = null;
  for (let i = 0; i < 260; i++) {
    O.obj.position.z -= 0.01; poseO(jab0.hit, S0()); aimAt.point = face(); poseA(jab0.hit);
    const c = contact('Left', sampler.sample());
    if (c && c.depth >= +(q.get('pen') || 0.06)) { placed = c.part; break; }
  }
  O.obj.position.z -= +(q.get('closer') || 0.09);   // a touch closer so the cross reaches too; gloves stop on contact
  window.PLACED = { placed, opp: O.obj.position.toArray() };
  const DT = 1 / 120;
  let S = S0();
  const step = () => {
    const t = S.t + DT;
    poseO(t, S); aimAt.point = face(); poseA(t);
    let pts = null;
    for (const a of actions) {
      const g = a.glove, gc = gloveC(A.gl[g]);
      if (t < a.hit - 0.12 || t > a.hit + 0.1) continue;
      const vel = S.prev[g] ? gc.clone().sub(S.prev[g]).divideScalar(DT) : new V();
      if (S.hits.some(x => x.a === a)) continue;
      pts = pts || sampler.sample();
      const c = contact(g, pts);
      if (!c) continue;
      const speed = vel.length();
      S.hits.push({ a, t, part: c.part, speed: +speed.toFixed(2), point: c.point.toArray(), kind: a.c === CROSS ? 2 : 1 });
      S.snapV += (a.c === CROSS ? 1.6 : 0.9) * Math.min(1.5, speed / 4);
      const n = c.normal.clone().setY(0).normalize(); S.hipV.addScaledVector(n, a.c === CROSS ? 0.5 : 0.22);
      if (a.c === CROSS) S.hh = t - 0.03;
    }
    settleA(t, pts || sampler.sample());
    for (const g of ['Left', 'Right']) S.prev[g] = gloveC(A.gl[g]);
    S.snapV += (-320 * S.snap - 24 * S.snapV) * DT; S.snap += S.snapV * DT;
    S.hipV.addScaledVector(S.hip, -90 * DT); S.hipV.multiplyScalar(1 - 14 * DT); S.hip.addScaledVector(S.hipV, DT);
    S.t = t;
  };

  // camera: [time, azimuth from +x toward +z, distance, height, look x/z blend toward the attacker (0) or him (1), look height]
  const aPos = new V(0, 0, 0.1), oPos = O.obj.position.clone().setY(0);
  const CK = [
    [0.0, -0.45, 8.6, 2.40, 0.50, 1.80], [3.0, -0.50, 8.0, 2.35, 0.55, 1.85], [8.0, -0.50, 8.0, 2.35, 0.55, 1.85],
    [9.2, 0.00, 9.6, 2.50, 0.50, 1.80], [13.2, 0.00, 9.6, 2.50, 0.50, 1.80], [14.2, -0.50, 7.8, 2.35, 0.55, 1.85],
    [18.6, -0.55, 7.6, 2.35, 0.55, 1.85], [19.2, -0.40, 8.6, 2.40, 0.50, 1.80], [23.2, -0.35, 9.0, 2.40, 0.50, 1.80],
    [27.0, -0.45, 8.6, 2.40, 0.50, 1.80]];
  // long cut: same keys to 23.2, then keyed by output time
  const CKL = [...CK.slice(0, 9),
    [23.7, -0.28, 7.4, 2.25, 0.50, 1.80], [31.2, -0.34, 7.2, 2.25, 0.50, 1.80],
    [32.2, -0.50, 7.8, 2.35, 0.55, 1.85], [39.2, -0.55, 7.6, 2.35, 0.55, 1.85],
    [40.8, -2.60, 7.4, 2.30, 0.45, 1.75], [46.6, -2.70, 7.2, 2.30, 0.45, 1.75],
    [48.6, -0.40, 8.8, 2.40, 0.50, 1.80], [54.8, -0.28, 8.6, 2.40, 0.50, 1.80],
    [56.0, -0.45, 8.6, 2.40, 0.50, 1.80], [63.0, -0.45, 8.6, 2.40, 0.50, 1.80]];
  const KEYS = LONG ? CKL : CK;
  cam.fov = 30; cam.updateProjectionMatrix();
  const camAt = (t, tb) => {
    let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1][0] <= t) i++;
    const A0 = KEYS[i], A1 = KEYS[i + 1], k = sstep(A0[0], A1[0], t);
    const Lr = j => A0[j] + (A1[j] - A0[j]) * k;
    const tgt = aPos.clone().lerp(oPos, Lr(4)); tgt.y = Lr(5);
    let sh = 0; for (const x of S.hits) if (tb >= x.t && tb < x.t + 0.25) sh = Math.max(sh, (x.kind === 2 ? 0.04 : 0.015) * (1 - (tb - x.t) / 0.25));
    cam.position.set(tgt.x + Math.cos(Lr(1)) * Lr(2) + sh * Math.sin(t * 77), Lr(3) + sh * Math.sin(t * 95), tgt.z + Math.sin(Lr(1)) * Lr(2));
    cam.lookAt(tgt); cam.updateMatrixWorld(true);
  };
  const scr = p => { const v = p.clone().project(cam); return [+((v.x + 1) / 2 * W).toFixed(1), +((1 - v.y) / 2 * H).toFixed(1)]; };

  window.DBG = (t) => {
    poseO(t, S0()); aimAt.point = face(); poseA(t);
    const out = {};
    for (const g of ['Left', 'Right']) { const c = contact(g, sampler.sample()); out[g] = c ? [+c.depth.toFixed(3), c.part] : null;
      out[g + 'Face'] = +(A.gl[g].localToWorld(new V(0.72, 0, 0)).distanceTo(face())).toFixed(3); }
    return out;
  };
  return (t) => {
    const tb = tauOf(t);
    if (tb < S.t - 1e-9) S = S0();
    while (S.t + DT <= tb + 1e-9) step();
    poseO(tb, S); aimAt.point = face(); poseA(tb); settleA(tb, sampler.sample()); camAt(t, tb);
    return { tau: +tb.toFixed(4),
      aL: scr(gloveC(A.gl.Left)), aR: scr(gloveC(A.gl.Right)), aSh: scr(bA('LeftArm').getWorldPosition(new V())),
      oHead: scr(bO('Head').localToWorld(new V(0, 9, 1))), oFace: scr(bO('Head').localToWorld(new V(0, 9, 9))),
      hits: S.hits.map(x => ({ t: x.t, part: x.part, kind: x.kind, s: scr(new V(...x.point)) })), placed: window.PLACED,
    };
  };
}
