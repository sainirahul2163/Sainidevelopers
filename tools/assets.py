"""Turns raw renders into the web files. Falls back to the low-res test render until the final one exists."""
import os,glob
from PIL import Image,ImageEnhance
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R=S+'/render/'; P=S+'/public/'
def jpgw(im,p,w,q): im=im.convert('RGB'); im.resize((w,round(im.height*w/im.width)),Image.LANCZOS).save(p,quality=q,method=6)
for n in ('kitchen','granite','lobby','herring'):
    f=f'{R}out/s/{n}.png'; f=f if os.path.exists(f) else f'{R}out/t/{n}.png'
    im=Image.open(f).convert("RGB")
    jpgw(im,f'{P}img/{n}-1440.webp',1440,80); jpgw(im,f'{P}img/{n}-720.webp',720,76)
# before and after rooms
for a,b in (('bath_new','bathroom'),('bath_old','bathroom-old'),('kitchen_new','kitchen'),('kitchen_old','kitchen-old')):
    im=Image.open(f'{R}out/rr/{a}.png').convert('RGB')
    for w,q in ((1200,80),(600,76)): im.resize((w,w*5//4),Image.LANCZOS).save(f'{P}img/{b}-{w}.webp',quality=q,method=6)
for a,b in (('bath_new','bath'),('bath_old','bath_old')):
    im=Image.open(f'{R}out/ff/{a}.png'); jpgw(im,f'{P}img/{b}-1440.webp',1440,80); jpgw(im,f'{P}img/{b}-720.webp',720,76)
import json,shutil
# use every frame when all are rendered, else every 2nd; seq.json lists the frames in use
N={}
def pack(name,src,n,save):
    have=[os.path.exists(src%i) for i in range(n)]
    pick=[i for i in range(n)] if all(have) else [i for i in list(range(0,n,2))+([n-1] if (n-1)%2 else []) if have[i]]
    out=f'{P}seq/{name}/'
    for f in glob.glob(out+'[0-9]*.webp'): os.remove(f)
    for i in pick: save(Image.open(src%i),f'{out}{i:02d}.webp')
    N[name]=pick; print(name,len(pick),'of',n)
    return pick
pack('l',R+'out/s/lay_%02d.png',36,lambda im,o:im.save(o,quality=70,alpha_quality=85,method=6))
json.dump(N,open(S+'/src/data/seq.json','w'))
last=sorted(glob.glob(f'{R}out/hd/*.png'))[-1]; im=Image.open(last)
# floor still: finished floor, 4:3 crop
w=int(im.height*4/3); c=im.crop((im.width-w-120,0,im.width-120,im.height)); jpgw(c,P+'img/floor-1440.webp',1440,80); jpgw(c,P+'img/floor-720.webp',720,76)
A=R+'src/ace-atmosphere.webp'  # the builder's own picture, supplied by the family
a=Image.open(A) if os.path.exists(A) else None
if a:
    w=int(a.height*4/3); a=a.crop((a.width-w-40,0,a.width-40,a.height)); jpgw(a,P+'img/ace-atmosphere-1440.webp',1440,80); jpgw(a,P+'img/ace-atmosphere-720.webp',720,76)
for n,c in dict(marble=4,beige=3,porc=2,oak=4,terrazzo=1,kota=3,verde=3,galaxy=1).items():
    for i in range(c):
        im=Image.open(f'{R}tex/{n}_{i}.png').convert('RGB'); im.thumbnail((640,640)); im.save(f'{P}tex/{n}_{i}.webp',quality=72,method=6)
im=Image.open(R+'tex/galaxy_0.png').convert('RGB').resize((600,600),Image.LANCZOS); im.save(P+'tex/galaxy.webp',quality=70,method=6)
