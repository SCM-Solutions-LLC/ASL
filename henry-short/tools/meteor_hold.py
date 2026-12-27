# Holds each real single-frame meteor streak on screen for about a second (decaying) and brightens
# it, so it can be seen at phone size. Nothing is drawn: only pixels the camera recorded are held
# and brightened.
import subprocess, numpy as np, sys
from scipy import ndimage
src,ss,tt,out=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
w,h=1280,720
GAIN,DECAY=2.4,0.93
p=subprocess.run(['ffmpeg','-loglevel','error','-ss',ss,'-t',tt,'-i',src,'-vf',f'scale={w}:{h}','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout
a=np.frombuffer(p,np.uint8).reshape(-1,h,w,3)
g=a.astype(np.int16).max(axis=3)
enc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','25','-i','-','-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
glow=np.zeros((h,w,3),np.float32); n_ev=0
for i in range(len(a)):
    f=a[i].astype(np.float32)
    if 2<=i<len(a)-2:
        d=g[i]-np.maximum(np.maximum(g[i-1],g[i+1]),np.maximum(g[i-2],g[i+2]))
        m=d>14; m[int(h*0.8):]=False
        lab,n=ndimage.label(m,structure=np.ones((3,3)))
        keep=np.zeros((h,w),bool)
        for k,sl in enumerate(ndimage.find_objects(lab)):
            L=max(sl[0].stop-sl[0].start,sl[1].stop-sl[1].start); comp=lab[sl]==k+1; size=int(comp.sum())
            if L>=14 and size>=10 and size<=L*4 and size>=L*0.6: keep[sl]|=comp; n_ev+=1; print("ev",i,sl[1].start,sl[0].start,L,file=sys.stderr)
        if keep.any():
            keep=ndimage.binary_dilation(keep,iterations=3)
            glow=np.maximum(glow,f*keep[...,None]*GAIN)
    o=np.maximum(f,glow); glow*=DECAY
    enc.stdin.write(np.clip(o,0,255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print('events',n_ev,'frames',len(a))
