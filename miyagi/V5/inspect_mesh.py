import os,sys,json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,'../V2/lib')
import numpy as np,pymeshlab as pm
ms=pm.MeshSet()
if 'stl' in sys.argv:ms.load_new_mesh('Miyagi_V5_200mm.stl')
else:
 d=np.load('flat.npz')
 ms.add_mesh(pm.Mesh(d['v'].astype(float),d['f'].astype(np.int32)))
m=ms.current_mesh()
def report():
 info=ms.get_topological_measures()
 info['size_mm']=(m.bounding_box().dim_x(),m.bounding_box().dim_y(),m.bounding_box().dim_z())
 info['volume_mm3']=ms.get_geometric_measures().get('mesh_volume',0)
 ms.compute_selection_by_self_intersections_per_face()
 info['self_intersecting_faces']=m.selected_face_number()
 print(info,flush=True)
 if m.selected_face_number():
  pts=m.vertex_matrix()[m.face_matrix()[m.face_selection_array()]].mean(1)
  print(pts[:8])
 return info
info=report()
if 'stl' in sys.argv:
 json.dump(info,open('stl_qa.json','w'),indent=2)
elif 'export' in sys.argv:
 assert info['is_mesh_two_manifold'] and not info['boundary_edges'] and info['connected_components_number']==1 and not info['self_intersecting_faces']
 ms.save_current_mesh('Miyagi_V5_200mm.stl',binary=True)





