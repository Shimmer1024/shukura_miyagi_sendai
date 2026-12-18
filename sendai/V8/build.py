import bpy as b, sys, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from pathlib import Path
from math import *
root=Path(__file__).resolve().parent
s=b.context.scene
rig=next((o for o in s.objects if o.type=='ARMATURE' and o.name.startswith('Sendai')),None)
head=b.data.objects['Sendai • smile']
k=.0001986
b.context.preferences.filepaths.save_version=0
def ease(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
old=[o for o in s.objects if o.name.split('.')[0] in ['Laugh','Lid','Lower fold','Lashes','Silk lash'] and (not rig or o.parent==rig)]
assert len(old)==10,len(old)
if rig:
 rig.name='Sendai V8'
 for o in rig.children:
  if o.get('index') in (1,2,3):
   key=o.data.shape_keys.key_blocks['Expression']
   mat=o.matrix_basis.copy();inv=mat.inverted()
   for v,p in zip(o.data.vertices,key.data):
    x,y,z=mat@v.co/k;h=997-z
    # Compact support around lip opening. No influence on mandible.
    t=h-148+1.6*(x/12)**2
    r=hypot(x/14,t/10)
    w=ease((1.57-r)/.65)*ease((-y-34)/14)*ease((163-h)/5)
    p.co=inv@(Vector((x*(1-.04*w),y,z+.19*t*w))*k)
   if o==head:
    for v in o.data.vertices:
     x,y,z=v.co*1000
     if z<164 and y<-5:
      a=ease((z-157)/7)
      a+=(1-a)*ease((-y-5)/2)*ease((z-159)/3)
      for n,w in [('head',a),('chest',1-a)]:o.vertex_groups[n].add([v.index],w,'REPLACE')
tree=BVHTree.FromPolygons([v.co/k for v in head.data.vertices],[p.vertices[:] for p in head.data.polygons])
from functools import lru_cache
@lru_cache(None)
def depth(x,h):
 return tree.ray_cast((x,-120,997-h),(0,1,0))[0].y
verts=[];closed=[];faces=[];slots=[];colors=[]
def grid(n,m,material,fn,flip=False):
 for i in range(n+1):
  for j in range(m+1):
   a,c,rgb=fn(i/n,j/m)
   verts.append(a);closed.append(c);colors.append((*rgb,1))
   if i*j:
    l=len(verts)-1
    q=(l-m-2,l-1,l,l-m-1)
    faces.append(q[::-1] if (sign>0) != (material==3 or (material==2) or flip) else q);slots.append(material)
def pos(x,h,d):return (x*k,(depth(x,h)-d)*k,(997-h)*k)
white=(1,1,1)
def eyes(i,v,kind):
 u=2*i-1;x=sign*(23.2+13.3*u)
 w=max(0,1-u*u)
 mid=118.3-1.1*u
 upper=mid-7.65*w**.69
 lower=mid+4.85*w**.78
 arc=mid-4.85*w
 rgb=white
 if kind==0:
  h=upper+(lower-upper)*v
  X=(abs(x)-21.9)/6.25;Y=(h-116.4)/7.65
  r=hypot(X,Y)
  rgb=(.99,.92,.88) if v>.2 else (.8,.69,.72)
  if r<1:
   q=ease((Y+.52)/1.38)*(.82+.18*cos(atan2(Y,X)*23))
   rgb=(.102+.54*q,.035+.245*q,.052+.123*q)
   if r>.87 or hypot(X,Y*.8)<.43:rgb=(.044,.013,.028)
   if hypot(X-.34*sign,Y-.54)<.105:rgb=(1,.72,.46)
   if hypot(X+.33*sign,Y+.32)<.195 or hypot(X+.58*sign,Y-.05)<.073:rgb=white
  return pos(x,h,.19+.39*w*sin(pi*v)),pos(x,h,-.24),rgb
 if kind in (1,2):
  start=(upper if kind==1 else lower)
  edge=start+(-1 if kind==1 else 1)*w**.5*2.2
  a=edge+(start-edge)*v;c=edge+(arc-edge)*v
  return pos(x,a,-.08+.68*ease(v*1.55)),pos(x,c,-.12+.19*ease(v*1.45)),rgb
 if kind==3:
  a=upper+(.66-3.05*v)*w**.64*(1+.35*u)
  c=arc+(.44-2.87*v)*w**.69
 elif kind==4:
  a=upper-(3.85+.55*v)*w**.66;c=arc-(4.4+.49*v)*w**.7
 else:
  a=lower+(.07+.46*v)*w**.56;c=arc+(1.85+.38*v)*w**.6
 return pos(x,a,.77),pos(x,c,.42),rgb
for sign in (1,-1):
 for j,mat in enumerate([0,1,1,2,3,4]):
  grid(176 if j==0 else 88,[80,12,12,5,2,2][j],mat,lambda i,v:eyes(i,v,j),j==2)
 for n in range(2):
  def wing(i,v):
   u=.68+.1*n;w=1-u*u
   x=sign*(23.2+13.3*u+(6-n)*i)
   a=118.3-1.1*u-7.65*w**.69-2.1*i+2.4*n*i-(1.7*v+.13)*(1-i)
   c=118.3-1.1*u-4.85*w-2.45*i+1.83*n*i-(1.42*v+.1)*(1-i)
   return pos(x,a,.81),pos(x,c,.49),white
  grid(28,2,2,wing)
mesh=b.data.meshes.new('Blink | Sendai')
mesh.from_pydata(verts,[],faces);mesh.update()
obj=b.data.objects.new('Eyelids',mesh);head.users_collection[0].objects.link(obj)
attr=mesh.color_attributes.new(name='Iris',type='FLOAT_COLOR',domain='POINT')
attr.data.foreach_set('color',np.asarray(colors,dtype='f').ravel())
mat=b.data.materials.new('Warm chestnut');mat.use_nodes=True
nt=mat.node_tree;node=nt.nodes.new('ShaderNodeVertexColor');node.layer_name='Iris'
bs=nt.nodes.get('Principled BSDF');nt.links.new(node.outputs[0],bs.inputs[0]);bs.inputs['Roughness'].default_value=.55
def oldmat(n):return next(o for o in old if o.name.split('.')[0]==n).data.materials[0]
for m in (mat,head.data.materials[0],oldmat('Laugh'),oldmat('Lid'),oldmat('Lower fold')):mesh.materials.append(m)
for p,j in zip(mesh.polygons,slots):p.material_index=j;p.use_smooth=True
if rig:
 obj.parent=rig;obj.parent_type='BONE';obj.parent_bone='head';obj.matrix_parent_inverse=old[0].matrix_parent_inverse.copy()
for o in old:b.data.objects.remove(o,do_unlink=True)
obj.shape_key_add(name='Basis')
for side,sign in [('L',1),('R',-1)]:
 key=obj.shape_key_add(name='Blink.'+side,from_mix=False)
 for v,c in zip(key.data,closed):
  if c[0]*sign>0:v.co=c
 key.value=1
 if rig:
  frames=[(1,1),(34,1),(42,0),(251,0),(259,1),(283,1),(294,0),(447,0),(456,1),(483,1),(491,0),(796,0),(804,1),(825,1),(834,0),(1102,0),(1114,1),(1140,1)]
  for f in [71,201,340,411,632,756,948,1081]:frames.extend([(f-3,0),(f,1),(f+2,1),(f+6,0)])
  for f,v in sorted(frames):key.value=v;key.keyframe_insert('value',frame=f)
obj['Blink guide']='0 open / 1 smiling closed'
obj.active_shape_key_index=1
s.frame_set(1)
s.render.filepath='//frames/V8_' if rig else '//Sendai_V8.png'
b.context.view_layer.update()
b.ops.wm.save_as_mainfile(filepath=str(root/('Miyagi_V5_Sendai_V8.blend' if rig else 'Sendai_V8.blend')),relative_remap=True)
