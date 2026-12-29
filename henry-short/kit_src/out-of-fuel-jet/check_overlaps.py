"""Finds meshes that cut through each other: every pair of objects in a shot, at every STEP seconds, with the depth and how much of
the cut the camera sees. Run it on every shot before a full render (a contact sheet hides these faults).
Usage: python check_overlaps.py SHOT [STEP_S] [T0 T1]   (any Python with bpy). Under 6 mm, or a hand inside its own cuff, is normal."""
import sys,gc,math,os
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); os.chdir(D)
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
shot=sys.argv[1]; step=float(sys.argv[2]) if len(sys.argv)>2 else .5
rng=[float(x) for x in sys.argv[3:5]] if len(sys.argv)>4 else None
src=open('scenes.py').read().replace('if args.clip:','if True:\n    pass\nelif args.clip:',1)
sys.path.insert(0,D+'/edit'); import build; DUR={n:f/30 for n,_,f in build.shots()}
sys.argv=['scenes.py','--shot',shot,'--out','x','--pct','20','--samples','1']
G={'__name__':'scn','__file__':D+'/scenes.py'}
exec(compile(src,'scenes.py','exec'),G)
frame=G['frame']; S=bpy.context.scene; cam=S.camera
Pup=G['Puppet']
def owners():
    own={}
    ps=[o for o in gc.get_objects() if isinstance(o,Pup)]
    ps.sort(key=lambda p:p.head.name)
    for i,p in enumerate(ps):
        n='P%d'%i
        L=[p.head]+[o for o,_ in p.extra]+[q[0] for q in p.parts]+list(p.hands.values())+list(p.shoes.values())
        for s in 'LR':
            if 'arm'+s in p.__dict__:
                f,c,b=p.__dict__['arm'+s]; L+=[f,c]+b
        for o in L: own[o.name]=n
        for s in 'LR': own[p.hands[s].name]=n; tag[p.hands[s].name]='hand'+s
    return own,ps
tag={}
def visible(o):
    while o:
        if o.hide_render: return False
        o=o.parent
    return True
SKIP_IN={('head','hat'),('tophat','coat'),('collar','coat'),('button','coat'),('head','collar'),('beard','head'),('moustache','head'),('tophat','head'),('hatband','head'),('hatband','tophat'),('bonnet','head'),('forearm','coat'),('cuff','coat'),('cuff','forearm'),('bump','forearm'),('coat','trousers'),('shirt','trousers'),('trousers','shoe'),('coat','head'),('shirt','head'),('collar','beard'),('button','collar'),('coat','beard'),('gown','head'),('poncho','shirt'),('shawl','gown'),('bump','bump'),('cuff','bump'),('forearm','bump'),('shawl','head'),('poncho','head'),('coat','bonnet'),('gown','bonnet'),('shawl','bonnet'),('forearm','shirt'),('cuff','shirt')}
best={}; arms={}
dur=DUR.get(shot,1.0); ts=np.arange(rng[0] if rng else 0.0,(rng[1] if rng else dur),step)
frame(0.0); own,ps=owners()
for t in ts:
    frame(float(t)); bpy.context.view_layer.update(); own,ps=owners()
    dg=bpy.context.evaluated_depsgraph_get(); eye=cam.matrix_world.translation
    M=[]
    for o in S.objects:
        if o.type!='MESH' or not visible(o): continue
        e=o.evaluated_get(dg); me=e.data
        n=len(me.vertices)
        if n<4: continue
        co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co); mw=np.array(o.matrix_world)
        P=co.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]
        F=[tuple(p.vertices) for p in me.polygons]
        M.append((o,P,F,P.min(0),P.max(0)))
    for i,p in enumerate(ps):
        if not visible(p.head): continue
        (e1,w1),(e2,w2)=p.joint['L'],p.joint['R']; g=np.linspace(0,1,15)[:,None]
        A1,A2=e1+g*(w1-e1),e2+g*(w2-e2); dd=np.linalg.norm(A1[:,None]-A2[None],axis=2); dd[-3:,-3:]=9
        if dd.min()<.105*p.size: arms.setdefault('P%d'%i,[]).append((round(float(t),2),round(float(dd.min())*1000)))
    trees={}
    def tree(i):
        if i not in trees: trees[i]=BVHTree.FromPolygons([tuple(v) for v in M[i][1]],M[i][2])
        return trees[i]
    for i in range(len(M)):
        for j in range(i+1,len(M)):
            a,b=M[i],M[j]
            if (a[3]>b[4]).any() or (b[3]>a[4]).any(): continue
            na,nb=a[0].name.split('.')[0],b[0].name.split('.')[0]
            oa,ob=own.get(a[0].name),own.get(b[0].name)
            if oa is None and ob is None:   # props: only moving or grouped things matter; sets are built overlapping
                if na=='box' or nb=='box' or os.environ.get('PROPS') is None: continue
            if oa==ob and oa is not None:
                if (na,nb) in SKIP_IN or (nb,na) in SKIP_IN or na==nb=='bump': continue
                if 'hand' in (na,nb):
                    # own sleeve swallows the wrist: count only what is far from the wrist
                    pass
            ta,tb=tree(i),tree(j)
            if not ta.overlap(tb): continue
            d=0;pt=None;nv=0
            for (x,ty) in ((a,tb),(b,ta)):
                P=x[1]; o2=b if x is a else a
                m=((P>o2[3]-.001)&(P<o2[4]+.001)).all(1); Q=P[m]
                if len(Q)>1500: Q=Q[::len(Q)//1500+1]
                if oa==ob and oa is not None and 'hand' in (na,nb):
                    p=ps[int(oa[1:])]; h=a if na=='hand' else b
                    s=tag[h[0].name][-1]; wr=p.joint[s][1]
                    Q=Q[np.linalg.norm(Q-wr,axis=1)>(.078 if 'forearm' not in (na,nb) else .05)*p.size] if len(Q) else Q
                for v in Q:
                    loc,nor,_,dist=ty.find_nearest(Vector(v))
                    if loc is None: continue
                    if (Vector(v)-loc).dot(nor)<0:
                        nv+=1
                        if dist>d: d=dist;pt=(v,loc)
            if d<.004 or pt is None: continue
            # seen by the camera?  ray to the point where the surfaces meet
            prs=ta.overlap(tb); seen=0; tot=0
            for (fa,fb) in prs[::max(1,len(prs)//24)]:
                c=Vector(np.mean([a[1][k] for k in a[2][fa]],0)); v=c-eye
                u_=v.normalized(); h=S.ray_cast(dg,eye+u_*cam.data.clip_start,u_,distance=v.length*1.05); tot+=1
                if h[0] and (h[1]-c).length<.012:
                    q=G['bpy'].context.scene and cam.matrix_world.inverted()@c
                    from bpy_extras.object_utils import world_to_camera_view as w
                    uv=w(S,cam,c)
                    if 0<uv.x<1 and 0<uv.y<1: seen+=1; last=(round(uv.x,2),round(1-uv.y,2))
            if not seen: continue
            key=((oa or '-')+':'+tag.get(a[0].name,a[0].name),(ob or '-')+':'+tag.get(b[0].name,b[0].name))
            r=best.setdefault(key,[0,None,0,None,[]]); r[4].append(round(float(t),2))
            if d>r[0]: r[0]=d;r[1]=round(float(t),2);r[2]=seen/tot;r[3]=last
for i,p in enumerate(ps): print('WHO',shot,'P%d'%i,'at',np.round(p.now,2),'size',p.size)
for k,r in sorted(best.items(),key=lambda x:-x[1][0]*x[1][2]): print('CUT %s %-22s %-22s %4.0f mm at %.2f seen %.0f%% uv %s n=%d t=%s-%s'%(shot,k[0],k[1],r[0]*1000,r[1],r[2]*100,r[3],len(r[4]),r[4][0],r[4][-1]))

for k,v in arms.items(): print('ARMS',shot,k,'forearms touch (mm between centres)',v[:3],'n=%d'%len(v))
