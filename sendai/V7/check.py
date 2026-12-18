import bpy as b,bmesh,json
from mathutils.bvhtree import BVHTree
from pathlib import Path
root=Path(__file__).resolve().parent
S=b.context.scene
bm=bmesh.new()
bm.from_object(b.data.objects['Sendai • smile'],b.context.evaluated_depsgraph_get())
tree=BVHTree.FromBMesh(bm)
report=dict(nonmanifold=sum(not e.is_manifold for e in bm.edges),overlap=len(tree.overlap(tree)),faces=len(bm.faces),external=list(b.utils.blend_paths(absolute=True)))
(root/'face_qa.json').write_text(json.dumps(report,indent=2))
bm.free()
S.render.use_persistent_data=True
for n in ['Oblique','Profile','Straight','Face','Joy','Low','Neck','Front','Sendai','Mandible','ClearOblique','ClearProfile','ClearFace','ClearStraight']:
 if n=='Mandible':
  for ob in S.objects:
   if ob.type not in ('CAMERA','LIGHT') and ob.name not in ['Sendai • smile','Tongue','Top teeth','Auricle','Auricle.001']:ob.hide_render=True
 S.camera=b.data.objects[n.replace('Clear','')]
 w,h=(700,2048) if n=='Front' else (1200,1200) if n in ('Joy','Sendai') else (800,800)
 S.render.resolution_x=w;S.render.resolution_y=h
 S.cycles.samples=8
 S.render.filepath=str(root/(n+'.png'))
 b.ops.render.render(write_still=True)
