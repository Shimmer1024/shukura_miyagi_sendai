import numpy as np
from scipy import sparse
d=np.load('flat.npz')
v=d['v'];f=d['f']
g=sparse.coo_matrix((np.ones(f.size,np.uint8),(f.ravel(),f[:,[1,2,0]].ravel())),shape=(len(v),len(v)))
c,l=sparse.csgraph.connected_components(g,directed=False)
print(c,np.bincount(l))
valid=l==np.bincount(l).argmax()
assert (~valid).sum()<50
v=v[valid]
f=(np.cumsum(valid)-1)[f[valid[f[:,0]]]]
np.savez('flat.npz',v=v,f=f.astype('I'))

