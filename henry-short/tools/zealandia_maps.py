# Seafloor maps and photo crops for the Zealandia carousel (src/carousel/zealandia.tsx).
# Run with a venv holding pmtiles, requests, pillow, numpy. Needs /tmp/dl/ne/ne_10m_land.json and
# ne_10m_minor_islands.json (Natural Earth geojson) and the NASA originals in /tmp/dl/nasa/.
#   python geo part:  zealandia_maps.py <name> <zoom> <lon0> <lon1> <lat0> <lat1> <hillshade-z>
#   (wide 6 138 196 -4 -57 0.035; nz 7 157 187 -27 -56 0.03; cato 8 150 160 -18.5 -29 0.02), then the crop and photo steps below.
import io, math, json, sys, numpy as np, requests
from pmtiles.reader import Reader
from PIL import Image, ImageDraw
URL="https://huggingface.co/datasets/markmclaren/global-bathymetry-pmtiles/resolve/main/gebco_2026_terrain_rgb.pmtiles"
s=requests.Session()
def get(o,l):
  for k in range(4):
    try:
      r=s.get(URL,headers={'Range':f'bytes={o}-{o+l-1}'},timeout=90); r.raise_for_status(); return r.content
    except Exception as ex: err=ex
  raise err
rd=Reader(get)
def tile_xy(lo,la,n):
  if lo<0: lo+=360
  return (lo+180)/360*n, (1-math.log(math.tan(math.radians(la))+1/math.cos(math.radians(la)))/math.pi)/2*n
def stitch(z,lo0,lo1,la0,la1):
  n=2**z; xa,ya=tile_xy(lo0,la0,n); xb,yb=tile_xy(lo1,la1,n)
  xs=range(int(xa),int(xb)+1); ys=range(int(ya),int(yb)+1)
  E=np.zeros((len(ys)*256,len(xs)*256),np.float32)
  for j,y in enumerate(ys):
    for i,x in enumerate(xs):
      b=rd.get(z,x%n,y)
      im=np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(np.float64)
      E[j*256:(j+1)*256,i*256:(i+1)*256]=(-10000+(im[...,0]*65536+im[...,1]*256+im[...,2])*0.1)[:256,:256]
  return E, xs[0], ys[0], n
def landmask(shape,x0,y0,n,S=2):
  H,W=shape; mask=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(mask)
  def P(lo,la):
    la=max(min(la,85),-85); X,Y=tile_xy(lo,la,n); return ((X-x0)*256*S,(Y-y0)*256*S)
  for fn in ['ne_10m_land','ne_10m_minor_islands']:
    for f in json.load(open(f'/tmp/dl/ne/{fn}.json'))['features']:
      g=f['geometry']; polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
      for poly in polys:
        lons=[p[0] for p in poly[0]]; lats=[p[1] for p in poly[0]]
        if max(lats)<-60 or min(lats)>10: continue
        if not (any(110<l<=180 for l in lons) or any(-180<=l<-160 for l in lons)): continue
        d.polygon([P(*p) for p in poly[0]],fill=255)
        for h in poly[1:]: d.polygon([P(*p) for p in h],fill=0)
  return np.asarray(mask.resize((W,H),Image.LANCZOS)).astype(np.float64)/255
def ramp(v,stops):
  out=np.zeros(v.shape+(3,))
  for c in range(3): out[...,c]=np.interp(v,[s[0] for s in stops],[s[1][c] for s in stops])
  return out
SEA=[(-9000,(6,12,32)),(-5500,(10,24,58)),(-4200,(16,40,86)),(-3200,(28,72,128)),(-2500,(52,128,168)),(-1500,(84,170,196)),(-600,(118,198,214)),(-150,(150,218,226)),(0,(178,232,236))]
def colour(E,m,zf=0.035,flat=False):
  e2=E.astype(np.float64).copy(); e2[(e2<=-9999)|(e2>=0)]=-50
  dy,dx=np.gradient(e2); sx=dx*zf; sy=dy*zf; az=math.radians(315); alt=math.radians(40)
  slope=np.arctan(np.hypot(sx,sy)); asp=np.arctan2(-sx,sy)
  hs=np.clip(np.sin(alt)*np.cos(slope)+np.cos(alt)*np.sin(slope)*np.cos(az-asp),0,1)
  sea=np.clip(ramp(e2,SEA)*(0.55+0.6*hs)[...,None],0,255)
  if flat: sea=np.zeros_like(sea)+np.array([38,96,150.])
  rgb=sea*(1-m[...,None])+np.array([214,196,150.])*m[...,None]
  return rgb.astype(np.uint8)
if __name__=='__main__':
  name,z,lo0,lo1,la0,la1,zf=sys.argv[1],int(sys.argv[2]),*map(float,sys.argv[3:8])
  E,x0,y0,n=stitch(z,lo0,lo1,la0,la1); m=landmask(E.shape,x0,y0,n)
  np.save(f'/tmp/work/{name}_E.npy',E); np.save(f'/tmp/work/{name}_m.npy',m)
  Image.fromarray(colour(E,m,zf)).save(f'/tmp/work/{name}.png')
  Image.fromarray(colour(E,m,zf,flat=True)).save(f'/tmp/work/{name}_flat.png')
  json.dump({'z':z,'x0':x0,'y0':y0,'n':n,'w':E.shape[1],'h':E.shape[0]},open(f'/tmp/work/{name}.json','w'))
  print(name,E.shape,x0,y0,E.min(),E.max())

# ---- crop step (run after the three maps exist) ----
CROPS = r"""
import json, math, numpy as np
from PIL import Image, ImageEnhance
OUT='/tmp/ASL/henry-short/public/img/zealandia/'
W,H=1080,1350
labels={}
def proj(meta,lo,la):
  n=meta['n']; lo=lo+360 if lo<0 else lo
  X=(lo+180)/360*n; Y=(1-math.log(math.tan(math.radians(la))+1/math.cos(math.radians(la)))/math.pi)/2*n
  return (X-meta['x0'])*256,(Y-meta['y0'])*256
def crop(name,src,clo,cla,srcw,pts,flat=False,out=None):
  meta=json.load(open(f'/tmp/work/{name}.json'))
  im=Image.open(f'/tmp/work/{src}.png'); cx,cy=proj(meta,clo,cla)
  srch=srcw*H/W; box=(cx-srcw/2,cy-srch/2,cx+srcw/2,cy+srch/2)
  assert box[0]>=0 and box[1]>=0 and box[2]<=im.width and box[3]<=im.height, (name,box,im.size)
  c=im.crop(tuple(int(round(b)) for b in box)).resize((W,H),Image.LANCZOS)
  c.save(OUT+(out or src)+'.jpg',quality=90)
  s=W/srcw; L={}
  for k,(lo,la) in pts.items():
    x,y=proj(meta,lo,la); L[k]=[round((x-box[0])*s),round((y-box[1])*s)]
  labels[out or src]=L; print(out or src, box, L)
crop('wide','wide',165,-38,1880,{'aus':(146,-27),'nz':(175.5,-39.5),'nc':(165.6,-21.4),'zea':(165,-36),'camp':(170.5,-48.3)})
crop('wide','wide_flat',165,-38,1880,{},out='wide_flat')
crop('nz','nz',171.5,-41.5,2600,{'nz':(172.5,-42.5),'lhr':(162.5,-34),'chal':(168,-39.5),'chat':(180,-43.6),'camp':(170.5,-48.3)})
crop('cato','cato',155.2,-23.0,1500,{'trough':(154.92,-23.5),'aus':(151.4,-23.5),'zea':(157.5,-22.8)})
json.dump(labels,open('/tmp/work/labels.json','w'),indent=1)
"""
PHOTOS = r"""
from PIL import Image, ImageEnhance
OUT='/tmp/ASL/henry-short/public/img/zealandia/'
def c(src,out,cx,cy,w,bright=1.0,contrast=1.0):
  im=Image.open(src).convert('RGB'); h=w*1350/1080
  box=(int(cx-w/2),int(cy-h/2),int(cx+w/2),int(cy+h/2)); assert box[0]>=0 and box[1]>=0 and box[2]<=im.width and box[3]<=im.height,(box,im.size)
  im=im.crop(box).resize((1080,1350),Image.LANCZOS)
  im=ImageEnhance.Brightness(im).enhance(bright); im=ImageEnhance.Contrast(im).enhance(contrast)
  im.save(OUT+out,quality=90); print(out,box)
c('/tmp/dl/nasa/GSFC_20171208_Archive_e000827.jpg','viirs-nz.jpg',2300,2650,3400,1.05,1.05)
c('/tmp/dl/nasa/53724091225_a897db05fa_o.jpg','iss-tekapo.jpg',4128,2752,4400,1.05,1.05)
c('/tmp/dl/nasa/GSFC_20171208_Archive_e001883.jpg','landsat-new-caledonia.jpg',2000,1500,2400,1.0,1.0)
"""
