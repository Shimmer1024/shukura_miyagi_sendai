import bpy as b, bmesh,numpy as np
dg=b.context.evaluated_depsgraph_get()
points=[]
for name in ('Hand.L','Hand.R'):
 ob=b.data.objects[name].evaluated_get(dg)
 bm=bmesh.new();bm.from_mesh(ob.data)
 for e in bm.edges:
  if len({f.material_index for f in e.link_faces})==2:
   for i in range(6):points.append(tuple(e.verts[0].co.lerp(e.verts[1].co,i/6)))
 bm.free()
p=np.array(points)/.0001986
p[:,2]+=24
print(len(p),p.min(0),p.max(0))
np.save('nail_edges.npy',p)



