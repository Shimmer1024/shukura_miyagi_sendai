import os,sys,time
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,'../V2/lib')
import numpy as np, manifold3d as md
data=np.load('engraved.npz')
v=data['v'].astype('f');f=data['f'].astype('I')
print('Input triangles',len(f),flush=True)
m=md.Manifold(md.Mesh(v,f))
print(m.status(),m.genus(),flush=True)
if m.status()!=md.Error.NoError:sys.exit(1)
m=m.simplify(float(sys.argv[1]))
new=m.to_mesh()
print(m.status(),m.genus(),m.volume(),m.num_tri(),flush=True)
np.savez('simple.npz',v=new.vert_properties,f=new.tri_verts)





