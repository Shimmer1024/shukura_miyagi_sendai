import sys,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,'../V2/lib')
import numpy as np,manifold3d as md
d=np.load('simple.npz')
m=md.Manifold(md.Mesh(d['v'],d['f']))
m=m.trim_by_plane((0,0,1),.25).translate((0,0,-.25))
m=m.scale(200/m.bounding_box()[-1]).simplify(.001)
out=m.to_mesh()
print(m.status(),m.bounding_box(),m.num_tri())
np.savez('flat.npz',v=out.vert_properties,f=out.tri_verts)



