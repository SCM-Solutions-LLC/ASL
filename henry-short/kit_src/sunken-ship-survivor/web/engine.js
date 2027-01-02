// A small painted-animation renderer on three.js: flat tone steps, ink lines found from depth, normals and object ids, light beams, silt, water.
import * as THREE from "three";
export { THREE };
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const C = (h) => new THREE.Color(h).convertLinearToSRGB();       // the painter works directly in display values
export const sat = (x) => Math.max(0, Math.min(1, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const ease = (x) => { x = sat(x); return x * x * (3 - 2 * x); };
export const ramp = (t, a, b) => ease((t - a) / (b - a));
export const keys = (t, ...k) => { if (t <= k[0][0]) return k[0][1]; for (let i = 1; i < k.length; i++) if (t < k[i][0]) return lerp(k[i - 1][1], k[i][1], ease((t - k[i - 1][0]) / (k[i][0] - k[i - 1][0]))); return k[k.length - 1][1]; };
export const rng = (s) => () => { s = (s * 1664525 + 1013904223) % 4294967296; return s / 4294967296; };
// slow organic drift, never periodic within a shot
export const drift = (t, s = 0, f = 1) => (Math.sin(t * .61 * f + s * 3.1) + Math.sin(t * 1.07 * f + s * 1.7 + 1.3) * .6 + Math.sin(t * .37 * f + s * 5.3 + 2.2) * .8) / 2.4;

const NL = 4;
export const world = {
  uT: { value: 0 }, uLP: { value: [...Array(NL)].map(() => V()) }, uLD: { value: [...Array(NL)].map(() => V(0, -1, 0)) }, uLC: { value: [...Array(NL)].map(() => new THREE.Color(0)) }, uLR: { value: [...Array(NL)].map(() => new THREE.Vector4(10, -2, -1.5, 0)) },
  uUp: { value: C("#1d3a40") }, uDn: { value: C("#0b161b") }, uFog: { value: C("#0c2a2e") }, uFogD: { value: .05 }, uWater: { value: new THREE.Vector4(-99, 0, 0, 0) }, uWaterC: { value: C("#2f7f80") }, uCaus: { value: 0 },
  uShM: { value: new THREE.Matrix4() }, uSh: { value: null }, uShOn: { value: 0 }, uDepth: { value: null }, uRes: { value: new THREE.Vector2(1, 1) }, uWave: { value: 0 },
};
export const NOISE = `
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){return .55*n3(p)+.3*n3(p*2.1+7.)+.15*n3(p*4.3+3.);}
float st(float e,float x,float w){return smoothstep(e-w,e+w,x);}
float caus(vec2 p,float t){float a=0.;vec2 q=p;for(int i=0;i<3;i++){float f=float(i);q+=vec2(sin(q.y*1.7+t*.9+f),cos(q.x*1.5-t*.8+f*2.))*.55;a+=abs(sin(q.x*1.3+q.y*.9+f));}return pow(1.-a/3.,2.);}
`;
const VERT = `
#include <common>
#include <skinning_pars_vertex>
attribute vec3 color,rest; varying vec3 vW,vN,vO,vC,vR; varying float vZ; uniform float uVC,uBend,uT;
void main(){
  vec3 objectNormal=normal;
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  vec3 transformed=position;
  #include <skinning_vertex>
  vO=position; vR=rest; vC=mix(vec3(1.),color,uVC); vec4 w=vec4(transformed,1.); vec3 n=objectNormal;
  #ifdef USE_INSTANCING
  w=instanceMatrix*w; n=mat3(instanceMatrix)*n; vO+=instanceMatrix[3].xyz*3.1;
  #endif
  #ifdef USE_INSTANCING_COLOR
  vC*=instanceColor;
  #endif
  w=modelMatrix*w; n=mat3(modelMatrix)*n;
  if(uBend>0.){float k=uBend*position.y; w.x+=sin(uT*.7+w.x*.6+w.y*.5)*k; w.z+=cos(uT*.55+w.z*.7+w.y*.4)*k;}
  vW=w.xyz; vN=n; vec4 v=viewMatrix*w; vZ=-v.z; gl_Position=projectionMatrix*v;
}`;
const FRAG = `precision highp float; precision highp sampler2D;
layout(location=0) out vec4 oC; layout(location=1) out vec4 oN;
in vec3 vW,vN,vO,vC,vR; in float vZ; uniform vec4 uFa,uFb; uniform float uFace; uniform vec3 uGaze;
uniform vec3 uFoamC,uCol,uEmit,uUp,uDn,uFog,uWaterC,uRimC; uniform float uTex,uTexS,uSpec,uRim,uId,uT,uFogD,uCaus,uShOn,uNoFog,uStreak,uGrime,uSoft,uTile,uWarm,uFoam,uVC; uniform vec4 uWater; uniform mat4 uShM; uniform sampler2D uSh;
uniform vec3 uLP[${NL}],uLD[${NL}],uLC[${NL}]; uniform vec4 uLR[${NL}];
${NOISE}
float shadow(vec3 p,float nl){ if(uShOn<.5) return 1.; vec4 q=uShM*vec4(p,1.); if(q.w<=0.) return 1.; vec3 s=q.xyz/q.w*.5+.5; if(s.x<0.||s.x>1.||s.y<0.||s.y>1.) return 1.; s.xy+=(vec2(n3(p*16.),n3(p*16.+9.))-.5)*.006; float d=q.w,b=.025+.05*(1.-nl),a=0.; for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++){vec2 c=s.xy*2048.+vec2(i,j)*1.3-.5,f=fract(c); ivec2 k=ivec2(c); float e=texelFetch(uSh,k,0).r+b<d?0.:1.,g=texelFetch(uSh,k+ivec2(1,0),0).r+b<d?0.:1.,h=texelFetch(uSh,k+ivec2(0,1),0).r+b<d?0.:1.,m=texelFetch(uSh,k+ivec2(1,1),0).r+b<d?0.:1.; a+=mix(mix(e,g,f.x),mix(h,m,f.x),f.y);} return smoothstep(.3,.7,a/25.); }
// the cook's crop, brows, moustache and goatee, laid on by place on the head: uFa = eye x, y, z and lip top; uFb = lip bottom, mouth half-width, chin, lip front
vec3 facePaint(vec3 a){ vec3 p=vR; float ax=abs(p.x),dy=p.y-uFa.y,dz=p.z-uFa.z,mw=uFb.y,lb=uFb.x; if(dy<-.19||ax>.115) return a; vec3 hr=vec3(.070,.052,.047); float g=(n3(p*420.)-.5),g2=n3(p*150.)-.5;
  // hair: a high rounded front line, a skin fade on the sides and nape
  float top=.082-.012*pow(ax/.05,3.)-.022*smoothstep(.050,.070,ax),nape=-.045+.02*smoothstep(-.17,-.12,dz); float line=mix(top,nape,smoothstep(-.095,-.125,dz)); line=mix(line,min(line,-.008),smoothstep(-.034,-.058,dz+g2*.004)*smoothstep(.046,.060,ax)); float e=dy-line+g2*.002; vec2 eq=vec2((dz+.078)/.036,(dy+.018)/.040); float ear=step(.06,ax)*(1.-smoothstep(.94,1.06,length(eq)));
  float side=max(smoothstep(.050,.066,ax),smoothstep(-.10,-.13,dz)); float fade=mix(smoothstep(-.002,.009,e+g*.008),smoothstep(-.002,.062,e+g*.012)*.95,side); a=mix(a,hr,fade*(1.-ear)*.96);
  // brows: low, full at the nose, arched past the middle, thin at the tail
  float u=(ax/uFa.x-.40)/1.18; float bc=.0160+.0050*sin(clamp(u,0.,1.)*2.35)-.0035*smoothstep(.72,1.,u); float bt=.0036*(1.-.68*smoothstep(.25,1.,u))*smoothstep(-.06,.16,u); float br=(1.-smoothstep(bt-.0010,bt+.0016,abs(dy-bc)+g*.0020))*step(0.,u+.05)*(1.-smoothstep(.95,1.04,u))*step(-.045,dz); a=mix(a,hr,br*.80);
  float fr=smoothstep(-.085,-.06,dz);
  // moustache: light, close to the lip, a little past the corners
  float my=uFa.w+.0045-.0075*smoothstep(.35*mw,1.15*mw,ax); float mt=.0030*(1.-.55*smoothstep(.2*mw,1.1*mw,ax))*(.45+.55*smoothstep(0.,.005,ax)); float mu=(1.-smoothstep(mt-.0012,mt+.0022,abs(p.y-my)+g*.0026))*(1.-smoothstep(mw*.96,mw*1.16,ax));
  // beard: a U along the jaw, clear skin under the lip, a small tuft in the middle
  vec2 q=vec2(ax/(mw*1.22),(p.y-lb+.006)/.0165); float cl=smoothstep(.90,1.16,length(q)+g*.14); float be=cl*(1.-smoothstep(lb-.008,lb+.006,p.y+g*.004+.16*max(0.,ax-.03)))*smoothstep(uFb.z-.034,uFb.z-.018,p.y)*(1.-smoothstep(.046,.078,ax+g*.012))*smoothstep(-.090,-.030,dz+g*.02); float tu=1.-smoothstep(.55,1.05,length(vec2(ax/.0085,(p.y-lb+.0065)/.0060))+g*.3);
  a=mix(a,hr,max(mu*.55,max(be*.80,tu*.62))*fr); float jaw=smoothstep(lb+.030,lb-.01,p.y+g*.01)*smoothstep(uFb.z-.035,uFb.z-.01,p.y)*fr; return mix(a,hr,jaw*.10*(1.-be)); }
void main(){
  vec3 N=normalize(vN); if(!gl_FrontFacing) N=-N; vec3 E=normalize(cameraPosition-vW);
  float so=uSoft+(uFace>.5?.10*smoothstep(-.17,-.10,vR.y-uFa.y):0.);   // the face is shaded more gently than the body
  float br=fbm(vO*uTexS)-.5, b2=fbm(vO*uTexS*vec3(.35,2.2,.35)+11.)-.5;
  vec3 alb=uCol*(uFoam>0.?vec3(1.):vC); if(uFace>.5) alb=facePaint(alb);
  if(uFace<-.5){ float q=acos(clamp(dot(normalize(vR-uFa.xyz),uGaze),-1.,1.))*57.3; alb=vec3(.66,.61,.55); alb=mix(alb,vec3(.10,.055,.035),1.-smoothstep(27.5,30.5,q)); alb=mix(alb,vec3(.20,.105,.055),(1.-smoothstep(21.,26.,q))*smoothstep(11.,17.,q)); alb=mix(alb,vec3(.018,.014,.014),1.-smoothstep(11.5,14.,q)); }  // the iris is painted where he looks
  float fo=0.; if(uFoam>0.){ float q=vC.x+(fbm(vW*vec3(1.6,1.,2.6)+vec3(0.,0.,uT*.12))-.5)*.9; fo=.45*st(.42,q,.03)+.55*st(.62,q,.025); alb=mix(alb,uFoamC,fo); } float tx=mix(br,b2,uStreak); tx=.6*(st(.06,tx,.02)-st(-.08,-tx,.02)*0.)-.5*st(.07,-tx,.02)+tx*.9; alb*=1.+uTex*tx;
  if(uTile>0.){vec3 a=abs(vN); vec2 q=(a.y>max(a.x,a.z)?vO.xz:a.x>a.z?vO.zy:vO.xy)/uTile; vec2 g=abs(fract(q)-.5); alb*=1.-.34*st(.465,max(g.x,g.y),.01); alb*=.93+.14*h3(vec3(floor(q),3.));}
  if(uGrime>0.){float g=.72*fbm(vO*2.1+5.)+.5*fbm(vO*7.); alb=mix(alb,alb*vec3(.62,.50,.40),uGrime*.8*st(.68,g,.03)); alb=mix(alb,alb*vec3(.45,.36,.30),uGrime*.7*st(.79,g,.02));}
  float bb=br*.16; vec3 up=mix(uUp,dot(uUp,vec3(.33))*vec3(1.35,1.02,.85),uWarm),dn=mix(uDn,dot(uDn,vec3(.33))*vec3(1.35,1.,.85),uWarm); vec3 c=alb*mix(dn,up,.25+.45*st(.42,.5+.5*N.y+bb,.03+so)+.3*st(.80,.5+.5*N.y+bb,.03+so));
  for(int i=0;i<${NL};i++){ vec3 L=uLP[i]-vW; float d=length(L); L/=d; vec4 R=uLR[i]; if(d>R.x) continue; float a=1.-d/R.x; a=a*a*(1.+.6*a); float cn=dot(-L,uLD[i]); float cone=.45*st(R.y,cn+bb*.05,.012)+.55*st(R.z,cn+bb*.05,.02); if(R.y<-1.) cone=1.;
    float nl=dot(N,L); float sh=i==0?shadow(vW+N*.01,max(nl,0.)):1.; float w=.018+so; float tn=.42*st(.04,nl+bb,w)+.33*st(.36,nl+bb,w)+.25*st(.72,nl+bb,w); tn*=sh;
    c+=alb*uLC[i]*tn*a*cone*1.9; vec3 H=normalize(L+E); c+=uLC[i]*uSpec*st(.5,pow(max(dot(N,H),0.),38.)+bb*.5,.05)*a*cone*sh*step(0.,nl); }
  float fr=1.-max(dot(N,E),0.); vec3 rc=uVC>.5?uRimC*(.10+2.2*alb):uRimC; c+=rc*uRim*st(uVC>.5?.80:.66,fr+bb*.4,.03)*(.35+.65*st(.5,.5+.5*N.y,.1));  // on people the edge light keeps the skin's own colour
  float uw=step(vW.y,uWater.x); if(uWater.y>0.){ c=mix(c,c*uWaterC*1.25+uWaterC*.05,uw*uWater.y); float wl=abs(vW.y-uWater.x-.012*sin(vW.x*7.+uT*1.3)); c+=uWaterC*.7*(1.-st(.012,wl,.004)); }
  if(uCaus>0.) c+=uWaterC*uCaus*st(.28,caus(vW.xz*1.1+vW.y*.5,uT),.05)*(.25+.75*max(N.y,0.))*mix(1.,uw,step(.01,uWater.y));
  if(uFace<-.5) c=max(c,alb*(.25*dot(uUp+uDn,vec3(.7))+.24));  // eyes never sink to black holes
  if(uFace<-.5){ vec3 g=normalize(uGaze+vec3(-.20,.24,0.)); float q=acos(clamp(dot(normalize(vR-uFa.xyz),g),-1.,1.))*57.3; c=mix(c,vec3(.95,.93,.86)*(.25+.9*dot(uUp,vec3(.5))+.2),(1.-smoothstep(3.2,5.0,q))*.6); }
  c+=uEmit; c=mix(c,uFog,(1.-exp(-vZ*uFogD))*(1.-uNoFog)); oC=vec4(c,uId); oN=vec4(N,vZ);
}`;
let ids = 0;
const all = [];
export function mat(col, o = {}) {
  const u = { ...world, uCol: { value: C(col) }, uEmit: { value: o.emit ? C(o.emit).multiplyScalar(o.glow ?? 1) : new THREE.Color(0) }, uTex: { value: o.tex ?? .16 }, uTexS: { value: o.scale ?? 3 }, uSpec: { value: o.spec ?? 0 }, uRim: { value: o.rim ?? 0 }, uRimC: { value: C(o.rimC ?? "#6fc7bd") }, uId: { value: o.id ?? (ids = (ids + 37) % 251) + 1 }, uVC: { value: o.vc ? 1 : 0 }, uBend: { value: o.bend ?? 0 }, uNoFog: { value: o.nofog ?? 0 }, uStreak: { value: o.streak ?? 0 }, uGrime: { value: o.grime ?? 0 }, so: { value: o.soft ?? 0 }, uTile: { value: o.tile ?? 0 }, uWarm: { value: o.warm ?? 0 }, uFoam: { value: o.foam ? 1 : 0 }, uFace: { value: o.eye ? -1 : o.face ? 1 : 0 }, uFa: { value: new THREE.Vector4(...(o.face?.slice(0, 4) ?? [0, 0, 0, 0])) }, uFb: { value: new THREE.Vector4(...(o.face?.slice(4) ?? [0, 0, 0, 0])) }, uGaze: { value: new THREE.Vector3(0, 0, 1) }, uFoamC: { value: C(o.foam ?? '#fff') } };
  const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: u, vertexShader: VERT.replace(/attribute /g, "in ").replace(/varying /g, "out "), fragmentShader: FRAG, side: o.side ?? THREE.DoubleSide });
  m.defaultAttributeValues = { color: [1, 1, 1] }; all.push(m); return m;
}
const depthMat = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, vertexShader: `#include <common>
#include <skinning_pars_vertex>
out float vZ; void main(){ vec3 transformed=position;
#include <skinbase_vertex>
#include <skinning_vertex>
vec4 w=vec4(transformed,1.);
#ifdef USE_INSTANCING
w=instanceMatrix*w;
#endif
w=viewMatrix*modelMatrix*w; vZ=-w.z; gl_Position=projectionMatrix*w; }`, fragmentShader: `precision highp float; in float vZ; out vec4 o; void main(){o=vec4(vZ);}` });

// see-through things, drawn over the inked picture: beams, glows, water, silt, bubbles
export function fx(frag, o = {}) {
  const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, depthTest: false, side: o.side ?? THREE.DoubleSide, blending: o.add ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: { ...world, uCol: { value: C(o.col ?? "#fff") }, uA: { value: o.a ?? 1 }, uSize: { value: o.size ?? .02 }, ...(o.u ?? {}) },
    vertexShader: o.vert ?? `out vec3 vW,vN,vO; out vec2 vU; out float vZ; uniform float uT; void main(){ vec4 w=vec4(position,1.);
#ifdef USE_INSTANCING
w=instanceMatrix*w;
#endif
w=modelMatrix*w; vW=w.xyz; vO=position; vN=mat3(modelMatrix)*normal; vU=uv; vec4 v=viewMatrix*w; vZ=-v.z; gl_Position=projectionMatrix*v; }`,
    fragmentShader: `precision highp float; precision highp sampler2D; in vec3 vW,vN,vO; in vec2 vU; in float vZ; out vec4 o; uniform sampler2D uDepth; uniform vec2 uRes; uniform vec3 uCol,uFog,uWaterC; uniform float uT,uA,uFogD; ${NOISE} ${o.decl ?? ""}
void main(){ float dz=texture(uDepth,gl_FragCoord.xy/uRes).w; if(dz<=0.) dz=1e4; float vis=${o.soft ? `smoothstep(0.,${o.soft.toFixed(3)},dz-vZ)` : "step(vZ,dz)"}; ${o.xray ? "vis=1.;" : ""} if(vis<=0.) discard; ${frag} o.a*=vis; }` });
  return m;
}
export const FXL = 1;
export const asFx = (m) => { m.traverse((o) => o.layers.set(FXL)); m.frustumCulled = false; return m; };
// a lamp beam: origin at the lamp, pointing along -z of its group
export function beam(len, r0, r1, col, a = .5) {
  const g = new THREE.CylinderGeometry(r0, r1, len, 48, 12, true); g.translate(0, -len / 2, 0); g.rotateX(Math.PI / 2);
  const m = fx(`vec3 N=normalize(vN),E=normalize(cameraPosition-vW); float f=abs(dot(N,E)); float k=-vO.z/${len.toFixed(2)}; float n=fbm(vW*vec3(1.1,1.3,1.1)+vec3(0.,uT*.05,uT*.03)); float v=pow(1.-k,1.5)*smoothstep(.05,.75,f)*(.75+.5*n); v=.35*st(.10,v,.04)+.3*st(.28,v,.05)+.35*st(.52,v,.06); o=vec4(uCol*v*uA,1.);`, { col, a, add: true, soft: .5 });
  return asFx(new THREE.Mesh(g, m));
}
export function glow(r, col, a = .8) {
  const s = new THREE.Mesh(new THREE.PlaneGeometry(2 * r, 2 * r), fx(`float d=length(vU-.5)*2.; float v=.25*(1.-st(.95,d,.05))*(1.-d)+.3*(1.-st(.5,d,.25))+.45*(1.-st(.16,d,.06)); o=vec4(uCol*v*uA,1.);`, { col, a, add: true, soft: .15 }));
  s.onBeforeRender = (r_, s_, cam) => {}; s.userData.face = true; return asFx(s);
}
// drifting silt or bubbles as round marks
export function specks(n, box, o = {}) {
  const r = rng(o.seed ?? 5), p = new Float32Array(n * 3), q = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) { p[3 * i + k] = lerp(box[0].getComponent(k), box[1].getComponent(k), r()); q[3 * i + k] = r(); } }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3)); g.setAttribute("rnd", new THREE.BufferAttribute(q, 3));
  const m = fx(o.ring ? `float d=length(gl_PointCoord-.5)*2.; float a=(1.-st(.95,d,.05))*st(.68,d,.08)*.9+.10*(1.-st(.9,d,.05))+.9*(1.-st(.17,length(gl_PointCoord-vec2(.33,.32))*2.,.06)); o=vec4(uCol,a*uA*vN.x);` : `float d=length(gl_PointCoord-.5)*2.; o=vec4(uCol*(1.-st(.6,d,.35))*uA*vN.x,1.);`, {
    col: o.col ?? "#bfe6dc", a: o.a ?? .5, size: o.size ?? .012, add: !o.ring && !o.solid, xray: o.xray, soft: .05, u: { uLo: { value: box[0] }, uHi: { value: box[1] }, uVel: { value: o.vel ?? V(0, -.02, 0) }, uOn: { value: o.on ?? 1 } },
    vert: `in vec3 rnd; out vec3 vW,vN,vO; out vec2 vU; out float vZ; uniform float uT,uSize,uOn; uniform vec3 uLo,uHi,uVel; uniform vec2 uRes;
void main(){ vec3 s=uHi-uLo; vec3 p=position+uVel*uT*(.5+rnd.x)+vec3(sin(uT*(.4+rnd.y)+rnd.z*40.),sin(uT*(.3+rnd.z)+rnd.x*40.)*.4,cos(uT*(.35+rnd.x)+rnd.y*40.))*${(o.wob ?? .05).toFixed(3)}; p=uLo+mod(p-uLo,s); vec3 e=smoothstep(0.,.08,(p-uLo)/s)*smoothstep(0.,.08,(uHi-p)/s); vec4 w=modelMatrix*vec4(p,1.); vW=w.xyz; vO=p; vU=vec2(0.); vec4 v=viewMatrix*w; vZ=-v.z; vN=vec3(e.x*e.y*e.z*step(rnd.y,uOn)*smoothstep(.15,.5,vZ)); gl_Position=projectionMatrix*v; gl_PointSize=min(uSize*(.5+1.2*rnd.z)*projectionMatrix[1][1]*uRes.y*.5/vZ,90.); }` });
  return asFx(new THREE.Points(g, m));
}
// water seen from above or below: a tinted sheet with drawn ripples
export function waterSheet(w, d, o = {}) {
  const g = new THREE.PlaneGeometry(w, d, 60, 60); g.rotateX(-Math.PI / 2);
  return asFx(new THREE.Mesh(g, fx(`vec3 E=normalize(cameraPosition-vW); float f=pow(1.-abs(E.y),2.); float c=caus(vW.xz*${(o.scale ?? 2.2).toFixed(2)},uT*.9); float l=st(.34,c,.03)*.8+st(.2,c,.05)*.25; vec3 k=mix(uCol*.55,uCol*1.15,st(.3,f+.3*c,.08)); o=vec4(k+uCol*l*.7,(${(o.op ?? .38).toFixed(2)}+.35*f+.25*l)*uA);`, { col: o.col ?? "#3f9a96", a: o.a ?? 1, soft: .03 })));
}

export class Painter {
  constructor(w, h, ss = 1.5) {
    this.r = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); this.r.setSize(w, h, false); this.r.outputColorSpace = THREE.LinearSRGBColorSpace; this.r.autoClear = false; this.w = w; this.h = h;
    const W = Math.round(w * ss), H = Math.round(h * ss); this.W = W; this.H = H;
    const o = { type: THREE.HalfFloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter };
    this.g = new THREE.WebGLRenderTarget(W, H, { ...o, count: 2 }); this.c = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false });
    this.sh = new THREE.WebGLRenderTarget(2048, 2048, { ...o, type: THREE.FloatType, format: THREE.RedFormat }); this.sc = new THREE.PerspectiveCamera(70, 1, .05, 60);
    const quad = (f, u) => { const s = new THREE.Scene(); s.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, uniforms: u, vertexShader: "out vec2 u; void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}", fragmentShader: `precision highp float; precision highp sampler2D; in vec2 u; out vec4 o; ${NOISE} ${f}` }))); s.children[0].frustumCulled = false; return s; };
    this.ink = { uG: { value: this.g.textures[0] }, uN: { value: this.g.textures[1] }, uP: { value: new THREE.Vector2(1 / W, 1 / H) }, uW: { value: ss * h / 1920 }, uInk: { value: C("#0a0f14") }, uFog: world.uFog, uFogD: world.uFogD, uBg0: { value: C("#0b1f26") }, uBg1: { value: C("#16383c") }, uLine: { value: 1 }, uCl: { value: 0 }, uClC: { value: C('#5a6f74') }, uT: world.uT, uHor: { value: 0 } };
    this.q1 = quad(`uniform sampler2D uG,uN; uniform vec2 uP; uniform float uW,uFogD,uLine; uniform vec3 uInk,uFog,uBg0,uBg1,uClC; uniform float uCl,uT,uHor;
void main(){ vec4 c=texture(uG,u),n=texture(uN,u); float z=n.w; if(z<=0.){c.rgb=mix(uBg0,uBg1,smoothstep(uHor,1.,u.y)); if(uCl>0.){float y=max(u.y-uHor,.02); float q=fbm(vec3(u.x*2.2+uT*.02,y*5.5,uT*.03))+.35*fbm(vec3(u.x*6.+uT*.03,y*13.,2.)); c.rgb=mix(c.rgb,uClC*.75,uCl*st(.60,q,.02)); c.rgb=mix(c.rgb,uClC,uCl*st(.74,q,.02)); c.rgb=mix(c.rgb,uClC*1.25,uCl*st(.88,q,.02));} z=1e3;}
 float w=uW*(.95+.75*n3(vec3(u*vec2(14.,24.),1.)))*mix(1.35,.75,smoothstep(1.,14.,z))*1.25; float e=0.,nr=1e4; for(int i=0;i<8;i++){ float a=float(i)*.785398; vec2 d=vec2(cos(a),sin(a))*uP*w; vec4 m=texture(uN,u+d),m2=texture(uN,u-d); float y=m.w<=0.?1e3:m.w,y2=m2.w<=0.?1e3:m2.w; float ci=texture(uG,u+d).a;
   nr=min(nr,y); float jump=smoothstep(.035,.07,(abs(y+y2-2.*z))/min(z,min(y,y2))); float di=abs(ci-c.a),id=di>1.5?1.:di>.5?smoothstep(2.5,1.7,z):0.;  // neighbours one id apart (eye and lid) are only outlined close up
   float cr=smoothstep(.45,.75,1.-dot(normalize(n.xyz+1e-5),normalize(m.xyz+1e-5)))*step(.5,abs(float(z<900.)))*.85; e=max(e,max(max(jump,id),cr)); }
 float f=exp(-min(z,nr)*uFogD); vec3 ik=mix(uFog*.75,uInk,f); c.rgb=mix(c.rgb,ik,e*uLine*mix(.35,1.,f)); o=vec4(c.rgb,1.); }`, this.ink);
    this.fin = { uC: { value: this.c.texture }, uT: world.uT, uPx: { value: new THREE.Vector2(w, h) }, uFade: { value: 0 }, uVig: { value: .55 }, uSat: { value: 1.08 } };
    this.q2 = quad(`uniform sampler2D uC; uniform vec2 uPx; uniform float uT,uFade,uVig,uSat; void main(){ vec2 p=.25/uPx; vec3 c=(texture(uC,u+p).rgb+texture(uC,u-p).rgb+texture(uC,u+vec2(p.x,-p.y)).rgb+texture(uC,u+vec2(-p.x,p.y)).rgb)*.25;
 vec2 q=u*uPx*1080./uPx.x; float g=n3(vec3(q*.55,1.))*.5+n3(vec3(q*.21,4.))*.3+n3(vec3(q*vec2(.05,.07),9.))*.35-.57; c*=1.+g*.15; c+=g*.012; c=max(c,0.); c=c/(1.+max(c-.75,0.)*.55); c=mix(c,c*c*(3.-2.*c),.35); float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,uSat); c+=vec3(.010,.022,.030)*(1.-smoothstep(0.,.3,l)); vec2 v=(u-.5)*vec2(1.,1.15); c*=1.-uVig*smoothstep(.28,.85,length(v)); c*=1.-uFade; o=vec4(c,1.); }`, this.fin);
    this.qc = new THREE.Camera();
  }
  render(S, t) {
    const r = this.r, { scene, cam } = S; world.uT.value = t; world.uRes.value.set(this.W, this.H); cam.aspect = this.w / this.h; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); scene.updateMatrixWorld();
    scene.traverse((o) => { if (o.userData.face) { o.quaternion.copy(cam.getWorldQuaternion(new THREE.Quaternion())); if (o.parent) o.quaternion.premultiply(o.parent.getWorldQuaternion(new THREE.Quaternion()).invert()); o.updateMatrixWorld(); } });
    world.uShOn.value = S.shadow ? 1 : 0;
    if (S.shadow) { const c = this.sc, p = world.uLP.value[0], d = world.uLD.value[0]; c.fov = S.shadow; c.position.copy(p); c.up.set(0, Math.abs(d.y) > .95 ? 0 : 1, Math.abs(d.y) > .95 ? 1 : 0); c.lookAt(p.clone().add(d)); c.updateProjectionMatrix(); c.updateMatrixWorld(); scene.overrideMaterial = depthMat; r.setRenderTarget(this.sh); r.setClearColor(0xffffff, 1); r.clear(); const hid = []; scene.traverse((o) => { if (o.userData.noShadow && o.visible) { hid.push(o); o.visible = false; } }); r.render(scene, c); hid.forEach((o) => (o.visible = true)); scene.overrideMaterial = null; world.uShM.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); world.uSh.value = this.sh.texture; }
    world.uDepth.value = null; r.setRenderTarget(this.g); r.setClearColor(0, 0); r.clear(); cam.layers.set(0); r.render(scene, cam);
    r.setRenderTarget(this.c); r.render(this.q1, this.qc); world.uDepth.value = this.g.textures[1]; cam.layers.set(FXL); r.render(scene, cam); cam.layers.set(0);
    world.uDepth.value = null; r.setRenderTarget(null); r.render(this.q2, this.qc);
  }
}
export function setLight(i, p, d, col, k, range, outer, inner) { world.uLP.value[i].copy(p); if (d) world.uLD.value[i].copy(d).normalize(); world.uLC.value[i].copy(C(col)).multiplyScalar(k); world.uLR.value[i].set(range, outer ? Math.cos(outer * Math.PI / 180) : -2, inner ? Math.cos(inner * Math.PI / 180) : -1.5, 0); }
export function setAir(o) { for (let i = 0; i < NL; i++) world.uLC.value[i].setRGB(0, 0, 0); world.uUp.value.copy(C(o.up ?? "#1d3a40")); world.uDn.value.copy(C(o.dn ?? "#0b161b")); world.uFog.value.copy(C(o.fog ?? "#0c2a2e")); world.uFogD.value = o.dens ?? .05; world.uWater.value.set(o.water ?? -99, o.water === undefined ? 0 : 1, 0, 0); world.uWaterC.value.copy(C(o.waterC ?? "#3f9a96")); world.uCaus.value = o.caus ?? 0; }
