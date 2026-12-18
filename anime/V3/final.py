import bpy as b, numpy as np,os,runpy
from math import *
from mathutils import Vector as V,Quaternion as Q,Matrix
s=b.context.scene
s.frame_end=960
def ease(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def fcset(obj):
 a=obj.animation_data
 return list(a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves)
def write(fc,start,pairs):
 pts=fc.keyframe_points
 while len(pts) and pts[-1].co.x>=start:pts.remove(pts[-1],fast=True)
 for f,x in pairs:
  p=pts.insert(f,x,options={'FAST'});p.interpolation='LINEAR'
 fc.update()
def endtime(f):
 if f<=914:return f
 u=min(1,(f-914)/36)
 return 914+36*(u-u*u*u+.5*u**4)
def fixend(o):
 if not o.animation_data or not o.animation_data.action:return
 for fc in fcset(o):
  if len(fc.keyframe_points) and fc.keyframe_points[-1].co.x>=914:
   write(fc,914,[(f,fc.evaluate(endtime(f))) for f in range(914,961,2)])
def pack(q):
 return -q.x,-q.z,-q.y,q.w
for obj in [s.camera,s.camera.data,*b.data.shape_keys,*s.objects]:
 if obj!=s.camera and obj!=s.camera.data:fixend(obj)
fixend(s.camera);fixend(s.camera.data)
for mark in list(s.timeline_markers):
 if mark.frame>932:s.timeline_markers.remove(mark)
s.timeline_markers.new('Curtain',frame=933)
# round sleeve cap on the humerus with a separate socket under the collar
for o in list(s.objects):
 if o.name.startswith('Shoulder '):
  d=-1 if ' R' in o.name else 1
  for p in o.data.vertices:
   x,y,z=p.co*1000
   p.co=V((d*13.15+(x-d*14.35)*1.075,y*1.045,147.8+(z-147)*1.02))*.001
 if not o.name.startswith('Tailored '):continue
 k=o.name.split()[1][0];d=1 if k=='L' else -1
 for i in range(73):
  # upper pole, round crown, then a long tangent into the existing sleeve
  u=i/72
  z=153.25-28.6*u
  a=1 if z<=147 else sqrt(max(.0001,1-((z-147)/6.25)**2))
  t=ease((147-z)/21)
  rx=(5.86-2.28*t)*a;ry=(6.22-.75*t)*a
  center=15+.108*max(0,147-z)
  w=ease((135-z)/10)
  for j in range(60):
   p=o.data.vertices[60*i+j];ang=tau*j/60
   pos=V((d*center+rx*sin(ang),-ry*cos(ang),z))*.001
   p.co=pos.lerp(p.co,w)
  if z>132:
   ids=list(range(60*i,60*i+60))
   o.vertex_groups['collar'+k].remove(ids)
   o.vertex_groups['arm'+k].add(ids,1,'REPLACE')
 o.data.update()
# Schedule blinks around turns, the embrace and the close-up
lids=b.data.objects['Eyelids'].data.shape_keys
exec(open('eyes.py',encoding='utf8').read())
exec(open('steps.py',encoding='utf8').read())
lib=runpy.run_path('../../skills_and_workflow/blender_mmd_tools/mmd_tools/core/vmd/__init__.py')
for rig in [o for o in s.objects if o.type=='ARMATURE']:
 send=rig.name.startswith('Sendai');rig.animation_data.action.name=rig.name+' | V3'
 channels=fcset(rig)
 def get(n,prop):
  return sorted([fc for fc in channels if fc.data_path=='pose.bones["'+n+'"].'+prop],key=lambda a:a.array_index)
 def rot(n,f):return Q(tuple(fc.evaluate(f) for fc in get(n,'rotation_quaternion'))).normalized()
 for d,k in [(-1,'R'),(1,'L')]:
  corrections={name:[] for name in ['elbow'+k,'bend'+k,'hand'+k]}
  dots=[]
  for f in range(1,961,2):
   tr=rot('chest',f)@rot('collar'+k,f)@rot('arm'+k,f)
   elbow=rot('elbow'+k,f);hand=rot('hand'+k,f)
   lower=tr@elbow;old=lower@hand
   w=ease((f-580)/49)*ease((760-f)/42)
   # Fingers point around the back. Palms face the wearer's own chest.
   tip=V((-d,-.16 if send else -.66,-.25 if send else -.16)).normalized()
   if send:
    lift=ease((f-619)/12)*ease((649-f)/10)+ease((f-709)/10)*ease((736-f)/10)
    tip=V((-d,-.16-.44*lift,-.25+.47*lift)).normalized()
   inward=V((-d*.18,1,0))
   normal=(inward-tip*tip.dot(inward)).normalized()
   x=-d*normal;z=-tip;y=z.cross(x)
   goal=Matrix((x,y,z)).transposed().to_quaternion()
   target=old.slerp(goal,w)
   # Share pronation between the forearm and wrist without moving the cuff.
   axis=V((3*d,-.7,-25)).normalized()
   rel=lower.inverted()@target
   if rel.w<0:rel.negate()
   tw=2*atan2(V((rel.x,rel.y,rel.z)).dot(axis),rel.w)
   twist=Q(axis,w*.64*tw)
   el=elbow@twist
   wrist=(tr@el).inverted()@target
   if 640<=f<=710:dots.append((target@V((-d,0,0))).dot(V((0,1,0))))
   for n,q in [('elbow'+k,el),('bend'+k,Q().slerp(el,.5)),('hand'+k,wrist)]:
    vals=corrections[n]
    if vals and vals[-1][1].dot(q)<0:q.negate()
    vals.append((f,q))
  print('inward',rig.name,k,min(dots),flush=True)
  for n,vals in corrections.items():
   for i,fc in enumerate(get(n,'rotation_quaternion')):write(fc,0,[(f,q[i]) for f,q in vals])
 clip=lib['File']();clip.header=lib['Header']();clip.header.model_name=rig.name;clip.boneAnimation=lib['BoneAnimation']()
 for bone in rig.pose.bones:
  n=bone.name
  loc=get(n,'location');rots=get(n,'rotation_quaternion')
  for f in range(1,961,2):
   key=lib['BoneFrameKey']();key.frame_number=f-1
   x,y,z=[fc.evaluate(f)*100 for fc in loc] if loc else (0,0,0)
   key.location=(x,z,y);key.rotation=pack(Q(tuple(fc.evaluate(f) for fc in rots)).normalized());key.interp=([20]*8+[107]*8)*4
   clip.boneAnimation[n].append(key)
 if send:
  clip.shapeKeyAnimation=lib['ShapeKeyAnimation']()
  for fc in fcset(lids):
   name='Blink.R' if 'Blink.R' in fc.data_path else 'Blink.L'
   for f in range(1,961):
    a=lib['ShapeKeyFrameKey']();a.frame_number=f-1;a.weight=fc.evaluate(f)
    clip.shapeKeyAnimation[name].append(a)
 file=rig.name.replace(' ','_')+'.vmd';clip.save(filepath=file);check=lib['File']();check.load(filepath=file)
 assert len(check.boneAnimation)==len(rig.pose.bones)
 if send:assert len(check.shapeKeyAnimation['Blink.L'])==960
s.frame_set(1)
seq=s.sequence_editor
for strip in list(seq.strips):
 if strip.type=='SOUND':seq.strips.remove(strip)
a=seq.strips.new_sound('危险派对 V3',os.path.abspath('Music.m4a'),1,1)
s.render.filepath='//frames/'
b.data.orphans_purge(do_recursive=True)
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Miyagi_V5_Sendai_V8_V3.blend'))



