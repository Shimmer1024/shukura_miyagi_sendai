import bpy,bmesh,json
report={}
for name in ['Hand.L','Hand.R']:
 ob=bpy.data.objects[name]
 bm=bmesh.new();bm.from_mesh(ob.data)
 nails={f for f in bm.faces if f.material_index==1}
 areas=[]
 while nails:
  q=[nails.pop()];group=[]
  while q:
   f=q.pop();group.append(f)
   for e in f.edges:
    for g in e.link_faces:
     if g in nails:nails.remove(g);q.append(g)
  areas.append(len(group))
 entry={'nail_islands':len(areas),'faces_per_nail':areas,'nonmanifold':sum(not e.is_manifold for e in bm.edges),'control_faces':len(bm.faces)}
 print(name,entry)
 assert len(areas)==5 and entry['nonmanifold']==0
 report[name]=entry
 bm.free()
assert not [o for o in bpy.data.objects if o.name.startswith(('Extensor','Knuckle','Nail','Thumbnail'))]
with open('hand_qa.json','w') as f:json.dump(report,f,indent=2)



