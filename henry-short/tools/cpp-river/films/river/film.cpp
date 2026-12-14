#include "film.hpp"
// Render (macOS, Apple command line tools, ffmpeg): cd tools/cpp-river && python3 mac_guide.py river, then
// ffmpeg -i renders/river/river-guide.mp4 -an -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p ../../public/video/dinosaurs-spring/river-cpp.mp4
// The engine is cpp-motion-guide (MIT, see LICENSE), changed for 9:16, 2x supersampling, glow and this scene's shader.
// The river surge for src/shorts/dinosaurs-spring: same camera move and timing as RiverScene in three.tsx.
// Frames of the short (30 fps), from F in its index.tsx. If the voice-over is re-timed, update these and re-render.
constexpr double MINUTES=600,SURGE=654,BEADS=759,RAINED=834,PADDLEFISH=895,XFADE=8;
constexpr double START=MINUTES-XFADE;
double riverX(double z){return 10*sin(z*.012)+4*sin(z*.031+1.3);}
double n2(double x,double z){return sin(x*.07+1.1)*sin(z*.05+.4)+.5*sin(x*.19+z*.13)+.25*sin(x*.41-z*.37+2.);}
double groundY(double x,double z){double d=fabs(x-riverX(z));
 return (d<16?-3.2+3.2*d*d/256:min(14.,(d-16)*.22))+1.6*n2(x,z)*sat(d/20);}
C hex(V c){auto q=[](double v){return C(clamp(v,0.,255.));};return q(c.x)<<16|q(c.y)<<8|q(c.z);}
double rnd(int i,int k){return noise(unsigned(i*131+k*7919+17));}
double fmod1(double x){return x-floor(x);}
// Ground, water grid and trees never change: build once, copy per frame. The shader sets ground and water height.
const vector<Face>& world(){
 static const vector<Face> w=[]{Scene s;
  s.group=GROUND;
  for(int i=0;i<210;i++)for(int j=0;j<230;j++){double x=-210+i*2,z=-10+j*2;s.quad({x,0,z},{x+2,0,z},{x+2,0,z+2},{x,0,z+2},0);}
  s.group=SET;
  for(double z=0;z<450;){double dz=z<200?.6:2.5;for(int i=0;i<72;i++){
   auto p=[&](double u,double z){return V{riverX(z)+(u/72-.5)*64,0,z};};
   s.quad(p(i,z),p(i+1,z),p(i+1,z+dz),p(i,z+dz),0);}z+=dz;}
  s.group=PROP;
  for(int i=0;i<900;i++){double z=-40+rnd(i,1)*520,x=riverX(z)+(rnd(i,2)<.5?-1:1)*(21+pow(rnd(i,3),.7)*120);
   double H=7+9*rnd(i,4),w=.8+.5*rnd(i,5),y=groundY(x,z);if(z<0)continue;
   bool pine=rnd(i,6)<.55;V base=pine?mix(rgb(0x2c4a2a),rgb(0x4a6638),rnd(i,7)):mix(rgb(0x33502a),rgb(0x5c7438),rnd(i,7));
   s.tube({x,y-.5,z},{x,y+H*(pine?1.:.6),z},.22*w,pine?.03:.1*w,0x3b2c20,5);
   int n=z<170?(pine?190:230):(pine?80:90);double big=z<170?1:1.6;
   for(int k=0;k<n;k++){int h=i*977+k;double a=2*pi*rnd(h,21),q=(k+.5)/n;V c,o;
    if(pine){double r=(1-q)*(2.1*w+.5)*(.55+.45*rnd(h,22))+.12,Y0=y+H*(.16+.86*q);
     V out{cos(a),0,sin(a)},side{-sin(a),0,cos(a)};double sw=(.2+.3*(1-q))*big;
     c={x,Y0+.25*r,z};o=c+out*r+V{0,-.42*r-.15,0};C col=hex(base*(.75+.5*rnd(h,23)));
     s.tri(c+side*sw,c-side*sw,o,col);s.tri(c+out*(r*.35)+side*sw*1.5,c+out*(r*.35)-side*sw*1.5,o+V{0,-.25,0},col);
    }else{double ph=acos(1-2*rnd(h,24)),R0=pow(rnd(h,22),.28)*(.82+.3*sin(3*a+i)*sin(2*ph));
     c=V{x,y+H*.64,z}+V{sin(ph)*cos(a)*3.1*w,cos(ph)*H*.36,sin(ph)*sin(a)*3.1*w}*R0;
     double z1=(.45+.6*rnd(h,25))*big,b=2*pi*rnd(h,26),e=2*pi*rnd(h,27);
     V u{cos(b),sin(e)*.6,sin(b)},v{-sin(b)*sin(e),cos(e),cos(b)};C col=hex(base*(.6+.35*rnd(h,23)+.3*(c.y-y)/H));
     s.tri(c+u*z1,c-u*(z1*.6)+v*z1,c-u*(z1*.6)-v*z1,col);}
   }}
  return s.triangles;}();
 return w;
}
void stage(Scene& s,Beat& b){
 double f=START+b.local,t=f/30,k=sat((f-START)/(PADDLEFISH-START)),u=sat((f-SURGE+10)/(PADDLEFISH-SURGE+10)),e=u<.5?4*u*u*u:1-pow(2-2*u,3)/2,z0=40-30*k;
 s.camera({8+4*k,22-6*k,z0},{0,0,z0+80},53.3);b.shadows=false;s.sun={-.15,.09,1};
 double front=170-120*e+z0-40,h=4.5;
 s.param[0]=float(t);s.param[1]=float(front);
 s.triangles=world();
 V F=(s.look-s.cam).unit(),RX=F.cross(Y).unit(),UP=RX.cross(F);
 // A round sprite facing the camera, optionally stretched by the screen-space vector `pull`.
 auto sprite=[&](V c,double r,C col,V pull={}){V A=UP,B=RX;double ra=r;
  V flat=pull-F*pull.dot(F);if(flat.len()>1e-6){A=flat.unit();B=A.cross(F);ra=r+flat.len();}
  s.tri(c+A*(2*ra),c-B*(1.7320508*r)-A*ra,c+B*(1.7320508*r)-A*ra,col);};
 auto tint=[](V c,double k){return hex(c*sat(k));};
 s.group=FX;
 int n=1500*sat((f-BEADS+12)/(RAINED-BEADS+12));
 for(int i=0;i<n;i++){double v=fmod1(t/4-rnd(i,8)),q=.5+.9*rnd(i,9);
  V p{8+4*k+(rnd(i,10)-.5)*160+14*v,70-74*v,z0-10+rnd(i,11)*260};if((p-s.cam).dot(F)<7)continue;
  double fl=.8+.2*sin(t*13+i);
  sprite(p,.65+.45*q,tint({255,186,104},.95*fl));
  V tail=V{-1.6,3.2,0}*q;sprite(p+tail*.42,.2,tint({255,138,58},1),tail*.8);}
 for(int i=0;i<40;i++){double v=fmod1(t/3-rnd(i,31)),L=30+60*rnd(i,32);
  V p{(rnd(i,33)-.5)*900+120*v,160+200*rnd(i,34)-90*v,300+500*rnd(i,35)},d=V{-.8,.6,0}*L;
  sprite(p+d*.5,.75,tint({255,150,80},1.4*sin(pi*v)),d*.5);sprite(p,2.4,tint({255,190,120},.9*sin(pi*v)));}
 s.group=14; // spray: red channel carries opacity, so each droplet cloud fades out
 for(int i=0;i<1500;i++){double sp=.7+.7*rnd(i,12),c=t*sp+rnd(i,13),p=fmod1(c);int g=i*7+int(c)*9973;
  double z=front+4-p*4.5+3*(rnd(g,14)-.5),x=riverX(z)+(rnd(g,15)-.5)*46;
  bool mist=i%6==0;double top=-1.2+h*(1.1+(mist?.4:.8)*pow(rnd(g,16),2)*4*p*(1-p)+.25*p*(mist?1.:0.));
  double r=mist?1.1+1.5*p+rnd(g,17):.07+.2*rnd(g,17)*rnd(g,18);
  V c0{x,top,z};if((c0-s.cam).dot(F)<4)continue;
  sprite(c0,r,hex(V{255,0,0}*((mist?.30:1.)*sin(pi*p))));}
}
const Film film{30,{{"River",int(PADDLEFISH-START)+1,stage}}};
