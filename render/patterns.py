"""Draws the patterned feature-wall tiles (our own designs, made from circles, stars and petals) and the plain beige tiles of the old rooms."""
import numpy as np, os
from PIL import Image
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'oldtiles.py')).read().split("CR,CR2=")[0]; exec(src)
N=1000; y,x=np.mgrid[:N,:N]; x=(x+.5)/N*2-1; y=(y+.5)/N*2-1; ax,ay=abs(x),abs(y)
CREAM,TERRA,OCHRE,TEAL,NAVY,CHAR,SAGE,BLUSH=[np.array(c,float) for c in ((236,226,206),(178,74,46),(212,148,62),(44,98,100),(36,54,80),(52,48,46),(132,146,112),(222,176,148))]
P=lambda a,b:(np.hypot(a,b),np.arctan2(b,a))
R,TH=P(x,y); cx,cy=1-ax,1-ay; CRr,CT=P(cx,cy)
ros=lambda r,t,n,a,b,ph=0:r<a+b*np.cos(n*t+ph)
petal=lambda r,t,n,L,w,ph=0:(np.abs(np.sin((t*n+ph)/2))*r<w*np.sin(np.pi*np.clip(r/L,0,1)))&(r<L)
def paint(bg,*layers):
    im=np.ones((N,N,3))*bg
    for m,c in layers: im[m]=c
    return im
d1=(ax+ay)/2**.5; sq=np.maximum(ax,ay)
D=[
 paint(CREAM,(CRr<.62,TERRA),(CRr<.50,CREAM),(CRr<.40,OCHRE),(CRr<.20,TERRA),(petal(R,TH,4,.92,.20),NAVY),(petal(R,TH,4,.78,.10),CREAM),(R<.13,OCHRE)),
 paint(TEAL,((sq<.62)|(d1<.62),CREAM),((sq<.52)|(d1<.52),OCHRE),(petal(R,TH,8,.52,.10),TERRA),(R<.12,CREAM),(CRr<.34,CREAM),(CRr<.25,TERRA),(CRr<.12,CREAM)),
 paint(CREAM,(ros(R,TH,8,.60,.10),SAGE),(ros(R,TH,8,.50,.08),CREAM),(petal(R,TH,8,.50,.11),CHAR),(R<.14,OCHRE),((CRr<.52)&(CRr>.44),CHAR),(petal(CRr,CT*1.0,8,.42,.10),SAGE)),
 paint(OCHRE,(abs(d1-.70)<.05,CREAM),(d1<.55,CREAM),(petal(R,TH,4,.56,.16,0),TERRA),(petal(R,TH,4,.70,.10,np.pi),CHAR),(R<.10,CREAM),(CRr<.30,TERRA),(CRr<.18,CREAM)),
 paint(CREAM,(((np.floor((x+1)*4)+np.floor((y+1)*4))%2==0)&(np.hypot(((x+1)*4)%1-.5,((y+1)*4)%1-.5)<.40),TEAL),(((np.floor((x+1)*4)+np.floor((y+1)*4))%2==1)&(np.hypot(((x+1)*4)%1-.5,((y+1)*4)%1-.5)<.17),TERRA)),
 paint(NAVY,(abs(CRr-1.0)<.085,CREAM),(abs(CRr-.72)<.05,OCHRE),(petal(R,TH,4,.62,.17,np.pi),CREAM),(petal(R,TH,4,.50,.09,np.pi),TERRA),(CRr<.30,CREAM),(CRr<.18,OCHRE)),
 paint(TERRA,(petal(R,TH,8,.98,.13),CREAM),(petal(R,TH,8,.84,.07),NAVY),(R<.24,OCHRE),(R<.14,CREAM),((CRr<.42)&(CRr>.34),CREAM),(CRr<.18,CREAM)),
 paint(CREAM,(((x*y>0)&(ax>ay))|((x*y<0)&(ax<ay)),TEAL),(R<.44,CREAM),((((x*y>0)&(ax>ay))|((x*y<0)&(ax<ay)))&(R<.36),OCHRE),(R<.10,CHAR)),
 paint(BLUSH,(abs(np.hypot(ax-.5,ay-.5)-.46)<.055,TERRA),(petal(R,TH,4,.60,.15),CREAM),(R<.12,TERRA),(petal(CRr,CT,8,.42,.10),CREAM),(sq>.95,CREAM)),
 paint(CHAR,(petal(np.hypot(ax-.5,ay-.5),np.arctan2(ay-.5,ax-.5),4,.46,.15,np.pi),CREAM),(petal(np.hypot(ax-.5,ay-.5),np.arctan2(ay-.5,ax-.5),4,.34,.07,np.pi),OCHRE),(R<.12,CREAM),(CRr<.12,CREAM),(((ax<.10)&(abs(ay-1)<.10))|((ay<.10)&(abs(ax-1)<.10)),TERRA)),
 paint(SAGE,(d1<.68,CREAM),(d1<.58,TEAL),(((sq<.40)|(d1<.40)),CREAM),(petal(R,TH,8,.36,.08),TERRA),(petal(CRr,CT,8,.46,.10),CREAM)),
 paint(CREAM,(((x*2+2)%1<.5)^((y*2+2)%1<.5),OCHRE),((abs(((x*2+2)%1)-.5)+abs(((y*2+2)%1)-.5))<.30,TERRA),((abs(((x*2+2)%1)-.5)+abs(((y*2+2)%1)-.5))<.14,CREAM)),
 paint(CREAM,(abs(ros(R,TH,4,.70,.22).astype(int)-ros(R,TH,4,.58,.22).astype(int))>0,NAVY),(ros(R,TH,4,.42,.18),NAVY),(petal(R,TH,4,.50,.10),OCHRE),(R<.1,CREAM),(CRr<.46,NAVY),(CRr<.36,CREAM),(petal(CRr,CT,8,.32,.08),TERRA)),
 paint(TEAL,(abs(CRr-.92)<.07,CREAM),(CRr<.60,OCHRE),(CRr<.50,CREAM),(petal(CRr,CT,8,.48,.12),TEAL),(ros(R,TH,8,.26,.07),CREAM),(R<.12,TERRA)),
]
for i,a in enumerate(D):
    im=np.asarray(Image.fromarray(np.uint8(a)).resize((500,500),Image.LANCZOS)).astype(float); f=fb(500,500,4,2000+i); g=fb(500,500,70,2100+i,3); im=im*(.90+.14*f[...,None])*(.97+.05*g[...,None]); save(edge(im,4,.22),f'pat_{i}')
for i in range(8):
    save(printed('p',400,600,(224,208,182),(208,188,158),(186,160,126),2200+i,.30,2.5),f'plain_{i}'); save(printed('p',600,600,(206,184,150),(182,156,120),(150,122,90),2300+i,.40,4),f'pfloor_{i}')
s=Image.new('RGB',(1400,620))
for i in range(14): s.paste(Image.open(O+f'pat_{i}.png').resize((200,200)),((i%7)*200,(i//7)*200))
for i in range(4): s.paste(Image.open(O+f'plain_{i}.png').resize((140,210)),(i*145,405)); s.paste(Image.open(O+f'pfloor_{i}.png').resize((200,200)),(600+i*205,405))
s.save('pat_sheet.jpg')
