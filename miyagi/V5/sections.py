# Inspect horizontal cuts on the actual binary STL, in millimetres
import os,numpy as np,json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
with open('Miyagi_V5_200mm.stl','rb') as fin:
 fin.seek(80);n=int(np.fromfile(fin,'<u4',1)[0])
 triangles=np.fromfile(fin,dtype=[('normal','<f4',(3,)),('points','<f4',(3,3)),('attr','<u2')],count=n)['points']
v,f=np.unique(triangles.reshape(-1,3),axis=0,return_inverse=True)
f=f.reshape(-1,3)
z=v[:,2].astype(float)
levels=np.arange(4000)*.05+.0250003
bins=np.searchsorted(levels,z)
low=bins[f].min(1);high=bins[f].max(1)
ids=np.repeat(np.arange(n),high-low)
idx=(np.arange(len(ids))-(np.cumsum(high-low)-(high-low))[ids])+low[ids]
order=np.argsort(idx)
cuts=np.searchsorted(idx[order],np.arange(4001))
bad=[];sections={}
for i,h in enumerate(levels):
 t=f[ids[order[cuts[i]:cuts[i+1]]]]
 a=t.flatten();b=t[:,[1,2,0]].flatten()
 ok=(z[a]<h)!=(z[b]<h)
 a=a[ok];b=b[ok]
 code=a.astype(np.int64)*len(z)+b
 if not len(code) or not np.array_equal(np.sort(code),np.sort(b.astype(np.int64)*len(z)+a)):bad.append(i)
 if i in (1820,1760,1790,3960,3980):
  xy=v[a,:2]+(v[b,:2]-v[a,:2])*((h-z[a])/(z[b]-z[a]))[:,None]
  d={};cycles=[]
  for j in range(0,len(code),2):
   u,w=code[j:j+2]
   d[u]=(b[j+1]*len(z)+a[j+1],xy[j]);d[w]=(b[j]*len(z)+a[j],xy[j+1])
  while d:
   k=next(iter(d));pts=[]
   while k in d:
    k,p=d.pop(k);pts.append(p)
   poly=np.array(pts)
   if poly[:,0].mean()>19 or i>3900:cycles.append([float(round(x,3)) for x in np.ptp(poly,axis=0)])
  sections[round(h,3)]=cycles[::2]
report={'step_mm':.05,'layers':len(levels),'empty_or_open_layers':bad,'sample_xy_extents_mm':sections}
print(report)
json.dump(report,open('sections.json','w'),indent=2)



