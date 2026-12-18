import sys,numpy as np
from scipy.spatial import cKDTree
d=np.load('surface.npz')
v=d['v'];f=d['f']
p=np.load('nail_edges.npy')*.19855
p[:,1]+=4
tree=cKDTree(p)
def dist(x):return tree.query(x)[0]
# Refine only those triangles near nail outlines, bisecting adjacent faces for a conforming surface.
near=(abs(v[:,0])>18)&(v[:,2]>82)&(v[:,2]<93)
island=near[f].all(axis=1)
rest=f[~island];tr=f[island]
for threshold in [.57,.32]:
 active=np.unique(tr)
 flags=np.zeros(len(v),bool)
 flags[active]=dist(v[active])<threshold
 edges=np.stack((tr,np.roll(tr,-1,1)),2)
 split=flags[edges].all(2)
 chosen,inv=np.unique(np.sort(edges[split],axis=1),axis=0,return_inverse=True)
 mid=np.full_like(tr,-1);mid[split]=len(v)+inv
 v=np.vstack((v,v[chosen].mean(1)))
 new=[tr[~split.any(1)]]
 m=split.all(1)
 new.append(mid[m])
 for i in range(3):
  new.append(np.column_stack((tr[m,i],mid[m,i],mid[m,i-1])))
  one=split[:,i]&~m
  a,b,c=tr[one,i],tr[one,(i+1)%3],tr[one,i-1];q=mid[one,i]
  new.extend([np.column_stack((a,q,c)),np.column_stack((q,b,c))])
 tr=np.vstack(new)
active,t=np.unique(tr,return_inverse=True);t=t.reshape(-1,3)
pts=v[active]
normal=np.zeros_like(pts)
n=np.cross(pts[t[:,1]]-pts[t[:,0]],pts[t[:,2]]-pts[t[:,0]])
for i in range(3):np.add.at(normal,t[:,i],n)
normal/=np.maximum(1e-12,np.linalg.norm(normal,axis=1,keepdims=True))
# Preserve the edge location along the tangent plane of each fingertip.
distance,hit=tree.query(pts)
delta=pts-p[hit]
along=(delta*normal).sum(1)
width=np.linalg.norm(delta-normal*along[:,None],axis=1)
weight=np.exp(-(width/.086)**2-(along/.21)**4)
v[active]-=normal*(.084*weight[:,None])
print(len(tr),weight.max(),(weight>.35).sum())
np.savez('engraved.npz',v=v,f=np.vstack((rest,tr)))



