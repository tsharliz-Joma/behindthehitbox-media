// Jabbed Up, video 1: the liver shot. Two mannequins, the rip to the body twice (HITS), real mesh hit
// detection with spring physics on the reaction, an x-ray liver, and a scripted camera.
import { FBXLoader } from 'three/addons/loaders/FBXLoader.js';
import { makeBodyHook } from '../bodyhook.js';
import { makeFold } from '../fold.js';
import { makeSkinSampler, gloveContact, sphereContact } from '../hitphys.js';
import { clipPlayer, rig, sstep } from '../rig.js';

export async function init(THREE, K, ctx, q) {
  const { scene, cam } = ctx;
  const V = THREE.Vector3;
  const W = ctx.r.domElement.width, H = ctx.r.domElement.height;
  K.floor(scene, '#3A2B4B');
  // long=1: the 63 second TikTok cut. Output time t maps to scene time (tau): a slow motion replay of the
  // second hit, then a blocked rip (elbow tucked) and a third rip that lands when the elbow lifts.
  const LONG = q.get('long') === '1';
  const HITS = (q.get('hits') || (LONG ? '5.2,19.6,26.5,35.6' : '5.2,19.6')).split(',').map(Number);
  const tauOf = t => !LONG ? t : (t < 23.5 ? t : t < 31.5 ? 19.0 + (t - 23.5) * 0.25 : t - 8.0);
  const loader = new FBXLoader();
  const load = async (file, body, glove, gloveD) => {
    const obj = await loader.loadAsync('./assets/anims/' + file);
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
    const clip = obj.animations.find(c => c.duration > 0);
    return { obj, mixer: clipPlayer(obj, clip), clip, gl };
  };
  const A = await load('27648683-Boxing_3.fbx', '#4C3A5C', K.PAL.glove, K.PAL.gloveD);
  const O = await load('d947920c-Idle.fbx', '#7A8296', K.PAL.teal, K.PAL.tealD);
  const END = 0.48;
  const hook = makeBodyHook(A.obj, A.mixer, { amount: 1, step: 0, rip: { sink: 0.035, back: 0.70, push: [0.0, 0.035, 0.012],
    keys: [[0.10, 'rest'], [0.22, 0.20, 0.22, 0.36], [0.30, 0.31, 0.12, 0.33], [0.37, 0.29, 0.11, 0.44],
           [0.43, 0.20, 0.16, 0.59], [END, 0.07, 0.29, 0.78]] } });
  const yaw = 0.5;
  O.obj.rotation.y = Math.PI + yaw;
  const f = new V(-Math.sin(yaw), 0, -Math.cos(yaw)), r = new V(Math.cos(yaw), 0, -Math.sin(yaw));
  const fold = makeFold(O.obj, { forward: f });
  const sampler = makeSkinSampler(O.obj);
  const glove = A.gl.Left;
  const bO = n => O.obj.getObjectByName('mixamorig' + n), bA = n => A.obj.getObjectByName('mixamorig' + n);
  const DUR = A.clip.duration, OD = O.clip.duration;
  const RA = rig(A.obj);

  // attacker: breathing guard, and the rip timed so its end of travel lands on each hit
  const punchAt = t => { for (const h of HITS) { const s0 = h - END; if (t >= s0 && t < s0 + DUR) return t - s0; } return null; };
  const breathW = t => { let w = 1; for (const h of HITS) { const s0 = h - END; w = Math.min(w, 1 - sstep(s0 - 0.25, s0, t) * (1 - sstep(s0 + DUR - 0.4, s0 + DUR, t))); } return w; };
  const poseA = t => {
    const u = punchAt(t);
    A.mixer.setTime(u ?? 0);
    if (u !== null) hook(u);
    A.obj.updateMatrixWorld(true);
    const k = breathW(t);
    if (k > 0) {
      const ph = t * Math.PI * 2 * 0.9;
      const feet = ['Left', 'Right'].map(sd => [sd, RA.wpos(RA.bone(sd + 'Foot')), RA.wquat(RA.bone(sd + 'Foot'))]);
      const p = bA('Hips').getWorldPosition(new V()); p.y += k * 0.014 * (Math.cos(ph) - 1); p.x += k * 0.012 * Math.sin(ph * 0.5);
      RA.setWorldPos(bA('Hips'), p);
      for (const [sd, T, fq] of feet) RA.leg(sd, T, fq);
      bA('Spine1').rotateX(k * 0.02 * Math.sin(ph));
      A.obj.updateMatrixWorld(true);
    }
  };
  const S0 = () => ({ t: 0, hits: [], blocks: [], hip: new V(), hipV: new V(), kf: 0, kfV: 0, kj: 0, kjV: 0, prev: null });
  const poseO = (t, S) => {
    O.mixer.setTime(t % OD);
    const last = S.hits.length ? S.hits[S.hits.length - 1].t : null;
    const tuck = LONG ? sstep(24.4, 24.8, t) * (1 - sstep(28.2, 28.6, t)) : 0;   // elbow tight to the ribs
    fold({ kf: S.kf, kj: S.kj, hip: S.hip, heaveT: last === null ? 0 : t - last, flare: 1 - tuck });
    O.obj.updateMatrixWorld(true);
  };

  // placement against the real mesh (see liver_preview.js)
  poseA(HITS[0]);
  const knuckle = glove.localToWorld(new V(0.72, 0, 0));
  O.mixer.setTime(HITS[0] % OD); O.obj.updateMatrixWorld(true);
  const liverGuess = bO('Spine1').getWorldPosition(new V()).addScaledVector(r, 0.13).addScaledVector(f, 0.10);
  O.obj.position.x += knuckle.x - liverGuess.x; O.obj.position.z += knuckle.z - liverGuess.z;
  const base = O.obj.position.clone();
  let hitPoint = null, hitNormal = null;
  for (let dz = 0.40; dz >= -0.30; dz -= 0.01) {
    O.obj.position.z = base.z + dz; poseO(HITS[0], S0());
    const c = gloveContact(glove, sampler);
    if (c && c.depth >= 0.03) { hitPoint = c.point; hitNormal = c.normal; break; }
  }
  // x-ray liver, carried by his spine
  const liverMat = new THREE.MeshBasicMaterial({ color: '#FF5068', transparent: true, opacity: 0, depthTest: false, depthWrite: false });
  const haloMat = new THREE.MeshBasicMaterial({ color: '#FF8C96', transparent: true, opacity: 0, depthTest: false, depthWrite: false });
  const liverMesh = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 20), liverMat);
  const halo = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 20), haloMat);
  liverMesh.renderOrder = 11; halo.renderOrder = 10;
  const lc = hitPoint.clone().addScaledVector(hitNormal, 0.09).add(new V(0, -0.02, 0));
  for (const [m, sc] of [[liverMesh, [0.15, 0.075, 0.10]], [halo, [0.22, 0.12, 0.16]]]) {
    m.position.copy(lc); m.scale.set(...sc); m.rotation.set(0, yaw, -0.25); scene.add(m); m.updateMatrixWorld(true); bO('Spine1').attach(m);
  }

  // hit physics, fixed 120 Hz steps
  const DT = 1 / 120;
  let S = S0();
  const live = t => HITS.some(h => t > h - 0.22 && t < h + 0.14);
  const foldTarget = t => { // folds on each hit and straightens back up, except after the final one
    const n = S.hits.length; if (!n) return 0;
    const lastHit = S.hits[n - 1], final = lastHit.t > HITS[HITS.length - 1] - 0.4;
    if (!final && t > lastHit.t + 2.0) return 0;
    return n === 1 ? 1 : 1.25;
  };
  const step = () => {
    const t = S.t + DT;
    poseA(t);
    const gc = glove.localToWorld(new V(0.15, 0, 0));
    const vel = S.prev ? gc.clone().sub(S.prev).divideScalar(DT) : new V();
    S.prev = gc;
    poseO(t, S);
    const pts = sampler.sample();
    const isLive = live(t);
    const c = isLive ? gloveContact(glove, sampler, undefined, undefined, pts) : null;
    if (c && /Spine|Hips/.test(c.bone) && !S.hits.some(x => t - x.t < 0.5)) {
      S.hits.push({ t, speed: +vel.length().toFixed(2), bone: c.bone, point: c.point.toArray() });
      S.blocks = S.blocks.filter(x => t - x.t > 0.3);   // a brush of the arm on the way in isn't a block
      S.kfV += 4; S.kjV += 6;
      const vh = vel.clone(); vh.y *= 0.3; S.hipV.addScaledVector(vh, 0.15);
    }
    if (c && !/Spine|Hips/.test(c.bone) && !S.blocks.some(x => t - x.t < 0.5) && !S.hits.some(x => t - x.t < 0.6)) S.blocks.push({ t, bone: c.bone, point: c.point.toArray() });
    const bumps = [c];
    if (!isLive) bumps.push(gloveContact(glove, sampler, undefined, undefined, pts));
    bumps.push(gloveContact(A.gl.Right, sampler, undefined, undefined, pts));
    bumps.push(sphereContact(bA('Head').localToWorld(new V(0, 9, 1)), 0.17, sampler, pts));
    for (const b of bumps) { if (!b) continue; const n = b.normal.clone(); n.y *= 0.3; n.normalize(); S.hipV.addScaledVector(n, b.depth / DT * 0.25); }
    const tgt = foldTarget(t);
    const kStiff = tgt === 0 ? 40 : 160, kDamp = tgt === 0 ? 12 : 19;   // recovers slower than it folds
    S.kfV += (kStiff * (tgt - S.kf) - kDamp * S.kfV) * DT; S.kf += S.kfV * DT;
    S.kjV += (-260 * S.kj - 18 * S.kjV) * DT; S.kj += S.kjV * DT;
    S.hipV.addScaledVector(S.hip, -140 * DT); S.hipV.multiplyScalar(1 - 16 * DT); S.hip.addScaledVector(S.hipV, DT);
    S.t = t;
  };

  // camera: [time, azimuth from +x toward +z, distance, height, look (0 = between them, 1 = the liver), look height]
  const mid = new V(O.obj.position.x / 2, 0, O.obj.position.z / 2);
  const CK = [
    [0.0, 0.10, 8.8, 2.35, 0.00, 1.75], [3.0, 0.12, 8.0, 2.30, 0.10, 1.72], [7.9, 0.10, 7.6, 2.25, 0.15, 1.72],
    [9.4, -0.35, 4.3, 2.05, 1.00, 1.85], [13.2, -0.42, 4.0, 2.05, 1.00, 1.85], [14.8, -0.25, 5.8, 2.30, 0.70, 1.95],
    [18.6, 0.00, 7.2, 2.30, 0.30, 1.80], [19.2, 0.08, 7.6, 2.30, 0.25, 1.75], [23.2, 0.15, 8.0, 2.30, 0.15, 1.72],
    [27.0, 0.12, 8.8, 2.35, 0.05, 1.75]];
  const CKL = [
    [0.0, 0.10, 8.8, 2.35, 0.00, 1.75], [3.0, 0.12, 8.0, 2.30, 0.10, 1.72], [7.9, 0.10, 7.6, 2.25, 0.15, 1.72],
    [9.4, -0.35, 4.3, 2.05, 1.00, 1.85], [13.2, -0.42, 4.0, 2.05, 1.00, 1.85], [14.8, -0.25, 5.8, 2.30, 0.70, 1.95],
    [18.6, 0.00, 7.2, 2.30, 0.30, 1.80], [19.2, 0.08, 7.6, 2.30, 0.25, 1.75], [23.4, 0.12, 7.6, 2.30, 0.25, 1.75],
    [23.6, -0.32, 5.0, 1.90, 1.00, 1.70], [31.3, -0.45, 4.7, 1.90, 1.00, 1.70],
    [31.7, 0.15, 7.0, 2.25, 0.45, 1.75], [39.3, 0.18, 6.9, 2.25, 0.45, 1.75],
    [39.7, -0.22, 6.6, 2.20, 0.50, 1.75], [46.8, -0.28, 6.4, 2.20, 0.50, 1.75],
    [47.2, 0.25, 7.4, 2.30, 0.30, 1.75], [54.8, 0.55, 7.8, 2.30, 0.30, 1.75],
    [55.2, 0.20, 8.2, 2.30, 0.15, 1.72], [63.0, 0.10, 8.8, 2.35, 0.00, 1.75]];
  const KEYS = LONG ? CKL : CK;
  cam.fov = 30; cam.updateProjectionMatrix();
  const lw = new V();
  const camAt = (t, tau) => {
    let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1][0] <= t) i++;
    const A0 = KEYS[i], A1 = KEYS[i + 1], k = sstep(A0[0], A1[0], t);
    const L = j => A0[j] + (A1[j] - A0[j]) * k;
    liverMesh.getWorldPosition(lw);
    const tgt = mid.clone().lerp(new V(lw.x, 0, lw.z), L(4)); tgt.y = L(5);
    let sh = 0; for (const x of S.hits) if (tau >= x.t && tau < x.t + 0.3) sh = 0.035 * (1 - (tau - x.t) / 0.3);
    cam.position.set(tgt.x + Math.cos(L(1)) * L(2), L(3) + sh * Math.sin(t * 95), tgt.z + Math.sin(L(1)) * L(2));
    cam.position.x += sh * Math.sin(t * 77);
    cam.lookAt(tgt);
    cam.updateMatrixWorld(true);
  };
  const scr = p => { const v = p.clone().project(cam); return [+((v.x + 1) / 2 * W).toFixed(1), +((1 - v.y) / 2 * H).toFixed(1)]; };
  const win = (t, a, b, e) => Math.min(sstep(a, a + e, t), 1 - sstep(b - e, b, t));

  return (t) => {
    const tb = tauOf(t);
    if (tb < S.t - 1e-9) S = S0();
    while (S.t + DT <= tb + 1e-9) step();
    poseA(tb); poseO(tb, S);
    // x-ray: on while the script talks about the liver (and through the replay), and flashes on each hit
    let flash = 0; for (const x of S.hits) if (tb >= x.t) flash = Math.max(flash, 1 - (tb - x.t) / 0.7);
    const xr = Math.max(win(t, 8.4, 19.4, 0.4), LONG ? win(t, 23.5, 31.5, 0.4) : 0, flash * 0.9);
    liverMat.opacity = 0.85 * xr; haloMat.opacity = (0.16 + 0.08 * Math.sin(tb * 6)) * xr + 0.2 * flash;
    camAt(t, tb);
    const head = bO('Head').localToWorld(new V(0, 9, 1)), neck = bO('Neck').getWorldPosition(new V()), chest = bO('Spine2').getWorldPosition(new V());
    const hits = S.hits.map(x => ({ t: x.t, s: scr(new V(...x.point)) }));
    const blocks = S.blocks.map(x => ({ t: x.t, s: scr(new V(...x.point)) }));
    const [lx, ly] = scr(liverMesh.getWorldPosition(new V()));
    return { tau: +tb.toFixed(4), lx, ly, chest: scr(chest), neck: scr(neck), head: scr(head), elbow: scr(bO('RightForeArm').getWorldPosition(new V())),
      hits, blocks, kf: +S.kf.toFixed(3) };
  };
}
