import sys,time,os;sys.path.insert(0,os.path.join(os.getcwd(),'scripts'))
import bpy,math
bpy.ops.wm.read_factory_settings(use_empty=True)
import cathedral_reliefs as T
from mathutils import Vector
A=[('transfiguracion',T.transfiguracion,0,0),('pastores',T.pastores,3.2,0),('reyes',T.reyes,5.6,0),('guada',T.guadalupe_,24.5,0),('jose',T.sanjose_,10.8,0),('escudo',T.escudo,13.1,0),('puerta',lambda:T.puerta(3.8,7.1),20.7,0),('placa',T.placa,17.7,0)]+[(f's{k}',(lambda k:lambda:T.santo(k,2.2))(k),3+1.6*k,4.75) for k in range(6)]+[(f'b{k}',(lambda k:lambda:T.busto(k))(k),13+1.2*k,5) for k in range(3)]
only=sys.argv[sys.argv.index('--')+1].split(',');out=sys.argv[-1]
mt=bpy.data.materials.new('m');mt.use_nodes=True;nt=mt.node_tree;p=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED');p.inputs['Roughness'].default_value=.9;c=nt.nodes.new('ShaderNodeVertexColor');c.layer_name='Color';mx=nt.nodes.new('ShaderNodeVectorMath');mx.operation='MULTIPLY';mx.inputs[1].default_value=(.66,.52,.43);nt.links.new(c.outputs[0],mx.inputs[0]);nt.links.new(mx.outputs[0],p.inputs['Base Color'])
xs=[]
for n,f,x,z in A:
    if n not in only: continue
    t=time.time();V,F,C=f();me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.polygons.foreach_set('use_smooth',[True]*len(F));a=me.color_attributes.new('Color','FLOAT_COLOR','POINT');[setattr(d,'color',(q,q,q,1)) for d,q in zip(a.data,C)];me.materials.append(mt);o=bpy.data.objects.new(n,me);o.location=(-x,0,z);bpy.context.scene.collection.objects.link(o);xs+=[(x+min(-v[0] for v in V),z),(x+max(-v[0] for v in V),z+max(v[2] for v in V))];print(n,'tris',len(F),round(time.time()-t,1),'s')
x0,x1=min(p[0] for p in xs),max(p[0] for p in xs);z0,z1=min(p[1] for p in xs),max(p[1] for p in xs)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=True
pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='OPTIX';pr.get_devices();[setattr(d,'use',True) for d in pr.devices];sc.cycles.device='GPU'
W,H=x1-x0+.4,z1-z0+.4;s=1500/max(W,H);sc.render.resolution_x,sc.render.resolution_y=int(W*s),int(H*s)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));c.data.type='ORTHO';c.data.ortho_scale=max(W,H);c.location=(-(x0+x1)/2,30,(z0+z1)/2);c.rotation_euler=(math.pi/2,0,math.pi);sc.collection.objects.link(c);sc.camera=c
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=2.6;sc.view_settings.view_transform='Standard';l.rotation_euler=Vector((.7,.75,.8)).to_track_quat('Z','Y').to_euler();sc.collection.objects.link(l)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;next(q for q in w.node_tree.nodes if q.type=='BACKGROUND').inputs[0].default_value=(.16,.2,.26,1)
sc.render.image_settings.file_format='JPEG';sc.render.filepath=os.path.abspath(out);bpy.ops.render.render(write_still=True)
