import sys,os,random; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import lib, numpy as np, argparse
from mathutils import noise as mn
a=argparse.ArgumentParser(); a.add_argument('shot'); a.add_argument('--w',type=int,default=640); a.add_argument('--h',type=int,default=360); a.add_argument('--s',type=int,default=16); a.add_argument('--n',type=int,default=48); a.add_argument('--frames',default='0'); a.add_argument('--out',default='out/f/'); A=a.parse_args()
lib._mesh.clear(); sc=reset(A.w,A.h,A.s,exposure=.12); sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=3; sc.cycles.glossy_bounces=3
rng=np.random.default_rng(3)
def vnoise(x,y,f,seed=0):
    "smooth value noise, numpy"
    r=np.random.default_rng(seed).random((256,256)); X=x*f+37.3; Y=y*f+11.7; xi=np.floor(X).astype(int); yi=np.floor(Y).astype(int); u=X-xi; v=Y-yi; u=u*u*(3-2*u); v=v*v*(3-2*v)
    g=lambda i,j:r[(xi+i)%256,(yi+j)%256]
    return (g(0,0)*(1-u)+g(1,0)*u)*(1-v)+(g(0,1)*(1-u)+g(1,1)*u)*v
def fbm(x,y,f,o=4,seed=0): return sum(vnoise(x,y,f*2**i,seed+i)*.5**i for i in range(o))/sum(.5**i for i in range(o))
class Field:
    def __init__(s,x0,x1,y0,y1,nx,ny,mat):
        s.x=np.linspace(x0,x1,nx); s.y=np.linspace(y0,y1,ny); s.X,s.Y=np.meshgrid(s.x,s.y,indexing='ij')
        i=np.arange(nx*ny).reshape(nx,ny); q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
        me=bpy.data.meshes.new('field'); me.vertices.add(nx*ny); me.loops.add(q.size); me.polygons.add(len(q)); me.loops.foreach_set('vertex_index',q.ravel()); me.polygons.foreach_set('loop_start',np.arange(0,q.size,4)); s.me=me
        s.co=np.stack([s.X.ravel(),s.Y.ravel(),np.zeros(nx*ny)],-1).astype('f4'); me.vertices.foreach_set('co',s.co.ravel()); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(q),bool)); me.materials.append(mat)
        o=bpy.data.objects.new('field',me); bpy.context.collection.objects.link(o)
    def set(s,Z): s.co[:,2]=Z.ravel(); s.me.vertices.foreach_set('co',s.co.ravel()); s.me.update(); s.me.update_tag()
ad=N('adh'); p=ad.coord(False); n1=ad.noise(p,220,4,.7); ad.bs(Base_Color=ad.ramp(ad.noise(p,9,4,.6),[(.3,(.20,.193,.180)),(.7,(.285,.276,.258))]),Roughness=.40); ad.set(ad.b,'Specular IOR Level',.45); ad.bump(n1,.16,.0012); ad=ad.m
sk=N('scr'); p=sk.coord(False); sk.bs(Base_Color=sk.ramp(sk.noise(p,3,9,.65),[(.3,(.11,.105,.098)),(.7,(.21,.202,.19))]),Roughness=.9); sk.bump(sk.noise(p,120,5,.7),.35,.004); sk=sk.m
steel=N('steel'); p=steel.coord(False); steel.bs(Base_Color=(.58,.575,.565,1),Metallic=1.0,Roughness=steel.math('ADD',.20,steel.math('MULTIPLY',steel.noise(p,40,4,.7),.16))); steel=steel.m
MT=imgmat('mt',[f'tex2/marble_{i}.png' for i in range(10)],(1.2,.6),.045)
wall=flat('wall',(.50,.45,.385),.9); dark=flat('dark',(.02,.021,.023),.4)
PITCH=.0125
def combed(X,Y,seed=1):
    ph=(Y+.0016*(vnoise(X,Y*0+.3,5,seed)-.5)*2)/PITCH; tri=np.abs((ph%1)-.5)*2; r=np.clip((tri-.38)/.34,0,1); r=r*r*(3-2*r)
    return .0012+.0078*r*(.80+.34*fbm(X,Y,34,3,seed+3))+.0007*fbm(X,Y,160,2,seed+7)
def room(back=3.2,wx=0):
    "soft bright room behind the macro set"
    box('bw',(9,.1,3),(0,back,1.5),wall)
    for x in (-2.1,-.7,.7,2.1): box('win',(1.12,.02,2.3),(x+wx,back-.06,1.22),emit('we',(1,.90,.76),3.6)); box('mu',(.05,.04,2.3),(x+wx+.62,back-.09,1.22),dark)
def tile(x,y,z=0,i=0,w=1.2,d=.6,t=.0095): return box('t',(w-.0022,d-.0022,t),(x,y,z-t/2),MT[i%10],.0012,seg=3)
fr=[]
for q in A.frames.split(','):
    if '-' in q:
        x,y=q.split('-'); y,_,st=y.partition(':'); fr+=list(range(int(x),int(y)+1,int(st or 1)))
    else: fr.append(int(q))
S=lambda t:t*t*(3-2*t)
if A.shot=='trowel':
    box('fl',(8,8,.1),(0,0,-.05),sk); room(3.0,1.6)
    F=Field(-.75,.75,-.30,.42,1500,720,ad); X,Y=F.X,F.Y; C=combed(X,Y); raw=.003+.0085*fbm(X,Y,11,4,20)**1.4+.0045*fbm(X+Y*.35,Y,26,3,30); lump=fbm(X,Y,22,4,40)
    ey=np.clip((Y+.30)/.03,0,1)*np.clip((.42-Y+.05*fbm(X,Y,9,3,50))/.03,0,1)
    # trowel: notched plate
    import bmesh
    Yc=.055; half=.135; bm=bmesh.new(); prof=[]
    y=-half; prof.append((-half,.118)); 
    k=0
    while y<half-1e-6:
        prof+= [(y,.0085),(y,0),(y+PITCH*.36,0),(y+PITCH*.36,.0085)]; y+=PITCH
    prof.append((half,.0085)); prof.append((half,.118))
    vs=[[bm.verts.new((dx,py,pz)) for py,pz in prof] for dx in (0,.0013)]
    bm.faces.new(vs[0]); bm.faces.new(vs[1][::-1]); m=len(prof)
    for i in range(m): j=(i+1)%m; bm.faces.new((vs[0][i],vs[1][i],vs[1][j],vs[0][j]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('blade'); bm.to_mesh(me); bm.free(); me.materials.append(steel); T=bpy.data.objects.new('blade',me); bpy.context.collection.objects.link(T); T.rotation_euler=(0,math.radians(-32),0)
    wd=wood('wd',(.22,.10,.04),(.40,.21,.09),.35,'Y')
    o=box('rib',(.012,.20,.022),(0,0,0),steel,.002); o.parent=T; o.location=(-.008,0,.100)
    sun((math.radians(66),0,math.radians(82)),8.5,.7,(1,.78,.54)); area((-1.4,-1.0,1.5),(math.radians(48),0,math.radians(-52)),(1.2,1.2),16,(.82,.9,1)); world(top=(.5,.6,.75),hor=(.9,.85,.8),strength=.42)
    c=cam((0,-.6,.2),(0,0,0),64,fstop=4.5,focus=.5)
    for i in fr:
        pth=os.path.abspath(f'{A.out}trowel_{i:03d}.png')
        if os.path.exists(pth): continue
        t=i/(A.n-1); xt=-.36+.62*(t*.9+.1*S(t)); T.location=(xt,Yc,.0012)
        iny=np.clip((half-np.abs(Y-Yc))/.004,0,1); behind=np.clip((xt-X)/.006,0,1); m=iny*behind
        mound=.026*np.exp(-(((X-xt-.030)/.026)**2))*iny*(.45+1.0*lump)*np.clip((X-xt+.002)/.008,0,1)
        side=.007*np.exp(-((np.abs(Y-Yc)-half-.004)/.0045)**2)*behind*(.5+lump)
        F.set((raw*(1-m)+C*m+mound+side)*ey-.002*(1-ey))
        l=Vector((xt*.80-.40,-.335+.03*t,.150-.015*t)); g=Vector((xt*.94-.030,-.012,.006)); c.location=l; c.rotation_euler=(g-l).to_track_quat('-Z','Y').to_euler(); c.data.dof.focus_distance=(Vector((xt-.02,-.03,.02))-l).length
        render(pth); print('FRAME',i,flush=True)
if A.shot=='set':
    box('fl',(8,8,.1),(0,0,-.0712),sk); room(3.4,.2)
    F=Field(-.66,.80,-.36,.34,1460,760,ad); F.set(combed(F.X,F.Y,5)*np.clip((F.Y+.36+.03*fbm(F.X,F.Y,8,3,4))/.02,0,1)-.0207+.0012*fbm(F.X,F.Y,7,3,9))
    # laid neighbours: behind and left
    k=0
    for r in range(1,6):
        for q in range(-3,4): tile(q*1.2,r*.6,0,(k:=k+1)*3)
    tile(-1.2,0,0,4); tile(-2.4,0,0,8)
    for q in range(-3,4): box('g',(1.2,.01,.004),(q*1.2,.3,-.006),flat('gr',(.4,.39,.37),.9))
    o=tile(0,0,0,5)
    sun((math.radians(67),0,math.radians(102)),8,.7,(1,.80,.58)); area((-1.5,-1.4,1.6),(math.radians(50),0,math.radians(-45)),(1.4,1.4),20,(.85,.92,1)); world(top=(.5,.6,.75),hor=(.9,.86,.8),strength=.5)
    c=cam((0,-.6,.2),(0,0,0),40,fstop=3.5,focus=.8)
    for i in fr:
        pth=os.path.abspath(f'{A.out}set_{i:03d}.png')
        if os.path.exists(pth): continue
        t=i/(A.n-1); u=min(1,t/.72); e=1-(1-u)**2.4; ang=math.radians(10.5)*(1-e); sl=.012*(1-S(min(1,t/.86)))
        # hinge on the back edge, then settle
        piv=.2989; o.rotation_euler=(ang,0,0); lift=.004*(1-S(min(1,max(0,(t-.45)/.42))))
        o.location=(0+sl*.3,piv-math.cos(ang)*piv-sl,-.00475+lift-math.sin(ang)*-0+0); o.location.z+= -0
        # rotate about back edge: front goes up
        o.rotation_euler=(-ang,0,0); o.location.z=-.00475+lift+math.sin(ang)*piv
        l=Vector((.95-.16*t,-.86+.05*t,.25-.03*t)); g=Vector((.10,-.04,.045-.02*t)); c.location=l; c.rotation_euler=(g-l).to_track_quat('-Z','Y').to_euler(); c.data.dof.focus_distance=(Vector((.30,-.27,.02))-l).length
        render(pth); print('FRAME',i,flush=True)
if A.shot=='level':
    room(3.6,.3); k=0
    for r in range(-2,7):
        for q in range(-3,4): tile(q*1.2+.35,r*.6+.1,0,(k:=k+1)*7+2)
    box('g',(9,6,.01),(0,1,-.0075),flat('gr',(.42,.41,.39),.9))
    al=N('al'); al.bs(Base_Color=(.012,.055,.62,1),Metallic=.55,Roughness=.27); al=al.m; blk=flat('bk',(.012,.012,.013),.35)
    Lb=.8; 
    for sz,lo in (((Lb,.024,.012),(0,0,.006)),((Lb,.024,.010),(0,0,.053)),((.33,.013,.036),(-.225,0,.030)),((.33,.013,.036),(.225,0,.030)),((.006,.026,.060),(-.402,0,.030)),((.006,.026,.060),(.402,0,.030))): box('lv',sz,lo,blk if sz[0]<.01 else al,.0016,seg=3)
    box('ho',(.118,.018,.036),(0,0,.030),blk,.003,seg=3)
    gl=N('vial'); gl.bs(Base_Color=(.62,.95,.10,1),Roughness=.02); gl.set(gl.b,'Transmission Weight',.55); gl.set(gl.b,'Emission Color',(.45,.9,.05,1)); gl.set(gl.b,'Emission Strength',.35); gl=gl.m
    cyl('v',.0098,.072,(0,-.0075,.033),gl,(0,math.pi/2,0),v=64)
    for x in (-.0125,.0125): cyl('ln',.0101,.0011,(x,-.0075,.033),blk,(0,math.pi/2,0),v=64)
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=24,radius=1); me=bpy.data.meshes.new('bub'); bm.to_mesh(me); bm.free()
    for f in me.polygons:f.use_smooth=True
    bubm=N('bub'); bubm.bs(Base_Color=(.93,1,.72,1),Roughness=.03); bubm.set(bubm.b,'Emission Color',(.85,1,.5,1)); bubm.set(bubm.b,'Emission Strength',.55); me.materials.append(bubm.m); B=bpy.data.objects.new('bub',me); B.scale=(.0098,.0042,.0040); bpy.context.collection.objects.link(B)
    sun((math.radians(68),0,math.radians(104)),7,.7,(1,.80,.58)); area((-1.2,-1.4,1.4),(math.radians(52),0,math.radians(-38)),(1.4,1.4),18,(.85,.92,1)); world(top=(.5,.6,.75),hor=(.9,.86,.8),strength=.5)
    c=cam((0,-.6,.2),(0,0,0),58,fstop=3.2,focus=.5)
    for i in fr:
        pth=os.path.abspath(f'{A.out}level_{i:03d}.png')
        if os.path.exists(pth): continue
        t=i/(A.n-1); B.location=(.017*math.exp(-3.6*t)*math.cos(6.2*t),-.0148,.0375)
        l=Vector((.30-.20*t,-.50+.035*t,.150-.02*t)); g=Vector((.035-.03*t,0,.030)); c.location=l; c.rotation_euler=(g-l).to_track_quat('-Z','Y').to_euler(); c.data.dof.focus_distance=(Vector((0,-.012,.033))-l).length
        render(pth); print('FRAME',i,flush=True)
