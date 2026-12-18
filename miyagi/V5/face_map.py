import bpy as b,os
from mathutils import Vector
s=b.context.scene
for o in s.objects:
 if o.type!='CAMERA':o.hide_render=not o.users_collection[0].name.startswith('01')
q=s.camera
q.location=Vector((0,-2,(997-137)*.0001986))
q.data.ortho_scale=110*.0001986
s.render.resolution_x=s.render.resolution_y=1650
s.view_settings.exposure=0;s.cycles.samples=6;s.cycles.max_bounces=0;s.world.node_tree.nodes["Background"].inputs[0].default_value=(1,1,1,1)
s.render.filepath=os.path.abspath('Face_Inlay.png')
b.ops.render.render(write_still=True)


