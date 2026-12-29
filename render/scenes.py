import sys,os,random; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import lib
def curve(pts,r,mat,name='cv'):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=6; c.resolution_u=16; c.use_fill_caps=True
    s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for b,p in zip(s.bezier_points,pts): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
    c.materials.append(mat); o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); return o
def tiles_h(mats,x0,y0,x1,y1,z,w,d,g=.002,t=.01,off=0,bev=.001,seed=1,jit=0):
    random.seed(seed); ny=round((y1-y0)/d); 
    for r in range(ny+1):
        y=y0+d/2+r*d
        if y-d/2>=y1-.004: break
        dy=min(d,y1-(y-d/2))
        x=x0-(off*w*(r%2))
        while x<x1-.004:
            a,b=max(x,x0),min(x+w,x1)
            if b-a>.02: box('t',(round(b-a-g,4),round(dy-g,4),t),((a+b)/2,y-d/2+dy/2,z-t/2+random.uniform(-jit,jit)),random.choice(mats),bev)
            x+=w
def tiles_v(mats,p0,axis,L,H,w,h,g=.002,t=.01,off=0,bev=.001,normal=1,z0=0,seed=2,skip=None,jit=0):
    """wall tiles; axis 'x' wall runs along x at fixed y; axis 'y' runs along y at fixed x"""
    random.seed(seed); r=0; z=z0
    while z<z0+H-.004:
        hh=min(h,z0+H-z); u=-(off*w*(r%2))
        while u<L-.004:
            a,b=max(u,0),min(u+w,L)
            if b-a>.012 and not (skip and skip(a,b,z,z+hh)):
                c=(a+b)/2; m=random.choice(mats); j=random.uniform(-jit,jit)
                if axis=='x': box('w',(round(b-a-g,4),t,round(hh-g,4)),(p0[0]+c,p0[1]+normal*t/2+j,z+hh/2),m,bev)
                else: box('w',(t,round(b-a-g,4),round(hh-g,4)),(p0[0]+normal*t/2+j,p0[1]+c,z+hh/2),m,bev)
            u+=w
        z+=h; r+=1
def glaze(name,c,rough=.08,var=.12):
    k=N(name); p=k.coord(True,30); r=k.n('ObjectInfo').outputs['Random']
    f=k.noise(p,9,4,.6); d=[x*(1-var) for x in c]
    col=k.mix(k.math('ADD',k.math('MULTIPLY',r,.7),k.math('MULTIPLY',f,.3)),tuple(d),tuple(c))
    k.bs(Base_Color=col,Roughness=rough); k.bump(k.noise(p,7,3,.5),.12,.01); return k.m
def glass(name='glass',rough=0):
    k=N(name); k.bs(Base_Color=(.93,.97,.96,1),Roughness=rough); k.set(k.b,'Transmission Weight',1.0); k.set(k.b,'IOR',1.1); return k.m
def plant(x,y,z,s=1,seed=3):
    random.seed(seed); lf=flat('leaf',(.055,.12,.045),.45); pot=flat('pot',(.55,.52,.47),.7)
    cyl('pot',.12*s,.22*s,(x,y,z+.11*s),pot)
    import bmesh
    for i in range(26):
        a=random.uniform(0,6.28); L=random.uniform(.3,.62)*s; el=random.uniform(.5,1.3)
        bm=bmesh.new(); prev=None
        for j in range(8):
            t=j/7; rr=L*math.cos(el)*t+L*.25*t*t; zz=L*math.sin(el)*t-L*.35*t*t*t; w=.045*s*math.sin(math.pi*min(1,t*.94+.05))
            c=Vector((x+math.cos(a)*rr,y+math.sin(a)*rr,z+.2*s+zz)); n=Vector((-math.sin(a),math.cos(a),0))*w
            v=(bm.verts.new(c-n),bm.verts.new(c+n))
            if prev: bm.faces.new((prev[0],prev[1],v[1],v[0]))
            prev=v
        me=bpy.data.meshes.new('lf'); bm.to_mesh(me); bm.free(); me.materials.append(lf)
        for f in me.polygons: f.use_smooth=True
        o=bpy.data.objects.new('lf',me); bpy.context.collection.objects.link(o)
def start(w,h,s,exp):
    lib._mesh.clear(); sc=reset(w,h,s,exposure=exp); return sc
MARB=lambda r=.05:imgmat('mb',[f'tex2/marble_{i}.png' for i in range(10)],(1.2,.6),r)
def bath(w,h,s,old=False):
    start(w,h,s,.75 if not old else 1.25)
    X,Y,Z=2.7,2.6,2.6
    grout=flat('grout',(.50,.49,.46) if not old else (.16,.13,.10),.9)
    for nm,sz,lo in (('f',(X+.4,Y+3,.1),(X/2,Y/2-1.5,-.062)),('b',(X+.4,.1,Z),(X/2,Y+.062,Z/2)),('l',(.1,Y+3,Z),(-.062,Y/2-1.5,Z/2))): box(nm,sz,lo,grout)
    paint=flat('pt',(.80,.78,.74) if not old else (.62,.58,.47),.9)
    # right wall w/ window
    wy0,wy1,wz0,wz1=1.0,1.95,1.25,2.15
    for sz,lo in (((.16,wy0+3,Z),(X+.08,(wy0-3)/2,Z/2)),((.16,Y-wy1+.2,Z),(X+.08,(Y+wy1+.2)/2,Z/2)),((.16,wy1-wy0,wz0),(X+.08,(wy0+wy1)/2,wz0/2)),((.16,wy1-wy0,Z-wz1),(X+.08,(wy0+wy1)/2,(Z+wz1)/2))): box('r',sz,lo,paint)
    box('c',(X+.4,Y+3,.1),(X/2,Y/2-1.5,Z+.05),flat('ce',(.85,.84,.82),.9))
    chrome=flat('chrome',(.75,.75,.76),.08,1); black=flat('blk',(.02,.02,.022),.35,.3); white=flat('cer',(.82,.82,.80),.05); 
    fr=black if not old else flat('alu',(.4,.38,.33),.5,.6)
    for yy in (wy0+.02,wy1-.02,(wy0+wy1)/2): box('m',(.05,.035,wz1-wz0),(X+.05,yy,(wz0+wz1)/2),fr)
    for zz in (wz0+.02,wz1-.02): box('m',(.05,wy1-wy0,.035),(X+.05,(wy0+wy1)/2,zz),fr)
    if not old:
        zel=[glaze('z1',(.30,.40,.36),.09,.32)]; floor=imgmat('tz',[f'tex/terrazzo_{i}.png' for i in range(3)],(.8,.8),.16); mb=MARB()
        tiles_h(floor,0,-3,X,Y,0,.6,.6,.002)
        tiles_v(zel,(0,Y),'x',X,Z,.075,.30,.0025,.009,0,.0016,-1,jit=.0007)
        pl=imgmat('pp',[f'tex/porc_{i}.png' for i in range(6)],(1.2,.6),.3)
        tiles_v(pl,(0,-3),'y',Y+3,Z,1.2,.6,.002,.009,0,.001,1)
        oak=wood('oak',(.23,.135,.07),(.40,.26,.15),.42,'X')
        # vanity
        box('van',(1.15,.48,.34),(.72,Y-.25,.60),oak,.004); box('gapv',(1.15,.004,.006),(.72,Y-.492,.60),black)
        gx=imgmat('gx',['tex/galaxy_0.png'],(.8,.8),.08)[0]; box('top',(1.19,.50,.03),(.72,Y-.26,.785),gx,.003)
        cyl('bas',.20,.13,(.72,Y-.27,.865),white,v=96); cyl('basin',.182,.02,(.72,Y-.27,.924),flat('inn',(.62,.62,.61),.05),v=96)
        curve([(.72,Y-.012,1.09),(.72,Y-.10,1.09),(.72,Y-.17,1.085),(.72,Y-.175,1.06)],.011,black)
        cyl('kn',.018,.03,(.84,Y-.02,1.09),black,(math.pi/2,0,0))
        mi=flat('mir',(.92,.93,.93),.01,1); cyl('mirr',.36,.012,(.72,Y-.03,1.62),mi,(math.pi/2,0,0),v=128); 
        o=cyl('mring',.372,.02,(.72,Y-.022,1.62),black,(math.pi/2,0,0),v=128)
        # shower: glass panel, niche, head
        gl=glass(); box('gl',(.008,1.05,2.0),(1.55,Y-.53,1.02),gl); box('glr',(.02,1.05,.02),(1.55,Y-.53,2.03),black)
        curve([(2.15,Y-.01,2.18),(2.15,Y-.2,2.18),(2.15,Y-.34,2.18)],.011,black); cyl('head',.125,.012,(2.15,Y-.36,2.15),black,v=96); cyl('hs',.012,.05,(2.15,Y-.36,2.175),black)
        cyl('mx',.045,.02,(2.15,Y-.02,1.12),black,(math.pi/2,0,0)); box('mxh',(.012,.06,.07),(2.15,Y-.04,1.12),black,.002)
        box('drain',(.62,.07,.004),(2.1,Y-.10,.0025),chrome,.001)
        # towel + stool
        tw=flat('towel',(.72,.67,.58),.95,bumpscale=160,bs=.5); box('bar',(.012,.6,.012),(.075,.9,1.12),black); box('tw',(.03,.42,.62),(.075,.88,.83),tw,.012)
        st=wood('st',(.20,.115,.06),(.34,.21,.12),.5,'Y'); 
        plant(1.28,Y-.27,.80,.55,5)
        cyl('bot',.028,.14,(.30,Y-.2,.87),flat('amb',(.12,.055,.02),.15),v=48); cyl('botc',.012,.03,(.30,Y-.2,.955),black)
        sun((math.radians(43),0,math.radians(66)),9,.8,(1,.86,.70)); world(top=(.4,.55,.8),hor=(.9,.9,.88),strength=1.6)
        area((X/2,-1.6,2.3),(math.radians(-62),0,0),(2,.8),42,(1,.96,.9))
    else:
        c1=[glaze('o1',(.60,.55,.43),.32,.22)]; c2=[glaze('o2',(.30,.17,.12),.3,.25)]; fl=[glaze('o3',(.28,.24,.19),.55,.35)]
        tiles_h(fl,0,-3,X,Y,0,.2,.2,.006,jit=.001)
        def miss(a,b,z,zz): return (abs((a+b)/2-1.95)<.16 and abs((z+zz)/2-.72)<.24 and not(abs((a+b)/2-1.8)<.08 and z>.7))
        tiles_v(c1,(0,Y),'x',X,1.95,.15,.15,.005,.007,0,.001,-1,jit=.0012,skip=lambda a,b,z,zz:(1.045<z<1.06) or miss(a,b,z,zz)); 
        tiles_v(c1,(0,-3),'y',Y+3,1.95,.15,.15,.005,.007,0,.001,1,jit=.0012)
        tiles_v(c2,(0,Y),'x',X,.14,.15,.14,.005,.008,0,.001,-1,z0=1.05); 
        box('up',(X,.03,Z-1.95),(X/2,Y-.0,1.95+(Z-1.95)/2),paint); box('g0',(X+.2,.2,.05),(X/2,Y+.09,-.02),grout); box('upl',(.03,Y+3,Z-1.95),(0,Y/2-1.5,1.95+(Z-1.95)/2),paint)
        wc=flat('wc',(.66,.63,.54),.16)
        box('bs',(.50,.40,.14),(.72,Y-.21,.80),wc,.035,seg=5); box('bi',(.40,.28,.02),(.72,Y-.22,.872),flat('bi',(.45,.42,.35),.2),.008); box('ped',(.16,.16,.74),(.72,Y-.13,.37),wc,.03,seg=4)
        ch=flat('och',(.42,.38,.32),.38,1); curve([(.72,Y-.06,.87),(.72,Y-.06,1.0),(.72,Y-.14,1.02),(.72,Y-.19,.97)],.011,ch)
        box('mr',(.42,.012,.55),(.72,Y-.02,1.50),flat('omi',(.55,.56,.53),.12,1)); box('mrf',(.45,.01,.58),(.72,Y-.012,1.50),flat('mf',(.24,.14,.08),.5))
        curve([(2.15,Y-.02,1.0),(2.15,Y-.02,2.0),(2.15,Y-.1,2.1),(2.15,Y-.24,2.06)],.010,ch); cyl('oh',.05,.04,(2.15,Y-.27,2.03),ch,(.5,0,0)); 
        for xx in (2.05,2.25): cyl('tp',.02,.06,(xx,Y-.05,.95),ch,(math.pi/2,0,0))
        bk=flat('bucket',(.10,.20,.33),.45); cyl('bk',.14,.28,(2.2,Y-.4,.14),bk,v=64)
        sun((math.radians(43),0,math.radians(66)),1.6,3,(1,.9,.75)); world(top=(.6,.65,.7),hor=(.8,.8,.76),strength=1.1)
        area((X/2,-1.6,2.3),(math.radians(-62),0,0),(1,.5),30,(1,.86,.64))
    cam((1.62,-1.75,1.42),(1.24,2.5,1.12),25,shift=(0,0))
def kitchen(w,h,s,close=False):
    start(w,h,s,.7)
    X,Y,Z=5.0,3.6,2.75
    wall=flat('w',(.74,.72,.68),.9); 
    fl=imgmat('pp',[f'tex/porc_{i}.png' for i in range(6)],(1.2,.6),.22)
    box('fb',(X+1,Y+4,.1),(X/2,Y/2-2,-.062),flat('g',(.4,.39,.37),.9)); tiles_h(fl,-.5,-4,X+.5,Y,0,1.2,.6,.0025)
    box('bw',(X+1,.1,Z),(X/2,Y+.06,Z/2),wall); box('lw',(.3,Y+5,Z+.4),(-.16,Y/2-2,Z/2),wall); box('ce',(X+1.6,Y+4,.1),(X/2,Y/2-1.6,Z+.05),flat('ce',(.84,.83,.80),.9)); box('bw2',(X+1.6,.4,Z+.6),(X/2,Y+.32,Z/2),wall)
    # right wall window
    box('r1',(.15,4.9,Z),(X+.08,-1.55,Z/2),wall); box('r2',(.15,.5,Z),(X+.08,Y-.2,Z/2),wall); box('r3',(.15,2.3,.95),(X+.08,2.1,.475),wall); box('r4',(.15,2.3,.4),(X+.08,2.1,Z-.2),wall)
    bl=flat('bl',(.02,.02,.022),.4,.3)
    for yy in (.93,1.95,3.12): box('m',(.05,.04,1.42),(X+.06,yy,1.66),bl)
    for zz in (.97,2.33): box('m',(.05,2.2,.04),(X+.06,2.02,zz),bl)
    g=imgmat('gx',['tex/galaxy_1.png'],(.8,.8),.07)[0]
    cab=flat('cab',(.215,.245,.225),.42); up=wood('oak',(.21,.125,.068),(.37,.24,.14),.42,'Z'); steel=flat('steel',(.55,.55,.56),.26,1); brass=flat('brass',(.62,.45,.22),.28,1)
    # base run
    n=8; cw=X/n
    for i in range(n):
        for z0,hh in ((.10,.44),(.545,.255)):
            box('d',(cw-.004,.02,hh-.004),(cw*(i+.5),Y-.61,z0+hh/2),cab,.0015); box('hd',(.20,.022,.008),(cw*(i+.5),Y-.63,z0+hh-.045),brass,.002)
    box('carc',(X,.58,.7),(X/2,Y-.30,.45),bl); box('kick',(X,.02,.1),(X/2,Y-.55,.05),bl)
    # granite platform with drop edge
    sx=3.05
    for x0,x1 in ((0,sx-.38),(sx+.38,X)): box('p',(x1-x0,.66,.02),((x0+x1)/2,Y-.33,.83),g,.004,seg=3)
    box('p',(.76,.12,.02),(sx,Y-.60,.83),g,.004,seg=3); box('p',(.76,.09,.02),(sx,Y-.045,.83),g,.004,seg=3)
    box('edge',(X,.02,.05),(X/2,Y-.652,.815),g,.005,seg=4)
    for sz,lo in (((.76,.45,.01),(sx,Y-.315,.63)),((.76,.01,.2),(sx,Y-.09,.735)),((.76,.01,.2),(sx,Y-.54,.735)),((.01,.45,.2),(sx-.38,Y-.315,.735)),((.01,.45,.2),(sx+.38,Y-.315,.735))): box('sk',sz,lo,steel)
    curve([(sx,Y-.05,.84),(sx,Y-.05,1.12),(sx,Y-.09,1.20),(sx,Y-.17,1.22),(sx,Y-.24,1.18),(sx,Y-.25,1.10)],.0115,brass); cyl('fb',.022,.05,(sx,Y-.05,.865),brass); box('lev',(.06,.01,.01),(sx+.05,Y-.05,.90),brass,.003)
    # backsplash zellige
    zl=[glaze('zk',(.74,.71,.64),.1,.16)]
    tiles_v(zl,(0,Y),'x',X,.66,.10,.10,.0022,.009,0,.0016,-1,z0=.84,jit=.0009)
    box('gb',(X,.02,.7),(X/2,Y+.005,1.18),flat('gr',(.55,.53,.49),.9))
    # uppers + shelf
    for i in range(3): box('u',(.62-.004,.34,.72),(.31+.62*i,Y-.17,1.87),up,.002)
    box('ush',(X-1.86,.24,.035),((X+1.86)/2,Y-.12,1.55),up,.003)
    random.seed(8); cer=[flat('c1',(.70,.66,.58),.5),flat('c2',(.30,.34,.31),.4),flat('c3',(.12,.12,.125),.4)]
    xx=2.05
    while xx<4.7:
        k=random.choice([0,1,2])
        if k==0:
            for j in range(random.randint(3,6)): cyl('pl',.095,.012,(xx,Y-.13,1.575+j*.015),cer[j%2*0+random.choice([0,0,1])],v=64)
            xx+=.27
        elif k==1: cyl('jar',.05,random.uniform(.12,.2),(xx,Y-.13,1.65),random.choice(cer),v=64); xx+=.16
        else: cyl('cup',.038,.08,(xx,Y-.13,1.608),random.choice(cer),v=64); xx+=.12
    # hob, board, bowl
    box('hob',(.6,.48,.008),(1.15,Y-.33,.845),flat('hb',(.01,.01,.011),.06),.002)
    for a,b in ((-.15,.1),(.15,.1),(-.15,-.11),(.15,-.11)): cyl('bn',.055,.018,(1.15+a,Y-.33+b,.858),bl); box('gt',(.2,.012,.012),(1.15+a,Y-.33+b,.878),bl); box('gt',(.012,.2,.012),(1.15+a,Y-.33+b,.878),bl)
    bd=wood('bd',(.26,.15,.08),(.42,.27,.15),.5,'Z'); box('brd',(.28,.02,.42),(2.12,Y-.05,1.04),bd,.006,rot=(-.13,0,0)); box('brd2',(.22,.018,.32),(2.32,Y-.075,1.0),flat('mbd',(.72,.7,.66),.25),.006,rot=(-.16,0,0))
    cyl('bowl',.13,.07,(4.15,Y-.32,.875),cer[0],v=96); random.seed(2)
    lem=flat('lem',(.72,.50,.05),.4)
    import bmesh
    for i in range(6):
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=20,radius=.036); me=bpy.data.meshes.new('l'); bm.to_mesh(me); bm.free(); me.materials.append(lem)
        for f in me.polygons:f.use_smooth=True
        o=bpy.data.objects.new('l',me); o.scale=(1.2,1,1); o.rotation_euler=(random.random()*3,random.random()*3,random.random()*3); a=i*1.05; o.location=(4.15+(.07*math.cos(a) if i<5 else 0),Y-.32+(.07*math.sin(a) if i<5 else 0),.925+(.03 if i==5 else 0)); bpy.context.collection.objects.link(o)
    plant(4.68,Y-.3,.84,.75,9)
    sun((math.radians(58),0,math.radians(66)),8.5,.8,(1,.86,.70)); world(top=(.4,.55,.8),hor=(.92,.9,.87),strength=1.5)
    area((X/2-1,-2.5,2.4),(math.radians(-65),0,0),(3,1),60,(1,.95,.88)); area((X+.2,2,1.7),(0,math.radians(90),0),(1.4,2.1),1,portal=True)
    if close: cam((4.05,2.02,1.22),(2.72,Y-.18,.90),38,fstop=2.8,focus=1.65)
    else: cam((3.15,-.95,1.45),(2.35,Y,1.13),27)
def lobby(w,h,s):
    start(w,h,s,.12)
    wall=flat('w',(.70,.675,.63),.9); bl=flat('bl',(.03,.03,.032),.4,.4)
    X,Y,Z=7,9,3.6
    box('fb',(X,Y+4,.1),(0,Y/2-2,-.062),flat('g',(.5,.49,.46),.9)); mb=MARB(.04); vd=imgmat('vd',[f'tex/verde_{i}.png' for i in range(4)],(1.2,.6),.05)
    B=1.0; gx=imgmat('gx',['tex/galaxy_2.png'],(.8,.8),.07)[0]
    tiles_h(mb,-X/2+B,-4,X/2-B,Y,0,1.2,.6,.0018,seed=5)
    for sg in (-1,1):
        x0,x1=sorted((sg*(X/2-B),sg*(X/2-B+.22))); tiles_h(vd,x0,-4,x1,Y,0,.22,1.2,.0018,seed=6)
        x0,x1=sorted((sg*(X/2-B+.22),sg*(X/2))); tiles_h(mb,x0,-4,x1,Y,0,.78,.6,.0018,seed=7)
    box('bw',(X+.4,.2,Z+3),(0,Y+3.4,Z/2+1),wall); box('lw',(.2,Y+10,Z+3),(-X/2-.1,Y/2,Z/2+1),wall); box('ce',(X+.4,Y+4,.2),(0,Y/2-2.2,Z+.1),flat('ce',(.82,.80,.77),.9))
    # stairs up at back : marble treads, verde risers
    n=11; rise,go=.16,.3
    for i in range(n):
        y=Y-.4+i*go; z=(i+1)*rise
        box('tr',(3.5,go+.03,.03),(-.6,y+go/2,z-.015),mb[(i*3)%10],.006,seg=4); box('ri',(3.46,.02,rise-.03),(-.6,y+.022,z-rise/2-.015),gx,.001); box('bk',(3.4,go,z),(-.6,y+go/2+.05,z/2-.04),wall)
    box('land',(X,2,.05),(0,Y+n*go+.6,n*rise-.02),mb[1])
    br=flat('br',(.60,.44,.22),.25,1)
    for xx in (-2.3,1.1):
        curve([(xx,Y-.45,.95),(xx,Y-.4+n*go*.5,.95+n*rise*.5),(xx,Y-.4+n*go,.95+n*rise)],.02,br)
        for i in range(n): cyl('bl',.007,.94,(xx,Y-.4+(i+.5)*go,(i+1)*rise+.45),bl)
    # right openings
    for y in (-3.2,-.6,2,4.6,7.2,9.8): box('pr',(.4,.7,Z),(X/2+.2,y,Z/2),wall)
    box('lt',(.4,Y+6,.5),(X/2+.2,Y/2-1,Z-.25),wall)
    for y0 in (-1.9,.7,3.3,5.9,8.5): box('mu',(.05,.05,Z-.5),(X/2+.25,y0,(Z-.5)/2),bl)
    ot=flat('ot',(.42,.40,.37),.8); box('o',(8,40,.1),(X/2+4.4,5,-.1),ot); hills(emit('hn',(.52,.57,.60),.95),emit('hf',(.72,.77,.80),1.1))
    plant(-2.75,Y-.9,0,1.9,11); 
    sun((math.radians(57),0,math.radians(112)),8,.8,(1,.85,.68)); world(top=(.38,.53,.8),hor=(.93,.9,.86),strength=1.25)
    area((X/2+.3,Y/2-1,1.6),(0,math.radians(90),0),(Z-.6,Y+5),1,portal=True)
    cam((.55,-1.9,1.5),(-.35,8,.95),26)
def herring(w,h,s):
    start(w,h,s,.55)
    ok=imgmat('kt',[f'tex/kota_{i}.png' for i in range(6)],(.9,.6),.3)
    k1=[wood(f'wd{i}',a,b,.32,'X') for i,(a,b) in enumerate((((.20,.12,.068),(.33,.215,.125)),((.235,.145,.082),(.38,.25,.15)),((.17,.10,.056),(.29,.185,.105))))]
    box('b',(12,12,.1),(0,0,-.062),flat('g',(.18,.14,.10),.9))
    random.seed(3); L,Wd=.9,.15; c45=math.cos(math.pi/4)
    for i in range(-16,17):
        for j in range(-34,35):
            for q in (0,1):
                # herringbone lattice
                bx=i*L*0+j*Wd; by=j*Wd
                u=j*Wd+i*L; v=j*Wd-i*L
                if q==0: cx,cy,r=u+L/2,v+Wd/2,0
                else: cx,cy,r=u+L+Wd/2-Wd*0,v+Wd-L/2+0,math.pi/2
                x,y=(cx-cy)*c45,(cx+cy)*c45
                if abs(x)>3.4 or y<-2.4 or y>4.2: continue
                box('h',(L-.0022,Wd-.0022,.01),(x,y,-.005),random.choice(k1),.0009,rot=(0,0,r+math.pi/4))
    wall=flat('w',(.72,.69,.64),.9); box('w',(8,.2,3.4),(0,3.4,1.6),wall); box('sk',(8,.02,.1),(0,3.29,.05),flat('s',(.8,.78,.74),.4))
    # gobo wall for window light
    for sz,lo in (((.2,3,4),(3.6,-1.9,2)),((.2,.35,4),(3.6,.9,2)),((.2,3,4),(3.6,3.6,2)),((.2,8,1.2),(3.6,1,3.4)),((.2,8,.4),(3.6,1,.2))): box('go',sz,lo,wall)
    plant(-1.75,2.75,0,1.7,4)
    sun((math.radians(60),0,math.radians(72)),9,.7,(1,.85,.68)); world(top=(.5,.6,.8),hor=(.92,.9,.87),strength=1.0)
    cam((.35,-1.9,1.55),(-.15,1.6,.05),32)
def layers(w,h,s,e):
    """exploded floor build-up. e: 0 assembled .. 1 apart"""
    sc=start(w,h,s,.45); sc.render.film_transparent=True
    slab=flat('slab',(.30,.295,.28),.9,bumpscale=20,bs=.3); 
    A=1.8; B=1.2
    def L(i): return e*i
    z=0
    box('slab',(A,B,.12),(0,0,.06),slab,.004)
    wp=flat('wp',(.03,.07,.20),.45,bumpscale=60,bs=.15); box('wp',(A-.10*e,B-.10*e,.006),(0,0,.124+L(.16)),wp,.002)
    k=N('scr'); p=k.coord(False); f=k.noise(p,4,8,.65); g=k.noise(p,80,4,.7); k.bs(Base_Color=k.ramp(k.math('ADD',k.math('MULTIPLY',f,.7),k.math('MULTIPLY',g,.3)),[(.3,(.33,.30,.26)),(.7,(.52,.48,.42))]),Roughness=.92); k.bump(g,.4,.006)
    box('scr',(A,B,.05),(0,0,.152+L(.34)),k.m,.003)
    # adhesive ridges : real geometry
    ad=flat('ad',(.60,.595,.58),.7); z0=.178+L(.54); box('adb',(A-.02,B-.02,.002),(0,0,z0),ad)
    import bmesh
    n=74
    bm=bmesh.new()
    for i in range(n):
        x=-A/2+.02+(A-.04)*(i+.5)/n; ww=.0062
        a=[bm.verts.new((x+dx,-B/2+.012,z0+dz)) for dx,dz in ((-ww,0),(-ww*.55,.0075),(ww*.55,.0075),(ww,0))]; b=[bm.verts.new((v.co.x,B/2-.012,v.co.z)) for v in a]
        for q in range(3): bm.faces.new((a[q],a[q+1],b[q+1],b[q]))
        bm.faces.new(a[::-1]); bm.faces.new(b)
    me=bpy.data.meshes.new('ad'); bm.to_mesh(me); bm.free(); me.materials.append(ad); o=bpy.data.objects.new('ad',me); bpy.context.collection.objects.link(o)
    mb=imgmat('mb',[f'tex2/marble_{i}.png' for i in (0,3,5,7,8,2)],(.6,.6),.05); random.seed(3); bd=wood('x')
    q=0
    for i in range(3):
        for j in range(2):
            z=.193+L(.74)+e*(.10*((i*2+j*3)%5)/4)
            box('t',(.6-.003,.6-.003,.011),(-.6+.6*i,-.3+.6*j,z),mb[q],.0012); q+=1
    area((1.5,-2.5,3.6),(math.radians(38),0,math.radians(25)),(2.4,2.4),150,(1,.96,.9)); area((-3,-1,2),(math.radians(70),0,math.radians(-70)),(2,2),38,(.86,.92,1)); world(top=(.8,.85,.9),hor=(.9,.9,.9),strength=.55)
    cam((2.55,-3.35,2.30),(0,0,.53),52)
S={'bath':lambda *a:bath(*a),'bath_old':lambda *a:bath(*a,old=True),'kitchen':lambda *a:kitchen(*a),'granite':lambda *a:kitchen(*a,close=True),'lobby':lobby,'herring':herring}
if __name__=='__main__':
    nm,w,h,s,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
    if nm=='layers':
        N_=int(sys.argv[6]); fr=[int(x) for x in sys.argv[7].split(',')] if len(sys.argv)>7 else range(N_)
        for i in fr:
            p=os.path.abspath(f'{out}_{i:02d}.png')
            if os.path.exists(p): continue
            t=i/(N_-1); layers(w,h,s,1-t*t*(3-2*t)); bpy.context.scene.render.image_settings.color_mode='RGBA'; render(p); print('DONE',i,flush=True)
    else: S[nm](w,h,s); render(os.path.abspath(out+'.png')); print('DONE',nm)
