import sys,math,random,time,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import argparse
a=argparse.ArgumentParser(); a.add_argument('--w',type=int,default=960); a.add_argument('--h',type=int,default=540); a.add_argument('--s',type=int,default=24)
a.add_argument('--n',type=int,default=90); a.add_argument('--frames',default='0'); a.add_argument('--out',default='out/h'); a.add_argument('--portrait',action='store_true'); a.add_argument('--film',action='store_true'); A=a.parse_args()
sc=reset(A.w,A.h,A.s,exposure=.62)
sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=3; sc.cycles.glossy_bounces=3
W,D,H=9.6,12.0,4.2   # room
TW,TD,G,T=1.2,.6,.003,.011
wall=flat('wall',(.66,.63,.585),.9); dark=flat('dark',(.02,.021,.023),.45); ceil=flat('ceil',(.78,.765,.74),.9)
# screed + snap lines + adhesive front
k=N('screed'); p=k.coord(False)
f=k.noise(p,1.3,9,.62,.4); g=k.noise(p,55,5,.7)
base=k.ramp(k.math('ADD',k.math('MULTIPLY',f,.75),k.math('MULTIPLY',g,.25)),[(.3,(.115,.113,.108)),(.7,(.23,.225,.215))])
xyz=k.n('SeparateXYZ',{'Vector':p})
def line(sock,step,w,off=0):
    m=k.math('ABSOLUTE',k.math('SUBTRACT',k.math('FRACT',k.math('ADD',k.math('DIVIDE',sock,step),off+.5)),.5))
    return k.math('LESS_THAN',k.math('MULTIPLY',m,step),w)
chalk=k.math('MAXIMUM',line(xyz.outputs[0],TW,.005),line(xyz.outputs[1],TD,.005))
cn=k.ramp(k.noise(p,70,3,.7),[(.38,(0,0,0)),(.55,(1,1,1))])
col=k.mix(k.math('MULTIPLY',k.math('MULTIPLY',chalk,cn),.9),base,(.02,.09,.62))
front=k.n('Value'); front.name='front'
edge=k.math('ADD',xyz.outputs[1],k.math('MULTIPLY',k.math('SUBTRACT',k.noise(p,3.5,3,.5),.5),.16))
adh=k.math('GREATER_THAN',edge,front.outputs[0])
wv=k.math('ABSOLUTE',k.math('SINE',k.math('MULTIPLY',k.math('ADD',xyz.outputs[0],k.math('MULTIPLY',k.noise(p,1.8,2),.10)),170)))
adcol=k.mix(wv,(.20,.198,.19),(.42,.415,.40))
k.bs(Base_Color=k.mix(adh,col,adcol),Roughness=k.math('SUBTRACT',.9,k.math('MULTIPLY',adh,.35)))
hgt=k.math('ADD',k.math('MULTIPLY',k.math('MULTIPLY',wv,adh),1.0),k.math('MULTIPLY',g,.12))
k.bump(hgt,.55,.012)
FR=k.t.nodes['front']
box('floor',(W,D+4,.1),(0,D/2-2,-.05-T),k.m)
# shell
box('back_l',(W*.56,.3,H),(-W/2+W*.28,D+.15,H/2),wall)
box('back_t',(W*.44,.3,.55),(W/2-W*.22,D+.15,H-.275),wall)
box('lwall',(.3,D+6,H),(-W/2-.15,D/2-3,H/2),wall)
box('ceil',(W+.6,D+6.6,.2),(0,D/2-3,H+.1),ceil)
# right wall : piers with full height glazing
py=[-6+.4,-1.9,1.7,5.3,8.9,D-.05]
for y in py: box('pier',(.42,.55,H),(W/2+.21,y,H/2),wall)
box('rlintel',(.42,D+6,.55),(W/2+.21,D/2-3,H-.275),wall)
for i in range(len(py)-1):
    y0,y1=py[i]+.275,py[i+1]-.275
    for yy in (y0+.03,(y0+y1)/2,y1-.03): box('mull',(.07,.05,H-.55),(W/2+.22,yy,(H-.55)/2),dark)
    box('mullb',(.07,y1-y0,.06),(W/2+.22,(y0+y1)/2,.03),dark)
for x in (W*.06+.03,W*.06+W*.147,W*.06+W*.294,W/2-.03): box('mullk',(.05,.07,H-.55),(x,D+.2,(H-.55)/2),dark)
box('mbk',(W*.44,.07,.06),(W/2-W*.22,D+.2,.03),dark)
sk=flat('sk',(.62,.615,.60),.35); box('skl',(.015,D+6,.1),(-W/2+.0075,D/2-3,.05),sk); box('skb',(W*.56,.015,.1),(-W/2+W*.28,D-.0075,.05),sk)
# terrace outside
out=flat('out',(.42,.40,.37),.7); box('terr',(W+7.2,D+20,.1),(3.6-W*0+0,D/2-6.4,-.1),out); box('gnd',(900,900,.1),(0,0,-14),emit('gd',(.66,.70,.70),.95))
rail=flat('rail',(.03,.031,.033),.4,.6)
def railing(x0,y0,x1,y1):
    L=math.hypot(x1-x0,y1-y0); ang=math.atan2(y1-y0,x1-x0)
    for z in (1.02,.12): box('rl',(L,.035,.035),((x0+x1)/2,(y0+y1)/2,z),rail,rot=(0,0,ang))
    n=int(L/.13)
    for i in range(n+1): box('rb',(.012,.012,.9),(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n,.57),rail)
railing(-2,D+3.2,W/2+3.2,D+3.2); railing(W/2+3.2,-7,W/2+3.2,D+3.2)
hills(emit('hn',(.50,.56,.60),.95),emit('hf',(.70,.76,.80),1.15))
MT=imgmat('mt',[f'tex2/marble_{i}.png' for i in range(10)],(1.2,.6),.05)
random.seed(4)
# stacked tiles + level
st=MT[2]
for i in range(9): box('st',(TW*.999,TD,T),(-W/2+.75+random.uniform(-.008,.008),D-1.2+random.uniform(-.008,.008),.006+i*(T+.002)),st,.0012)
tiles=[]
cols=int(W/TW)+1; rows=int((D+3.6)/TD); NEAR=-.75 if A.portrait else .85
CY=-1.85 if A.portrait else -1.35
cz=1.62
def scr(y): return 1/(y-CY)
ymax,ymin=D,.0
for r in range(rows):
    y=D-TD/2-r*TD
    for c in range(-1,cols):
        x=-W/2+TW/2+c*TW+(0 if r%2==0 else 0)
        if x-TW/2>W/2-.01 or x<-W/2: continue
        s=(scr(y)-scr(ymax))/(scr(NEAR)-scr(ymax))
        s=max(0,min(1.0,s))**.62
        off=(c/cols)*.5+random.random()*.35
        o=box('t',(TW-G,TD-G,T),(x,y,-T/2),MT[(r*3+c*7+(r*c)%5)%10],.0014)
        o.rotation_euler=(0,0,0)
        tiles.append((o,x,y,s,off,random.uniform(-1,1),random.uniform(-1,1),random.uniform(-1,1)))
sun((math.radians(60),0,math.radians(128)),7.5,.9,(1,.84,.66))
world(top=(.36,.52,.80),hor=(.93,.90,.86),strength=1.0)
area((W/2+.5,D/2-3,H/2-.3),(0,math.radians(90),0),(H-.6,D+5),1,portal=True)
def ease(t): return t*t*(3-2*t)*.6+(1-(1-t)**2.2)*.4
P0=.52 if A.portrait else .36; DUR=.2; FR_START=.0
def setf(i):
    if A.film:
        for o,x,y,*_ in tiles: o.location=(x,y,-T/2); o.rotation_euler=(0,0,0)
        FR.outputs[0].default_value=-99; p=i/(A.n-1); loc=(-1.9+1.0*p,-.9+1.9*p,.74+.05*p); tg=(1.0,7.2,.52)
        C.location=loc; C.rotation_euler=(Vector(tg)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); C.data.lens=25; return
    p=i/(A.n-1); q=P0+(1.02-P0+DUR)*p   # head position in "s" space
    last=99
    for o,x,y,s,off,a1,a2,a3 in tiles:
        st=s*.90+off*.10
        u=(q-st)/DUR
        if u<=0: o.hide_render=True; continue
        o.hide_render=False
        u=min(1,u); e=ease(u)
        h=(1-e)*(.78+.26*a1); tilt=(1-e)
        if u<1: last=min(last,y)
        # settle
        o.location=(x+a2*.10*tilt,y-.28*tilt,-T/2+h)
        o.rotation_euler=(math.radians(-16-7*a1)*tilt,math.radians(9*a2)*tilt,math.radians(9*a3)*tilt)
    # adhesive front y for current head
    sq=max(0,min(1,q+.05))
    # invert s->y
    v=min(1,sq/.93)**(1/.62)
    inv=scr(ymax)+v*(scr(NEAR)-scr(ymax))
    FR.outputs[0].default_value=(1/inv+CY)-.35 if p<.9 else -9
    e=p*p*(3-2*p)
    if A.portrait: loc=(.35,CY-.5+.25*e,2.45-.15*e); tg=(.15,3.3,.30); ln=21
    else: loc=(-.45+.5*e,CY-.2+.2*e,2.42-.2*e); tg=(.05,3.9,.55); ln=24
    C.location=loc; C.rotation_euler=(Vector(tg)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); C.data.lens=ln
C=cam((0,CY,cz),(0,6,1),25)
if A.portrait: C.data.sensor_fit='HORIZONTAL'
fr=[]
for q in A.frames.split(','):
    if '-' in q:
        x,y=q.split('-'); y,_,stp=y.partition(':'); fr+=list(range(int(x),int(y)+1,int(stp or 1)))
    else: fr.append(int(q))
for i in fr:
    pth=f'{A.out}_{i:03d}.png'
    if os.path.exists(os.path.abspath(pth)): continue
    t=time.time(); setf(i); render(os.path.abspath(pth)); print('FRAME',i,round(time.time()-t,1),flush=True)
