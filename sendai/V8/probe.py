import bpy as b, numpy as np
s=b.context.scene
print(s.frame_start,s.frame_end,s.render.fps,s.camera.name,b.utils.blend_paths(absolute=True)[:8])
for r in s.objects:
 if r.type=='ARMATURE':
  print(r.name,len(r.children),r.animation_data.action.name)
  if r.name.startswith('Sendai'):rig=r
for o in rig.children:
 if 0<o.get('index',0)<=32:
  print(o['index'],o.name,o.parent_type,o.parent_bone,[m.name for m in o.data.materials])
  if o['index']==1:h=o
print(h.matrix_basis,h.parent.name,[(m.name,m.type,m.show_viewport) for m in h.modifiers])
print([g.name for g in h.vertex_groups])
p=np.array([v.co[:] for v in h.data.vertices])*1000
print(p.min(0),p.max(0))
for key in h.data.shape_keys.key_blocks:
 d=np.array([v.co[:] for v in key.data])*1000-p
 print(key.name,key.value,d.min(0),d.max(0))
for f in [1,71,263,460,632,806,1118]:
 s.frame_set(f)
 print(f,h.data.shape_keys.key_blocks[-1].value,rig.pose.bones['head'].matrix_basis.to_euler()[:])
print([o.name for o in s.objects if o.type=='LIGHT'])
print('other',[(o.name,o.type) for o in s.objects if o.name.startswith('Sendai')][:12])
