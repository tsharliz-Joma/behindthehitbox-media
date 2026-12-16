// Jabbed Up, video 3: why a square ring is called a ring. The ring morphs from a roped square to a rough circle on
// the ground with a crowd round it, the crowd closes in, then 1838's square (posts, two ropes) is built back up.
import { FBXLoader } from 'three/addons/loaders/FBXLoader.js';
import { rig, sstep, poseMixer } from '../rig.js';

export async function init(THREE, K, ctx, q) {
  const { scene, cam } = ctx;
  const V = THREE.Vector3;
  const W = ctx.r.domElement.width, H = ctx.r.domElement.height;
  K.floor(scene, '#2A1F35');
  const lerp = (a, b, k) => a + (b - a) * k;
  const HALF = 4.0;
  // long=1: the 63 second TikTok cut. Same as the 27 s cut to 23.5, then the ring shrinks to 16 feet and back,
  // two more ropes go up (four today), and the scratch line is drawn between the fighters.
  const LONG = q.get('long') === '1';
  const halfAt = t => !LONG ? HALF : HALF * (1 - (8 / 24) * sstep(24.4, 26.0, t) * (1 - sstep(28.8, 30.4, t)));

  // ---- the two fighters, sparring lightly in the middle (same idle clip, out of step with each other)
  const loader = new FBXLoader();
  const fighter = async (body, glove, gloveD) => {
    const objs = await Promise.all(['d947920c-Idle.fbx', '3d7be538-Short_Right_Side_Step.fbx'].map(f => loader.loadAsync('./assets/anims/' + f)));
    const obj = objs[0];
    const box = new THREE.Box3().setFromObject(obj);
    const s = 2.4 / box.getSize(new V()).y;
    obj.scale.setScalar(s); obj.position.y = -box.min.y * s;
    obj.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true;
      o.material = o.name.includes('Joints') ? K.mat(K.PAL.gold, 0.35, { metalness: 0.3 }) : K.mat(body, 0.4, { clearcoat: 0.6 }); } });
    for (const side of ['Left', 'Right']) {
      const g = K.glove3d(glove, gloveD); g.scale.setScalar(13); g.rotation.set(0, 0, Math.PI / 2); g.position.set(0, 9, 2);
      obj.getObjectByName('mixamorig' + side + 'Hand').add(g);
    }
    const clips = objs.map(o => o.animations.find(c => c.duration > 0));
    return { obj, clips, mix: poseMixer(obj, clips) };
  };
  const pair = new THREE.Group(); scene.add(pair);
  const A = await fighter('#4C3A5C', K.PAL.glove, K.PAL.gloveD);
  const O = await fighter('#7A8296', K.PAL.teal, K.PAL.tealD);
  for (const [F, x, ry] of [[A, -1.05, Math.PI / 2], [O, 1.05, -Math.PI / 2]]) {
    const g = new THREE.Group(); g.position.x = x; g.rotation.y = ry; g.add(F.obj); pair.add(g); F.holder = g;
  }
  const STEPS = LONG ? [4.6, 10.6, 17.2, 21.8, 27.2, 35.0, 50.6] : [4.6, 10.6, 17.2, 21.8];          // they circle a little on each side step
  const poseFighters = t => {
    for (const [F, off] of [[A, 0], [O, 0.9]]) {
      const L = [[0, (t + off) % F.clips[0].duration, 1]];
      for (const s0 of STEPS) {
        const u = t - s0 - off * 0.3, d = F.clips[1].duration;
        if (u >= 0 && u < d) L.push([1, u, sstep(0, 0.15, u) * (1 - sstep(d - 0.25, d, u))]);
      }
      F.mix(L);
    }
    let turn = 0; for (const s0 of STEPS) turn += sstep(s0, s0 + 1.1, t);
    pair.rotation.y = 0.35 - turn * 0.22;
    pair.updateMatrixWorld(true);
  };

  // ---- the ring floor: a rounded square that can become a circle
  const shapeK = t => sstep(3.1, 3.9, t) * (1 - sstep(14.2, 15.4, t));                  // 0 square, 1 circle
  const circR = t => 4.3 - 1.1 * sstep(9.0, 12.0, t) + 1.1 * sstep(13.6, 14.4, t);
  const matMat = new THREE.MeshStandardMaterial({ color: '#3B2B48', roughness: 0.92 });
  const edgeMat = new THREE.MeshStandardMaterial({ color: '#1A1320', roughness: 0.95 });
  const mat = new THREE.Mesh(new THREE.BufferGeometry(), matMat), edge = new THREE.Mesh(new THREE.BufferGeometry(), edgeMat);
  mat.rotation.x = edge.rotation.x = -Math.PI / 2; mat.position.y = 0.012; edge.position.y = 0.006;
  mat.receiveShadow = edge.receiveShadow = true; scene.add(mat, edge);
  const rrShape = (h, rc) => {
    rc = Math.min(rc, h - 1e-4); const s = new THREE.Shape();
    s.moveTo(-h + rc, -h); s.lineTo(h - rc, -h); s.absarc(h - rc, -h + rc, rc, -Math.PI / 2, 0);
    s.lineTo(h, h - rc); s.absarc(h - rc, h - rc, rc, 0, Math.PI / 2);
    s.lineTo(-h + rc, h); s.absarc(-h + rc, h - rc, rc, Math.PI / 2, Math.PI);
    s.lineTo(-h, -h + rc); s.absarc(-h + rc, -h + rc, rc, Math.PI, Math.PI * 1.5);
    return s;
  };
  const setFloor = t => {
    const k = shapeK(t), r = circR(t), h = lerp(halfAt(t), r, k), rc = lerp(0.35, r, k);
    mat.geometry.dispose(); edge.geometry.dispose();
    mat.geometry = new THREE.ShapeGeometry(rrShape(h, rc), 24);
    edge.geometry = new THREE.ShapeGeometry(rrShape(h + 0.18, rc + 0.18), 24);
    return { k, r };
  };
  // dashed chalk line of the circle on the ground
  const dashes = [];
  const dashMat = new THREE.MeshBasicMaterial({ color: '#F8F8FA', transparent: true, opacity: 0 });
  for (let i = 0; i < 56; i++) { const d = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.01, 0.06), dashMat); scene.add(d); dashes.push(d); }

  // ---- posts and two ropes (1838: a square, 24 feet a side, two ropes)
  const UNIT = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
  const corners = UNIT.map(([x, z]) => new V(x * (HALF - 0.2), 0, z * (HALF - 0.2)));
  const setCorners = h => UNIT.forEach(([x, z], i) => corners[i].set(x * (h - 0.2), 0, z * (h - 0.2)));
  const posts = corners.map(c => {
    const g = new THREE.Group(); g.position.copy(c);
    const p = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.13, 1.7, 20), K.mat('#4C3A5C', 0.4, { clearcoat: 0.5 })); p.position.y = 0.85;
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.22, 20), K.mat(K.PAL.gold, 0.35, { metalness: 0.3 })); cap.position.y = 1.7;
    p.castShadow = cap.castShadow = true; g.add(p, cap); scene.add(g); return g;
  });
  // ropes 0 and 1 are 1838's two; 2 and 3 only go up in the long cut (four ropes today)
  const ropes = [[1.25, K.PAL.glove], [0.72, '#F8F8FA'], [0.98, '#F8F8FA'], [0.46, K.PAL.glove]].map(([y, col]) => corners.map((c, i) => {
    const m = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1, 10), K.mat(col, 0.45, { clearcoat: 0.4 }));
    m.castShadow = true; scene.add(m);
    return { m, i, y, a: new V(), b: new V() };
  }));
  const placeRopes = () => ropes.forEach(lvl => lvl.forEach(seg => { seg.a.copy(corners[seg.i]).setY(seg.y); seg.b.copy(corners[(seg.i + 1) % 4]).setY(seg.y); }));
  const UPV = new V(0, 1, 0);
  const setRope = (seg, k) => {
    seg.m.visible = k > 0.001;
    const end = seg.a.clone().lerp(seg.b, k), len = seg.a.distanceTo(end);
    seg.m.position.copy(seg.a).lerp(end, 0.5); seg.m.scale.set(1, Math.max(len, 1e-3), 1);
    seg.m.quaternion.setFromUnitVectors(UPV, seg.b.clone().sub(seg.a).normalize());
  };

  // ---- the scratch line (long cut): chalk across the middle, between the two fighters
  const scratchMat = new THREE.MeshBasicMaterial({ color: '#F8F8FA', transparent: true, opacity: 0 });
  const scratch = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.012, 2.4), scratchMat); scratch.position.y = 0.025; pair.add(scratch);

  // ---- the crowd
  const COLS = [K.PAL.gold, K.PAL.teal, '#B39DFF', K.PAL.glove, '#8B7BA0', '#F8F8FA'];
  let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const crowd = [];
  for (let i = 0; i < 36; i++) {
    const g = new THREE.Group();
    const col = COLS[i % COLS.length], sc = 0.85 + 0.3 * rnd();
    const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.26, 0.7, 6, 16), K.mat(col, 0.5)); body.position.y = 0.62;
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.21, 20, 14), K.mat(col, 0.45)); head.position.y = 1.36;
    body.castShadow = head.castShadow = true; g.add(body, head); g.scale.setScalar(sc * 1.05); scene.add(g);
    crowd.push({ g, ang: i * Math.PI * 2 / 36 + (rnd() - 0.5) * 0.1, ph: rnd() * 6.28, d: 0.9 + 0.5 * rnd() });
  }
  const squarePt = (ang, h) => { const dx = Math.cos(ang), dz = Math.sin(ang), m = Math.max(Math.abs(dx), Math.abs(dz)); return [dx / m * h, dz / m * h]; };

  // ---- camera: [time, azimuth, elevation, distance, look height]
  const CK = [[0.0, 0.45, 0.50, 12.5, 1.00], [2.8, 0.30, 0.98, 22, 0.0], [8.4, 0.12, 0.98, 21, 0.0],
              [9.6, 0.30, 0.62, 16, 0.6], [13.3, 0.42, 0.60, 15, 0.6], [14.4, 0.05, 1.05, 22, 0.0],
              [19.2, 0.00, 1.12, 22, 0.0], [23.3, 0.20, 0.92, 20, 0.0], [27.0, 0.40, 0.62, 15.5, 0.6]];
  // long cut keys; azimuth = the pair's turn puts the camera side on to the fighters (pair.rotation.y is
  // -0.75 after the 27.2 step, -0.97 after 35.0, -1.19 after 50.6)
  const CKL = [...CK.slice(0, 8),
    [24.4, 0.10, 1.05, 21, 0.0], [31.0, 0.14, 1.05, 21, 0.0],
    [32.4, -0.55, 0.58, 14.5, 0.7], [39.0, -0.68, 0.55, 14.0, 0.7],
    [40.2, -0.88, 0.78, 14.0, 0.4], [46.6, -0.97, 0.76, 13.5, 0.4],
    [47.6, -0.97, 0.50, 11.0, 0.9], [54.4, -1.17, 0.48, 10.5, 0.9],
    [57.2, -1.05, 0.60, 15.0, 0.6], [63.0, -1.15, 0.52, 13.0, 0.9]];
  const KEYS = LONG ? CKL : CK;
  cam.fov = 40; cam.updateProjectionMatrix();
  const camAt = t => {
    let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1][0] <= t) i++;
    const A0 = KEYS[i], A1 = KEYS[i + 1], k = sstep(A0[0], A1[0], t), L = j => lerp(A0[j], A1[j], k);
    const az = L(1), el = L(2), d = L(3);
    cam.position.set(d * Math.cos(el) * Math.sin(az), d * Math.sin(el), d * Math.cos(el) * Math.cos(az));
    cam.lookAt(0, L(4), 0); cam.updateMatrixWorld(true);
  };
  const scr = p => { const v = p.clone().project(cam); return [+((v.x + 1) / 2 * W).toFixed(1), +((1 - v.y) / 2 * H).toFixed(1)]; };

  return (t) => {
    poseFighters(t);
    const { k, r } = setFloor(t);
    const h0 = halfAt(t);
    setCorners(h0); placeRopes();
    posts.forEach((p, j) => p.position.copy(corners[j]));
    const sk = LONG ? sstep(39.8, 40.6, t) : 0;
    scratch.scale.z = Math.max(0.001, sk); scratchMat.opacity = 0.9 * Math.min(1, sk * 3); scratch.visible = sk > 0.001;
    dashMat.opacity = 0.75 * k;
    dashes.forEach((d, i) => { const a = i * Math.PI * 2 / dashes.length + t * 0.05; d.position.set(Math.cos(a) * (r - 0.25), 0.02, Math.sin(a) * (r - 0.25)); d.rotation.y = -a + Math.PI / 2; d.visible = k > 0.01; });
    const building = t > 13.6 && t < 19.4;
    posts.forEach((p, j) => { const s = building ? Math.min(1, Math.max(0, (t - 14.4 - 0.25 * j) / 0.3)) : 1 - k; const e = s <= 0 ? 0 : 1 + 0.25 * Math.sin(Math.PI * Math.min(1, s)) * (s < 1 ? 1 : 0); p.scale.set(e, Math.max(0.001, s), e); p.visible = s > 0.001; });
    ropes.forEach((lvl, li) => {
      let s = building ? Math.min(1, Math.max(0, (t - (li === 0 ? 15.6 : 16.1)) / 0.3)) : 1 - k;
      if (li >= 2) s = LONG ? Math.min(1, Math.max(0, (t - (li === 2 ? 32.6 : 33.2)) / 0.3)) : 0;
      lvl.forEach(seg => setRope(seg, s));
    });
    for (const c of crowd) {
      const jig = 0.06 * Math.sin(t * 6 + c.ph);
      const push = (t > 9.0 && t < 13.6) ? 0.18 * Math.abs(Math.sin(t * 3 + c.ph)) : 0;
      const rc = r + 0.75 * c.d + jig - push;
      const [sx, sz] = squarePt(c.ang, h0 + 0.8 * c.d);
      const x = lerp(sx, Math.cos(c.ang) * rc, k), z = lerp(sz, Math.sin(c.ang) * rc, k);
      c.g.position.set(x, Math.max(0, 0.08 * Math.sin(t * 7 + c.ph)), z);
      c.g.rotation.y = Math.atan2(-x, -z);
      c.g.children[1].position.y = 1.36 + 0.03 * Math.sin(t * 9 + c.ph);
    }
    camAt(t);
    const circ = []; for (let i = 0; i <= 40; i++) { const a = i / 40 * Math.PI * 2; circ.push(scr(new V(Math.cos(a) * (HALF - 0.9), 0.02, Math.sin(a) * (HALF - 0.9)))); }
    return {
      front: [scr(new V(-h0 + 0.4, 0.02, h0 - 0.6)), scr(new V(h0 - 0.4, 0.02, h0 - 0.6))], feet: +(24 * h0 / HALF).toFixed(2),
      scratch: scr(scratch.localToWorld(new V(0, 0, 1.3))), ropes: (() => {   // the middle of the rope side nearest the camera
        let best = null, bd = 1e9;
        for (let i = 0; i < 4; i++) { const m = corners[i].clone().lerp(corners[(i + 1) % 4], 0.5).setY(1.45); const d = m.distanceTo(cam.position); if (d < bd) { bd = d; best = m; } }
        return scr(best); })(),
      back: scr(new V(0, 3.1, 0)), centre: scr(new V(0, 0, 0)), circ,
    };
  };
}
