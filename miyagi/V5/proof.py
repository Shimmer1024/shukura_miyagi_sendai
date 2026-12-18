import bpy as b,os,numpy as np,sys
from mathutils import Vector as V
from math import *
os.chdir(os.path.dirname(os.path.abspath(__file__)))
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.unit_settings.system='METRIC';S.unit_settings.scale_length=.001;S.unit_settings.length_unit='MILLIMETERS'
if 'verify' in sys.argv:
 b.ops.wm.stl_import(filepath=os.path.abspath('Miyagi_V5_200mm.stl'))
 o=b.context.object
else:
 d=np.load('surface.npz');v=d['v'].astype(np.float32);f=d['f'].astype(np.int32)
 m=b.data.meshes.new('Edition 02')
 m.vertices.add(len(v));m.vertices.foreach_set('co',v.ravel())
 m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel())
 m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32))
 m.update()
 o=b.data.objects.new('Miyagi',m);S.collection.objects.link(o)
o.name='Miyagi'
print('Size',o.dimensions[:],len(o.data.polygons))
o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool))
exec(open('paint.py',encoding='utf-8-sig').read())
S.world=b.data.worlds.new('Studio');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.86,.89,.95,1)
S.render.engine='CYCLES';S.cycles.samples=5;S.cycles.max_bounces=1;S.cycles.use_denoising=True
S.render.resolution_percentage=100;S.render.use_persistent_data=True
S.view_settings.exposure=-.36;S.cycles.max_bounces=2
for name,angle,en in [('Window',(.36,-.83,.57),1.38),('Bounce',(-.8,.4,.6),.86)]:
 l=b.data.lights.new(name,'SUN');l.energy=en;l.angle=.86
 ob=b.data.objects.new(name,l);S.collection.objects.link(ob);ob.rotation_euler=V(angle).to_track_quat('Z','Y').to_euler()
def shot(n,ang,x,y,z,w,h,zoom):
 q=b.data.cameras.new(n);a=b.data.objects.new(n,q);S.collection.objects.link(a);q.type='ORTHO';q.ortho_scale=zoom
 t=V((x,y,z));a.location=t+V((sin(ang)*400,-cos(ang)*400,9));a.rotation_euler=(t-a.location).to_track_quat('-Z','Y').to_euler()
 S.camera=a;S.render.resolution_x=w;S.render.resolution_y=h;S.render.filepath=os.path.abspath(n+'.png')
 b.ops.render.render(write_still=True)
if 'test' in sys.argv:
 for args in [('Face',.32,0,4,180,570,570,45),('Jacket',.3,0,4,137,570,570,65),('Skirt',.1,0,4,95,570,570,52)]:
  shot('Test'+args[0],*args[1:])
 shot('TestFront',0,0,0,100,430,1050,210)
else:
 shot('Cast_face',.38,0,4,180,1050,1050,43)
 shot('Cast_front',.31,0,0,100,940,2100,213)
if 'verify' in sys.argv and 'test' not in sys.argv:
 S.render.filepath='//Cast_front.png'
 for area in b.context.screen.areas:
  if area.type=='VIEW_3D':
   p=area.spaces.active;p.overlay.show_overlays=False;p.shading.color_type='MATERIAL';p.shading.light='FLAT';p.shading.show_cavity=True;p.shading.cavity_type='WORLD';p.region_3d.view_location=(0,0,100);p.region_3d.view_distance=255;p.region_3d.view_rotation=S.camera.rotation_euler.to_quaternion();p.region_3d.view_perspective='ORTHO'
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Miyagi_V5_Print.blend'),compress=True)





