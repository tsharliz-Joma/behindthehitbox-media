// 3D kit for Jabbed Up (three.js). y is up, the camera looks toward -z, characters face +z.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

export const PAL = {
  bg: '#2A1F35', floor: '#3A2B4B', glove: '#FF4D5E', gloveD: '#C9303F', cream: '#FFF4E2', band: '#C9303F',
  white: '#F8F8FA', pupil: '#120D16', hair: '#2E1E15', gold: '#FFC845', teal: '#52E0C4', tealD: '#2FB59C',
  plum: '#2C2036', plum2: '#3B2B48', plum3: '#4C3A5C', muted: '#A898B4', cheek: '#FF8C96', liver: '#A32C42',
};

const mats = {};
export function mat(color, rough = 0.5, opts = {}) {
  const key = color + rough + JSON.stringify(opts);
  if (!mats[key]) {
    mats[key] = new THREE.MeshPhysicalMaterial({ color, roughness: rough, ...opts });
  }
  return mats[key];
}

export function setup(canvas, w, h, bg = PAL.bg) {
  const r = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  r.setPixelRatio(1);
  r.setSize(w, h, false);
  r.shadowMap.enabled = true;
  r.shadowMap.type = THREE.PCFSoftShadowMap;
  r.toneMapping = THREE.NeutralToneMapping;
  r.toneMappingExposure = 1.0;
  r.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(bg);
  scene.fog = new THREE.Fog(bg, 14, 34);
  const pm = new THREE.PMREMGenerator(r);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.55;
  const cam = new THREE.PerspectiveCamera(32, w / h, 0.1, 200);
  // lights
  const key = new THREE.DirectionalLight('#FFF3E6', 2.4);
  key.position.set(5, 9, 7);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  const sc = key.shadow.camera; sc.left = -8; sc.right = 8; sc.top = 8; sc.bottom = -8; sc.near = 1; sc.far = 40;
  key.shadow.bias = -0.0004;
  key.shadow.radius = 6;
  scene.add(key);
  const rim = new THREE.DirectionalLight('#FF9FC0', 1.3);
  rim.position.set(-6, 6, -6);
  scene.add(rim);
  scene.add(new THREE.HemisphereLight('#FFFFFF', bg, 0.55));
  return { r, scene, cam, key, rim };
}

export function floor(scene, color = PAL.floor) {
  const f = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), mat(color, 0.92));
  f.rotation.x = -Math.PI / 2;
  f.receiveShadow = true;
  scene.add(f);
  return f;
}

export function sphere(parent, pos, scale, material, seg = 48) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(1, seg, Math.max(8, seg / 2)), material);
  m.position.set(...pos);
  m.scale.set(...scale);
  m.castShadow = true;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}

export function cylinder(parent, pos, r, h, material, seg = 48) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, seg, 1), material);
  m.position.set(...pos);
  m.castShadow = true;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}

export function roundedCyl(parent, pos, r, h, bevel, material) {
  // a capsule-ish cylinder with rounded rims, built from a lathe profile
  const pts = [];
  pts.push(new THREE.Vector2(0, -h / 2));
  for (let i = 0; i <= 8; i++) {
    const a = -Math.PI / 2 + (Math.PI / 2) * (i / 8);
    pts.push(new THREE.Vector2(r - bevel + Math.cos(a) * bevel, -h / 2 + bevel + Math.sin(a) * bevel));
  }
  for (let i = 0; i <= 8; i++) {
    const a = (Math.PI / 2) * (i / 8);
    pts.push(new THREE.Vector2(r - bevel + Math.cos(a) * bevel, h / 2 - bevel + Math.sin(a) * bevel));
  }
  pts.push(new THREE.Vector2(0, h / 2));
  const m = new THREE.Mesh(new THREE.LatheGeometry(pts, 64), material);
  m.position.set(...pos);
  m.castShadow = true;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}

export function arc(parent, radius, a0, a1, thick, material, pos, rot = [0, 0, 0]) {
  // a bent tube in the xy plane (angles in degrees)
  const pts = [];
  for (let i = 0; i <= 20; i++) {
    const a = THREE.MathUtils.degToRad(a0 + (a1 - a0) * (i / 20));
    pts.push(new THREE.Vector3(Math.cos(a) * radius, Math.sin(a) * radius, 0));
  }
  const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 32, thick, 12, false);
  const m = new THREE.Mesh(g, material);
  m.position.set(...pos);
  m.rotation.set(...rot);
  parent.add(m);
  // round caps
  for (const p of [pts[0], pts[pts.length - 1]]) {
    const c = new THREE.Mesh(new THREE.SphereGeometry(thick, 12, 8), material);
    c.position.copy(p);
    m.add(c);
  }
  return m;
}

function rng(seed) {
  let s = seed;
  return () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
}

export function buildMitt(opts = {}) {
  const { afro = true, seed = 7 } = opts;
  const rand = rng(seed);
  const root = new THREE.Group();
  const body = new THREE.Group();
  root.add(body);
  const g = mat(PAL.glove, 0.38, { clearcoat: 0.35, clearcoatRoughness: 0.4 });
  const gd = mat(PAL.gloveD, 0.5);
  const cream = mat(PAL.cream, 0.7), band = mat(PAL.band, 0.5);
  const white = mat(PAL.white, 0.2), pupil = mat(PAL.pupil, 0.15), hair = mat(PAL.hair, 0.95);
  // cuff and band
  roundedCyl(body, [0, 0.32, 0], 0.52, 0.64, 0.08, cream);
  roundedCyl(body, [0, 0.34, 0], 0.535, 0.16, 0.03, band);
  // fist and thumb
  const fist = sphere(body, [0, 1.22, 0], [0.78, 0.72, 0.68], g, 64);
  const thumb = sphere(body, [-0.62, 1.02, 0.22], [0.2, 0.36, 0.2], g);
  thumb.rotation.set(THREE.MathUtils.degToRad(-15), THREE.MathUtils.degToRad(28), THREE.MathUtils.degToRad(18));
  arc(body, 0.7, 200, 340, 0.018, gd, [0, 1.5, 0], [Math.PI / 2, 0, 0]);
  // face
  const face = new THREE.Group();
  face.position.set(0.06, 1.24, 0.6);
  body.add(face);
  const eyes = [];
  for (const sx of [-1, 1]) {
    const eye = new THREE.Group();
    eye.position.set(sx * 0.22, 0.08, 0.02);
    face.add(eye);
    sphere(eye, [0, 0, 0], [0.14, 0.17, 0.08], white, 32);
    const pp = sphere(eye, [0, -0.02, 0.07], [0.085, 0.1, 0.035], pupil, 24);
    sphere(pp, [-0.4, 0.5, 0.9], [0.33, 0.28, 0.4], white, 12);
    const brow = arc(face, 0.12, 55, 125, 0.03, hair, [sx * 0.22, 0.13, 0.05], [0, 0, THREE.MathUtils.degToRad(10 * sx)]);
    eyes.push({ eye, pp, brow });
  }
  const smile = arc(face, 0.13, 205, 335, 0.03, pupil, [0, -0.07, 0.07]);
  const mouthO = sphere(face, [0, -0.16, 0.06], [0.065, 0.08, 0.03], pupil, 24);
  mouthO.visible = false;
  for (const sx of [-1, 1]) sphere(face, [sx * 0.38, -0.1, 0.0], [0.085, 0.05, 0.03], mat(PAL.cheek, 0.8), 16);
  // afro
  let afroG = null;
  if (afro) {
    afroG = new THREE.Group();
    afroG.position.set(0, 1.82, -0.1);
    body.add(afroG);
    sphere(afroG, [0, 0, 0], [0.8, 0.48, 0.72], hair, 40);
    for (let i = 0; i < 74; i++) {
      const th = rand() * Math.PI * 2;
      const ph = Math.acos(1 - rand() * 1.05);
      const x = 0.8 * Math.sin(ph) * Math.cos(th), z = 0.72 * Math.sin(ph) * Math.sin(th), y = 0.48 * Math.cos(ph);
      if (z > 0.45 && y < 0.06) continue;
      const r = 0.16 + rand() * 0.08;
      sphere(afroG, [x, y, z], [r, r * 0.92, r], hair, 18);
    }
  }
  const api = {
    root, body, face, eyes, smile, mouthO, fist, afro: afroG,
    pose({ blink = 0, look = [0, 0], mood = 'smile', squash = 0, tilt = 0, brow = 0 } = {}) {
      body.scale.set(1 + squash * 0.2, 1 - squash * 0.22, 1 + squash * 0.2);
      body.rotation.z = tilt;
      for (const e of eyes) {
        e.eye.scale.y = Math.max(0.08, 1 - blink);
        e.pp.position.x = look[0] * 0.04;
        e.pp.position.y = -0.02 + look[1] * 0.04;
        e.brow.position.y = 0.13 + brow * 0.05;
      }
      smile.visible = mood === 'smile';
      mouthO.visible = mood === 'o';
    },
  };
  api.pose();
  return api;
}

export function glove3d(color = PAL.glove, dark = PAL.gloveD) {
  // a plain glove (no face), knuckles pointing along +x
  const g = new THREE.Group();
  const m = mat(color, 0.38, { clearcoat: 0.35 }), cream = mat(PAL.cream, 0.7), band = mat(dark, 0.5);
  sphere(g, [0.15, 0, 0], [0.62, 0.52, 0.55], m, 48);
  const th = sphere(g, [0.05, 0.38, 0.28], [0.3, 0.16, 0.16], m, 24);
  th.rotation.z = 0.3;
  const cuff = roundedCyl(g, [-0.55, 0, 0], 0.36, 0.5, 0.06, cream);
  cuff.rotation.z = Math.PI / 2;
  const bd = roundedCyl(g, [-0.55, 0, 0], 0.37, 0.12, 0.02, band);
  bd.rotation.z = Math.PI / 2;
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; } });
  return g;
}

// ---------- the human avatar: a cartoon boxer with an afro ----------
const UP = new THREE.Vector3(0, 1, 0);
export function limb(mesh, a, b) {
  // stretch a unit capsule (length 1 along y) between points a and b
  const d = new THREE.Vector3().subVectors(b, a);
  const len = d.length();
  mesh.position.copy(a).addScaledVector(d, 0.5);
  mesh.quaternion.setFromUnitVectors(UP, d.clone().normalize());
  mesh.scale.set(1, len, 1);
}

export function buildBoxer(opts = {}) {
  const { skin = '#8A5636', hair = '#22160F', top = P2.top, shorts = P2.shorts, trim = P2.trim, seed = 11 } = opts;
  const rand = rng(seed);
  const root = new THREE.Group();
  const body = new THREE.Group();
  root.add(body);
  const sk = mat(skin, 0.55, { sheen: 0.4, sheenColor: '#FFB89A' });
  const hm = mat(hair, 0.95), wht = mat(PAL.white, 0.2), pup = mat(PAL.pupil, 0.15);
  const topM = mat(top, 0.7), shM = mat(shorts, 0.35, { clearcoat: 0.5 }), trimM = mat(trim, 0.5);
  const bootM = mat('#F4F1F6', 0.5), bootT = mat(PAL.glove, 0.45);
  // legs and boots
  const legs = [];
  for (const sx of [-1, 1]) {
    const leg = new THREE.Mesh(new THREE.CapsuleGeometry(0.115, 1, 6, 16), sk);
    leg.castShadow = true; body.add(leg);
    const boot = sphere(body, [sx * 0.21, 0.13, 0.06], [0.16, 0.14, 0.25], bootM, 32);
    sphere(boot, [0, 0.35, 0.05], [0.9, 0.35, 0.8], bootT, 24);
    legs.push({ leg, boot, sx });
  }
  // shorts and waistband
  const shortsG = roundedCyl(body, [0, 0.86, 0], 0.37, 0.4, 0.1, shM);
  shortsG.scale.z = 0.82;
  const wb = roundedCyl(body, [0, 1.05, 0], 0.375, 0.09, 0.03, trimM);
  wb.scale.z = 0.83;
  // torso in a tank top, with shoulders in skin
  const torso = sphere(body, [0, 1.36, 0], [0.38, 0.36, 0.27], topM, 48);
  for (const sx of [-1, 1]) sphere(body, [sx * 0.33, 1.56, 0], [0.13, 0.12, 0.13], sk, 24);
  const neck = cylinder(body, [0, 1.68, 0], 0.11, 0.16, sk, 24);
  // head
  const headG = new THREE.Group();
  headG.position.set(0, 2.12, 0);
  body.add(headG);
  sphere(headG, [0, 0, 0], [0.5, 0.52, 0.47], sk, 64);
  for (const sx of [-1, 1]) sphere(headG, [sx * 0.49, -0.02, 0], [0.08, 0.11, 0.06], sk, 20);
  sphere(headG, [0, -0.07, 0.46], [0.075, 0.06, 0.06], sk, 20);
  const face = new THREE.Group();
  face.position.set(0, 0, 0.42);
  headG.add(face);
  const eyes = [];
  for (const sx of [-1, 1]) {
    const eye = new THREE.Group();
    eye.position.set(sx * 0.17, 0.07, 0.0);
    face.add(eye);
    sphere(eye, [0, 0, 0], [0.095, 0.115, 0.05], wht, 32);
    const pp = sphere(eye, [0, -0.01, 0.045], [0.06, 0.072, 0.025], pup, 24);
    sphere(pp, [-0.4, 0.5, 0.9], [0.33, 0.28, 0.4], wht, 12);
    const brow = arc(face, 0.09, 55, 125, 0.024, hm, [sx * 0.17, 0.13, 0.03], [0, 0, THREE.MathUtils.degToRad(10 * sx)]);
    eyes.push({ eye, pp, brow });
  }
  const smile = arc(face, 0.1, 210, 330, 0.022, pup, [0, -0.13, 0.02]);
  const mouthO = sphere(face, [0, -0.2, 0.02], [0.05, 0.065, 0.025], pup, 24);
  mouthO.visible = false;
  // afro
  const afro = new THREE.Group();
  afro.position.set(0, 0.3, -0.1);
  headG.add(afro);
  sphere(afro, [0, 0.05, 0], [0.6, 0.46, 0.56], hm, 40);
  for (let i = 0; i < 90; i++) {
    const th = rand() * Math.PI * 2, ph = Math.acos(1 - rand() * 1.2);
    const x = 0.6 * Math.sin(ph) * Math.cos(th), z = 0.56 * Math.sin(ph) * Math.sin(th), y = 0.46 * Math.cos(ph) + 0.05;
    if (z > 0.22 && y < 0.2) continue;          // keep the face and forehead clear
    const r = 0.13 + rand() * 0.07;
    sphere(afro, [x, y, z], [r, r * 0.92, r], hm, 16);
  }
  // arms with gloves
  const arms = [];
  for (const sx of [-1, 1]) {
    const upper = new THREE.Mesh(new THREE.CapsuleGeometry(0.085, 1, 6, 12), sk);
    const fore = new THREE.Mesh(new THREE.CapsuleGeometry(0.08, 1, 6, 12), sk);
    upper.castShadow = fore.castShadow = true;
    body.add(upper); body.add(fore);
    const glove = glove3d();
    glove.scale.setScalar(0.36);
    body.add(glove);
    arms.push({ sx, upper, fore, glove });
  }
  const tmp = new THREE.Vector3();
  const api = {
    root, body, headG, face, eyes, smile, mouthO, arms, legs,
    // lead / rear: 0..1 punch extension (lead is his left hand, our right); guard: 0 hands low, 1 hands up
    pose({ blink = 0, look = [0, 0], mood = 'smile', squash = 0, tilt = 0, brow = 0, lead = 0, rear = 0,
           guard = 1, guardL = null, guardR = null, bob = 0, headTurn = 0, headTilt = 0, crouch = 0,
           handL = null, handR = null, gloveYawL = null, gloveYawR = null } = {}) {
      body.position.y = bob - crouch * 0.12;
      body.scale.set(1 + squash * 0.12, 1 - squash * 0.14, 1 + squash * 0.12);
      body.rotation.z = tilt;
      headG.rotation.set(0, headTurn, headTilt);
      for (const e of eyes) {
        e.eye.scale.y = Math.max(0.08, 1 - blink);
        e.pp.position.x = look[0] * 0.03;
        e.pp.position.y = -0.01 + look[1] * 0.03;
        e.brow.position.y = 0.13 + brow * 0.04;
      }
      smile.visible = mood === 'smile';
      mouthO.visible = mood === 'o';
      for (const L of legs) {
        const hip = new THREE.Vector3(L.sx * 0.2, 0.8 - crouch * 0.12, 0);
        const ankle = new THREE.Vector3(L.sx * 0.22, 0.2, 0.02);
        limb(L.leg, ankle, hip);
      }
      for (const A of arms) {
        const ext = A.sx > 0 ? lead : rear;              // +x is his left hand (our right)
        const g = A.sx > 0 ? (guardL ?? guard) : (guardR ?? guard);
        const sh = new THREE.Vector3(A.sx * 0.36, 1.52, 0.02);
        const guardHand = new THREE.Vector3(A.sx * lerpN(0.36, 0.34, g), lerpN(1.18, 1.76, g), lerpN(0.34, 0.5, g));
        const punch = new THREE.Vector3(A.sx * 0.14, 1.84, 1.4);
        const over = A.sx > 0 ? handL : handR;
        let hand = guardHand.clone().lerp(punch, ext);
        let elbow = new THREE.Vector3(A.sx * lerpN(0.5, 0.36, ext), lerpN(1.16, 1.6, ext), lerpN(0.12, 0.6, ext));
        if (over) {
          // a scripted hand position (for hooks and body shots); the elbow swings out to the side
          hand = new THREE.Vector3(...over);
          elbow = sh.clone().lerp(hand, 0.5).add(tmp.set(A.sx * 0.3, -0.12, -0.08));
        }
        limb(A.upper, sh, elbow);
        limb(A.fore, elbow, hand);
        A.glove.position.copy(hand).add(tmp.set(0, 0, over ? 0 : 0.1));
        const yawOver = A.sx > 0 ? gloveYawL : gloveYawR;
        A.glove.rotation.set(0, yawOver ?? (-Math.PI / 2 + A.sx * lerpN(0.55, 0.1, ext)), A.sx * -0.2);
      }
    },
  };
  api.pose();
  return api;
}
const lerpN = (a, b, x) => a + (b - a) * x;
export const P2 = { top: '#4C3A5C', shorts: '#FFC845', trim: '#C9303F' };
