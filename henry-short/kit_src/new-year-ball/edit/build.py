"""Assemble the New Year ball short: clips + graphics on the narration's line times, sound, end card.

Run graphics.js first (see README.md), then: python3 build.py v3 OUT.mp4   ("plan" as OUT prints the cut list only)
"""
import json,subprocess as sp,sys,os
from pathlib import Path
import numpy as np
from concurrent.futures import ThreadPoolExecutor
K=str(Path(__file__).resolve().parent.parent)+'/';V=sys.argv[1];OUT=sys.argv[2];FPS=30
T=json.load(open(K+f'timings_{V}.json'));L={x['id']:x for x in T['lines']};s=lambda i,o=-.2:L[i]['start']+o;e=lambda i:L[i]['end']
END=e('11b')+1.9
C=lambda n:C_({'20o':'20','02':'09'}.get(n,n))  # 20o: unused start of today's crowd; 02: the ship on the reef, from 2.0 s in, under "could sink a ship"
C_=lambda n:next((p for x in('_v5','_v4','_v3','_v2','') if os.path.exists(p:=K+f'clips/{n}{x}.mp4')),None)  # newest version
mid=lambda i,f:L[i]['start']+(L[i]['end']-L[i]['start'])*f
z16='crop=864:1536:20:190,scale=1080:1920:flags=lanczos'
S=[('01',0),('20o',s('01b')-.1),('03',s('01c')+.02),('02',mid('01c',.43)),('04s',s('02b')),('04',s('02b')+4.55),('05a',s('02b')+8.3),('05b',s('02b')+12.45),('G1',s('03a')),('07',s('04b')),('G2',mid('04b',.27)),('08',mid('04b',.82)),('09',s('04d')),('10w',mid('04d',.42)),('10',s('05b')),('11',s('06a')),('G3',s('06c')),('12',s('07a')),('13',s('07b')),('14',s('08a')),('15',mid('08a',.6)),('18',s('09b')),('18b',mid('09b',.58)),('19',s('10a')),('19b',s('10b')),('19c',s('10c')),('20',s('11b'))]
SS={'20':3.0,'02':2.0}  # clip 20_v3 comes in late, so its ball lands as the question ends
PL=[('04s',1.2,4.5,.56,.38),('10',2.5,9,.76,.7)]  # yellow name plate CHARLES SCOTT: shot, from, to (s into the shot), centre x and top y as fractions
dur=lambda p:float(sp.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames','-select_streams','v','-of','csv=p=0',p]).decode().strip().strip(','))/FPS
seg=[];miss=[]
for i,(n,t) in enumerate(S):
    ss=round(SS.get(n,0)*FPS);a=round(t*FPS);b=round((S[i+1][1] if i+1<len(S) else END)*FPS)
    p=f'/tmp/nyb-edit/{n.lower()}.mp4' if n[0]=='G' else C(n)
    if p is None: miss.append(n)
    elif dur(p)*FPS-ss<b-a-.5: print(f'SHORT {n}: have {dur(p)-ss/FPS:.2f}, need {(b-a)/FPS:.2f}')
    seg.append((n,p,a,b-a,ss))
    print(f'{n:4} {a/FPS:6.2f} {(b-a)/FPS:5.2f}s', os.path.basename(p) if p else 'MISSING')
if miss: print('missing',miss)
if OUT=='plan': sys.exit()
CL='scale=out_chroma_loc=left,' if b'out_chroma_loc' in sp.run(['ffmpeg','-v','error','-h','filter=scale'],capture_output=True).stdout else ''  # older ffmpeg has no such option and does not need it; the check at the end catches dropped sound either way
os.makedirs('/tmp/nyb-edit/seg',exist_ok=True)
GR='curves=all=0/0 0.25/0.36 0.6/0.74 1/1,eq=saturation=1.3:contrast=1.06'  # the storm-at-sea shots were too dark for a phone in daylight
def one(x):
    n,p,a,c,ss=x;f=f'/tmp/nyb-edit/seg/{n}.mp4';vf=(z16+',' if n=='16' else '')+(GR+',' if n in('02','07','08','09') else '')+'setsar=1,'+CL+'format=yuv420p'  # the maps have centred chroma: a change between segments makes ffmpeg restart the final filters and drop about 3 s of sound
    src=['-ss',f'{ss/FPS:.4f}','-i',p] if p else ['-f','lavfi','-i','color=0x444444:s=1080x1920:r=30']
    sp.run(['ffmpeg','-v','error','-y','-threads','2',*src,'-vf',vf,'-frames:v',str(c),'-r','30','-c:v','libx264','-preset','veryfast','-crf','12',f],check=True);return f
fs=[f'/tmp/nyb-edit/seg/{x[0]}.mp4' for x in seg] if len(sys.argv)>3 else list(ThreadPoolExecutor(2).map(one,seg))
open('/tmp/nyb-edit/l.txt','w').write(''.join(f"file '{f}'\n" for f in fs))
# ---- sound: own synthesis (sea, storm, ticking, night air) + CC0 bed
R=48000;N=int(END*R);rng=np.random.default_rng(5)
def noise(n,lo,hi):
    m=1<<int(np.ceil(np.log2(n)));F=np.fft.rfftfreq(m,1/R);X=np.fft.rfft(rng.standard_normal(m));X*=1/(1+(lo/np.maximum(F,1))**4)/(1+(F/hi)**4)/np.sqrt(np.maximum(F,40));y=np.fft.irfft(X)[:n];return y/np.sqrt((y**2).mean())
at={n:(a/FPS,(a+c)/FPS) for n,_,a,c,_s in seg};amb=np.zeros((N,2))
def add(a,b,y,g,fade=.35):
    i,j=int(a*R),min(N,int(b*R));n=j-i;w=np.minimum(1,np.minimum(np.arange(n),n-1-np.arange(n))/(fade*R));amb[i:j]+=(np.stack([np.roll(y,0)[:n],np.roll(y,997)[:n]],1)*(w*g)[:,None])
t=np.arange(N)/R;sea=noise(N,120,1400)*(.62+.38*np.sin(2*np.pi*t/5.3));storm=noise(N,45,700)*(.7+.3*np.sin(2*np.pi*t/3.1))+.35*noise(N,900,5000)*(.6+.4*np.sin(2*np.pi*t/2.3+1));air=noise(N,90,500)
tk=np.zeros(N);k=np.arange(int(.035*R))/R
for q,x in enumerate(np.arange(0,END-.1,.4)):
    c=np.exp(-k*260)*(np.sin(2*np.pi*(3100 if q%2 else 2500)*k)+.5*rng.standard_normal(len(k)));i=int(x*R);tk[i:i+len(k)]+=c
db=lambda x:10**(x/20)
add(at['01'][0],at['20o'][1],air,db(-44));add(*at['03'],sea,db(-39))
add(at['02'][0],at['02'][1],storm,db(-27))
add(at['04s'][0],at['04'][1],sea,db(-37))
add(at['05a'][0],at['05b'][1],tk*0+sea,db(-47))
add(*at['G1'],tk,db(-27))
add(at['07'][0],at['10w'][1],storm,db(-24));add(*at['10'],sea,db(-39))
add(at['11'][0],at['G3'][1],tk,db(-25));add(at['12'][0],at['13'][1],sea,db(-41));add(at['14'][0],at['15'][1],air,db(-42));add(at['18'][0],at['20'][1],air,db(-44))
if os.environ.get('FX','1')=='1':  # accents: a crowd swell on each drop, a thud at the strike and when today's ball lands
    import wave
    def wav(nm):
        w=wave.open(K+f'../../public/sfx/{nm}.wav');y=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype('f4')/32768
        if w.getnchannels()==2: y=y.reshape(-1,2).mean(1)
        assert w.getframerate()==R;return y
    def hit(t0,y,g):
        i=int(t0*R);n=min(len(y),N-i);amb[i:i+n]+=(y[:n]*g)[:,None]
    def cheer(a,b,g):
        n=int((b-a)*R)+2;tt=np.arange(n)/R;y=np.zeros(n)
        for q in range(14): y+=noise(n,300+q*170,700+q*260)*(.55+.45*np.sin(2*np.pi*tt*rng.uniform(.6,2.4)+rng.uniform(0,6.3)))
        y/=np.sqrt((y**2).mean());add(a,b,y*np.minimum(1,.35+tt/(.6*(b-a))),g,fade=.5)
    hit(at['10w'][0]+1.2,wav('thud'),db(-9));hit(at['10w'][0]+1.2,wav('rumble'),db(-14))
    def band(n,lo,hi): y=noise(n,lo,hi);return y/np.abs(y).max()
    for q in (0,1.05,3.05,4.10):  # plane on wood, timed to Scott's strokes
        n=int(.61*R);u=np.arange(n)/n;d=min(n,int((at['04s'][1]-at['04s'][0]-q)*R))
        if d>R*.1: hit(at['04s'][0]+q,(band(n,1400,5200)*(.75+.25*np.sin(2*np.pi*46*u*.61+3*u))*np.sin(np.pi*u)**.6*np.minimum(1,(d/n-u).clip(0)/.05))[:d],db(-12.5))
    for q in np.arange(.25,at['13'][1]-at['13'][0]-.9,1/.85):  # rope creak, one per heave on the time ball
        n=int(.7*R);u=np.arange(n)/R;y=np.zeros(n);c=0.
        while c<.62:
            i=int(c*R);k2=np.arange(min(n-i,int(.03*R)))/R;y[i:i+len(k2)]+=rng.uniform(.6,1)*np.exp(-k2*170)*(np.sin(2*np.pi*rng.uniform(560,640)*k2)+.6*np.sin(2*np.pi*rng.uniform(1250,1400)*k2));c+=1/(26+34*np.sin(np.pi*c/.62)+rng.uniform(-4,4))
        hit(at['13'][0]+q,y/np.abs(y).max()*np.sin(np.pi*np.minimum(1,u/.66))**.5,db(-13))
    for nm,g in (('20o',-27),('19',-25),('19b',-25),('19c',-25),('20',-24)): cheer(at[nm][0],at[nm][1],db(g))
    hit(at['20'][0]+5.4-SS['20'],wav('thud'),db(-14))
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(R),'-ac','2','-i','-','/tmp/nyb-edit/amb.wav'],input=amb.astype('<f4').tobytes(),check=True)
F=K+'../../public/fonts/Inter-Black.otf';pl=''.join(f",drawtext=fontfile={F}:text='CHARLES SCOTT':fontsize=46:fontcolor=0x3a2616:box=1:boxcolor=0xf9d23c:boxborderw=16:x={x}*w-tw/2:y={y}*h:enable='between(t,{at[n][0]+a:.3f},{min(at[n][1],at[n][0]+b)-.034:.3f})'" for n,a,b,x,y in PL)
qa,qb=e('05b')+.05,s('05c',-.15)  # a beat of near silence after "Only six survive."
M=K+'../../public/music/discovery.mp3';ec=e('11b')+.35;ef=round(ec*FPS)
sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/tmp/nyb-edit/l.txt','-framerate','30','-i','/tmp/nyb-edit/endcard/%03d.png','-i',K+f'narration_{V}.wav','-i',M,'-i','/tmp/nyb-edit/amb.wav','-filter_complex',
 f"[1:v]setpts=PTS-STARTPTS+{ef}/30/TB[ec];[0:v][ec]overlay=0:0:eof_action=repeat:enable='gte(t,{ef/30:.4f})',format=yuv420p{pl},scale=out_color_matrix=bt709:out_range=tv[v];"
 f"[2:a]aresample=48000,volume=7.5dB,apad,asplit[n][k];[3:a]aresample=48000,volume=0dB,afade=t=in:d=0.6,afade=t=out:st={END-2.2:.2f}:d=2.2[m];[m][4:a]amix=2:normalize=0,volume=eval=frame:volume='0.1+0.9*clip(max(({qa:.3f}-t)/0.35,(t-{qb:.3f})/0.45),0,1)'[b];[b][k]sidechaincompress=threshold=0.03:ratio=1.8:attack=60:release=500[bd];[n][bd]amix=2:normalize=0,aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[a]",
 '-map','[v]','-map','[a]','-t',f'{END:.3f}','-c:v','libx264','-preset',os.environ.get('PRE','medium'),'-crf','17','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-r','30','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT],check=True)
n=int(sp.check_output(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=nb_frames','-of','csv=p=0',OUT]).decode().strip().strip(','))*1024/R
assert abs(n-END)<.1,f'sound dropped out: {n:.2f} s of {END:.2f} s'
json.dump({'seg':[(n,a/FPS,c/FPS) for n,_,a,c,_s in seg],'end':END},open('/tmp/nyb-edit/cut.json','w'))
