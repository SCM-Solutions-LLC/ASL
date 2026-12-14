// River-scene shader. Scene groups: 0 ground, 1 water, 2 foliage, 10 added light, 14 see-through spray.
#include <metal_stdlib>
using namespace metal;
struct Camera { float4 origin, forward, horizontal, vertical, sun, horizon, zenith; uint2 settings; float2 param; }; // param: time, surge front z
struct Triangle { packed_float3 a; uint paint; packed_float3 b; uint group; packed_float3 c; };
static_assert(sizeof(Triangle)==44 && sizeof(Camera)==128, "layout must match api.hpp");
struct Vertex { float4 position [[position]]; float3 world; float3 rgb [[flat]]; float3 normal [[flat]]; uint group [[flat]]; float3 weights; };

static float hash(float2 p){ p=fract(p*float2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
static float vnoise(float2 p){ float2 i=floor(p),f=p-i; f=f*f*(3-2*f);
  return mix(mix(hash(i),hash(i+float2(1,0)),f.x),mix(hash(i+float2(0,1)),hash(i+1),f.x),f.y); }
static float fbm(float2 p,int n){ float s=0,a=.5; for(int i=0;i<n;i++){ s+=a*vnoise(p); p=float2x2(1.6,1.2,-1.2,1.6)*p+3.1; a*=.5; } return s; }
static float3 hex(uint k){ return float3((k>>16)&255u,(k>>8)&255u,k&255u)/255.f; }

static float riverX(float z){ return 10*sin(z*.012)+4*sin(z*.031+1.3); }
static float groundY(float2 p){ float x=p.x,z=p.y,d=abs(x-riverX(z));
  float n=sin(x*.07+1.1)*sin(z*.05+.4)+.5*sin(x*.19+z*.13)+.25*sin(x*.41-z*.37+2);
  return (d<16 ? -3.2+3.2*d*d/256 : min(14.f,(d-16)*.22f))+1.6*n*saturate(d/20); }
// Distance behind the ragged leading edge, then the surface height there.
static float behind(float2 p,constant Camera& c){ return p.y-c.param.y+5*(fbm(float2(p.x*.16,c.param.x*.7),3)-.45)-.012*pow(abs(p.x-riverX(p.y)),2); }
static float waterY(float2 p,constant Camera& c,int n){
  float t=c.param.x,q=behind(p,c),up=smoothstep(-1.5f,5.f,q),u=(p.x-riverX(p.y))/60;
  float y=-1.2+4.5*up*(.75+.25*exp(-max(q,0.f)/40))+1.7*exp(-pow((q-4)/2.6,2));
  y-=up*7*smoothstep(21.f,32.f,abs(p.x-riverX(p.y))); // sink under the bank
  y+=.05*sin(p.y*.9-t*4+u*17)+.04*sin(p.y*1.7+t*3+u*29);
  float rough=.16+2.*up*(.35+exp(-max(q,0.f)/22));
  return y+rough*(fbm(p*float2(.35,.6)+float2(0,t*(up>.01?1.5:.5)),n)-.45); }

static float3 skyColor(float3 d,constant Camera& c,bool clouds=true){
  float h=max(d.y,0.f),toSun=max(0.f,dot(normalize(float3(d.x,0,d.z)),normalize(float3(c.sun.x,0,c.sun.z))));
  float3 s=mix(float3(.33,.175,.115),float3(.15,.075,.085),smoothstep(0.f,.16f,h));
  s=mix(s,float3(.042,.034,.066),smoothstep(.1f,.55f,h));
  s+=float3(.42,.22,.09)*exp(-h*19)*pow(toSun,7.f);
  float2 q=d.xz/(h+.16); float cloud=clouds?fbm(q*1.1+float2(c.param.x*.02,0),5):.5; cloud=mix(.5,cloud,smoothstep(.0f,.07f,d.y));
  s*=mix(.62,1.22,smoothstep(.3f,.7f,cloud));
  s+=float3(.13,.06,.035)*smoothstep(.5f,.75f,cloud)*exp(-h*5);
  return s; }
static float3 haze(float3 col,float3 p,constant Camera& c){
  float3 v=p-c.origin.xyz; float z=length(v); float3 d=v/z; d.y=max(d.y,.015f);
  float f=.93*(1-exp(-pow(max(z-35,0.f)/250,1.4f))); f*=mix(1.f,.8f,saturate(p.y/30));
  return mix(col,skyColor(d,c,false)*1.05,saturate(f)); }

vertex float4 backgroundVertex(uint i [[vertex_id]]){ return float4(i==2?3.f:-1.f,i==1?3.f:-1.f,0,1); }
fragment float4 backgroundPixel(float4 p [[position]],constant Camera& c [[buffer(1)]]){
  float2 px=p.xy*.5-.5*float2(c.horizon.w,c.zenith.w);
  float3 d=normalize(c.forward.xyz*c.horizontal.w+c.horizontal.xyz*px.x-c.vertical.xyz*px.y);
  return float4(skyColor(d,c)+(hash(p.xy)-.5)/200,1); } // dither: stops banding in the dark sky

static float4 projectPoint(float3 p,constant Camera& c){ float3 d=p-c.origin.xyz; float z=dot(d,c.forward.xyz);
  return float4(float2(dot(d,c.horizontal.xyz),dot(d,c.vertical.xyz))*c.horizontal.w*2/float2(c.horizon.w,c.zenith.w),c.forward.w,z); }
static Vertex make(uint index,const device Triangle* ts,constant Camera& c,bool fx){
  const device Triangle& q=ts[index/3]; uint k=index%3; float3 a=q.a,b=q.b,d=q.c; Vertex v;
  float3 p=k==0?a:(k==1?b:d);
  if(q.group==0)p.y=groundY(p.xz); if(q.group==1)p.y=waterY(p.xz,c,3);
  v.world=p; v.group=q.group; v.rgb=hex(q.paint); v.normal=normalize(cross(b-a,d-a)+1e-9);
  v.weights=float3(k==0,k==1,k==2);
  v.position=(q.group>=10)==fx ? projectPoint(p,c) : float4(0,0,0,-1); return v; }
vertex Vertex sceneVertex(uint i [[vertex_id]],const device Triangle* t [[buffer(0)]],constant Camera& c [[buffer(1)]]){ return make(i,t,c,false); }
vertex Vertex glowVertex(uint i [[vertex_id]],const device Triangle* t [[buffer(0)]],constant Camera& c [[buffer(1)]]){ return make(i,t,c,true); }

fragment float4 scenePixel(Vertex v [[stage_in]],constant Camera& c [[buffer(1)]]){
  float3 p=v.world,e=normalize(c.origin.xyz-p),sun=c.sun.xyz,col; float dist=length(c.origin.xyz-p);
  const float3 warm=float3(1.15,.62,.32),sky=float3(.15,.115,.13);
  if(v.group==0){
    float E=.15+dist*.004; float2 g=p.xz;
    auto H=[&](float2 s){ return groundY(s)+.55*fbm(s*.8,4)+.12*vnoise(s*5); };
    float h=H(g); float3 n=normalize(float3(h-H(g+float2(E,0)),E,h-H(g+float2(0,E))));
    float d=abs(p.x-riverX(p.z)),m=fbm(g*.5,4);
    col=mix(float3(.16,.115,.075),mix(float3(.115,.15,.065),float3(.23,.2,.10),smoothstep(.35f,.65f,m)),smoothstep(12.f,20.f,d+4*(m-.5)));
    col*=.7+.6*vnoise(g*3.5);
    col=col*(sky*(1.6+1.2*n.y)+warm*1.9*max(0.f,dot(n,normalize(sun+float3(0,.12,0)))));
  } else if(v.group==1){
    float E=.06+dist*.0035; float2 g=p.xz; float h=waterY(g,c,6);
    float3 n=normalize(float3(h-waterY(g+float2(E,0),c,6),E,h-waterY(g+float2(0,E),c,6)));
    float q=behind(g,c),t=c.param.x,up=smoothstep(-.5f,2.f,q);
    float fres=.04+.96*pow(1-saturate(dot(n,e)),5.f);
    float3 r=reflect(-e,n); r.y=abs(r.y)+.02;
    float3 body=mix(float3(.05,.046,.046),float3(.15,.105,.07),up);
    body*=.75+.9*max(0.f,dot(n,normalize(sun+float3(0,.35,0))));
    col=mix(body,skyColor(normalize(r),c)*1.25,saturate(fres)*mix(1.f,.55f,up));
    col+=warm*.5*pow(max(0.f,dot(normalize(r),normalize(sun+float3(0,.05,0)))),60.f)*mix(1.f,.35f,up);
    // foam: thick at the breaking edge, torn into streaks behind it
    float lace=fbm(float2(p.x*1.1+.5*p.y,p.z*.8+p.y*1.5+t*2.6),6),edge=exp(-pow((q-3.2)/3.2,2));
    float foam=smoothstep(.55f,.8f,lace+.36*edge+.1*up*exp(-max(q,0.f)/30)-.04)*up;
    float3 fc=float3(.74,.68,.6)*(sky*3.4+warm*.42*max(0.f,dot(n,normalize(sun+float3(0,.5,0)))))*(.25+1.5*lace);
    col=mix(col,fc,saturate(foam)*.85);
  } else {
    // leaf cards: ragged edges from noise, light coming through from the low sun behind
    float edge=min(v.weights.x,min(v.weights.y,v.weights.z));
    if(edge*3<.75*vnoise(p.xy*5+p.z*3.1)-.12) discard_fragment();
    float through=pow(max(0.f,dot(-e,normalize(float3(sun.x,.05,sun.z)))),5.f);
    col=v.rgb*(sky*(1.5+v.normal.y*.4)+warm*(.22+.5*through)*abs(dot(v.normal,sun)));
    col*=.75+.5*vnoise(p.xy*3+p.z);
  }
  col=haze(col,p,c);
  return float4(col+(hash(v.position.xy)-.5)/255,1); }

// One triangle per sprite; weights give the distance from its centre (0) to its edge (1).
fragment float4 glowPixel(Vertex v [[stage_in]],constant Camera& c [[buffer(1)]]){
  float2 q=v.weights.x*float2(0,2)+v.weights.y*float2(-1.7320508,-1)+v.weights.z*float2(1.7320508,-1);
  float r=length(q); if(r>1)discard_fragment();
  float fade=exp(-length(v.world-c.origin.xyz)/330),soft=(1-r)*(1-r);
  if(v.group==14){ float a=v.normal.x*0+soft*(.35+.65*vnoise(q*2.5+v.world.xy*.8))*v.rgb.r; // red carries opacity
    float3 col=haze(float3(.60,.49,.42),v.world,c); return float4(col*a,a); }
  float3 light=v.rgb*(1.0*soft*soft)+float3(1,.93,.78)*1.3*exp(-r*r*55)*max(v.rgb.r,v.rgb.g);
  return float4(light*fade,0); }
