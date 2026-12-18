import bpy as b,sys
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
s=b.context.scene
rig=next((o for o in s.objects if o.type=='ARMATURE' and o.name.startswith('Sendai')),None)
h=b.data.objects['Sendai • smile']
for m in list(h.modifiers):
 if m.type=='SUBSURF' and 'V8.blend' not in b.data.filepath:h.modifiers.remove(m)
s.render.engine='CYCLES'
s.cycles.device='CPU';s.cycles.samples=5;s.cycles.use_denoising=True
s.render.resolution_percentage=100
s.render.resolution_x=s.render.resolution_y=480
s.render.image_settings.file_format='PNG';s.render.use_persistent_data=True
s.render.use_compositing=False;s.render.use_sequencer=False
s.render.use_motion_blur=False
cam=b.data.objects.new('QC',b.data.cameras.new('QC'))
s.collection.objects.link(cam); cam.data.type='ORTHO';cam.data.clip_start=.0001;cam.data.ortho_scale=.032
s.timeline_markers.clear()
for a in sys.argv[sys.argv.index('--')+1:]:
 name,f,x,y,z=a.split(',')
 s.frame_set(int(f) if rig else 1)
 if not rig:
  for key in b.data.objects['Eyelids'].data.shape_keys.key_blocks[1:]:key.value=float(f)
  b.context.view_layer.update()
 target=Vector((0,-.008,.1715))
 offset=Vector(tuple(map(float,(x,y,z)))).normalized()*.065
 if rig:
  mat=rig.matrix_world@rig.pose.bones['head'].matrix@rig.data.bones['head'].matrix_local.inverted()
  target=mat@target;offset=mat.to_3x3()@offset
 cam.location=target+offset;cam.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler();s.camera=cam
 s.render.filepath=str(root/(name+'.png'))
 b.ops.render.render(write_still=True)
