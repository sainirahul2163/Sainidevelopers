"""Draws the printed ceramic tiles that Indian flats had around 2010: cream and brown marble prints, floral highlighters, border strips."""
import numpy as np, math, random, os
from PIL import Image, ImageDraw, ImageFilter
O='tex3/'; os.makedirs(O,exist_ok=True)
def fb(w,h,s,seed,oct=6,sx=1,sy=1):
    r=np.random.default_rng(seed); a=np.zeros((h,w)); amp=1; t=0
    for o in range(oct):
        n=s*2**o; g=r.random((max(2,int(n*sy)+2),max(2,int(n*sx)+2))).astype('f4')
        a+=amp*np.asarray(Image.fromarray(g).resize((w,h),Image.BICUBIC)); t+=amp; amp*=.55
    a/=t; return (a-a.min())/(a.max()-a.min())
def veins(w,h,s,seed,wd=.03):
    n=fb(w,h,s,seed,5); return np.clip(1-np.abs(n-.5)/wd,0,1)
def lerp(a,b,f): return np.array(a)[None,None]*(1-f[...,None])+np.array(b)[None,None]*f[...,None]
def edge(im,px=5,d=.16):
    h,w=im.shape[:2]; y,x=np.mgrid[:h,:w]; e=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y)); return im*(1-d*np.clip(1-e/px,0,1))[...,None]
def save(a,n): Image.fromarray(np.uint8(np.clip(a,0,255))).save(O+n+'.png')
def printed(n,w,h,a,b,v,seed,va=.5,s=3):
    c=lerp(a,b,fb(w,h,s,seed)); f=veins(w,h,s*.8,seed+50,.022)*fb(w,h,2,seed+9)*va
    c=c*(1-f[...,None])+np.array(v)*f[...,None]; return edge(c)
def flower(d,cx,cy,r,col,cen,rot=0,n=5):
    for i in range(n):
        a=rot+i*2*math.pi/n; 
        for k,sh in ((1,0),(.72,26),(.42,-22)):
            px=[]; 
            for t in range(41):
                u=t/40*2*math.pi; X=r*.56+math.cos(u)*r*.46*k; Y=math.sin(u)*r*.36*k*(1+.25*math.cos(u)); px.append((cx+X*math.cos(a)-Y*math.sin(a),cy+X*math.sin(a)+Y*math.cos(a)))
            d.polygon(px,fill=tuple(int(max(0,min(255,c+sh))) for c in col))
    d.ellipse((cx-r*.17,cy-r*.17,cx+r*.17,cy+r*.17),fill=cen)
def leaf(d,x,y,L,a,col):
    p=[];q=[]
    for t in range(21):
        u=t/20; w=L*.17*math.sin(math.pi*u**.8); X=L*u; p.append((x+X*math.cos(a)-w*math.sin(a),y+X*math.sin(a)+w*math.cos(a))); q.append((x+X*math.cos(a)+w*math.sin(a),y+X*math.sin(a)-w*math.cos(a)))
    d.polygon(p+q[::-1],fill=col); d.line([(x,y),(x+L*.9*math.cos(a),y+L*.9*math.sin(a))],fill=tuple(int(c*.75) for c in col),width=3)
def floral(n,w,h,base,seed):
    S=2; im=Image.fromarray(np.uint8(np.clip(base,0,255))).resize((w*S,h*S)); d=ImageDraw.Draw(im); random.seed(seed)
    st=(112,92,52); pts=[(w*S*(.18+.55*t+.12*math.sin(t*5)),h*S*(1.0-.92*t)) for t in [i/30 for i in range(31)]]; d.line(pts,fill=st,width=9,joint='curve')
    for i,t in enumerate((.15,.32,.5,.66,.82)):
        x,y=pts[int(t*30)]; s=1 if i%2 else -1; leaf(d,x,y,w*S*.30,-1.2+s*1.0,(120,122,66)); leaf(d,x,y,w*S*.20,-1.6-s*.8,(146,134,78))
    for t,r,c in ((.30,.21,(158,62,48)),(.62,.25,(176,78,54)),(.93,.17,(168,84,62))):
        x,y=pts[int(t*30)]; flower(d,x+(-1)**int(t*10)*w*S*.07,y,w*S*r,c,(222,178,84),t*4,6)
    im=im.filter(ImageFilter.GaussianBlur(1.6)).resize((w,h),Image.LANCZOS); a=np.asarray(im).astype(float); save(edge(a*.92+18*np.array([1,.9,.7])*.6),n)
CR,CR2=(226,208,172),(206,182,140); BR,BR2=(112,66,42),(142,90,58)
for i in range(6):
    save(printed('c',500,750,CR,CR2,(168,130,88),i,.55),f'cream_{i}'); save(printed('b',500,750,BR,BR2,(196,150,108),20+i,.6),f'brown_{i}')
    save(printed('af',600,600,(150,118,84),(118,86,58),(92,64,42),40+i,.4,7)*(1-.10*(fb(600,600,60,90+i,3)[...,None])),f'anti_{i}')
for i in range(3): floral(f'flor_{i}',500,750,printed('c',500,750,CR,CR2,(168,130,88),70+i,.4),i)
# border strip 250 x 80 mm
w,h=500,160; b=lerp((120,62,38),(92,44,28),fb(w,h,4,5)); im=Image.fromarray(np.uint8(b)).resize((w*2,h*2)); d=ImageDraw.Draw(im); g=(206,164,92)
for y in (18,34,h*2-34,h*2-18): d.line([(0,y),(w*2,y)],fill=g,width=6)
d.line([(x,h+math.sin(x/w/2*4*math.pi)*52) for x in range(0,w*2+1,6)],fill=(178,150,88),width=9)
for k in range(4): flower(d,w*2*(k+.5)/4,h+(-34 if k%2 else 34),50,(204,120,82),(236,200,110),k,5)
im=im.filter(ImageFilter.GaussianBlur(1.3)).resize((w,h),Image.LANCZOS); save(edge(np.asarray(im).astype(float)),'strip')
# hall floor: 400 mm glossy ceramic with a cloudy beige print and a darker printed edge
for i in range(8):
    n=700; a=lerp((216,198,164),(184,156,118),fb(n,n,3.2,100+i)); v=veins(n,n,2.6,130+i,.02)*.35; a=a*(1-v[...,None])+np.array((138,98,64))*v[...,None]
    y,x=np.mgrid[:n,:n]; e=np.minimum(np.minimum(x,n-1-x),np.minimum(y,n-1-y)); a*=(1-.17*np.clip(1-e/70,0,1)**1.5)[...,None]
    im=Image.fromarray(np.uint8(np.clip(a,0,255))); d=ImageDraw.Draw(im)
    if i>=6:   # cracked and chipped
        random.seed(i); p=[(0,random.randint(150,500))]
        while p[-1][0]<n: p.append((p[-1][0]+random.randint(20,60),p[-1][1]+random.randint(-32,42)))
        d.line(p,fill=(48,34,24),width=5); q=p[len(p)//2]; d.line([q]+[(q[0]+k*22+random.randint(-9,9),q[1]-k*40) for k in range(1,8)],fill=(60,44,32),width=3)
        d.polygon([(n,n),(n-85,n),(n-60,n-35),(n-20,n-70),(n,n-90)],fill=(96,78,60))
    save(edge(np.asarray(im).astype(float),6,.3),f'hall_{i}')
for i in range(4): save(edge(printed('hb',700,700,(104,62,40),(74,42,28),(150,104,70),160+i,.5),6,.3),f'hallb_{i}')
# old wall paint with a damp patch near the ceiling
n=1600; b=lerp((216,202,172),(206,190,156),fb(n,n,3,300)); m=fb(n,n,3,301); y=np.linspace(0,1,n)[:,None]
s=np.clip((m-.56-y*1.3)*5,0,1); ring=np.clip(1-np.abs(s-.35)*4,0,1)*(s>0); b=b*(1-.10*s[...,None])-ring[...,None]*np.array((26,32,38))*.6
st=fb(n,n,2,302,5,14,.7)*np.clip(1-y*1.5,0,1); b*=1-.13*st[...,None]; save(b,'paint')
sh=Image.new('RGB',(1500,1000),(90,90,90)); x=0
for k,(f,s) in enumerate((('cream_0',(250,375)),('brown_1',(250,375)),('flor_0',(250,375)),('flor_1',(250,375)),('strip',(250,80)),('anti_0',(250,250)))): sh.paste(Image.open(O+f+'.png').resize(s),(k*250,0))
for k,f in enumerate(('hall_0','hall_3','hall_6','hallb_0','paint')): sh.paste(Image.open(O+f+'.png').resize((300,300)),(k*300,400))
sh.save('tex3_sheet.jpg')
# new tile: warm travertine-look porcelain, 800 x 1600 and 600 x 1200
for i in range(6):
    w,h=1000,2000; r=fb(w,h,3,400+i,7,1.0,2.6); q=fb(w,h,9,420+i,6,1,2.4); f=np.clip(r*.65+q*.35,0,1); f=(f-f.min())/(f.max()-f.min())
    a=lerp((220,212,199),(196,185,168),np.clip((f-.15)*1.25,0,1)); p=(fb(w,h,60,440+i,3,.5,3)>.80)*(fb(w,h,6,460+i,3,.5,5)>.5); a=a*(1-.16*p[...,None]); save(a,f'trav_{i}')

# new tile: big marble-look slab with long diagonal veins, made to be mirrored (book-match)
def slab(n,w,h,seed,ang=58,base=(236,230,220),dk=(120,92,66),gold=(186,140,84),big=1.0):
    N=int(math.hypot(w,h))+80
    def warp(a,s,k):
        from numpy import indices
        dy=(fb(N,N,s,seed+k,5)-.5); dx=(fb(N,N,s,seed+k+1,5)-.5); y,x=np.mgrid[:N,:N]; A=N*.10
        return a[np.clip(y+dy*A,0,N-1).astype(int),np.clip(x+dx*A,0,N-1).astype(int)]
    f=warp(fb(N,N,2.2,seed,4,.45,1.5),4,10); g=warp(fb(N,N,4.5,seed+3,4,.45,1.4),6,20); m=fb(N,N,3,seed+5,4,.5,1)
    def v(q,l,wd): return np.clip(1-np.abs(q-l)/wd,0,1)
    W=.010+.030*m**2
    main=np.maximum.reduce([v(f,l,W*big)**1.3 for l in (.34,.52,.70)])*np.clip(m*1.9-.35,.12,1); halo=np.maximum.reduce([v(f,l,W*4.5) for l in (.34,.52,.70)])*np.clip(m*1.6-.4,0,1)
    fine=np.maximum.reduce([v(g,l,.006) for l in (.3,.42,.55,.68)])*np.clip(fb(N,N,5,seed+8,4)*2-.7,0,1)
    cl=fb(N,N,2,seed+30,6); a=lerp(base,tuple(c*.95 for c in base),cl); T=np.array
    a=a*(1-.20*halo[...,None])+T((196,172,140))*.20*halo[...,None]
    a=a*(1-.78*main[...,None])+lerp(dk,gold,np.clip(m*2-.8,0,1))*.78*main[...,None]
    a=a*(1-.42*fine[...,None])+T(gold)*.42*fine[...,None]
    im=Image.fromarray(np.uint8(np.clip(a,0,255))).rotate(ang,Image.BICUBIC); c=N//2; im.crop((c-w//2,c-h//2,c-w//2+w,c-h//2+h)).save(O+n+'.png')
for i,sd in enumerate((900,931,964,990)): slab(f'slab_{i}',960,2240,sd)
for i in range(6): slab(f'cream_f{i}',1100,1100,1100+37*i,24,(228,220,207),(176,156,130),(196,172,140),.6)
