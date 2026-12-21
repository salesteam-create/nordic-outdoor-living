/* NOL POD, interactive 3D model for the product page gallery.
   Built in code to the published footprint (260 x 92 cm). Units are meters, y is up, +z faces the viewer.
   Exports mount(stage) and setColors(pod, cabinets). Three.js is vendored in assets/vendor/three. */
import * as THREE from "../vendor/three/three.module.min.js";
import { OrbitControls } from "../vendor/three/OrbitControls.js";
import { RoomEnvironment } from "../vendor/three/RoomEnvironment.js";
import { RoundedBoxGeometry } from "../vendor/three/RoundedBoxGeometry.js";
import { RectAreaLightUniformsLib } from "../vendor/three/RectAreaLightUniformsLib.js";

const SHADE = { gray: 0x3c3e42, white: 0xeeece7 };
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
const touch = matchMedia("(pointer: coarse)").matches;

let root, renderer, scene, camera, controls, running = false, last = 0;
let roof, struts = [], doors = [], podMats = [], cabMats = [], ledMat, ledLight;
let roofOpen = true, roofT = 1, doorsOpen = false, idleSince = 0, userMoved = false;
const ROOF_OPEN = -0.12, ROOF_CLOSED = 0.405, HINGE = new THREE.Vector3(0, 1.4, -0.44);

/* ---------- materials ---------- */
function mats(){
  const powder = (c) => new THREE.MeshStandardMaterial({ color: c, roughness: .62, metalness: .25 });
  const m = {
    pod: powder(SHADE.gray), podDark: powder(SHADE.gray),
    door: new THREE.MeshStandardMaterial({ color: SHADE.white, roughness: .42, metalness: .05 }),
    steel: new THREE.MeshStandardMaterial({ color: 0xd9dbdd, roughness: .26, metalness: 1 }),
    steelDark: new THREE.MeshStandardMaterial({ color: 0x9a9c9f, roughness: .35, metalness: 1 }),
    black: new THREE.MeshStandardMaterial({ color: 0x111214, roughness: .45, metalness: .4 }),
    blackMatte: new THREE.MeshStandardMaterial({ color: 0x161718, roughness: .7, metalness: .2 }),
    top: new THREE.MeshStandardMaterial({ color: 0x2b2c2e, roughness: .38, metalness: .1 }),
    inside: new THREE.MeshStandardMaterial({ color: 0x1c1d1f, roughness: .9 }),
    glass: new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: .04, metalness: 0, transparent: true, opacity: .16, envMapIntensity: 1.6, depthWrite: false }),
    fridgeIn: new THREE.MeshStandardMaterial({ color: 0xf3e6d2, emissive: 0xffd7a3, emissiveIntensity: .55, roughness: .6, side: THREE.BackSide }),
    wire: new THREE.MeshStandardMaterial({ color: 0xcfd1d3, roughness: .3, metalness: 1 }),
    green: new THREE.MeshPhysicalMaterial({ color: 0x5f7d3a, roughness: .08, transmission: 0, metalness: 0, clearcoat: 1, emissive: 0x24320f, emissiveIntensity: .35 }),
    amber: new THREE.MeshPhysicalMaterial({ color: 0xc58a3c, roughness: .1, clearcoat: 1, emissive: 0x5a3610, emissiveIntensity: .4 }),
    label: new THREE.MeshStandardMaterial({ color: 0xf2eee6, roughness: .8 }),
    can: new THREE.MeshStandardMaterial({ color: 0xc9ccd0, roughness: .25, metalness: 1 }),
    led: new THREE.MeshStandardMaterial({ color: 0xffe2b8, emissive: 0xffc982, emissiveIntensity: 2.2 })
  };
  podMats = [m.pod]; cabMats = [m.door]; ledMat = m.led;
  return m;
}

/* ---------- geometry helpers ---------- */
function shade(o){ o.traverse((n) => { if (n.isMesh){ n.castShadow = true; n.receiveShadow = true; } }); return o; }
// box from extents
function B(x1, x2, y1, y2, z1, z2, mat, r = .003){
  const w = x2 - x1, h = y2 - y1, d = z2 - z1;
  const g = r > 0 ? new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2.2, h / 2.2, d / 2.2)) : new THREE.BoxGeometry(w, h, d);
  const mesh = new THREE.Mesh(g, mat); mesh.position.set((x1 + x2) / 2, (y1 + y2) / 2, (z1 + z2) / 2);
  return shade(mesh);
}
function cyl(r, len, mat, seg = 24){ return shade(new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, seg), mat)); }
function between(mesh, a, b){ // orient a y-axis cylinder from a to b
  const d = new THREE.Vector3().subVectors(b, a), len = d.length();
  mesh.scale.set(1, len, 1); mesh.position.copy(a).addScaledVector(d, .5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
}

/* ---------- the POD ---------- */
function build(m){
  const pod = new THREE.Group();
  const PL = .07, CT = .79, TOP = .81, FZ = .43;

  // frame: side panels, plinth, back, back posts
  pod.add(B(-1.30, -1.21, 0, 1.0, -.46, .46, m.pod, .006), B(1.21, 1.30, 0, 1.0, -.46, .46, m.pod, .006));
  pod.add(B(-1.21, 1.21, 0, PL, -.40, .46, m.pod), B(-1.21, 1.21, 0, .02, -.46, -.40, m.pod, 0));
  pod.add(B(-1.21, 1.21, PL, 1.0, -.46, -.42, m.pod, 0));
  pod.add(B(-1.16, 1.16, 1.0, 1.40, -.46, -.42, m.pod, .002));
  pod.add(B(-1.16, -1.10, .99, 1.38, -.44, -.39, m.pod), B(1.10, 1.16, .99, 1.38, -.44, -.39, m.pod));
  // open cabinet boxes behind the doors: floor, back and partitions
  pod.add(B(-1.21, .556, PL, PL + .015, -.42, FZ, m.inside, 0), B(-1.21, .556, PL, CT, -.42, -.41, m.inside, 0));
  pod.add(B(-.29, -.282, PL, CT, -.41, FZ, m.inside, 0), B(.556, .561, PL, CT, -.41, FZ, m.inside, 0));

  // counter with cut-outs for sink and grill
  const s = new THREE.Shape(); const P = (x, z) => [x, -z];
  s.moveTo(...P(-1.21, -.42)); s.lineTo(...P(1.21, -.42)); s.lineTo(...P(1.21, .465)); s.lineTo(...P(-1.21, .465)); s.closePath();
  const hole = (x1, x2, z1, z2) => { const h = new THREE.Path(); h.moveTo(...P(x1, z1)); h.lineTo(...P(x1, z2)); h.lineTo(...P(x2, z2)); h.lineTo(...P(x2, z1)); h.closePath(); return h; };
  s.holes.push(hole(-1.06, -.66, -.30, .20), hole(-.27, .44, -.38, .13));
  const cg = new THREE.ExtrudeGeometry(s, { depth: TOP - CT, bevelEnabled: false }); cg.rotateX(-Math.PI / 2);
  const counter = shade(new THREE.Mesh(cg, m.top)); counter.position.y = CT; pod.add(counter);

  // sink: stainless basin and rim, black gooseneck faucet
  const sink = new THREE.Group();
  const bx1 = -1.05, bx2 = -.67, bz1 = -.29, bz2 = .19, by = .62;
  sink.add(B(bx1, bx2, by, by + .006, bz1, bz2, m.steel, 0));
  sink.add(B(bx1, bx1 + .004, by, TOP, bz1, bz2, m.steel, 0), B(bx2 - .004, bx2, by, TOP, bz1, bz2, m.steel, 0));
  sink.add(B(bx1, bx2, by, TOP, bz1, bz1 + .004, m.steel, 0), B(bx1, bx2, by, TOP, bz2 - .004, bz2, m.steel, 0));
  const rs = new THREE.Shape(); rs.moveTo(...P(-1.075, -.32)); rs.lineTo(...P(-.645, -.32)); rs.lineTo(...P(-.645, .225)); rs.lineTo(...P(-1.075, .225)); rs.closePath();
  rs.holes.push(hole(-1.05, -.67, -.29, .19));
  const rg = new THREE.ExtrudeGeometry(rs, { depth: .004, bevelEnabled: false }); rg.rotateX(-Math.PI / 2);
  const rim = shade(new THREE.Mesh(rg, m.steel)); rim.position.y = TOP; sink.add(rim);
  const drain = cyl(.022, .004, m.steelDark); drain.position.set(-.86, by + .007, -.05); sink.add(drain);
  const fx = -.86, fz = -.36;
  const neck = new THREE.CatmullRomCurve3([[fx, TOP, fz], [fx, 1.0, fz], [fx, 1.07, fz + .03], [fx, 1.08, fz + .1], [fx, 1.05, fz + .17], [fx, .99, fz + .19]].map((p) => new THREE.Vector3(...p)));
  sink.add(shade(new THREE.Mesh(new THREE.TubeGeometry(neck, 64, .011, 16), m.black)));
  const base = cyl(.022, .03, m.black); base.position.set(fx, TOP + .015, fz); sink.add(base);
  const lever = cyl(.007, .07, m.black); lever.rotation.z = Math.PI / 2.4; lever.position.set(fx + .04, .9, fz); sink.add(lever);
  pod.add(sink);

  // grill: control panel, knobs, hood with handle and thermometer
  const grill = new THREE.Group();
  grill.add(B(-.282, .45, .58, TOP + .002, .1, .462, m.steel, .004));
  grill.add(B(-.27, .44, .70, TOP + .004, -.38, .13, m.steel, 0));
  grill.add(B(-.282, .45, .555, .58, .1, .455, m.blackMatte, 0));
  [-.161, -.003, .151, .306].forEach((x) => {
    const k = cyl(.03, .035, m.steel, 32); k.rotation.x = Math.PI / 2; k.position.set(x, .675, .48); grill.add(k);
    const ring = cyl(.036, .004, m.steelDark, 32); ring.rotation.x = Math.PI / 2; ring.position.set(x, .675, .463); grill.add(ring);
  });
  const prof = new THREE.Shape(); const Q = (z, y) => [-z, y];
  prof.moveTo(...Q(-.37, TOP)); prof.lineTo(...Q(-.37, .95));
  prof.quadraticCurveTo(...Q(-.36, 1.04), ...Q(-.2, 1.04)); prof.lineTo(...Q(.02, 1.04));
  prof.quadraticCurveTo(...Q(.17, 1.04), ...Q(.17, .93)); prof.lineTo(...Q(.17, .835)); prof.lineTo(...Q(.15, TOP)); prof.closePath();
  const hg = new THREE.ExtrudeGeometry(prof, { depth: .69, bevelEnabled: true, bevelThickness: .004, bevelSize: .004, bevelSegments: 2, curveSegments: 28 });
  hg.rotateY(Math.PI / 2);
  const hood = shade(new THREE.Mesh(hg, m.steel)); hood.position.x = -.263; grill.add(hood);
  const bar = cyl(.011, .62, m.steel); bar.rotation.z = Math.PI / 2; bar.position.set(.083, .875, .225); grill.add(bar);
  [-.18, .35].forEach((x) => { const so = cyl(.008, .06, m.steel); so.rotation.x = Math.PI / 2; so.position.set(x, .875, .2); grill.add(so); });
  const th = cyl(.026, .012, m.steel, 32); th.rotation.x = Math.PI / 2 - .5; th.position.set(.083, .99, .135); grill.add(th);
  const face = cyl(.021, .002, m.label, 32); face.rotation.x = Math.PI / 2 - .5; face.position.set(.083, .993, .141); grill.add(face);
  pod.add(grill);

  // filler beside the grill (cabinet color)
  pod.add(B(.452, .556, .555, .79, FZ, .452, m.door, .003));

  // fridge: black frame, lit interior, shelves, bottles and cans, glass door
  const fr = new THREE.Group();
  fr.add(B(.561, .618, .071, CT, .40, .46, m.black, .003), B(1.142, 1.21, .071, CT, .40, .46, m.black, .003));
  fr.add(B(.618, 1.142, .071, .151, .40, .46, m.black, 0), B(.618, 1.142, .712, CT, .40, .46, m.black, 0));
  fr.add(B(.60, 1.17, .085, .118, .459, .466, m.blackMatte, 0));
  for (let x = .62; x < 1.16; x += .022) fr.add(B(x, x + .01, .09, .113, .462, .468, m.inside, 0));
  const inner = new THREE.Mesh(new THREE.BoxGeometry(.52, .57, .5), m.fridgeIn); inner.position.set(.88, .43, .17); fr.add(inner);
  [.31, .51].forEach((y) => { for (let z = -.05; z < .4; z += .03) fr.add(B(.62, 1.14, y, y + .004, z, z + .004, m.wire, 0)); fr.add(B(.62, 1.14, y, y + .006, .39, .4, m.wire, 0)); });
  const bottle = (mat, h) => {
    const pts = [[0, 0], [.03, 0], [.032, .005], [.032, h * .55], [.026, h * .68], [.012, h * .82], [.011, h * .97], [.013, h], [0, h]].map((p) => new THREE.Vector2(p[0], p[1]));
    const g = new THREE.Group(); g.add(shade(new THREE.Mesh(new THREE.LatheGeometry(pts, 24), mat)));
    const lab = shade(new THREE.Mesh(new THREE.CylinderGeometry(.0325, .0325, h * .22, 24, 1, true), m.label)); lab.position.y = h * .3; g.add(lab);
    return g;
  };
  [.68, .81, .94, 1.07].forEach((x) => { const b = bottle(m.green, .22); b.position.set(x, .515, .2); fr.add(b); });
  [.68, .81, .94, 1.07].forEach((x) => { const b = bottle(m.amber, .19); b.position.set(x, .12, .2); fr.add(b); });
  [.7, .79, .88].forEach((x) => { const c = cyl(.032, .12, m.can, 24); c.position.set(x, .375, .22); fr.add(c); });
  fr.add(B(.618, 1.142, .151, .712, .462, .466, m.glass, 0));
  const fh = cyl(.008, .52, m.steel); fh.position.set(.59, .43, .485); fr.add(fh);
  [.2, .66].forEach((y) => { const so = cyl(.005, .03, m.steel); so.rotation.x = Math.PI / 2; so.position.set(.59, y, .472); fr.add(so); });
  pod.add(fr);

  // doors: hinged groups so they can swing open
  const door = (x1, x2, y1, y2, hingeLeft, hy, hl) => {
    const g = new THREE.Group(), w = x2 - x1;
    g.position.set(hingeLeft ? x1 : x2, 0, FZ);
    const panel = B(0, w, y1, y2, 0, .022, m.door, .004); panel.position.x = hingeLeft ? w / 2 : -w / 2; g.add(panel);
    const hx = hingeLeft ? w - .035 : -w + .035;
    const h = B(hx - .007, hx + .007, hy - hl / 2, hy + hl / 2, .036, .048, m.black, .005); g.add(h);
    [hy - hl / 2 + .015, hy + hl / 2 - .015].forEach((y) => { const so = cyl(.004, .016, m.black); so.rotation.x = Math.PI / 2; so.position.set(hx, y, .03); g.add(so); });
    g.userData = { hingeLeft, open: 0, target: 0 };
    g.traverse((n) => { n.userData.door = g; });
    doors.push(g); pod.add(g);
  };
  door(-1.205, -.738, .074, .765, true, .47, .22); door(-.734, -.287, .074, .765, false, .47, .22);
  door(-.281, .129, .074, .553, true, .35, .17); door(.133, .556, .074, .553, false, .35, .17);

  // roof on a hinge at the back, LED strip underneath, gas struts
  roof = new THREE.Group(); roof.position.copy(HINGE);
  const slab = B(-1.37, 1.37, 0, .045, -.02, 1.0, m.pod, .008); roof.add(slab);
  roof.add(B(-1.37, 1.37, -.015, 0, .96, 1.0, m.pod, .003));
  roof.add(B(-1.15, 1.15, -.012, -.004, .9, .912, m.led, 0));
  ledLight = new THREE.RectAreaLight(0xffc98a, 9, 2.3, .06); ledLight.position.set(0, -.02, .9); ledLight.rotation.x = -Math.PI / 2; roof.add(ledLight);
  [-1, 1].forEach((sx) => { const hb = B(sx * 1.13 - .02, sx * 1.13 + .02, -.01, .03, -.03, .03, m.black, .003); roof.add(hb); });
  pod.add(roof);
  [-1, 1].forEach((sx) => {
    const body = cyl(.012, 1, m.black, 16), rod = cyl(.005, 1, m.steel, 12);
    const top = new THREE.Object3D(); top.position.set(sx * 1.255, -.01, .78); roof.add(top);
    struts.push({ body, rod, a: new THREE.Vector3(sx * 1.255, .985, .1), top }); pod.add(body, rod);
  });
  return pod;
}

function updateStruts(){
  const b = new THREE.Vector3();
  struts.forEach((s) => {
    s.top.getWorldPosition(b); const mid = new THREE.Vector3().lerpVectors(s.a, b, .58);
    between(s.body, s.a, mid); between(s.rod, mid, b);
  });
}

/* ---------- floor: soft contact shadow + light shadow catcher ---------- */
function floor(){
  const g = new THREE.Group();
  const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d");
  const grd = x.createRadialGradient(128, 128, 10, 128, 128, 128); grd.addColorStop(0, "rgba(0,0,0,.55)"); grd.addColorStop(.55, "rgba(0,0,0,.18)"); grd.addColorStop(1, "rgba(0,0,0,0)");
  x.fillStyle = grd; x.fillRect(0, 0, 256, 256);
  const ao = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 1.5), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }));
  ao.rotation.x = -Math.PI / 2; ao.position.y = .002; g.add(ao);
  const sh = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), new THREE.ShadowMaterial({ opacity: .22 }));
  sh.rotation.x = -Math.PI / 2; sh.receiveShadow = true; g.add(sh);
  return g;
}

/* ---------- UI overlay ---------- */
function ui(){
  const bar = document.createElement("div"); bar.className = "p3d-ui";
  bar.innerHTML =
    '<button type="button" class="p3d-btn" data-a="roof" aria-pressed="true">Close roof</button>' +
    '<button type="button" class="p3d-btn" data-a="doors" aria-pressed="false">Open doors</button>' +
    '<button type="button" class="p3d-btn p3d-ico" data-a="reset" aria-label="Reset view"><svg viewBox="0 0 24 24"><path d="M4 12a8 8 0 1 0 2.4-5.7M4 4v4.5h4.5"/></svg></button>';
  bar.addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b) return;
    if (b.dataset.a === "roof"){ roofOpen = !roofOpen; b.textContent = roofOpen ? "Close roof" : "Open roof"; b.setAttribute("aria-pressed", String(roofOpen)); }
    if (b.dataset.a === "doors"){ doorsOpen = !doorsOpen; doors.forEach((d) => { d.userData.target = doorsOpen ? 1 : 0; }); syncDoorBtn(); }
    if (b.dataset.a === "reset") resetView(true);
    kick();
  });
  const hint = document.createElement("p"); hint.className = "p3d-hint";
  hint.textContent = touch ? "Drag to turn. Pinch to zoom. Tap a door." : "Drag to turn. Scroll to zoom. Right-drag to move. Click a door to open it.";
  root.append(bar, hint);
}
function syncDoorBtn(){
  const any = doors.some((d) => d.userData.target === 1); doorsOpen = any;
  const b = root.querySelector('[data-a="doors"]'); b.textContent = any ? "Close doors" : "Open doors"; b.setAttribute("aria-pressed", String(any));
}

/* ---------- camera ---------- */
const HOME = { pos: new THREE.Vector3(2.5, 1.85, 5.6), target: new THREE.Vector3(0, .68, 0) };
let fly = null;
function fitDistance(){ const a = camera.aspect; return a < 1 ? 1 + (1 - a) * 1.6 : a > 1.4 ? .85 : 1; }
function resetView(animate){
  const to = HOME.pos.clone().sub(HOME.target).multiplyScalar(fitDistance()).add(HOME.target);
  if (!animate){ camera.position.copy(to); controls.target.copy(HOME.target); return; }
  fly = { t: 0, p0: camera.position.clone(), p1: to, t0: controls.target.clone() };
}

/* ---------- loop ---------- */
const ease = (t) => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
function kick(){ if (!running && root.isConnected){ running = true; last = performance.now(); requestAnimationFrame(tick); } }
function tick(now){
  if (!root.isConnected){ running = false; return; }
  const dt = Math.min(.05, (now - last) / 1000); last = now;
  let busy = false;
  // roof
  const goal = roofOpen ? 1 : 0;
  if (Math.abs(roofT - goal) > .001){ roofT += Math.sign(goal - roofT) * dt / 1.4; roofT = Math.max(0, Math.min(1, roofT)); busy = true; }
  const k = ease(roofT);
  roof.rotation.x = ROOF_CLOSED + (ROOF_OPEN - ROOF_CLOSED) * k;
  ledMat.emissiveIntensity = 2.2 * k; ledLight.intensity = 9 * k;
  updateStruts();
  // doors
  doors.forEach((d) => {
    const u = d.userData; if (Math.abs(u.open - u.target) > .001){ u.open += Math.sign(u.target - u.open) * dt / .7; u.open = Math.max(0, Math.min(1, u.open)); busy = true; }
    d.rotation.y = (u.hingeLeft ? -1 : 1) * 1.75 * ease(u.open);
  });
  // camera fly-back
  if (fly){
    fly.t = Math.min(1, fly.t + dt / .9); const e = ease(fly.t);
    camera.position.lerpVectors(fly.p0, fly.p1, e); controls.target.lerpVectors(fly.t0, HOME.target, e);
    if (fly.t >= 1) fly = null; busy = true;
  }
  // slow turntable until the visitor takes over
  controls.autoRotate = !reduce && !userMoved;
  if (controls.update()) busy = true;
  if (controls.autoRotate) busy = true;
  renderer.render(scene, camera);
  if (busy || now - idleSince < 400) requestAnimationFrame(tick); else running = false;
}

/* ---------- picking doors ---------- */
function picker(){
  const ray = new THREE.Raycaster(), p = new THREE.Vector2(); let down = null;
  const hit = (e) => {
    const r = renderer.domElement.getBoundingClientRect();
    p.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(p, camera);
    const h = ray.intersectObjects(doors, true)[0]; return h && h.object.userData.door;
  };
  const el = renderer.domElement;
  el.addEventListener("pointerdown", (e) => { down = [e.clientX, e.clientY]; });
  el.addEventListener("pointerup", (e) => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return;
    const d = hit(e); if (!d) return;
    d.userData.target = d.userData.target ? 0 : 1; syncDoorBtn(); kick();
  });
  if (!touch) el.addEventListener("pointermove", (e) => { if (e.buttons) return; el.style.cursor = hit(e) ? "pointer" : "grab"; });
}

/* ---------- setup ---------- */
function init(){
  root = document.createElement("div"); root.className = "p3d";
  try {
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "high-performance" });
  } catch (e){
    root.innerHTML = '<p class="p3d-fail">3D view needs WebGL, which this browser has turned off.</p>'; return;
  }
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  root.appendChild(renderer.domElement);

  RectAreaLightUniformsLib.init();
  scene = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(renderer), .04).texture;

  camera = new THREE.PerspectiveCamera(30, 1, .05, 60);
  const key = new THREE.DirectionalLight(0xffffff, 1.6); key.position.set(3.5, 6, 4.5); key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 6; key.shadow.bias = -.0004; key.shadow.normalBias = .02;
  Object.assign(key.shadow.camera, { left: -3, right: 3, top: 3, bottom: -2, near: 1, far: 15 });
  scene.add(key, new THREE.HemisphereLight(0xffffff, 0xd9d6cf, .35));

  const m = mats(); const pod = build(m); scene.add(pod, floor());

  controls = new OrbitControls(camera, renderer.domElement);
  Object.assign(controls, { enableDamping: true, dampingFactor: .08, minDistance: 2.2, maxDistance: 9, maxPolarAngle: Math.PI / 2 - .04, autoRotateSpeed: .6, screenSpacePanning: true, panSpeed: .8 });
  controls.addEventListener("start", () => { userMoved = true; root.classList.add("used"); kick(); });
  controls.addEventListener("change", () => { idleSince = performance.now(); kick(); });

  const ro = new ResizeObserver(() => {
    const w = root.clientWidth, h = root.clientHeight; if (!w || !h) return;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
    if (!userMoved) resetView(false);
    renderer.render(scene, camera); kick();
  });
  ro.observe(root);
  ui(); picker();
}

export function mount(stage){
  if (!root) init();
  stage.insertBefore(root, stage.firstChild);
  kick();
}
export function setColors(pod, cab){
  if (!root || !renderer) return;
  podMats.forEach((mt) => mt.color.setHex(SHADE[pod] || SHADE.gray));
  cabMats.forEach((mt) => mt.color.setHex(SHADE[cab] || SHADE.white));
  kick();
}
