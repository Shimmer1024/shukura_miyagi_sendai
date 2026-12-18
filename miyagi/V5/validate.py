import bpy as b
mats={m for o in b.context.scene.objects for m in getattr(o.data,'materials',[]) if m}
for m in mats:
 for n in m.node_tree.nodes:
  assert n.type!='EMISSION',m.name
  if n.type=='BSDF_PRINCIPLED': assert n.inputs['Emission Strength'].default_value==0
print('PASS zero emission',len(mats),b.data.filepath)
if 'Print' in b.data.filepath:
 assert all(i.packed_file for i in b.data.images if i.users and i.type=='IMAGE')
 print(len(b.data.objects['Miyagi'].data.polygons))
