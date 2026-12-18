import sys,os,pickle,time
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,'../V2/lib')
import numpy as np
from scipy import ndimage as nd,sparse
from skimage.measure import marching_cubes
sys.modules['numpy._core.numeric']=np.core.numeric
clock=time.time()
def status(*a):print(round(time.time()-clock,1),*a,flush=True)
step=float(sys.argv[1])
origin=np.array([3.123,-149.657,-146.122])
M=np.zeros(np.ceil([1026/step,300/step,268/step]).astype(int),np.uint8)
parts=pickle.load(open('parts.bin','rb'))
def raster(n,P,T):
 # Vertical scan conversion in each closed part. Half-open intervals at shared edges.
 p=(P-origin)/step+offset3
 mn=np.maximum(0,np.floor(p.min(0)).astype(int)-1)
 mx=np.minimum(M.shape,np.ceil(p.max(0)).astype(int)+2)
 p-=mn
 A,B,C=p[T].transpose(1,0,2)
 mi=np.ceil(np.minimum(np.minimum(A,B),C)[:,:2]).astype(int)
 delta=np.ceil(np.maximum(np.maximum(A,B),C)[:,:2]).astype(int)-mi
 counts=delta[:,0]*delta[:,1]
 total=counts.sum()
 if not total:return
 rid=np.repeat(np.arange(len(T)),counts)
 ix=np.arange(total)-(np.cumsum(counts)-counts)[rid]
 y=mi[rid,0]+ix//delta[rid,1];x=mi[rid,1]+ix%delta[rid,1]
 a=A[rid];b=(B-A)[rid];c=(C-A)[rid]
 s=y-a[:,0];t=x-a[:,1];det=b[:,0]*c[:,1]-b[:,1]*c[:,0]
 with np.errstate(all='ignore'):
  u=(s*c[:,1]-t*c[:,0])/det;v=(t*b[:,0]-s*b[:,1])/det
  keep=(u>=0)&(v>=0)&(u+v<=1)&(det!=0)
 d=a[keep,2]+u[keep]*b[keep,2]+v[keep]*c[keep,2]
 y=y[keep];x=x[keep]
 if not len(d):return
 q=np.zeros(mx-mn,np.uint8)
 np.bitwise_xor.at(q,(y,x,np.ceil(d).astype(int)),255)
 np.bitwise_xor.accumulate(q,axis=2,out=q)
 errors=q[:,:,-1]>0
 if errors.sum()>4:status('open rays',ascii(n),errors.sum())
 q[errors]=0
 # subvoxel coverage along the viewing axis
 z=np.floor(d).astype(int)
 fractional=((d-z)*255).astype(np.uint8)
 q[y,x,z]=np.where(q[y,x,z]>0,fractional,255-fractional)
 q[errors]=0
 view=M[tuple(slice(l,h) for l,h in zip(mn,mx))]
 if n.startswith('Subtract'):np.minimum(view,255-q,out=view)
 else:np.maximum(view,q,out=view)
acc=np.zeros_like(M,dtype=np.uint16)
for x,y in [(-.25,-.25),(.25,.25),(-.25,.25),(.25,-.25)]:
 M.fill(0)
 offset3=np.array([x,y,.5])
 for n,p,t in parts:raster(n,p,t)
 acc+=M
 status('coverage',x,y)
np.floor_divide(acc,4,out=M,casting='unsafe')
del acc
del parts
status('scan complete',M.shape)
# merge short seams and soften edges by a small fraction of a millimeter
V=[];F=[];offset=0
for start in range(0,len(M)-1,72):
 end=min(len(M)-1,start+72)
 low=max(0,start-8)
 tile=M[low:end+9]
 mask=tile.max(0)
 a,b=np.nonzero(mask)
 if not len(a):continue
 i,j=0,0

 arr=nd.gaussian_filter(tile.astype(np.float32),sigma=max(.74,.44/step),truncate=3.5)
 arr=arr[start-low:end-low+1]
 if arr.max()<128:continue
 v,f,_,_=marching_cubes(arr,127.321,allow_degenerate=False)
 v+=[start,i,j]
 V.append(v);F.append(f+offset);offset+=len(v)
del M
v=np.vstack(V);f=np.vstack(F)
del V,F
status('march',v.shape,f.shape)
# Weld slice boundaries
border=np.where((v[:,0]%72)==0)[0]
_,keep,inv=np.unique(v[border],axis=0,return_inverse=True,return_index=True)
ids=np.arange(len(v),dtype=np.int32);ids[border]=border[keep[inv]]
f=ids[f]
def largest(v,f):
 g=sparse.coo_matrix((np.ones(f.size,np.uint8),(f.ravel(),f[:,[1,2,0]].ravel())),shape=(len(v),len(v))).tocsr()
 count,labels=sparse.csgraph.connected_components(g,directed=False)
 sizes=np.bincount(labels);idx=sizes.argmax()
 status('largest surfaces',sorted(sizes,reverse=True)[:12])
 for l in np.argsort(sizes)[-5:-1]:
  if sizes[l]>150:
   part=v[labels==l]*step+origin
   status('remove shell',sizes[l],part.min(0).round(2),part.max(0).round(2))
 valid=labels==idx
 f=f[valid[f[:,0]]]
 return v[valid],(np.cumsum(valid,dtype=np.int32)-1)[f]
v,f=largest(v,f)
# smooth sample noise while retaining sculpt contours
g=sparse.coo_matrix((np.ones(f.size,np.float32),(f.ravel(),f[:,[1,2,0]].ravel())),shape=(len(v),len(v))).tocsr()
g.data/=np.repeat(np.asarray(g.sum(1)).ravel(),np.diff(g.indptr))
for rate in [.38,.36,.30]:v+=rate*(g@v-v)
del g
v=v.astype(float)*step+origin
v=v[:,[1,2,0]];base=v[:,2].max();v[:,2]=base-v[:,2];np.save("scale.npy",[base,200/v[:,2].max()])
v*=200/v[:,2].max()
v[v[:,2]<.05,2]=0
v[:,1]+=4
if np.einsum('ij,ij->',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]]))<0:f=f[:,::-1].copy()
status('final raw faces',len(f))
np.savez('surface.npz',v=v,f=f)









