"""The eight small material tiles on the home page. Run after oldtiles.py and patterns.py."""
import numpy as np, os
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
exec(open('oldtiles.py').read().split("CR,CR2=")[0])
OUT=os.path.join(H,'../public/tex/mat-'); W,Hh=520,390
def put(im,n,q=76): im.convert('RGB').resize((W,Hh),Image.LANCZOS).save(OUT+n+'.webp',quality=q,method=6)
def crop(f,b): return Image.open(f).convert('RGB').crop(b)
put(crop('tex3/slab_1.png',(0,300,960,1020)),'marble')
put(crop('tex/galaxy_0.png',(0,0,800,600)),'granite',62)
v=np.asarray(crop('tex3/cream_f3.png',(0,200,1000,950))).astype(float); v=v.mean(2,keepdims=True)*np.array((.90,.915,.925)); put(Image.fromarray(np.uint8(v)),'vitrified')
put(crop('tex3/trav_1.png',(0,300,1000,1050)),'stone')
put(crop('tex/terrazzo_1.png',(0,0,800,600)),'terrazzo',66)
p=[Image.open(f'tex3/pat_{i}.png').resize((260,260),Image.LANCZOS) for i in (1,5,0,13,3,6)]; s=Image.new('RGB',(780,520)); [s.paste(a,((k%3)*260,(k//3)*260)) for k,a in enumerate(p)]; put(s.crop((43,0,737,520)),'patterned')
# wood-finish planks with a staggered joint
a=np.zeros((780,1040,3)); y=0
for r in range(4):
    o=(r*410)%1040
    for k,x0 in enumerate((o-1040,o)):
        w=1040; g=fb(w,195,5,700+r*7+k,7,.5,6); f=fb(w,195,26,760+r*7+k,4,.25,7); t=np.clip(g*.75+f*.35-.05,0,1); pl=lerp((150,104,64),(203,158,110),t)*(.93+.10*((r*3+k)%3)/2)
        pl[:3]*=.55; pl[:,:3]*=.55; xa,xb=max(x0,0),min(x0+w,1040)
        if xb>xa: a[r*195:(r+1)*195,xa:xb]=pl[:,xa-x0:xb-x0]
put(Image.fromarray(np.uint8(np.clip(a,0,255))),'wood')
# fish scale in green glaze
S=2; w,h=1040*S,780*S; yy,xx=np.mgrid[:h,:w]; R=86*S; im=np.zeros((h,w,3)); rng=np.random.default_rng(4); rows=int(h/R)+3
for k in range(rows):
    cy=k*R; 
    for i in range(int(w/(2*R))+2):
        cx=i*2*R+(R if k%2 else 0); x0,x1,y0,y1=max(0,cx-R),min(w,cx+R),max(0,cy-R),min(h,cy+R)
        if x1<=x0 or y1<=y0: continue
        d=np.hypot(xx[y0:y1,x0:x1]-cx,yy[y0:y1,x0:x1]-cy); b=np.array((44,98,74))*(.72+.62*rng.random()); sh=.86+.30*(yy[y0:y1,x0:x1]-(cy-R))/(2*R); q=im[y0:y1,x0:x1]; q[d<R]=(222,216,198); m=d<R-5*S; q[m]=(b[None]*sh[m][:,None]).clip(0,255)
put(Image.fromarray(np.uint8(im)),'fishscale')
