import { THREE, V, C, mat, Painter, setLight, setAir, beam, specks, world } from "./engine.js"; import { loadBody, Person } from "./figure.js";
const q = new URLSearchParams(location.search), w = +(q.get("w") ?? 540); const P = new Painter(w, Math.round(w * 16 / 9), +(q.get("ss") ?? 1.5)); document.body.append(P.r.domElement);
await loadBody(); const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, 9 / 16, .05, 60);
const a = new Person(["man", "trunks", "eyel", "eyer", "teeth"]), b = new Person(["suit", "gloves", "boots"]); a.o.position.x = -.5; b.o.position.x = .5; scene.add(a.o, b.o);
const fl = new THREE.Mesh(new THREE.BoxGeometry(8, .1, 8), mat("#4a5a5c", { grime: .8 })); fl.position.y = -.05; scene.add(fl); const wl = new THREE.Mesh(new THREE.BoxGeometry(8, 6, .1), mat("#5f7274", { grime: 1 })); wl.position.z = -1.5; scene.add(wl);
a.turn("head", 5, 20); a.arm("L", V(.35, 1.25, .35), V(1, .8, -.3), V(-.3, .6, .6), V(-.5, 0, -1)).curl("L", .35); a.arm("R", V(-.2, 1.3, .45), V(-1, .8, -.2), V(.3, .5, .8), V(.3, .9, -.5)).curl("R", .9);
b.arm("R", V(-.15, 1.35, .5), V(-1, .8, -.2), V(.2, .1, 1), V(0, -1, .1)).curl("R", .15, .2, 5); b.leg("L", V(.12, .5, .35), V(.1, 1, 2), V(0, -.6, 1));
window.draw = (f) => { setAir({ up: "#2c5257", dn: "#142229", fog: "#0c2a2e", dens: .02 }); setLight(0, V(-1.8, 2.6, 2.4), V(.45, -.45, -.7), "#ffb765", 1, 9, 50, 40); setLight(1, V(3, 2, -1), null, "#3fa79c", .6, 7);
  const S = { scene, cam, shadow: 110 }; if (f == 0) { cam.position.set(0, 1.1, 5); cam.lookAt(0, .95, 0); } if (f == 1) { cam.position.set(-.3, 1.7, 1.3); cam.lookAt(-.5, 1.62, 0); } if (f == 2) { cam.position.set(-.1, 1.45, 1.35); cam.lookAt(-.3, 1.3, .3); } if (f == 3) { cam.position.set(.3, 1.5, 1.6); cam.lookAt(.4, 1.35, .3); }
  P.render(S, f / 30); return P.r.domElement.toDataURL("image/jpeg", .95); }; window.ready = 1;
