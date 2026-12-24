"""Assemble the New Year ball short: clips + graphics on the narration's line times, sound, end card.

Run graphics.js first (see README.md), then: python3 build.py v3 OUT.mp4   ("plan" as OUT prints the cut list only)
"""
import json,subprocess as sp,sys,os
from pathlib import Path
import numpy as np
from concurrent.futures import ThreadPoolExecutor
K=str(Path(__file__).resolve().parent.parent)+'/';V=sys.argv[1];OUT=sys.argv[2];FPS=30
T=json.load(open(K+f'timings_{V}.json'));L={x['id']:x for x in T['lines']};s=lambda i,o=-.2:L[i]['start']+o;e=lambda i:L[i]['end']
END=e('11b')+4.6
C=lambda n:next((p for x in('_v4','_v3','_v2','') if os.path.exists(p:=K+f'clips/{n}{x}.mp4')),None)  # newest version
mid=lambda i,f:L[i]['start']+(L[i]['end']-L[i]['start'])*f
z16='crop=864:1536:20:190,scale=1080:1920:flags=lanczos'
S=[('01',0),('02',s('01c')+.02),('03',s('02a')),('04',mid('02b',.44)),('05a',s('02c')+1.04),('05b',mid('02c',.875)),('G1',s('03a')),('06',s('03b')),('07',s('04a')),('G2',s('04b')),('08',s('04c')),('09',s('04d')),('10',s('05a')),('11',s('06a')),('G3',s('06c')),('12',s('07a')),('13',s('07b')),('14',s('08a')),('15',mid('08b',.5)),('16',s('09a')),('17a',s('09b')),('17b',mid('09b',.52)),('18',s('09c')),('18b',mid('09c',.42)),('20',s('11a')),('19',s('10a')),('19b',s('10b')),('19c',s('10c')),('20b',s('11b'))]  # 20b: clip 20 carries on where its first part stopped
dur=lambda p:float(sp.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames','-select_streams','v','-of','csv=p=0',p]).decode().strip().strip(','))/FPS
seg=[];miss=[]
for i,(n,t) in enumerate(S):
    ss=0;a=round(t*FPS);b=round((S[i+1][1] if i+1<len(S) else END)*FPS)
    p=f'/tmp/nyb-edit/{n.lower()}.mp4' if n[0]=='G' else C(n.replace('20b','20'))
    if n=='20b': ss=next(x[3] for x in seg if x[0]=='20')
    if p is None: miss.append(n)
    elif dur(p)*FPS-ss<b-a-.5: print(f'SHORT {n}: have {dur(p)-ss/FPS:.2f}, need {(b-a)/FPS:.2f}')
    seg.append((n,p,a,b-a,ss))
    print(f'{n:4} {a/FPS:6.2f} {(b-a)/FPS:5.2f}s', os.path.basename(p) if p else 'MISSING')
if miss: print('missing',miss)
if OUT=='plan': sys.exit()
os.makedirs('/tmp/nyb-edit/seg',exist_ok=True)
def one(x):
    n,p,a,c,ss=x;f=f'/tmp/nyb-edit/seg/{n}.mp4';vf=(z16+',' if n=='16' else '')+'setsar=1,scale=out_chroma_loc=left,format=yuv420p'  # the maps have centred chroma: a change between segments makes ffmpeg restart the final filters and drop about 3 s of sound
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
add(*at['01'],air,db(-44))
add(at['02'][0],at['02'][1],storm,db(-33))
add(at['03'][0],at['04'][1],sea,db(-37))
add(at['05a'][0],at['05b'][1],tk*0+sea,db(-47))
add(*at['G1'],tk,db(-27))
add(*at['06'],sea,db(-37));add(at['07'][0],at['09'][1],storm,db(-31));add(*at['10'],sea,db(-39))
add(at['11'][0],at['G3'][1],tk,db(-25));add(at['12'][0],at['13'][1],sea,db(-41));add(at['14'][0],at['16'][1],air,db(-42));add(at['17a'][0],at['20b'][1],air,db(-44))
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(R),'-ac','2','-i','-','/tmp/nyb-edit/amb.wav'],input=amb.astype('<f4').tobytes(),check=True)
M=K+'../../public/music/discovery.mp3';ec=e('11b')+.35;ef=round(ec*FPS)
sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/tmp/nyb-edit/l.txt','-framerate','30','-i','/tmp/nyb-edit/endcard/%03d.png','-i',K+f'narration_{V}.wav','-i',M,'-i','/tmp/nyb-edit/amb.wav','-filter_complex',
 f"[1:v]setpts=PTS-STARTPTS+{ef}/30/TB[ec];[0:v][ec]overlay=0:0:eof_action=repeat:enable='gte(t,{ef/30:.4f})',format=yuv420p,scale=out_color_matrix=bt709:out_range=tv[v];"
 f"[2:a]aresample=48000,volume=7.5dB,apad,asplit[n][k];[3:a]aresample=48000,volume=0dB,afade=t=in:d=0.6,afade=t=out:st={END-2.2:.2f}:d=2.2[m];[m][4:a]amix=2:normalize=0[b];[b][k]sidechaincompress=threshold=0.03:ratio=1.8:attack=60:release=500[bd];[n][bd]amix=2:normalize=0,aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[a]",
 '-map','[v]','-map','[a]','-t',f'{END:.3f}','-c:v','libx264','-preset',os.environ.get('PRE','medium'),'-crf','17','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-r','30','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT],check=True)
n=int(sp.check_output(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=nb_frames','-of','csv=p=0',OUT]).decode().strip().strip(','))*1024/R
assert abs(n-END)<.1,f'sound dropped out: {n:.2f} s of {END:.2f} s'
json.dump({'seg':[(n,a/FPS,c/FPS) for n,_,a,c,_s in seg],'end':END},open('/tmp/nyb-edit/cut.json','w'))
