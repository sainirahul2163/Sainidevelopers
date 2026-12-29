"""Bathroom and kitchen before and after: python3 rooms.py bath|kitchen old|new width height samples out"""
import sys,os; ARG=sys.argv[:]; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'flat.py')).read().split("if __name__=='__main__'")[0]
sys.argv=['x','none']; __file__=os.path.abspath(__file__); exec(src)
def loft(rings,mat,cap=(True,True),n=64,close=False):
    """rings: (cx,cy,z,rx,ry); egg-shaped when rx is a pair (front, back)"""
    bm=bmesh.new(); R=[]
    for cx,cy,z,rx,ry in rings:
        a=[]
        for i in range(n):
            t=2*math.pi*i/n; r=rx if not isinstance(rx,tuple) else (rx[0] if math.cos(t)>0 else rx[1]); a.append(bm.verts.new((cx+r*math.cos(t),cy+ry*math.sin(t),z)))
        R.append(a)
    for a,b in zip(R,R[1:]):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    if cap[0]: bm.faces.new(R[0][::-1])
    if cap[1]: bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('loft'); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for f in me.polygons: f.use_smooth=len(f.vertices)==4
    o=bpy.data.objects.new('loft',me); bpy.context.collection.objects.link(o); return o
def wall(axis,p,L,rows,sgn,skip=None,g=.004,jit=.0008,seed=7,t=.008,off=0):
    """courses of tiles. rows: (height, width, axis materials). p: start (x,y); runs +x on a 'y' wall, runs towards the camera (-y) on an 'x' wall"""
    random.seed(seed); z=0
    for ri,(hh,tw,ms) in enumerate(rows):
        u=-(off*tw*(ri%2)); i=0
        while u<L-.01:
            a,b=max(u,0),min(u+tw,L); c=(a+b)/2; j=random.uniform(-jit,jit); m=ms(i,ri) if callable(ms) else random.choice(ms)
            if b-a>.012 and not (skip and skip(a,b,z,z+hh)):
                if axis=='y': box('w',(round(b-a-g,4),t,round(hh-g,4)),(p[0]+c,p[1]+sgn*(t/2+j),z+hh/2),m,.0009)
                else: box('w',(t,round(b-a-g,4),round(hh-g,4)),(p[0]+sgn*(t/2+j),p[1]-c,z+hh/2),m,.0009)
            u+=tw; i+=1
        z+=hh
    return z
def shell(X,Y,Z,g,ceil,back=2.2):
    box('fl',(X+.6,Y+back+.6,.1),(X/2,(Y-back)/2,-.062),g); box('bw',(X+.6,.1,Z+.2),(X/2,Y+.062,Z/2),g); box('lw',(.1,Y+back+.6,Z+.2),(-.062,(Y-back)/2,Z/2),g); box('ce',(X+.6,Y+back+.6,.1),(X/2,(Y-back)/2,Z+.05),ceil)
def hole(X,Y,Z,y0,y1,z0,z1,mat,back=2.2):
    for sz,lo in (((.12,y0+back,Z),(X+.062,(y0-back)/2,Z/2)),((.12,Y-y1+.3,Z),(X+.062,(Y+y1+.3)/2,Z/2)),((.12,y1-y0,z0),(X+.062,(y0+y1)/2,z0/2)),((.12,y1-y0,Z-z1),(X+.062,(y0+y1)/2,(Z+z1)/2))): box('r',sz,lo,mat)
def louvre(X,y0,y1,z0,z1,fr):
    for yy in (y0+.015,y1-.015): box('m',(.05,.03,z1-z0),(X+.03,yy,(z0+z1)/2),fr)
    for zz in (z0+.015,z1-.015): box('m',(.05,y1-y0,.03),(X+.03,(y0+y1)/2,zz),fr)
    gl=flat('lv',(.80,.86,.86),.25); n=int((z1-z0)/.10)
    for i in range(n): box('lv',(.004,y1-y0-.06,.095),(X+.035,(y0+y1)/2,z0+.06+i*(z1-z0-.06)/n),gl,rot=(0,.55,0))
def wcpan(x,y,mat,seat,hung=False):
    c=x+.40
    if hung: loft([(c-.08,y,.14,(.16,.24),.10),(c-.03,y,.20,(.22,.30),.145),(c,y,.30,(.26,.34),.175),(c,y,.385,(.27,.35),.182),(c,y,.40,(.265,.345),.178)],mat)
    else: loft([(c-.06,y,.0,(.17,.22),.115),(c-.07,y,.05,(.15,.21),.10),(c-.06,y,.18,(.16,.21),.11),(c-.01,y,.30,(.24,.30),.165),(c,y,.375,(.265,.32),.18),(c,y,.39,(.26,.32),.178)],mat)
    loft([(c+.004,y,.40,(.268,.30),.183),(c+.004,y,.418,(.270,.30),.185),(c+.004,y,.435,(.264,.295),.180),(c+.004,y,.440,(.245,.28),.165)],seat)
def bathroom2(w,h,s,old):
    start(w,h,s,1.15 if old else .62)
    X,Y,Z=1.85,2.75,2.45; y0,y1,z0,z1=1.95,2.45,1.45,2.05; SH=1.72
    g=flat('g',(.17,.13,.095) if old else (.60,.56,.50),.95); cl=flat('ce',(.74,.71,.65) if old else (.87,.86,.83),.9); shell(X,Y,Z,g,cl)
    wcm=flat('wc',(.74,.70,.62) if old else (.86,.85,.82),.08)
    if old:
        hole(X,Y,Z,y0,y1,z0,z1,flat('hl',(.66,.58,.45),.6)); al=flat('al',(.50,.49,.46),.42,.8); louvre(X,y0,y1,z0,z1,al)
        ty=pic([f'tex3/plain_{i}.png' for i in range(8)],.2,.3,'y',.13); tx=pic([f'tex3/plain_{i}.png' for i in range(8)],.2,.3,'x',.13); sy=pic(['tex3/strip.png'],.25,.08,'y',.14); sx=pic(['tex3/strip.png'],.25,.08,'x',.14)
        def rows(t,st): return [(.3,.2,t)]*4+[(.08,.25,st)]+[(.3,.2,t)]*3
        H=wall('y',(0,Y),X,rows(ty,sy),-1); wall('x',(0,Y),Y+1.9,rows(tx,sx),1); wall('x',(X,Y),Y+1.9,rows(tx,sx),-1,skip=lambda a,b,z,zz:Y-b<y1-.02 and Y-a>y0+.02 and z<z1-.02 and zz>z0+.02)
        pt=flat('pt',(.72,.65,.52),.9); box('u',(X,.02,Z-H),(X/2,Y+.006,(Z+H)/2),pt); box('u',(.02,Y+2,Z-H),(-.006,Y/2-1,(Z+H)/2),pt); box('u',(.02,Y+2,Z-H),(X+.006,Y/2-1,(Z+H)/2),pt)
        fl=pic([f'tex3/pfloor_{i}.png' for i in range(8)],.3,.3,'z',.20); random.seed(4)
        for i in range(7):
            for j in range(16): box('f',(.294,.294,.01),(i*.3+.12,Y-j*.3-.15,-.005+random.uniform(-.0008,.0008)),random.choice(fl),.001)
        # low kerb and aluminium shower partition
        box('kb',(X,.10,.12),(X/2,SH,.06),flat('kbm',(.50,.41,.29),.25),.004)
        for xx in (.03,.80,.86,X-.03): box('pf',(.035,.035,1.85),(xx,SH,1.045),al,.003)
        for zz in (.14,1.97): box('pf',(X,.045,.045),(X/2,SH,zz),al,.003)
        fg=N('frost'); fg.bs(Base_Color=(.90,.93,.91,1),Roughness=.10); fg.set(fg.b,'Transmission Weight',1.0); fg.set(fg.b,'IOR',1.05); box('gl',(.75,.005,1.8),(.415,SH,1.05),fg.m); box('gl',(.93,.005,1.8),(1.34,SH+.012,1.05),fg.m)
        # boxed basin unit with an oval basin
        cb=flat('cb',(.66,.60,.49),.4); box('cab',(.50,1.10,.78),(.255,.55,.41),cb,.004); box('gap',(.004,.004,.70),(.507,.55,.42),g); box('ctop',(.56,1.16,.05),(.28,.55,.83),flat('ct',(.72,.68,.59),.18),.012,seg=4)
        for yy in (.48,.62): curve([(.51,yy,.60),(.535,yy,.60),(.535,yy,.68),(.51,yy,.68)],.005,al)
        loft([(.29,.55,.853,.215,.275),(.29,.55,.868,.205,.265),(.29,.55,.868,.180,.240),(.29,.55,.845,.165,.225),(.29,.55,.800,.11,.16),(.29,.55,.785,.04,.05)],wcm,(False,True))
        cyl('dr',.022,.004,(.29,.55,.787),al); curve([(.05,.55,.855),(.05,.55,.95),(.10,.55,.985),(.17,.55,.96)],.013,al); 
        for yy in (.47,.63): cyl('tp',.02,.05,(.055,yy,.88),al)
        wcpan(.12,1.32,wcm,flat('seat',(.70,.66,.57),.25)); box('ci',(.18,.40,.34),(.105,1.32,.60),wcm,.03,seg=5); box('cil',(.20,.42,.03),(.108,1.32,.785),wcm,.01,seg=3); cyl('bt',.018,.01,(.11,1.32,.803),al)
        box('mi',(.012,.62,.72),(.022,.52,1.47),flat('mir',(.62,.64,.61),.05,1)); 
        for sz,lo in (((.022,.66,.025),(.024,.52,1.845)),((.022,.66,.025),(.024,.52,1.095)),((.022,.025,.77),(.024,.20,1.47)),((.022,.025,.77),(.024,.84,1.47))): box('mf',sz,lo,al,.002)
        cyl('tu',.014,.62,(.07,.55,2.12),emit('tu',(.94,.98,1),4.5),(math.pi/2,0,0)); box('tb',(.045,.70,.06),(.028,.55,2.12),flat('tb',(.70,.68,.62),.5),.004)
        # shower, soap dish, pipes
        curve([(.55,Y-.01,2.0),(.55,Y-.12,2.02),(.55,Y-.20,1.97)],.011,al); cyl('sh',.045,.04,(.55,Y-.22,1.945),al,(.5,0,0)); 
        for xx in (.45,.65): cyl('tp',.024,.06,(xx,Y-.04,1.06),al,(math.pi/2,0,0)); box('th',(.07,.012,.014),(xx,Y-.075,1.065),al,.003)
        curve([(.55,Y-.01,.72),(.55,Y-.12,.72),(.55,Y-.14,.67)],.013,al); box('sd',(.15,.05,.10),(1.05,Y-.03,1.15),wcm,.012,seg=4); bk=flat('bu',(.07,.18,.36),.35); loft([(1.45,Y-.32,.0,.12,.12),(1.45,Y-.32,.27,.15,.15),(1.45,Y-.32,.275,.158,.158),(1.45,Y-.32,.29,.158,.158),(1.45,Y-.32,.29,.142,.142),(1.45,Y-.32,.05,.115,.115)],bk)
        cyl('dl',.10,.05,(.95,1.0,Z-.025),flat('dm',(.70,.67,.58),.4),v=64)
        sun((math.radians(50),0,math.radians(78)),2.0,3,(1,.93,.82)); world(top=(.6,.66,.72),hor=(.85,.85,.82),strength=1.1)
        area((X/2,-1.3,2.1),(math.radians(-58),0,0),(1.4,.7),30,(1,.95,.86)); area((X/2,2.2,Z-.02),(0,0,0),(.8,.5),7,(1,.96,.88))
    else:
        hole(X,Y,Z,y0,y1,z0,z1,g); bl=flat('bl',(.022,.022,.024),.32,.4); louvre(X,y0,y1,z0,z1,bl)
        tx=pic(T('trav',range(6)),1.2,1.2,'x',.36); rw=[(1.2,1.2,tx),(Z-1.2,1.2,tx)]
        wall('x',(0,Y),Y+1.9,rw,1,g=.0022,jit=0); wall('x',(X,Y),Y+1.9,rw,-1,g=.0022,jit=0,seed=9,skip=lambda a,b,z,zz:Y-b<y1 and Y-a>y0 and zz>z0)
        # tiles cut round the window
        for sz,lo in (((.008,1.2-(Y-y1)-(y0-(Y-1.2)) if 0 else .30-.003,Z-1.2),(X-.004,Y-.15,(Z+1.2)/2)),((.008,y0-(Y-1.2)-.002,Z-1.2),(X-.004,(y0+Y-1.2)/2,(Z+1.2)/2)),((.008,y1-y0,z0-1.2),(X-.004,(y0+y1)/2,(z0+1.2)/2)),((.008,y1-y0,Z-z1),(X-.004,(y0+y1)/2,(Z+z1)/2))): box('wc',sz,lo,tx[1])
        # the feature wall: our own patterned tiles, 9 across
        n=6; t=X/n; pt=pic([f'tex3/pat_{i}.png' for i in range(14)],t,t,'y',.20); pl=flat('ptp',(.78,.72,.61),.22); random.seed(21); grid={}
        def ch(i,r):
            for _ in range(60):
                k=random.randrange(14)
                if all(grid.get(q)!=k for q in ((i-1,r),(i,r-1),(i-1,r-1),(i+1,r-1),(i-2,r),(i,r-2))): break
            grid[(i,r)]=k; return pl if (i,r) in ((2,1),(4,3),(0,4),(3,6)) else pt[k]
        rz=[(t,t,ch)]*7+[(Z-7*t,t,ch)]; wall('y',(0,Y),X,rz,-1,g=.0024,jit=.0004,seed=21)
        fl=pic(T('trav',range(6)),1.0,1.0,'z',.30)
        for i in range(2):
            for j in range(5): box('f',(X/2-.0022,.922,.01),(X*(i+.5)/2,Y-j*.9244-.4622,-.005),fl[(i*2+j)%6],.0008)
        glow((X-.04,.012,.014),(X/2,Y-.055,Z-.012),13); box('dr',(X-.5,.05,.004),(X/2,Y-.09,.002),bl)
        # clear screen
        gl=glass(); box('gl',(.66,.008,2.05),(X-.33,SH,1.03),gl); box('gf',(.014,.014,2.05),(X-.66,SH,1.03),bl); box('gf',(.66,.014,.014),(X-.33,SH,2.055),bl); box('gf',(.66,.014,.014),(X-.33,SH,.008),bl)
        # shower set, slim so the tiles stay in view
        sx=.52; curve([(sx,Y-.02,1.0),(sx,Y-.045,1.02),(sx,Y-.05,1.6),(sx,Y-.05,2.12),(sx,Y-.10,2.18),(sx,Y-.36,2.18)],.010,bl); cyl('hd',.125,.012,(sx,Y-.38,2.14),bl,v=96); cyl('hs',.012,.05,(sx,Y-.38,2.165),bl); box('mx',(.26,.045,.035),(sx,Y-.045,1.05),bl,.006); cyl('hh',.018,.20,(sx+.085,Y-.075,1.50),bl,(.15,0,0)); curve([(sx+.085,Y-.06,1.40),(sx+.10,Y-.06,.95),(sx+.05,Y-.06,.70),(sx,Y-.06,.85),(sx,Y-.05,1.03)],.006,bl)
        # wall-hung unit, stone top, bowl
        wn=wood('wn',(.13,.072,.038),(.25,.15,.085),.40,'Y'); box('van',(.48,1.10,.42),(.25,.55,.57),wn,.004); box('gp',(.004,1.10,.008),(.489,.55,.575),bl); st=pic(['tex3/trav_2.png'],.6,1.3,'z',.25)[0]; box('top',(.52,1.14,.05),(.262,.55,.808),st,.003); glow((.02,1.0,.012),(.10,.55,.352),9)
        loft([(.27,.55,.833,.09,.09),(.27,.55,.87,.155,.155),(.27,.55,.93,.198,.198),(.27,.55,.965,.205,.205),(.27,.55,.968,.196,.196),(.27,.55,.93,.182,.182),(.27,.55,.88,.13,.13),(.27,.55,.865,.05,.05)],flat('bow',(.80,.77,.70),.25))
        curve([(.01,.55,1.10),(.10,.55,1.10),(.20,.55,1.10),(.215,.55,1.07)],.0115,bl); cyl('kn',.02,.03,(.02,.72,1.10),bl,(0,math.pi/2,0))
        # rounded mirror, lit from behind
        def rr(d,x,hw,hh,r,mat):
            bm=bmesh.new(); vs=[]
            for (sy,sz),a0 in (((1,1),0),((-1,1),math.pi/2),((-1,-1),math.pi),((1,-1),1.5*math.pi)):
                for i in range(13): a=a0+i*math.pi/24; vs.append(bm.verts.new((x,.55+sy*(hw-r)+r*math.cos(a),1.62+sz*(hh-r)+r*math.sin(a))))
            f=bm.faces.new(vs); e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(d,0,0),verts=[v for v in e['geom'] if isinstance(v,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('rr'); bm.to_mesh(me); bm.free(); me.materials.append(mat); bpy.context.collection.objects.link(bpy.data.objects.new('rr',me))
        rr(.012,.012,.36,.42,.13,emit('ha',(1,.76,.50),9)); rr(.012,.034,.385,.445,.15,bl); rr(.003,.047,.375,.435,.14,flat('mir',(.90,.90,.89),.012,1))
        wcpan(-.02,1.32,wcm,wcm,True); box('fp',(.012,.24,.16),(.016,1.32,1.02),bl,.003)
        for k,(yy,c) in enumerate(((.95,(.10,.05,.02)),(1.03,(.60,.55,.46)))): cyl('bo',.028,.14,(.16,yy,.903),flat(f'bo{k}',c,.25),v=48); cyl('bn',.008,.035,(.16,yy,.985),bl)
        for xx,yy in ((.95,.55),(1.05,1.35),(.93,2.2)): cyl('dl',.035,.008,(xx,yy,Z-.003),emit('dl',(1,.86,.68),16))
        l=bpy.data.lights.new('sp','SPOT'); l.energy=60; l.spot_size=math.radians(82); l.spot_blend=.8; l.color=(1,.88,.72); l.shadow_soft_size=.05; o=bpy.data.objects.new('sp',l); o.location=(.93,1.95,Z-.03); o.rotation_euler=(math.radians(32),0,0); bpy.context.collection.objects.link(o)
        sun((math.radians(50),0,math.radians(78)),6,1,(1,.90,.76)); world(top=(.45,.58,.8),hor=(.92,.90,.87),strength=1.3)
        area((X/2,-1.3,2.1),(math.radians(-58),0,0),(1.6,.8),34,(1,.93,.84)); 
    cam((1.12,-1.02,1.46),(.90,2.75,1.12),27)
def kitchen2(w,h,s,old):
    start(w,h,s,1.1 if old else .55)
    X,Y,Z=2.6,2.6,2.65; wx0,wx1,wz0,wz1=1.55,2.25,1.25,2.05
    g=flat('g',(.17,.13,.095) if old else (.60,.56,.50),.95); cl=flat('ce',(.74,.71,.65) if old else (.87,.86,.83),.9)
    box('fl',(X+.6,Y+3,.1),(X/2,Y/2-1.2,-.062),g); box('ce',(X+.6,Y+3,.1),(X/2,Y/2-1.2,Z+.05),cl); wp=flat('wp',(.70,.63,.50) if old else (.82,.79,.74),.9)
    for x in (-.05,X+.05): box('sw',(.1,Y+3,Z),(x,Y/2-1.2,Z/2),wp)
    for sz,lo in (((wx0,.12,Z),(wx0/2,Y+.062,Z/2)),((X-wx1,.12,Z),((X+wx1)/2,Y+.062,Z/2)),((wx1-wx0,.12,wz0),((wx0+wx1)/2,Y+.062,wz0/2)),((wx1-wx0,.12,Z-wz1),((wx0+wx1)/2,Y+.062,(Z+wz1)/2))): box('bw',sz,lo,flat('hl',(.66,.58,.45),.6) if old else g)
    fr=flat('al',(.50,.49,.46),.42,.8) if old else flat('bl',(.022,.022,.024),.32,.4); steel=flat('stl',(.55,.55,.56),.28,1)
    for xx in (wx0+.02,(wx0+wx1)/2,wx1-.02): box('m',(.035,.05,wz1-wz0),(xx,Y+.05,(wz0+wz1)/2),fr)
    for zz in (wz0+.02,wz1-.02): box('m',(wx1-wx0,.05,.035),((wx0+wx1)/2,Y+.05,zz),fr)
    win=lambda a,b,z,zz:b>wx0+.01 and a<wx1-.01 and zz>wz0+.01 and z<wz1-.01
    D=.60; sx=(wx0+wx1)/2
    def top(mat,z,t,ov=0):
        for x0,x1 in ((0,sx-.36),(sx+.36,X)): box('p',(x1-x0,D+.03,t),((x0+x1)/2,Y-(D+.03)/2,z),mat,.003)
        box('p',(.72,.10,t),(sx,Y-D+.02,z),mat,.002); box('p',(.72,.09,t),(sx,Y-.045,z),mat,.002)
        for sz,lo in (((.72,.42,.01),(sx,Y-.30,z-.20)),((.72,.01,.2),(sx,Y-.09,z-.10)),((.72,.01,.2),(sx,Y-.53,z-.10)),((.01,.44,.2),(sx-.36,Y-.31,z-.10)),((.01,.44,.2),(sx+.36,Y-.31,z-.10))): box('sk',sz,lo,steel)
    if old:
        ir=flat('ir',(.45,.43,.40),.5,.4)
        for i in range(6): box('gr',(.012,.012,wz1-wz0),(wx0+.09+i*.105,Y+.10,(wz0+wz1)/2),ir)
        ty=pic([f'tex3/plain_{i}.png' for i in range(8)],.2,.3,'y',.13); fy=pic(T('flor',range(3)),.2,.3,'y',.13); sy=pic(['tex3/strip.png'],.25,.08,'y',.14); tx=pic([f'tex3/plain_{i}.png' for i in range(8)],.2,.3,'x',.13)
        wall('y',(0,Y),X,[(.3,.2,ty),(.3,.2,ty),(.24,.2,ty),(.3,.2,ty),(.3,.2,lambda i,r:(fy[i%3] if i%3==1 else ty[(i*3)%8])),(.08,.25,sy)],-1,skip=win)
        H=1.52; box('u',(wx0,.02,Z-H),(wx0/2,Y+.004,(Z+H)/2),wp); box('u',(X-wx1,.02,Z-H),((X+wx1)/2,Y+.004,(Z+H)/2),wp); box('u',(wx1-wx0,.02,Z-wz1),((wx0+wx1)/2,Y+.004,(Z+wz1)/2),wp)
        fl=pic([f'tex3/pfloor_{i}.png' for i in range(8)],.3,.3,'z',.20); random.seed(4)
        for i in range(9):
            for j in range(16): box('f',(.294,.294,.01),(i*.3+.12,Y-j*.3-.15,-.005+random.uniform(-.0008,.0008)),random.choice(fl),.001)
        kd=flat('kd',(.05,.05,.052),.22); top(kd,.84,.03); lam=wood('lam',(.20,.11,.055),(.32,.19,.10),.35,'Z')
        for x in (.02,.88,1.52,X-.02): box('v',(.04,D-.02,.82),(x,Y-D/2,.41),flat('vt',(.60,.54,.43),.6))
        for x,ww in ((.45,.80),): box('sh',(ww,D-.04,.03),(x,Y-D/2,.42),kd)
        for a,b in ((.90,1.20),(1.21,1.51),(1.54,2.055),(2.065,X-.04)): box('d',(b-a,.02,.74),((a+b)/2,Y-D+.01,.44),lam,.003); cyl('kb',.012,.025,(b-.05,Y-D-.01,.70),steel,(math.pi/2,0,0))
        # gas cylinder, vessels, stove, tap, shelf, tube light
        rd=flat('gas',(.46,.05,.035),.35); loft([(.30,Y-.36,.02,.13,.13),(.30,Y-.36,.05,.15,.15),(.30,Y-.36,.36,.155,.155),(.30,Y-.36,.41,.12,.12),(.30,Y-.36,.43,.05,.05)],rd)
        box('sv',(.62,.36,.09),(.62,Y-.34,.90),steel,.012,seg=4)
        for xx in (.47,.77): cyl('bn',.06,.02,(xx,Y-.33,.955),flat('bn',(.10,.08,.05),.4,.7)); box('gt',(.20,.012,.014),(xx,Y-.33,.975),fr); box('gt',(.012,.20,.014),(xx,Y-.33,.975),fr); cyl('kn',.018,.03,(xx,Y-.53,.90),fr,(math.pi/2,0,0))
        loft([(.47,Y-.33,.985,.09,.09),(.47,Y-.33,1.00,.115,.115),(.47,Y-.33,1.10,.115,.115),(.47,Y-.33,1.105,.125,.125),(.47,Y-.33,1.105,.108,.108),(.47,Y-.33,1.0,.105,.105)],steel); loft([(.70,Y-.33,.44,.09,.09),(.70,Y-.33,.60,.10,.10),(.70,Y-.33,.63,.05,.05)],steel)
        curve([(sx,Y-.01,1.10),(sx,Y-.12,1.10),(sx,Y-.17,1.07)],.012,steel); box('th',(.06,.012,.012),(sx,Y-.05,1.135),steel,.002)
        box('sf',(1.25,.20,.022),(.72,Y-.10,1.78),lam); random.seed(5)
        for i in range(9): cyl('jr',.052,random.choice((.14,.17,.20)),(.18+i*.135,Y-.10,1.79+.09),random.choice((steel,flat(f'j{i}',random.choice(((.50,.12,.07),(.55,.45,.22),(.40,.40,.36))),.35))),v=40)
        cyl('tu',.014,1.0,(.75,Y-.07,2.30),emit('tu',(.94,.98,1),4.5),(0,math.pi/2,0)); box('tb',(1.1,.045,.06),(.75,Y-.028,2.30),flat('tb',(.70,.68,.62),.5),.004)
        area((X/2,-1.0,2.3),(math.radians(-58),0,0),(1.8,.7),46,(1,.94,.84)); sun((math.radians(52),0,math.radians(195)),1.5,3,(1,.93,.82)); world(top=(.6,.66,.72),hor=(.85,.85,.82),strength=1.1)
    else:
        # fish-scale feature wall in a deep green glaze, up to the ceiling
        rim=flat('rim',(.70,.67,.58),.8); gz=[glaze(f'gz{i}',c,.07,.30) for i,c in enumerate(((.075,.175,.120),(.095,.210,.140),(.055,.140,.105),(.135,.250,.160)))]; r=.075; random.seed(6); nz=int((Z-.8)/r)+2; box('bk',(X,.004,Z-.85),(X/2,Y+.004,(Z+.85)/2),flat('gr2',(.62,.60,.54),.9)) if 0 else None
        for k in range(nz):
            z=Z+.04-k*r
            if z<.80: break
            for i in range(int(X/(2*r))+2):
                x=i*2*r+(r if k%2 else 0)
                if x-r>X or (wx0-.03<x<wx1+.03 and wz0-.03<z<wz1+.03): continue
                cyl('rim',r,.006,(x,Y-.006,z),rim,(math.pi/2+.05,0,0),v=48); cyl('sc',r-.0035,.006,(x,Y-.0085,z),random.choice(gz),(math.pi/2+.05,0,0),v=48)
        # window reveal
        rv=flat('rv',(.80,.77,.71),.5)
        tw=.095; mx,mz=(wx0+wx1)/2,(wz0+wz1)/2
        for sz,lo in (((tw,.07,wz1-wz0+2*tw),(wx0-tw/2+.01,Y-.01,mz)),((tw,.07,wz1-wz0+2*tw),(wx1+tw/2-.01,Y-.01,mz)),((wx1-wx0,.07,tw),(mx,Y-.01,wz1+tw/2-.01)),((wx1-wx0,.09,tw),(mx,Y-.02,wz0-tw/2+.01))): box('rv',sz,lo,rv,.002)
        fl=pic(T('trav',range(6)),1.3,1.3,'z',.26)
        for i in range(2):
            for j in range(4): box('f',(X/2-.0022,1.298,.01),(X*(i+.5)/2,Y-.55-j*1.3+.0,-.005),fl[(i*2+j)%6],.0008)
        top(pic(['tex3/slab_0.png'],2.6,3.2,'z',.10)[0],.85,.02); box('ed',(X,.02,.05),(X/2,Y-D-.02,.835),pic(['tex3/slab_0.png'],2.6,1.2,'y',.10)[0],.002)
        cb=flat('cb',(.70,.66,.58),.45); bl=fr; xs=[0,.65,1.30,1.95,2.6]
        for a,b in zip(xs,xs[1:]):
            for zz,hh in ((.10,.42),(.535,.255)): box('d',(b-a-.004,.02,hh),((a+b)/2,Y-D-.005,zz+hh/2),cb,.0015)
        box('cc',(X,D-.05,.7),(X/2,Y-D/2+.02,.46),bl); box('kk',(X,.02,.10),(X/2,Y-D+.05,.05),bl)
        box('hb',(.60,.46,.008),(.62,Y-.32,.864),flat('hbb',(.01,.01,.011),.06),.002)
        for a,b in ((-.15,.1),(.15,.1),(-.15,-.11),(.15,-.11)): cyl('bn',.05,.016,(.62+a,Y-.32+b,.876),bl); box('gt',(.18,.01,.01),(.62+a,Y-.32+b,.893),bl); box('gt',(.01,.18,.01),(.62+a,Y-.32+b,.893),bl)
        box('ch',(.60,.44,.05),(.62,Y-.24,1.62),bl,.004); box('ch2',(.26,.24,Z-1.62),(.62,Y-.13,(Z+1.62)/2),bl,.003)
        curve([(sx,Y-.045,.86),(sx,Y-.045,1.14),(sx,Y-.09,1.21),(sx,Y-.17,1.22),(sx,Y-.235,1.18),(sx,Y-.24,1.10)],.0115,bl)
        cyl('bw',.12,.05,(1.18,Y-.30,.886),flat('bwl',(.62,.56,.47),.5),v=96)
        for xx,yy in ((.62,1.4),(1.3,1.4),(1.98,1.4)): cyl('dl',.035,.008,(xx,yy,Z-.003),emit('dl',(1,.88,.72),16))
        for xx in (.35,1.30,2.3):
            l=bpy.data.lights.new('sp','SPOT'); l.energy=38; l.spot_size=math.radians(75); l.spot_blend=.8; l.color=(1,.90,.76); l.shadow_soft_size=.04; o=bpy.data.objects.new('sp',l); o.location=(xx,1.75,Z-.03); o.rotation_euler=(math.radians(30),0,0); bpy.context.collection.objects.link(o)
        area((X/2,-1.0,2.3),(math.radians(-58),0,0),(1.8,.8),48,(1,.95,.87)); sun((math.radians(52),0,math.radians(195)),6,1,(1,.90,.76)); world(top=(.45,.58,.8),hor=(.92,.90,.87),strength=1.3)
    cam((1.30,-1.45,1.42),(1.30,2.6,1.16),27)
if __name__=='__main__' and len(ARG)>5:
    room,age,w,h,s,out=ARG[1:7]; {'bath':bathroom2,'kitchen':kitchen2}[room](int(w),int(h),int(s),age=='old'); render(os.path.abspath(out+'.png'))
