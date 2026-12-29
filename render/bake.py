import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
def bake(matf,name,w,h,n,px,spp=6):
    for i in range(n):
        s=reset(int(w*px),int(h*px),spp); s.cycles.use_denoising=False; s.cycles.use_adaptive_sampling=False
        s.view_settings.view_transform='Standard'; s.view_settings.look='None'
        import lib; lib._mesh.clear()
        m=matf(); t=m.node_tree
        b=[x for x in t.nodes if x.type=='BSDF_PRINCIPLED'][0]; e=t.nodes.new('ShaderNodeEmission')
        t.links.new(b.inputs['Base Color'].links[0].from_socket,e.inputs[0]); o=[x for x in t.nodes if x.type=='OUTPUT_MATERIAL'][0]; t.links.new(e.outputs[0],o.inputs[0])
        # random via dummy objects: shift object + coords
        import bmesh
        bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=.5); 
        off=(i*7.31,i*3.77,i*1.9)
        for v in bm.verts: v.co=(v.co.x*w*1.01+off[0],v.co.y*h*1.01+off[1],off[2])
        me=bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); me.materials.append(m); ob=bpy.data.objects.new('p',me); bpy.context.collection.objects.link(ob)
        c=cam((off[0],off[1],off[2]+5),(off[0],off[1],off[2]),50); c.data.type='ORTHO'; c.data.ortho_scale=max(w,h); c.rotation_euler=(0,0,0)
        render(os.path.abspath(f'tex/{name}_{i}.png'))
which=sys.argv[1]
J={'marble':lambda:bake(lambda:marble(base=(.80,.785,.755),veinc=(.21,.20,.195)),'marble',1.2,.6,10,1000),
'beige':lambda:bake(lambda:marble('b',base=(.60,.50,.385),veinc=(.36,.25,.155),scale=1.3,amount=.8),'beige',1.2,.6,6,1000),
'grey':lambda:bake(lambda:porcelain(),'porc',1.2,.6,6,1000),
'galaxy':lambda:bake(lambda:granite_black(),'galaxy',.8,.8,3,1500),
'steel':lambda:bake(lambda:granite_grey(),'steel',.8,.8,3,1500),
'kota':lambda:bake(lambda:kota(),'kota',.9,.6,6,1200),
'terrazzo':lambda:bake(lambda:terrazzo(),'terrazzo',.8,.8,3,1500),
'oak':lambda:bake(lambda:wood('o',(.27,.165,.09),(.46,.31,.185),.4,'X'),'oak',1.2,.2,4,1000),
'verde':lambda:bake(lambda:marble('v',base=(.035,.075,.055),veinc=(.42,.50,.43),scale=1.5,amount=.8),'verde',1.2,.6,4,1000)}
J[which]()
