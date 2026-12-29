import bpy, math, random, os
from mathutils import Vector, Euler
def reset(w,h,samples=48,engine_look='AgX - Medium High Contrast',exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'; c=s.cycles
    c.device='CPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=0.03
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=7; c.diffuse_bounces=4; c.glossy_bounces=4; c.transmission_bounces=4; c.caustics_reflective=False; c.caustics_refractive=False
    c.sample_clamp_indirect=6
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100
    s.render.use_persistent_data=True
    s.view_settings.view_transform='AgX'
    try: s.view_settings.look=engine_look
    except Exception as e: print(e)
    s.view_settings.exposure=exposure
    s.render.image_settings.file_format='PNG'
    return s
class N:
    """tiny node helper"""
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True
        s.t=s.m.node_tree; s.t.nodes.clear()
        s.out=s.t.nodes.new('ShaderNodeOutputMaterial'); s.b=s.t.nodes.new('ShaderNodeBsdfPrincipled')
        s.t.links.new(s.b.outputs[0],s.out.inputs[0])
    def n(s,typ,_in=None,**p):
        x=s.t.nodes.new('ShaderNode'+typ)
        for k,v in p.items(): setattr(x,k,v)
        for k,v in (_in or {}).items(): s.set(x,k,v)
        return x
    def set(s,x,k,v):
        i=x.inputs[k]
        if hasattr(v,'is_output') or isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
        else: i.default_value=v
    def bs(s,**kw):
        for k,v in kw.items(): s.set(s.b,k.replace('_',' '),v)
    def math(s,op,a,b=0.0,clamp=False):
        x=s.t.nodes.new('ShaderNodeMath'); x.operation=op; x.use_clamp=clamp
        s.set(x,0,a); s.set(x,1,b); return x.outputs[0]
    def vm(s,op,a,b):
        x=s.t.nodes.new('ShaderNodeVectorMath'); x.operation=op
        s.set(x,0,a); s.set(x,1,b); return x.outputs[0]
    def noise(s,v,scale,detail=6,rough=.55,dist=0,out=0):
        x=s.n('TexNoise',{'Vector':v,'Scale':scale,'Detail':detail,'Roughness':rough,'Distortion':dist}); return x.outputs[out]
    def ramp(s,f,stops,interp='LINEAR'):
        x=s.t.nodes.new('ShaderNodeValToRGB'); s.set(x,0,f); r=x.color_ramp; r.interpolation=interp
        while len(r.elements)<len(stops): r.elements.new(.5)
        for e,(p,c) in zip(r.elements,stops):
            e.position=p; e.color=c if len(c)==4 else (*c,1)
        return x.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode
        s.set(x,0,f)
        s.set(x,6,a if not isinstance(a,tuple) else ((*a,1) if len(a)==3 else a)); s.set(x,7,b if not isinstance(b,tuple) else ((*b,1) if len(b)==3 else b)); return x.outputs[2]
    def bump(s,h,strength=.2,dist=.01):
        x=s.n('Bump',{'Height':h,'Strength':strength,'Distance':dist}); s.t.links.new(x.outputs[0],s.b.inputs['Normal'])
    def coord(s,per_object=True,spread=20):
        tc=s.n('TexCoord').outputs['Object']
        if not per_object: 
            return s.n('NewGeometry').outputs['Position']
        r=s.n('ObjectInfo').outputs['Random']
        c=s.n('CombineXYZ',{'X':s.math('MULTIPLY',r,spread),'Y':s.math('MULTIPLY',s.math('FRACT',s.math('MULTIPLY',r,97.13)),spread),'Z':s.math('MULTIPLY',s.math('FRACT',s.math('MULTIPLY',r,31.7)),spread)}).outputs[0]
        return s.vm('ADD',tc,c)
def vein(k,p,scale,width,warp=.35,wscale=1.3,detail=8):
    w=k.n('TexNoise',{'Vector':p,'Scale':wscale,'Detail':detail,'Roughness':.55}).outputs['Color']
    w=k.vm('SUBTRACT',w,(.5,.5,.5)); 
    x=k.t.nodes.new('ShaderNodeVectorMath'); x.operation='SCALE'; k.set(x,0,w); x.inputs['Scale'].default_value=warp
    q=k.vm('ADD',p,x.outputs[0])
    n=k.noise(q,scale,2,.5)
    d=k.math('ABSOLUTE',k.math('SUBTRACT',n,.5))
    return k.math('SUBTRACT',1.0,k.math('DIVIDE',d,width),True)
def marble(name='marble',base=(.82,.815,.80),veinc=(.20,.21,.225),gold=None,rough=.06,per=True,scale=1.0,amount=1.0):
    k=N(name); p=k.coord(per)
    mp=k.n('Mapping',{'Vector':p,'Rotation':(0,0,.62),'Scale':(scale*1.0,scale*2.1,scale)}).outputs[0]
    v1=vein(k,mp,.85,.030,.55,1.1); v2=vein(k,mp,2.1,.016,.5,2.3); v3=vein(k,mp,4.4,.022,.3,3.1)
    m=k.ramp(k.noise(mp,.9,3),[(.42,(0,0,0)),(.62,(1,1,1))])
    m2=k.ramp(k.noise(mp,1.7,3),[(.48,(0,0,0)),(.66,(1,1,1))])
    a=k.math('MULTIPLY',k.math('POWER',v1,1.6),k.math('ADD',k.math('MULTIPLY',m,.75),.12))
    b=k.math('MULTIPLY',k.math('POWER',v2,1.5),k.math('MULTIPLY',m2,.55))
    c=k.math('MULTIPLY',v3,k.math('MULTIPLY',m,.16))
    f=k.math('MULTIPLY',k.math('ADD',k.math('ADD',a,b,True),c,True),amount)
    cloud=k.ramp(k.noise(mp,1.2,6,.6,.6),[(.3,(*[x*.90 for x in base],1)),(.7,(*base,1))])
    col=k.mix(f,cloud,veinc)
    if gold: col=k.mix(k.math('MULTIPLY',k.math('POWER',v2,3),m),col,gold)
    k.bs(Base_Color=col,Roughness=rough); k.set(k.b,'Specular IOR Level',.5); return k.m
def granite_black(name='galaxy',rough=.07,per=False,scale=1.0):
    k=N(name); p=k.coord(per)
    vo=k.n('TexVoronoi',{'Vector':p,'Scale':150*scale}); 
    r=k.n('SeparateColor',{'Color':vo.outputs['Color']}).outputs[0]
    fl=k.math('MULTIPLY',k.math('GREATER_THAN',r,.93),k.math('LESS_THAN',vo.outputs['Distance'],.33))
    vo2=k.n('TexVoronoi',{'Vector':p,'Scale':420*scale}); r2=k.n('SeparateColor',{'Color':vo2.outputs['Color']}).outputs[1]
    base=k.mix(k.math('MULTIPLY',k.math('GREATER_THAN',r2,.72),.6),(.006,.0065,.0075),(.03,.032,.036))
    col=k.mix(fl,base,(.55,.40,.22))
    k.bs(Base_Color=col,Roughness=rough,Metallic=k.math('MULTIPLY',fl,.7)); return k.m
def granite_grey(name='steelgrey',rough=.1,per=False,scale=1.0):
    k=N(name); p=k.coord(per)
    a=k.n('TexVoronoi',{'Vector':p,'Scale':230*scale}); ra=k.n('SeparateColor',{'Color':a.outputs['Color']}).outputs[0]
    n=k.noise(p,38*scale,5,.65)
    f=k.math('ADD',k.math('MULTIPLY',ra,.55),k.math('MULTIPLY',n,.6))
    col=k.ramp(f,[(.30,(.018,.019,.021)),(.52,(.07,.073,.078)),(.72,(.20,.205,.21)),(.92,(.42,.42,.41))])
    k.bs(Base_Color=col,Roughness=rough); return k.m
def porcelain(name='porc',a=(.52,.51,.485),b=(.60,.59,.565),rough=.28,per=True,scale=1.0,bump=.02):
    k=N(name); p=k.coord(per)
    f=k.noise(p,2.2*scale,9,.62,.8); fine=k.noise(p,60*scale,4,.6)
    g=k.math('ADD',k.math('MULTIPLY',f,.8),k.math('MULTIPLY',fine,.2))
    k.bs(Base_Color=k.ramp(g,[(.32,a),(.68,b)]),Roughness=k.math('ADD',rough-.05,k.math('MULTIPLY',fine,.1)))
    if bump: k.bump(fine,bump,.002)
    return k.m
def terrazzo(name='terrazzo',per=True):
    k=N(name); p=k.coord(per); col=(.70,.69,.66)
    out=col
    for sc,th,cs in ((38,.62,[(0,(.12,.13,.14)),(.35,(.42,.40,.36)),(.6,(.30,.36,.33)),(.8,(.85,.84,.80))]),(90,.7,[(0,(.2,.2,.21)),(.5,(.5,.48,.44)),(.8,(.86,.85,.82))])):
        v=k.n('TexVoronoi',{'Vector':p,'Scale':sc}); sep=k.n('SeparateColor',{'Color':v.outputs['Color']})
        e=k.n('TexVoronoi',{'Vector':p,'Scale':sc},feature='DISTANCE_TO_EDGE').outputs[0]
        mask=k.math('MULTIPLY',k.math('GREATER_THAN',sep.outputs[0],th),k.math('GREATER_THAN',e,.09))
        out=k.mix(mask,out,k.ramp(sep.outputs[1],cs,'CONSTANT'))
    k.bs(Base_Color=out,Roughness=.14); return k.m
def kota(name='kota',per=True):
    k=N(name); p=k.coord(per)
    f=k.noise(p,1.6,10,.6,1.4); g=k.noise(p,24,5,.6)
    k.bs(Base_Color=k.ramp(k.math('ADD',k.math('MULTIPLY',f,.8),k.math('MULTIPLY',g,.2)),[(.3,(.135,.165,.145)),(.5,(.20,.235,.205)),(.72,(.29,.31,.27))]),Roughness=.33); k.bump(g,.06,.003); return k.m
def flat(name,c,rough=.6,metal=0,bumpscale=None,bs=.05):
    k=N(name); k.bs(Base_Color=(*c,1),Roughness=rough,Metallic=metal)
    if bumpscale: k.bump(k.noise(k.coord(False),bumpscale,6,.6),bs,.01)
    return k.m
def wood(name='wood',a=(.10,.055,.028),b=(.24,.14,.075),rough=.38,axis='Z'):
    k=N(name); p=k.coord(True,5)
    sc={'Z':(22,22,1.1),'X':(1.1,22,22),'Y':(22,1.1,22)}[axis]
    mp=k.n('Mapping',{'Vector':p,'Scale':sc}).outputs[0]
    f=k.noise(mp,1.0,8,.6,1.1); k.bs(Base_Color=k.ramp(f,[(.3,a),(.7,b)]),Roughness=rough); k.bump(f,.05,.002); return k.m
def emit(name,c,s):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear()
    e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s
    o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); return m
_mesh={}
def box(name,size,loc,mat,bevel=0.0,rot=(0,0,0),seg=2):
    key=(tuple(round(x,5) for x in size),bevel,mat.name if mat else '')
    me=_mesh.get(key)
    if me is None or me.name not in bpy.data.meshes:
        import bmesh
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=size,verts=bm.verts)
        if bevel: bmesh.ops.bevel(bm,geom=bm.edges[:]+bm.verts[:],offset=bevel,segments=seg,affect='EDGES',profile=.6)
        me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        if mat: me.materials.append(mat)
        if bevel:
            mx=max(f.area for f in me.polygons)
            for f in me.polygons: f.use_smooth=f.area<mx*.02
        _mesh[key]=me
    o=bpy.data.objects.new(name,me); o.location=loc; o.rotation_euler=rot; bpy.context.collection.objects.link(o); return o
def cyl(name,r,h,loc,mat,rot=(0,0,0),v=48,bev=0):
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=v,radius1=r,radius2=r,depth=h)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for f in me.polygons: f.use_smooth=len(f.vertices)==4
    o=bpy.data.objects.new(name,me); o.location=loc; o.rotation_euler=rot; bpy.context.collection.objects.link(o); return o
def cam(loc,target,lens=28,shift=(0,0),fstop=None,focus=None):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.lens=lens; c.shift_x,c.shift_y=shift
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus
    bpy.context.collection.objects.link(o); bpy.context.scene.camera=o; return o
def sun(rot,strength,angle=1.0,color=(1,.93,.84)):
    l=bpy.data.lights.new('s','SUN'); l.energy=strength; l.angle=math.radians(angle); l.color=color
    o=bpy.data.objects.new('s',l); o.rotation_euler=rot; bpy.context.collection.objects.link(o); return o
def area(loc,rot,size,power,color=(1,1,1),portal=False):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=size; l.energy=power; l.color=color
    if portal: l.cycles.is_portal=True
    o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=rot; o.visible_camera=False; bpy.context.collection.objects.link(o); return o
def world(top=(.55,.68,.9),hor=(.95,.97,1.0),strength=1.0):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; t=w.node_tree; t.nodes.clear()
    tc=t.nodes.new('ShaderNodeTexCoord'); sp=t.nodes.new('ShaderNodeSeparateXYZ'); r=t.nodes.new('ShaderNodeValToRGB'); b=t.nodes.new('ShaderNodeBackground'); o=t.nodes.new('ShaderNodeOutputWorld')
    t.links.new(tc.outputs['Generated'],sp.inputs[0]); t.links.new(sp.outputs[2],r.inputs[0]); t.links.new(r.outputs[0],b.inputs[0]); t.links.new(b.outputs[0],o.inputs[0])
    r.color_ramp.elements[0].color=(*hor,1); r.color_ramp.elements[1].color=(*top,1); r.color_ramp.elements[1].position=.6; b.inputs[1].default_value=strength
def render(path):
    bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)

_im={}
def imgmat(name,files,size,rough=.06,rot=False,bump=None,spec=.5):
    """one material per image; object-space planar map on XY (or XZ/YZ through axis)"""
    out=[]
    for fi in files:
        m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree
        b=[x for x in t.nodes if x.type=='BSDF_PRINCIPLED'][0]
        tc=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); im=t.nodes.new('ShaderNodeTexImage')
        im.image=bpy.data.images.load(os.path.abspath(fi),check_existing=True); im.projection='BOX'; im.extension='MIRROR'
        mp.inputs['Scale'].default_value=(1/size[0],1/size[1],1/size[1]); mp.inputs['Location'].default_value=(.5,.5,.5)
        t.links.new(tc.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],im.inputs[0]); t.links.new(im.outputs[0],b.inputs['Base Color'])
        b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec
        out.append(m)
    return out
def hills(mat_near,mat_far):
    import bmesh
    from mathutils import noise as mn
    for k,(dist,hh,m,sd) in enumerate(((170,17,mat_far,3.1),(110,8.5,mat_near,9.7))):
        bm=bmesh.new(); prev=None
        for i in range(241):
            a=math.radians(-150+i*1.25)
            x,y=dist*math.sin(a+1.2),dist*math.cos(a+1.2)
            h=hh*(.35+.9*abs(mn.fractal(Vector((i*.035,sd,0)),.9,2.0,5)))+hh*.25*mn.noise(Vector((i*.01,sd,4)))
            v0=bm.verts.new((x,y,-14)); v1=bm.verts.new((x,y,h))
            if prev: bm.faces.new((prev[0],v0,v1,prev[1]))
            prev=(v0,v1)
        me=bpy.data.meshes.new('hill'); bm.to_mesh(me); bm.free(); me.materials.append(m)
        o=bpy.data.objects.new('hill',me); bpy.context.collection.objects.link(o)
        o.visible_shadow=False; o.visible_diffuse=False
