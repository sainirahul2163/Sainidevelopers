"""Before and after rooms for the renovation slider: python3 flat.py hall|bath old|new width height samples out"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
A=sys.argv; sys.argv=['x','none']
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'scenes.py')).read().split("if __name__")[0].split("\nwhich=")[0].split("\nA=sys")[0])
import bmesh
def pic(files,w,h,axis='z',rough=.1,flip=False,ext='EXTEND',ox=0):
    """image fitted once on each tile; axis = the way the tile faces"""
    out=[]
    for f in files:
        m=bpy.data.materials.new('pic'+os.path.basename(f)); m.use_nodes=True; t=m.node_tree; b=[x for x in t.nodes if x.type=='BSDF_PRINCIPLED'][0]
        n=t.nodes.new; tc=n('ShaderNodeTexCoord'); s=n('ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Object'],s.inputs[0]); c=n('ShaderNodeCombineXYZ')
        u,v={'z':(0,1),'y':(0,2),'x':(1,2)}[axis]
        for k,(i,d) in enumerate(((u,-w if flip else w),(v,h))):
            q=n('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; t.links.new(s.outputs[i],q.inputs[0]); q.inputs[1].default_value=1/d; q.inputs[2].default_value=.5+(ox if k==0 else 0); t.links.new(q.outputs[0],c.inputs[k])
        im=n('ShaderNodeTexImage'); im.image=bpy.data.images.load(os.path.abspath(f),check_existing=True); im.extension=ext; t.links.new(c.outputs[0],im.inputs[0]); t.links.new(im.outputs[0],b.inputs['Base Color'])
        b.inputs['Roughness'].default_value=rough; out.append(m)
    return out
def T(n,k): return [f'tex3/{n}_{i}.png' for i in k]
def cloth(name,c,sc=220,bs=.5): return flat(name,c,.95,bumpscale=sc,bs=bs)
def curtain(x,y0,y1,z0,z1,mat,amp=.045,wl=.13):
    bm=bmesh.new(); n=int((y1-y0)/wl*14); pv=None
    for i in range(n+1):
        t=i/n; y=y0+(y1-y0)*t; o=amp*math.sin(t*(y1-y0)/wl*2*math.pi)+.012*math.sin(t*31)
        v=(bm.verts.new((x+o,y,z0)),bm.verts.new((x+o*.8,y,z1)))
        if pv: bm.faces.new((pv[0],v[0],v[1],pv[1]))
        pv=v
    me=bpy.data.meshes.new('cu'); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for f in me.polygons: f.use_smooth=True
    o=bpy.data.objects.new('cu',me); bpy.context.collection.objects.link(o)
def sheer(c=(.86,.84,.80)):
    k=N('sheer'); k.bs(Base_Color=(*c,1),Roughness=.9); k.set(k.b,'Transmission Weight',0)
    tr=k.n('BsdfTranslucent'); tr.inputs[0].default_value=(*c,1); mx=k.n('MixShader'); mx.inputs[0].default_value=.55; k.t.links.new(k.b.outputs[0],mx.inputs[1]); k.t.links.new(tr.outputs[0],mx.inputs[2]); k.t.links.new(mx.outputs[0],k.out.inputs[0]); return k.m
def flutes(x0,x1,y,z0,z1,mat,w=.036):
    n=round((x1-x0)/w); w=(x1-x0)/n
    for i in range(n): cyl('fl',w*.48,z1-z0,(x0+w*(i+.5),y,(z0+z1)/2),mat,v=20)
def glow(size,loc,k=6,c=(1,.74,.46)): return box('led',size,loc,emit('led%d'%int(k*10),c,k))
def cushion(sz,loc,mat,rot=(0,0,0)):
    o=box('cus',sz,loc,mat,min(sz)*.45,rot=rot,seg=7); return o
def hall(w,h,s,old):
    start(w,h,s,1.25 if old else .55)
    X,Y,Z=4.7,4.6,2.8; WY0,WY1,WH=1.5,4.0,2.25
    g=flat('g',(.10,.075,.055) if old else (.60,.56,.50),.95)
    wall=pic(['tex3/paint.png'],X,Z,'y',.9)[0] if old else flat('w',(.76,.73,.68),.9); wx=pic(['tex3/paint.png'],7.6,Z,'x',.9)[0] if old else wall
    plain=flat('pl',(.63,.56,.44),.9) if old else wall
    box('sl',(X+.6,Y+5,.1),(X/2,Y/2-2.4,-.062),g)
    box('bw',(X+.4,.1,Z),(X/2,Y+.05,Z/2),wall); box('lw',(.1,Y+3,Z),(-.05,Y/2-1.5,Z/2),wx)
    ce=flat('ce',(.70,.66,.58) if old else (.86,.85,.82),.9); box('ce',(X+.6,Y+5,.1),(X/2,Y/2-2.4,Z+.05),ce)
    # right wall with the balcony door
    for sz,lo in (((.15,WY0+3,Z),(X+.075,(WY0-3)/2,Z/2)),((.15,Y-WY1+.2,Z),(X+.075,(Y+WY1+.2)/2,Z/2)),((.15,WY1-WY0,Z-WH),(X+.075,(WY0+WY1)/2,(Z+WH)/2))): box('r',sz,lo,plain)
    fr=flat('fr',(.42,.40,.36),.5,.7) if old else flat('fb',(.03,.03,.032),.4,.4)
    for yy in ((WY0+.03,(WY0+WY1)/2,WY1-.03) if not old else (WY0+.03,WY0+.86,WY0+1.68,WY1-.03)): box('m',(.05,.05,WH),(X+.06,yy,WH/2),fr)
    for zz in ((.03,WH-.03) if not old else (.03,.95,WH-.03)): box('m',(.05,WY1-WY0,.05),(X+.06,(WY0+WY1)/2,zz),fr)
    if old:
        ir=flat('ir',(.20,.17,.14),.6,.4)
        for i in range(24): box('gr',(.012,.012,WH),(X+.13,WY0+.06+i*.104,WH/2),ir)
        for zz in (.5,1.1,1.7): box('gr',(.012,WY1-WY0,.02),(X+.13,(WY0+WY1)/2,zz),ir)
    # balcony and hills
    box('bal',(1.6,6,.1),(X+.95,2.8,-.09),flat('ba',(.45,.42,.38),.8)); bl=flat('bl',(.03,.03,.032),.4,.4)
    for i in range(40): box('rl',(.012,.012,1.0),(X+1.6,-.2+i*.15,.5),bl)
    box('rt',(.05,6,.03),(X+1.6,2.8,1.02),bl); hills(emit('hn',(.50,.56,.56),.95),emit('hf',(.72,.77,.80),1.15))
    if old:
        # 400 mm printed ceramic, dark border row, stained joints, two cracked tiles and one that never matched
        t=.40; hm=pic(T('hall',range(6)),t,t,'z',.16); ck=pic(T('hall',(6,7)),t,t,'z',.18); bd=pic(T('hallb',range(4)),t,t,'z',.16); odd=[flat('odd',(.62,.62,.60),.12)]
        random.seed(4); nx,ny=int(X/t)+1,int((Y+2.6)/t)+1
        for i in range(nx):
            for j in range(ny):
                x,y=i*t+t/2,Y-j*t-t/2; r=(random.choice(ck) if (i,j) in ((4,7),(6,4),(2,9)) else odd[0] if (i,j)==(7,8) else random.choice(bd) if j==1 or i==1 or i==nx-3 and 0 else random.choice(hm))
                box('t',(t-.007,t-.007,.01),(x,y,-.005+random.uniform(-.0012,.0012)),r,.0012,rot=(random.uniform(-.0015,.0015),random.uniform(-.0015,.0015),0))
        sk=pic(T('hallb',range(4)),t,t,'y',.2); sx=pic(T('hallb',range(4)),t,t,'x',.2)
        for i in range(12): box('s',(t-.006,.012,.10),(i*t+t/2,Y-.006,.05),sk[i%4],.001)
        for j in range(18): box('s',(.012,t-.006,.10),(.006,Y-j*t-t/2,.05),sx[j%4],.001)
        # showcase unit with an old TV
        lam=wood('lam',(.13,.055,.025),(.24,.11,.05),.3,'Z'); lx=2.35; ly=Y-.22
        for x in (-.95,-.42,.42,.95): box('v',(.03,.42,1.9),(lx+x,ly,.95),lam,.002)
        for z in (.02,.52,1.88): box('hz',(1.93,.42,.03),(lx,ly,z),lam,.002)
        for x in (-.685,.685):
            for z in (.88,1.22,1.55): box('sh',(.50,.38,.02),(lx+x,ly,z),lam,.001)
            box('dr',(.50,.02,.47),(lx+x,ly-.21,.27),lam,.003); cyl('kb',.012,.03,(lx+x*.72,ly-.23,.30),flat('kb',(.6,.45,.2),.3,1),(math.pi/2,0,0))
        for x in (-.21,.21): box('dr',(.40,.02,.47),(lx+x,ly-.21,.27),lam,.003)
        box('bk',(1.9,.01,1.9),(lx,Y-.015,.95),flat('bk',(.17,.085,.045),.6))
        tv=flat('tv',(.055,.055,.06),.35); box('tv',(.72,.36,.56),(lx,ly,.82),tv,.03,seg=5); box('scr',(.58,.02,.43),(lx,ly-.185,.85),flat('sc',(.035,.045,.045),.06),.012,seg=4)
        random.seed(3); bc=[flat(f'bk{i}',c,.6) for i,c in enumerate(((.42,.10,.07),(.10,.18,.32),(.60,.48,.25),(.16,.28,.16),(.55,.52,.46)))]
        for x0,z in ((-.90,.895),(.47,1.235),(-.9,1.565)):
            x=x0
            while x<x0+.36: q=random.uniform(.018,.04); hh=random.uniform(.17,.25); box('bo',(q,.15,hh),(lx+x+q/2,ly-.02,z+hh/2),random.choice(bc)); x+=q+.002
        cyl('va',.05,.2,(lx+.7,ly,1.0),bc[0],v=48); cyl('va',.045,.14,(lx-.68,ly,1.30),bc[4],v=48)
        # wooden sofa with flat cushions
        so=wood('so',(.12,.05,.024),(.22,.10,.045),.3,'Y'); fa=cloth('fa',(.30,.085,.06))
        for y in (.75,2.55):
            for x in (.12,.80): box('lg',(.06,.06,.62 if x>.5 else .86),(x,y,.31 if x>.5 else .43),so,.004)
            box('ar',(.80,.07,.04),(.46,y,.63),so,.008)
        box('ra',(.05,1.8,.09),(.80,1.65,.28),so,.004); box('ra',(.05,1.8,.09),(.10,1.65,.84),so,.004); box('se',(.70,1.8,.03),(.46,1.65,.30),so)
        for y in (1.05,1.65,2.25): cushion((.66,.57,.12),(.48,y,.385),fa); cushion((.13,.56,.42),(.19,y,.62),fa,(0,-.18,0))
        # tube light, switchboard, wire, calendar, fan
        box('tb',(1.25,.05,.06),(3.55,Y-.03,2.45),flat('tb',(.62,.60,.55),.5),.004); cyl('tu',.014,1.18,(3.55,Y-.075,2.45),emit('tu',(.93,.98,1),5),(0,math.pi/2,0))
        sw=flat('sw',(.55,.47,.34),.4); box('sb',(.26,.03,.18),(4.18,Y-.015,1.28),sw,.004)
        for i in range(4): box('ss',(.03,.012,.05),(4.09+i*.06,Y-.033,1.28),flat('s2',(.22,.16,.11),.4),.003)
        box('wi',(.025,.014,1.1),(4.18,Y-.008,1.92),sw); box('wi',(.62,.014,.025),(3.88,Y-.008,2.455),sw)
        box('ca',(.30,.006,.44),(.72,Y-.004,1.62),flat('ca',(.66,.62,.54),.7)); box('ca2',(.27,.007,.20),(.72,Y-.006,1.72),flat('cb',(.55,.22,.08),.6))
        fn=flat('fn',(.34,.24,.15),.4,.3); cyl('ro',.012,.32,(2.35,1.55,Z-.16),fn); cyl('hu',.10,.09,(2.35,1.55,Z-.36),fn,v=64,bev=0)
        for i in range(3): a=.5+i*2.094; box('bla',(.50,.13,.008),(2.35+.36*math.cos(a),1.55+.36*math.sin(a),Z-.36),fn,.003,rot=(.10,0,a))
        ch=flat('chp',(.42,.09,.06),.35)
        sun((math.radians(58),0,math.radians(112)),2.4,3,(1,.90,.76)); world(top=(.55,.62,.7),hor=(.80,.79,.74),strength=1.0)
        area((X/2,-1.9,2.3),(math.radians(-66),0,0),(2.4,.8),70,(1,.92,.80)); area((X+.2,(WY0+WY1)/2,WH/2),(0,math.radians(90),0),(WH,WY1-WY0),1,portal=True)
    else:
        # 1200 x 1200 porcelain with hairline joints
        fl=pic([f'tex3/cream_f{i}.png' for i in range(6)],1.2,1.2,'z',.085); tiles_h(fl,-.2,-3.0,X+.3,Y,0,1.2,1.2,.0018,seed=12)
        # book-matched slab wall
        for k,(x,fi) in enumerate(((1.25,False),(2.45,True))):
            m=pic(['tex3/slab_1.png'],1.2,Z,'y',.07,flip=fi)[0]; box('slab',(1.1985,.02,Z-.12),(x+.6,Y-.03,Z/2-.06),m,.0008)
        wn=wood('wn',(.13,.072,.038),(.25,.15,.085),.42,'Z'); flutes(0,1.22,Y-.03,0,Z,wn); flutes(3.68,X,Y-.03,0,Z,wn)
        for x in (1.235,3.665): glow((.012,.02,Z-.1),(x,Y-.05,Z/2),9)
        # ceiling: dropped border with a light line
        ce2=flat('ce2',(.84,.82,.78),.9)
        for sz,lo in (((X,.55,.12),(X/2,Y-.275,Z-.06)),((.55,Y+2.4,.12),(.275,Y/2-1.75,Z-.06)),((.45,Y+2.4,.12),(X-.225,Y/2-1.75,Z-.06))): box('dc',sz,lo,ce2)
        glow((X-1.0,.03,.02),(X/2,Y-.58,Z-.02),14); glow((.03,Y+2,.02),(.58,Y/2-1.2,Z-.02),14); glow((.03,Y+2,.02),(X-.48,Y/2-1.2,Z-.02),14)
        for x,y in ((1.3,3.0),(2.45,3.0),(3.6,3.0)): cyl('dl',.035,.01,(x,y,Z-.004),emit('dl',(1,.85,.66),14))
        # floating console + TV
        st=pic(['tex3/slab_2.png'],2.6,.5,'z',.1)[0]; box('co',(2.5,.40,.24),(2.45,Y-.24,.42),wn,.004); box('ct',(2.54,.43,.02),(2.45,Y-.25,.552),st,.002); glow((2.4,.02,.012),(2.45,Y-.10,.295),10)
        box('tv',(1.56,.03,.88),(2.45,Y-.075,1.32),flat('tvb',(.012,.012,.013),.25),.004); box('ts',(1.53,.004,.85),(2.45,Y-.092,1.32),flat('tvs',(.008,.009,.011),.05))
        cyl('v',.07,.24,(1.42,Y-.25,.68),flat('vs',(.62,.56,.48),.6),v=64); random.seed(9)
        for i in range(9): a=random.uniform(-.5,.5); L=random.uniform(.35,.6); curve([(1.42,Y-.25,.78),(1.42+a*.12,Y-.25,.78+L*.6),(1.42+a*.42,Y-.27+random.uniform(-.1,.06),.78+L)],.0022,flat('tw',(.36,.25,.14),.8)); 
        for i,c in enumerate(((.55,.46,.36),(.28,.24,.20),(.66,.62,.56))): box('bk',(.26-.02*i,.19,.028),(3.38,Y-.26,.576+i*.029),flat(f'b{i}',c,.6),.002)
        # sofa, low and long
        fa=cloth('boucle',(.62,.57,.49),140,.8); y0,y1=.35,2.95; L=y1-y0
        box('sb',(.98,L,.20),(.60,(y0+y1)/2,.20),fa,.06,seg=6)
        for k in range(3): cushion((.80,L/3-.02,.20),(.70,y0+L*(k+.5)/3,.38),fa); cushion((.24,L/3-.03,.46),(.26,y0+L*(k+.5)/3,.62),fa,(0,-.14,0))
        for y in (y0-.02,y1+.02): box('ar',(.98,.20,.50),(.60,y,.33),fa,.08,seg=7)
        cg=cloth('cg',(.33,.17,.085)); co=cloth('co',(.20,.19,.165)); cushion((.16,.46,.46),(.50,.72,.66),cg,(0,-.30,.1)); cushion((.15,.42,.42),(.52,2.55,.64),co,(0,-.32,-.12)); cushion((.14,.38,.38),(.62,2.22,.62),cg,(0,-.36,-.2))
        # rug, table, chair
        rg=cloth('rg',(.55,.49,.41),90,1.0); box('rug',(1.75,2.2,.016),(1.80,1.85,.008),rg,.006)
        cyl('tt',.44,.045,(1.95,1.80,.36),pic(['tex3/slab_0.png'],1.0,2.0,'z',.08)[0],v=128); cyl('tb',.17,.33,(1.95,1.80,.18),wn,v=64); cyl('t2',.27,.035,(2.42,2.22,.27),wn,v=96); cyl('t2b',.03,.25,(2.42,2.22,.13),bl,v=32)
        cyl('bw',.12,.05,(1.92,1.86,.41),flat('bw',(.10,.095,.09),.5),v=96); box('bk',(.28,.20,.03),(2.08,1.60,.398),flat('bkk',(.60,.50,.38),.6),.002,rot=(0,0,.3))
        # curtains and plant
        sh=sheer(); curtain(X-.13,WY0-.35,WY0+.35,.01,Z-.12,sh); curtain(X-.13,WY1-.30,Y-.08,.01,Z-.12,sh)
        plant(4.15,Y-.55,0,2.0,11)
        sun((math.radians(56),0,math.radians(112)),7.5,.8,(1,.85,.68)); world(top=(.40,.55,.8),hor=(.93,.90,.86),strength=1.35)
        area((X/2,-1.9,2.3),(math.radians(-66),0,0),(3,1),55,(1,.93,.84)); area((X+.2,(WY0+WY1)/2,WH/2),(0,math.radians(90),0),(WH,WY1-WY0),1,portal=True)
    cam((2.45,-1.95,1.42),(2.42,4.6,1.08),23)
def bathroom(w,h,s,old):
    start(w,h,s,1.45 if old else .95)
    X,Y,Z=2.7,2.6,2.6; wy0,wy1,wz0,wz1=1.0,1.95,1.25,2.15
    g=flat('grout',(.10,.075,.055) if old else (.56,.52,.46),.95); paint=flat('pt',(.62,.52,.38) if old else (.80,.77,.72),.9)
    for sz,lo in (((X+.6,Y+3.4,.1),(X/2,Y/2-1.4,-.062)),((X+.4,.1,Z),(X/2,Y+.062,Z/2)),((.1,Y+3,Z),(-.062,Y/2-1.5,Z/2))): box('b',sz,lo,g)
    k_=0
    for sz,lo in (((.16,wy0+3,Z),(X+.08,(wy0-3)/2,Z/2)),((.16,Y-wy1+.2,Z),(X+.08,(Y+wy1+.2)/2,Z/2)),((.16,wy1-wy0,wz0),(X+.08,(wy0+wy1)/2,wz0/2)),((.16,wy1-wy0,Z-wz1),(X+.08,(wy0+wy1)/2,(Z+wz1)/2))): box('r',sz,lo,(paint if not old else flat('rv',(.60,.52,.40),.8)) if old else pic(T('trav',(k_%6,)),.8,1.6,'x',.34,ext='MIRROR')[0]); k_+=1
    box('c',(X+.4,Y+3,.1),(X/2,Y/2-1.5,Z+.05),flat('ce',(.68,.63,.55) if old else (.86,.85,.82),.9))
    fr=flat('alu',(.42,.40,.36),.5,.7) if old else flat('blk',(.02,.02,.022),.35,.3)
    for yy in (wy0+.02,wy1-.02,(wy0+wy1)/2): box('m',(.05,.035,wz1-wz0),(X+.05,yy,(wz0+wz1)/2),fr)
    for zz in (wz0+.02,wz1-.02): box('m',(.05,wy1-wy0,.035),(X+.05,(wy0+wy1)/2,zz),fr)
    if old:
        tw,th=.25,.375; an=pic(T('anti',range(6)),.3,.3,'z',.45); random.seed(5)
        for i in range(10):
            for j in range(19): box('f',(.293,.293,.01),(i*.3+.15,Y-j*.3-.15,-.005+random.uniform(-.001,.001)),random.choice(an),.001)
        # rows: 2 brown, border, cream, floral row, cream, border / paint above 2.05
        def course(axis,L,p,n):
            br=pic(T('brown',range(6)),tw,th,axis,.10); cr=pic(T('cream',range(6)),tw,th,axis,.10); fl=pic(T('flor',range(3)),tw,th,axis,.10); st=pic(['tex3/strip.png'],tw,.08,axis,.12); z=0; seq=[(th,br),(th,br),(.08,st),(th,cr),(th,'mix'),(th,cr),(.08,st)]; random.seed(7)
            for ri,(hh,m) in enumerate(seq):
                for i in range(int(L/tw)+1):
                    a,b=i*tw,min((i+1)*tw,L)
                    if b-a<.02: continue
                    mm=random.choice(m) if m!='mix' else (random.choice(fl) if i%3==1 else random.choice(cr)); c=(a+b)/2; j=random.uniform(-.0009,.0009)
                    if axis=='y':
                        if ri==1 and i in (7,) : continue      # one fell off
                        box('w',(b-a-.005,.008,hh-.005),(p[0]+c,p[1]-.004+j,z+hh/2),mm,.0012)
                    else:
                        yy=p[1]-c
                        if n<0 and yy+tw/2>wy0 and yy-tw/2<wy1 and z+hh>wz0+.02 and z<wz1: continue
                        box('w',(.008,b-a-.005,hh-.005),(p[0]+n*.004,yy+j,z+hh/2),mm,.0012)
                z+=hh
            return z
        H=course('y',X,(0,Y),0); course('x',Y+2.8,(0,Y),1); course('x',Y+2.8,(X,Y),-1)
        pn=pic(['tex3/paint.png'],X,1.2,'y',.9)[0]; box('u',(X,.03,Z-H),(X/2,Y+.004,(Z+H)/2),pn); box('u',(.03,Y+3,Z-H),(-.004,Y/2-1.5,(Z+H)/2),paint); box('u',(.02,Y+3,Z-wz1),(X+.0,Y/2-1.5,(Z+wz1)/2),paint)
        wc=flat('wc',(.62,.55,.42),.12); ch=flat('och',(.46,.43,.38),.32,1)
        box('bs',(.50,.40,.14),(.72,Y-.21,.80),wc,.045,seg=6); box('bi',(.38,.26,.02),(.72,Y-.23,.872),flat('bi',(.42,.36,.27),.2),.008); box('ped',(.17,.17,.74),(.72,Y-.13,.37),wc,.04,seg=5)
        curve([(.72,Y-.06,.87),(.72,Y-.06,.98),(.72,Y-.14,1.0),(.72,Y-.19,.95)],.012,ch); box('mr',(.40,.012,.52),(.72,Y-.022,1.50),flat('omi',(.50,.51,.48),.10,1)); box('mrf',(.45,.012,.57),(.72,Y-.014,1.50),flat('mf',(.55,.50,.42),.4))
        box('sh',(.45,.12,.012),(.72,Y-.07,1.16),flat('shg',(.5,.48,.42),.3)); cyl('cu',.03,.09,(.60,Y-.07,1.21),flat('cu',(.12,.25,.42),.4)); cyl('cu',.02,.12,(.84,Y-.07,1.225),flat('cu2',(.6,.55,.5),.4))
        curve([(2.1,Y-.02,.98),(2.1,Y-.02,1.95),(2.1,Y-.1,2.05),(2.1,Y-.22,2.0)],.011,ch); cyl('oh',.05,.04,(2.1,Y-.25,1.97),ch,(.5,0,0))
        for xx in (1.98,2.22): cyl('tp',.022,.07,(xx,Y-.05,.95),ch,(math.pi/2,0,0)); box('tl',(.06,.012,.014),(xx,Y-.09,.96),ch,.003)
        curve([(2.1,Y-.02,.72),(2.1,Y-.12,.72),(2.1,Y-.14,.67)],.013,ch)
        # geyser and pipes
        gw=flat('gw',(.66,.62,.54),.3); cyl('ge',.17,.42,(1.50,Y-.20,2.20),gw,v=96); cyl('ge2',.172,.03,(1.50,Y-.20,1.99),flat('ge2',(.30,.28,.25),.4),v=96)
        for xx in (1.44,1.56): curve([(xx,Y-.2,2.0),(xx,Y-.16,1.9),(xx,Y-.03,1.82)],.008,ch)
        bk=flat('bucket',(.06,.17,.36),.35); cyl('bk',.15,.30,(2.1,Y-.42,.15),bk,v=64); cyl('bkr',.16,.02,(2.1,Y-.42,.295),bk,v=64); cyl('mg',.06,.11,(1.80,Y-.35,.055),flat('mg',(.50,.10,.08),.35),v=48); cyl('dr',.06,.004,(1.65,Y-.55,.002),ch,v=48)
        box('st',(.30,.26,.22),(2.42,Y-1.05,.11),flat('stl',(.42,.10,.08),.4),.02,seg=4)
        cyl('tu',.014,.55,(.72,Y-.06,2.12),emit('tu',(.95,.98,1),5),(0,math.pi/2,0)); box('tb',(.62,.03,.05),(.72,Y-.025,2.12),gw)
        sun((math.radians(43),0,math.radians(66)),2.0,3,(1,.90,.76)); world(top=(.6,.65,.7),hor=(.8,.8,.76),strength=1.1)
        area((X/2,-1.6,2.3),(math.radians(-62),0,0),(1.4,.6),48,(1,.92,.78))
    else:
        tr=pic(T('trav',range(6)),.8,1.6,'z',.38); trx=pic(T('trav',range(6)),.8,1.6,'x',.34)
        tiles_h(tr,0,-3,X,Y,0,.8,1.6,.0018,seed=3); 
        for j in range(8): 
            for k in range(2): zz=(0,1.6)[k]; hh=(1.6,Z-1.6)[k]; box('w',(.01,.798,hh-.002),(.005,Y-j*.8-.4,zz+hh/2),trx[(j*2+k)%6],.0006)
        for x,fi,ww in ((.0,False,1.2),(1.2,True,1.2)): box('slab',(1.1985,.012,Z),(x+.6,Y-.006,Z/2),pic(['tex3/slab_2.png'],1.2,2.8,'y',.06,flip=fi)[0],.0006)
        box('slab',(.299,.012,Z),(2.55,Y-.006,Z/2),pic(['tex3/slab_2.png'],1.2,2.8,'y',.06,ox=-.375)[0],.0006)
        br=flat('br',(.60,.42,.20),.24,1); wn=wood('wn',(.13,.072,.038),(.25,.15,.085),.42,'Z'); white=flat('cer',(.84,.83,.80),.06)
        # fluted vanity with a stone top
        box('van',(1.24,.46,.34),(.74,Y-.25,.60),wn,.004); flutes(.12,1.36,Y-.485,.43,.77,wn,.028); box('top',(1.30,.53,.035),(.74,Y-.265,.79),pic(['tex3/slab_0.png'],1.4,1.4,'z',.10)[0],.003); glow((1.2,.02,.012),(.74,Y-.10,.42),9)
        cyl('bas',.205,.13,(.74,Y-.27,.873),white,v=96); cyl('basin',.188,.02,(.74,Y-.27,.932),flat('inn',(.60,.59,.56),.06),v=96)
        curve([(.74,Y-.012,1.12),(.74,Y-.12,1.12),(.74,Y-.19,1.115),(.74,Y-.195,1.08)],.0125,br); cyl('kn',.02,.035,(.88,Y-.025,1.12),br,(math.pi/2,0,0))
        # pill mirror with a light behind it
        def pill(ww,hh,d,y,mat):
            r=ww/2; q=(hh-ww)/2; bm=bmesh.new(); vs=[]
            for sg,a0 in ((1,0),(-1,math.pi)): vs+=[bm.verts.new((.74+r*math.cos(a0+i*math.pi/48),y-d/2,1.64+sg*q+r*math.sin(a0+i*math.pi/48))) for i in range(49)]
            f=bm.faces.new(vs); e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,d,0),verts=[v for v in e['geom'] if isinstance(v,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
            me=bpy.data.meshes.new('pill'); bm.to_mesh(me); bm.free(); me.materials.append(mat); o=bpy.data.objects.new('pill',me); bpy.context.collection.objects.link(o)
        pill(.60,1.02,.012,Y-.022,emit('halo',(1,.78,.52),11)); pill(.62,1.04,.02,Y-.045,br); pill(.605,1.025,.004,Y-.058,flat('mir',(.90,.90,.89),.012,1))
        # shower
        gl=glass(); box('gl',(.008,1.05,2.1),(1.62,Y-.53,1.06),gl); box('glr',(.014,1.05,.014),(1.62,Y-.53,2.115),br); box('glr',(.014,.014,2.1),(1.62,Y-1.055,1.06),br)
        curve([(2.16,Y-.01,2.2),(2.16,Y-.2,2.2),(2.16,Y-.36,2.2)],.012,br); cyl('head',.14,.012,(2.16,Y-.38,2.165),br,v=96); box('mx',(.16,.012,.09),(2.16,Y-.018,1.12),br,.002); 
        for xx in (2.12,2.20): cyl('k',.018,.03,(xx,Y-.035,1.12),br,(math.pi/2,0,0))
        box('nic',(.62,.02,.30),(2.16,Y-.004,1.50),flat('ni',(.30,.20,.12),.4)); glow((.60,.012,.01),(2.16,Y-.018,1.642),10); box('nib',(.62,.05,.012),(2.16,Y-.03,1.35),br,.001)
        for i,(xx,c) in enumerate(((1.98,(.12,.055,.02)),(2.07,(.60,.55,.47)),(2.32,(.10,.095,.09)))): cyl('bo',.026,.15,(xx,Y-.035,1.432),flat(f'bo{i}',c,.25),v=48)
        box('drain',(.9,.06,.004),(2.16,Y-.10,.0025),br,.001)
        tw=cloth('towel',(.70,.62,.50),160,.6); box('bar',(.014,.62,.014),(.085,.95,1.14),br); box('tw',(.035,.44,.66),(.085,.93,.83),tw,.014,seg=4); cushion((.34,.22,.07),(1.16,Y-.27,.845),tw) 
        plant(.30,Y-.27,.81,.5,5)
        ce2=flat('ce2',(.84,.82,.78),.9); box('dc',(.35,Y+3,.10),(.175+.03,Y/2-1.5,Z-.05),ce2); glow((.02,Y+2.6,.02),(.02,Y/2-1.3,Z-.09),9)
        for x,y in ((.74,1.7),(1.6,1.2),(2.16,1.9)): cyl('dl',.035,.01,(x,y,Z-.004),emit('dl',(1,.85,.66),14))
        sun((math.radians(43),0,math.radians(66)),8,.8,(1,.86,.70)); world(top=(.4,.55,.8),hor=(.92,.9,.87),strength=1.6)
        area((X/2,-1.6,2.3),(math.radians(-62),0,0),(2,.8),40,(1,.94,.86))
    cam((1.62,-1.75,1.42),(1.27,2.5,1.14),25)
if __name__=='__main__':
    room,age,w,h,s,out=A[1:7]; {'hall':hall,'bath':bathroom}[room](int(w),int(h),int(s),age=='old'); render(os.path.abspath(out+'.png'))
