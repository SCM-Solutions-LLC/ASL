// The two people: poses by reaching for points, so hands and feet land where a shot asks.
import { THREE, V, mat, lerp, sat } from "./engine.js";
const Q = THREE.Quaternion, D = Math.PI / 180;
const EYE_OUT = 8;
const figs = {};   // the cook and the diver are two builds on the same kind of skeleton
export async function loadBody() { for (const k of ["man", "diver"]) figs[k] = { data: await (await fetch(`body-${k}.json`)).json(), bin: await (await fetch(`body-${k}.bin`)).arrayBuffer() }; }
const geos = {};
function geo(name, fig = "man") {
  const key = fig + name, { data, bin } = figs[fig]; if (geos[key]) return geos[key].morph.length ? { ...geos[key], g: geos[key].g.clone() } : geos[key];
  const p = data.parts.find((q) => q.name === name), n = p.pos[1] / 3, q = new Uint16Array(bin, p.pos[0], n * 3), a = new Float32Array(n * 3);
  for (let i = 0; i < n * 3; i++) a[i] = p.lo[i % 3] + (q[i] / 65535) * (p.hi[i % 3] - p.lo[i % 3]);
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(a, 3)); g.setAttribute("color", new THREE.BufferAttribute(new Uint8Array(bin, p.col[0], n * 3), 3, true)); g.setIndex(new THREE.BufferAttribute(new (p.big ? Uint32Array : Uint16Array)(bin, p.idx[0], p.idx[1]), 1)); g.setAttribute("skinIndex", new THREE.BufferAttribute(new Uint8Array(bin, p.si[0], n * 4), 4)); g.setAttribute("skinWeight", new THREE.BufferAttribute(new Uint8Array(bin, p.sw[0], n * 4), 4, true)); g.computeVertexNormals(); if (/^(man|headonly|eye.)$/.test(name)) g.setAttribute("rest", new THREE.BufferAttribute(a.slice(), 3));
  return (geos[key] = { g, base: a.slice(), morph: p.morph.map((m) => new Int16Array(bin, m[0], m[1])) });
}
export class Person {
  constructor(parts, tint = {}) {
    const fig = parts.includes("suit") ? "diver" : "man", data = (this.data = figs[fig].data);
    this.o = new THREE.Group(); this.b = {}; this.rest = {}; this.par = {}; const bones = [];
    for (const q of data.bones) { const b = new THREE.Bone(); this.b[q.n] = b; this.rest[q.n] = V(...q.h); this.par[q.n] = q.p < 0 ? null : data.bones[q.p].n; b.position.copy(this.rest[q.n]); if (q.p >= 0) { b.position.sub(V(...data.bones[q.p].h)); bones[q.p].add(b); } bones.push(b); }
    this.o.add(bones[0]); this.o.updateMatrixWorld(true); const inv = data.bones.map((q) => new THREE.Matrix4().makeTranslation(-q.h[0], -q.h[1], -q.h[2])); this.sk = new THREE.Skeleton(bones, inv); this.m = {};
    for (const n of parts) { const { g } = geo(n, fig); const m = new THREE.SkinnedMesh(g, tint[n] ?? mat("#ffffff", { ...(/^(man|headonly|eye.|teeth)$/.test(n) ? { id: 201 } : {}), ...(n.startsWith("eye") ? { eye: 1, id: 202 } : {}), vc: 1, tex: n === "man" ? .05 : .1, scale: n === "man" ? 9 : 14, face: /^(man|headonly)$/.test(n) ? ((q) => [q.ex, q.ey, q.ez, q.up, q.lo, q.mw, q.chin, q.mz])(data.face) : n.startsWith("eye") ? [...data.eyes[n === "eyel" ? 0 : 1], 0, 0, 0, 0, 0] : null, warm: /man|head|eye|teeth/.test(n) ? .7 : n === 'gloves' ? .6 : 0, rim: n.startsWith("eye") || n === "teeth" || n === "man" ? 0 : .35, soft: n === "man" ? .01 : 0 })); m.bind(this.sk, new THREE.Matrix4()); m.frustumCulled = false; m.userData.part = n; this.o.add(m); this.m[n] = m; }
    this.fig = fig; this.face_ = ""; this.look();
  }
  reset() { for (const n in this.b) this.b[n].quaternion.identity(); this.b.root.position.copy(this.rest.root); return this; }
  turn(n, x = 0, y = 0, z = 0) { this.b[n].quaternion.multiply(new Q().setFromEuler(new THREE.Euler(x * D, y * D, z * D, "YXZ"))); return this; }
  // orientation and place of a bone in the figure's own space
  frame(n) { const c = []; for (let k = n; k; k = this.par[k]) c.unshift(k); const q = new Q(), p = V(); for (const k of c) { p.add(this.b[k].position.clone().applyQuaternion(q)); q.multiply(this.b[k].quaternion); } return { p, q }; }
  setQ(n, q) { const pq = this.par[n] ? this.frame(this.par[n]).q : new Q(); this.b[n].quaternion.copy(pq.invert().multiply(q)); }
  aim(n, child, to) { const f = this.frame(n); const r = this.rest[child].clone().sub(this.rest[n]).applyQuaternion(f.q).normalize(); const q = new Q().setFromUnitVectors(r, to.clone().sub(f.p).normalize()); this.setQ(n, q.multiply(f.q)); }
  limb(a, b, c, target, pole) {
    const S = this.frame(a).p, l1 = this.rest[b].distanceTo(this.rest[a]), l2 = this.rest[c].distanceTo(this.rest[b]); const d = target.clone().sub(S); let L = Math.min(d.length(), (l1 + l2) * .997); d.normalize(); const k = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(l1 * l1 - k * k, 0)); const p = pole.clone().sub(S); p.addScaledVector(d, -p.dot(d)).normalize(); const E = S.clone().addScaledVector(d, k).addScaledVector(p, h); this.aim(a, b, E); this.aim(b, c, S.clone().addScaledVector(d, L)); return E;
  }
  hand0(s) { const f = this.rest[`finger3-1.${s}`].clone().sub(this.rest[`wrist.${s}`]).normalize(), a = this.rest[`finger2-1.${s}`].clone().sub(this.rest[`finger5-1.${s}`]); const n = s === "R" ? a.clone().cross(f) : f.clone().cross(a); /* out of the palm */ n.addScaledVector(f, -n.dot(f)).normalize(); return [f, n]; }
  // wrist point, elbow direction point, where the fingers point, where the palm faces (all in the figure's space)
  arm(s, wrist, pole, f, n, lift = 0) {
    if (lift) this.turn(`clavicle.${s}`, 0, 0, (s === "L" ? 1 : -1) * lift);
    const E = this.limb(`upperarm01.${s}`, `lowerarm01.${s}`, `wrist.${s}`, wrist, pole); const [f0, n0] = this.hand0(s); f = f.clone().normalize(); n = n.clone().addScaledVector(f, -n.dot(f)).normalize();
    const B = (a, b) => new THREE.Matrix4().makeBasis(a, b, a.clone().cross(b)); const R = new Q().setFromRotationMatrix(B(f, n).multiply(B(f0, n0).transpose()));
    const w = this.frame(`wrist.${s}`), ax = w.p.clone().sub(E).normalize(), T = R.clone().multiply(w.q.clone().invert()); let tw = 2 * Math.atan2(V(T.x, T.y, T.z).dot(ax), T.w); tw = ((tw + 3 * Math.PI) % (2 * Math.PI)) - Math.PI; const l2 = this.frame(`lowerarm02.${s}`); this.setQ(`lowerarm02.${s}`, new Q().setFromAxisAngle(ax, tw * .62).multiply(l2.q)); this.setQ(`wrist.${s}`, R); return this;
  }
  leg(s, ankle, pole, toe) { this.limb(`upperleg01.${s}`, `lowerleg01.${s}`, `foot.${s}`, ankle, pole); if (toe) { const f = this.frame(`foot.${s}`), r = V(0, -.25, 1).applyQuaternion(f.q).normalize(); this.setQ(`foot.${s}`, new Q().setFromUnitVectors(r, toe.clone().normalize()).multiply(f.q)); } return this; }
  curl(s, k, thumb = k, spread = 0) {
    const [f, n] = this.hand0(s); for (let i = 2; i <= 5; i++) for (let j = 1; j <= 3; j++) { const b = `finger${i}-${j}.${s}`, e = this.data.bones.find((q) => q.n === b), d = V(...e.t).sub(V(...e.h)).normalize(); const kk = Array.isArray(k) ? k[i - 2] : k; this.b[b].quaternion.setFromAxisAngle(d.cross(n).normalize(), kk * [62, 78, 50][j - 1] * D); if (j === 1) this.b[b].quaternion.premultiply(new Q().setFromAxisAngle(n, (s === "L" ? 1 : -1) * (i - 3.4) * spread * D)); }
    for (let j = 1; j <= 3; j++) { const b = `finger1-${j}.${s}`; const to = this.rest[`finger3-1.${s}`].clone().addScaledVector(n, .045), e = this.data.bones.find((q) => q.n === b), d = V(...e.t).sub(V(...e.h)).normalize(); const ax = d.clone().cross(to.sub(V(...e.h)).normalize()).normalize(); this.b[b].quaternion.setFromAxisAngle(ax, thumb * [20, 24, 34][j - 1] * D); } return this;
  }
  // where he looks, in degrees from straight ahead: right is his left. Each eye is set a little outward, because the lids sit outside the eyeball's middle
  look(x = 0, y = 0) { for (const [n, k] of [["eyel", 1], ["eyer", -1]]) { const m = this.m[n]; if (!m) continue; const a = (x + k * EYE_OUT) * D, b = y * D; m.material.uniforms.uGaze.value.set(Math.sin(a) * Math.cos(b), Math.sin(b), Math.cos(a) * Math.cos(b)); } return this; }
  // blink and open, then the feeling: { fear, frown, sad, smile }, each 0 to 1
  face(blink, open, o = {}) {
    const k = [blink, open, o.fear ?? 0, o.frown ?? 0, o.sad ?? 0, o.smile ?? 0], key = k.join(); if (this.face_ === key) return this; this.face_ = key; const m = this.m.man ?? this.m.headonly; if (!m) return this; const a = m.geometry.attributes.position, { base, morph } = geos[this.fig + m.userData.part]; for (let i = 0; i < base.length; i++) { let v = 0; for (let j = 0; j < morph.length; j++) if (k[j]) v += morph[j][i] * k[j]; a.array[i] = base[i] + v * 1e-5; } a.needsUpdate = true; return this;
  }
  add(bone, o) { this.b[bone].add(o); return o; }
  at(n) { return this.rest[n].clone(); }
}
