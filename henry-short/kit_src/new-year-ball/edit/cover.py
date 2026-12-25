"""Cover (1080x1920) and YouTube thumbnail (1280x720). Usage: python3 cover.py OUTDIR"""
import sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
R0=Path(__file__).resolve().parent.parent;K=str(R0/'stills')+'/';F=str(R0.parent.parent/'public/fonts/Inter-Black.otf');O=sys.argv[1]+'/'
a=Image.open(K+'a.jpg').convert('RGB');e=Image.open(K+'e.jpg').convert('RGB');cx,cy,r=527,878,297
def ball(R):
    s=R/r;m=Image.new('L',a.size,0);d=ImageDraw.Draw(m);d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=255);d.rectangle((495,0,550,cy-r+20),fill=255);d.polygon([(462,590),(478,562),(565,562),(582,590),(560,610),(485,610)],fill=255)
    m=m.filter(ImageFilter.GaussianBlur(1.5));o=a.copy();o.putalpha(m);return o.crop((cx-r-10,0,cx+r+10,cy+r+10)).resize((int((2*r+20)*s),int((cy+r+10)*s)),3)
def put(im,R,x,y):
    b=ball(R);g=Image.new('RGBA',im.size,0);d=ImageDraw.Draw(g)
    for k,al in((1.9,26),(1.5,38),(1.2,60)): d.ellipse((x-R*k,y-R*k,x+R*k,y+R*k),fill=(255,214,140,al))
    g=g.filter(ImageFilter.GaussianBlur(R//4));im.alpha_composite(g);im.alpha_composite(b,(x-b.width//2,0),(0,b.height-(y+R)-int(10*R/r))) if b.height>=y+R+int(10*R/r) else im.alpha_composite(b,(x-b.width//2,y+R+int(10*R/r)-b.height))
    if b.height<y+R:
        top=b.crop((0,0,b.width,30));h=y+R+int(10*R/r)-b.height;im.alpha_composite(top.resize((b.width,h+4)),(x-b.width//2,0))
def text(im,L,x,y,z,al='c'):
    d=ImageDraw.Draw(im)
    for t,hi in L:
        f=ImageFont.truetype(F,z);w=d.textlength(t,font=f);X=x-w/2 if al=='c' else x
        if hi: d.rectangle((X-24,y-2,X+w+24,y+z*1.13),fill='#f9d23c');d.text((X,y-z*.06),t,font=f,fill='#121212')
        else:
            sh=Image.new('RGBA',im.size,0);ImageDraw.Draw(sh).text((X,y-z*.06),t,font=f,fill=(0,0,0,230));im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)));d.text((X,y-z*.06),t,font=f,fill='white')
        y+=int(z*1.2)
LIFT=[int(255*min(1,(x/255)**.6*1.06)) for x in range(256)]  # opens the dark hull and rocks without blowing out the sky
g=lambda i:ImageEnhance.Color(ImageEnhance.Contrast(i.point(LIFT*3)).enhance(1.42)).enhance(1.6).convert('RGBA')
v=g(e);v=v.resize((1296,2304),3).crop((160,80,1240,2000));put(v,285,540,560);text(v,[('WHY DO WE',0),('DROP A BALL?',1)],540,1340,126);v.convert('RGB').save(O+'cover-1080x1920.png')
h=g(e.crop((0,640,1080,1248))).resize((1280,721),3).crop((0,0,1280,720));put(h,205,235,350);text(h,[('WHY DO WE',0),('DROP A BALL?',1)],500,60,96,'l');h.convert('RGB').save(O+'youtube-1280x720.jpg',quality=93)
