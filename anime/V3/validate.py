import bpy as b,bmesh
import numpy as np
def tree(o,dg):
 ob=o.evaluated_get(dg);me=ob.data
 x=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',x.ravel())
 f=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('vertices',f.ravel())
 m=np.array(ob.matrix_world);V=x@m[:3,:3].T+m[:3,3]
 return BVHTree.FromPolygons(V.tolist(),f.tolist(),all_triangles=True)
from mathutils.bvhtree import BVHTree
from collections import defaultdict
s=b.context.scene
groups=defaultdict(list)
for o in s.objects:
 if o.type!='MESH' or not o.parent:continue
 j=o.get('index',-1);who=o.parent.name[0]
 if who not in 'MS':continue
 if o.name.startswith('Hand.'):group='hand'
 elif o.name.startswith('Tailored'):group='arm'
 elif o.name.startswith('Leg'):group='leg'
 elif o.name.startswith(('32 knife','Pressed pleats')):group='skirt'
 elif o.name.startswith(('Blazer','Gusset')):group='coat'
 elif j==1:group='face'
 elif who=='S' and o.name.startswith(('Cascade','Turned lock','Side veil')):group='hair'
 else:continue
 groups[who+group].append(o)
print({k:len(v) for k,v in groups.items()},flush=True)
def run(i):
 s.frame_set(i);dg=b.context.evaluated_depsgraph_get()
 tests=[('Mskirt','Mleg'),('Sskirt','Sleg'),('Mhand','Mcoat'),('Shand','Scoat')]
 if i<500 or 576<=i<=762:
  tests+= [(x,y) for x in ('Marm','Mhand','Mcoat','Mface') for y in ('Shand','Sarm','Sface','Scoat','Shair')]+[('Mskirt','Sskirt'),('Mleg','Sleg')]
 cache={}
 def get(n):
  if n not in cache:cache[n]=[tree(o,dg) for o in groups[n]]
  return cache[n]
 hits={}
 for x,y in tests:
  n=sum(len(a.overlap(c)) for a in get(x) for c in get(y))
  if n:hits[x+'-'+y]=n
 print(i,hits,flush=True)

for i in [*range(83,436,5),*range(590,755,3)]:run(i)
keep=[ob for n in ['Mskirt','Mleg','Sskirt','Sleg'] for ob in groups[n]]
b.data.batch_remove([o for o in s.objects if o not in keep and o.type!='ARMATURE'])
for ob in keep:
 for m in ob.modifiers:
  if m.type=='SUBSURF':m.levels=1
for i in range(1,961):
 s.frame_set(i);dg=b.context.evaluated_depsgraph_get()
 for who in 'MS':
  skirt=tree(groups[who+'skirt'][0],dg)
  for o in groups[who+'leg']:
   hit=skirt.overlap(tree(o,dg))
   if hit:print(i,who,o.name,len(hit),flush=True)
 if i%100==0 or i==960:print('checked',i,flush=True)
