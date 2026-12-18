import bpy as b,sys,json
from pathlib import Path
from math import exp
from mathutils import Vector
root=Path(__file__).resolve().parent
assert Path(b.data.filepath).name=='Sendai_V6.blend'
s=b.context.scene
k=.0001986
def smooth(t):
 t=min(1,max(0,t))
 return t*t*t*(10+t*(-15+6*t))
def warp(co):
 x,d,z=co/k
 h=997-z
 support=smooth((-d-16)/32)*smooth((h-61)/24)*smooth((184-h)/11)
 if support==0:return
 def g(y,w):return exp(-((h-y)/w)**2)
 # Sagittal curve shared by forehead, brow, orbit and malar plane.
 vault=-1.3*g(78,10)+.95*g(97,10)-1.80*g(114,10.8)
 arch=3.05*g(133,15.4)+1.25*g(143,15)-2.1*smooth((h-141)/25)
 # The nasal root, vermilion and chin read separately in profile.
 central=exp(-(x/12)**2)
 nose=-1.76*g(131,8.4)-.29*g(138,3.8)
 mouth= .74*g(142.3,4.6)+.66*g(156.5,4.8)-.12*g(163,3.6)+.59*g(169,4.6)
 delta=(vault+arch)*exp(-(x/37)**4)+central*(nose+mouth)
 co.y-=k*support*delta
def report(obj):
 import numpy as np
 p=np.array([v.co[:] for v in obj.data.vertices])/k
 edges=np.array([e.vertices[:] for e in obj.data.edges])
 h=997-p[:,2]
 result={}
 for y in [98,113,122,130,134,139,143,148,155,158,163,168,172]:
  i,j=edges.T
  m=(h[i]<y)!=(h[j]<y)
  i,j=i[m],j[m]
  xy=p[i,:2]+((y-h[i])/(h[j]-h[i]))[:,None]*(p[j,:2]-p[i,:2])
  result[y]=[round(float(x)*k*1000,3) for x in [np.ptp(xy[:,0]),max(-xy[:,1]),max(.63715*xy[:,0]-.77074*xy[:,1])]]
 return result
head=b.data.objects['Sendai • smile']
before=report(head)
for o in b.data.collections['01   |   Portrait'].objects:
 if o.type=='MESH':
  for v in o.data.vertices:warp(v.co)
  if o.name=='Top teeth':
   for v in o.data.vertices:v.co.y+=.85*k
  o.data.update()
 elif o.type=='CURVE':
  for spline in o.data.splines:
   for p in spline.bezier_points:warp(p.co)
after=report(head)
assert all(before[y][0]==after[y][0] for y in before)
(root/'profile.json').write_text(json.dumps({'columns_mm':['width','forward','oblique'],'V6':before,'V7':after},indent=1))
b.context.view_layer.update()
if 'final' in sys.argv:
 b.context.preferences.filepaths.save_version=0
 s.render.filepath='//Sendai_V7_render.png'
 s.camera=b.data.objects['Oblique']
 b.ops.wm.save_as_mainfile(filepath=str(root/'Sendai_V7.blend'))
else:
 head.modifiers.clear()
 s.render.use_persistent_data=True;s.cycles.samples=4
 s.render.resolution_x=s.render.resolution_y=600
 for n in ['Oblique','Profile','Straight','Joy','Cheek','Low','ClearOblique','ClearProfile']:
  if n=='ClearOblique':
   for ob in s.objects:
    if ob.type not in ('CAMERA','LIGHT') and ob.name not in ['Sendai • smile','Tongue','Top teeth','Auricle','Auricle.001']:ob.hide_render=True
  s.camera=b.data.objects[n.replace('Clear','')]
  s.render.filepath=str(root/('round2_'+n+'.png'))
  b.ops.render.render(write_still=True)
