import bpy as b,os,sys
from math import *
from mathutils import Vector as V
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
os.chdir(os.path.dirname(os.path.abspath(__file__)))
S.render.engine='CYCLES'
S.cycles.samples=12
S.render.filepath='//Miyagi_render.png'
S.cycles.use_denoising=False
S.render.resolution_percentage=100
S.view_settings.view_transform='Standard'
S.world=b.data.worlds.new('Porcelain')
S.world.use_nodes=True
S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.96,.97,1,1)
S.render.use_persistent_data=True
S.unit_settings.system='METRIC'
k=.0001986
S.unit_settings.length_unit='MILLIMETERS'
def group(n):
 global C
 C=b.data.collections.new(n);S.collection.children.link(C)
def pos(x,y,d):return V((x,d,997-y))*k
def color(h):return tuple((i/255)**2.2 for i in bytes.fromhex(h))+(1,)
def mat(n,h,shade=.56,gloss=False):
 m=b.data.materials.new(n);m.diffuse_color=color(h);m.use_nodes=True
 t=m.node_tree;t.nodes.clear()
 out=t.nodes.new('ShaderNodeOutputMaterial');out.location=(600,0)
 bs=t.nodes.new('ShaderNodeBsdfDiffuse');bs.location=(340,0);bs.inputs[0].default_value=color(h)
 t.links.new(bs.outputs[0],out.inputs[0])
 if n=='杏桃':
  fac=t.nodes.new('ShaderNodeAttribute');fac.attribute_name='Flush';fac.location=(-360,0)
  mix=t.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=color(h);mix.inputs[2].default_value=color('ff7586')
  t.links.new(fac.outputs['Fac'],mix.inputs[0]);t.links.new(mix.outputs[0],bs.inputs[0])
 return m
skin=mat('杏桃','ffe0d5',.74);rose=mat('耳廓','e49e98');lip=mat('唇','9d585e');ink=mat('睫','292232');white=mat('白瓷','fffafa',.95);iris=mat('暮蓝','49648a');light=mat('虹彩','a1c6e0')
hair=[mat('青墨 '+str(i),c,.42) for i,c in enumerate(['17192e','252943','323753','20243b','202138','8992ac','292b41','545e80'])]
coat=mat('藤灰哔叽','858aa4');edge=mat('藏青滚边','353951');stitch=mat('缝线','797489');shirt=mat('衬衣','f6f6ff');vest=mat('针织','f2cfa9');tie=mat('领带','1c3143');blue=mat('斜纹','445d69');sock=mat('及膝袜','fcfcff');shoe=mat('葡萄棕','593436',.38);sole=mat('鞋底','302832');welt=mat('皮革高光','947e85');button=mat('牛角扣','30303e')
def obj(n,data,m):
 o=b.data.objects.new(n,data);C.objects.link(o);data.materials.append(m);return o
def mesh(n,P,F,m,sub=0,th=0):
 d=b.data.meshes.new(n);d.from_pydata([pos(*p) for p in P],[],F);d.update();o=obj(n,d,m)
 for f in d.polygons:f.use_smooth=True
 if sub:
  a=o.modifiers.new('Smooth','SUBSURF');a.levels=a.render_levels=sub
 if th:
  a=o.modifiers.new('Lining','SOLIDIFY');a.thickness=k*th;a.offset=0
 return o
def grid(n,rows,m,sub=1,th=0,wrap=False,rev=False):
 N=len(rows[0]);F=[]
 for i in range(len(rows)-1):
  for j in range(N if wrap else N-1):
   a=i*N+j;c=i*N+(j+1)%N;f=(a,a+N,c+N,c);F.append(f[::-1] if rev else f)
 return mesh(n,sum(rows,[]),F,m,sub,th)
def loft(n,L,m,N=48,sub=2,fn=None,powr=1):
 R=[]
 for i,(y,x,d,w,h) in enumerate(L):
  row=[]
  for j in range(N):
   a=tau*j/N;u=sin(a);v=-cos(a)
   pt=(x+w*copysign(abs(u)**powr,u),y,d+h*copysign(abs(v)**powr,v))
   row.append(fn(*pt,a,i) if fn else pt)
  R.append(row)
 o=grid(n,R,m,sub,0,True)
 return o
def ball(n,p,r,m,tilt=0):
 x,y,d=p;w,h,z=r
 return loft(n,[(y-h*cos(a),x,d,w*sin(a),z*sin(a)) for a in [pi*j/16 for j in range(17)]],m,32,1,lambda X,Y,D,a,i:(X,Y+tilt*(X-x),D))
def line(n,L,m,r=1):
 d=b.data.curves.new(n,'CURVE');d.dimensions='3D';d.resolution_u=8;d.bevel_depth=r*k;d.bevel_resolution=3;d.use_fill_caps=True
 sp=d.splines.new('BEZIER');sp.bezier_points.add(len(L)-1)
 for q,p in zip(sp.bezier_points,L):
  q.co=pos(*p[:3]);q.handle_left_type=q.handle_right_type='AUTO';q.radius=p[3] if len(p)>3 else 1
 return obj(n,d,m)
def mirror(s,P):return [(s*x,*p) for x,*p in P]
def panel(n,R,m,s=1,t=1):
 return grid(n,[mirror(s,row) for row in R],m,1,t,False,s<0)
group('01   |   Portrait')
import numpy as np
# Sections: height, half-width, forehead/chin depth, occipital depth
profile=[(43,.2,0,2),(51,35,-40,42),(80,54,-61,53),(101,55,-64,52),(112,54,-64,50),(121,52,-63,47),(129,51,-62.4,45),(137,50,-62.5,42),(145,48,-62.5,37),(151,46,-62,34),(156,44,-61,27),(162,41,-60,18),(168,36,-58.8,6),(174,28,-57,-9),(180,18,-55,-24),(184,9,-52,-36),(186,.3,-47,-46)]
from bisect import bisect_right
def interp(B,y):
 i=max(0,min(len(B)-2,bisect_right([a[0] for a in B],y)-1))
 t=max(0,min(1,(y-B[i][0])/(B[i+1][0]-B[i][0])))
 return [q+.5*t*(r-p+t*(2*p-5*q+4*r-s+t*(3*(q-r)+s-p))) for p,q,r,s in zip(B[max(i-1,0)],B[i],B[i+1],B[min(i+2,len(B)-1)])][1:]
def detail(x,y):
 x=abs(x)
 def g(a,h,u,v):return exp(-((x-a)/u)**2-((y-h)/v)**2)
 return 1.55*g(24,130,13,7.5)-1.45*g(26,142,16,8)-1.1*g(20,115,15,5)-3.2*g(0,141,5,11)-4.4*g(0,149,5.3,4.5)-1.35*g(4,151,3,2)-1.12*g(0,163,7,2.4)-1.18*g(0,168,6,2.2)-.95*g(0,178,8,5)
def front(x,y):
 w,lo,hi=interp(profile,y)
 return (hi+lo)/2-(hi-lo)/2*sqrt(max(0,1-abs(x/w)**2.33))+detail(x,y)
def section(y):
 w,lo,hi=interp(profile,y)
 R=[]
 for j in range(144):
  a=tau*j/144;x=w*sin(a)
  R.append((x,y,front(x,y) if cos(a)>0 else (hi+lo)/2-(hi-lo)/2*cos(a)))
 return R
grid('輪郭', [section(y) for y in list(range(43,101,3))+list(range(101,187))],skin,1,0,True)
loft('首',[(137,0,1,22,22),(161,0,0,20,21),(187,0,0,16,18),(207,0,0,18,22),(225,0,0,34,32)],skin)
for s in [-1,1]:
 ball('耳',(s*49,141,-4),(9,15,10),skin)
 ball('Concha',(s*56,140,-4),(2,9,6),rose)
 line('Helix',mirror(s,[(54,151,-4,1),(57,144,1,1.7),(56,132,0,1.8),(55,130,-7,1.6),(55,136,-11,.8)]),skin)
 line('Antihelix',mirror(s,[(57,145,-6,1),(58,140,-3,1.3),(57,135,-5,.5)]),skin)
 def stroke(n,L,m,relief=.5):
  line(n,mirror(s,[(x,y,front(x,y)-relief,r) for x,y,r in L]),m)
 def lens(n,x,y,w,h,z,t,m):
  o=ball(n,(s*x,y,0),(w,h,t),m,-.07*s)
  for v in o.data.vertices:
   X,D,Z=v.co/k;Y=997-Z
   v.co.y+=k*(front(X,Y)-z)
 lens('Sclera',24,130.8,13.2,7.35,-.22,2.05,white)
 lens('Iris rim',24,130,7.75,7.6,1.05,1.5,ink)
 lens('Iris',24,130.75,6.75,6.65,1.53,1.25,iris)
 lens('Refraction',24,134.2,5.55,2.95,2.22,.74,light)
 lens('Pupil',24,129,3.8,5.35,2.46,.8,ink)
 lens('Catchlight',24-s*3.1,127,1.8,1.55,3,.7,white)
 lens('Star',24+s*3,133.2,.88,.8,3,.55,white)
 stroke('Eyeliner',[(10,131,.3),(14,127,1.1),(21,124,1.8),(29,123.4,2.15),(35,124.5,2.25),(40,122,.3)],ink,1.35)
 stroke('Canthus',[(32,124,1.55),(36,127,1.65),(35,132,.4)],ink,1.15)
 stroke('Lash',[(34,126,1.45),(38,126,.9),(40,125,.1)],ink,1)
 stroke('Crease',[(13,123,.15),(23,119,.64),(33,119.5,.42)],lip,.28)
 stroke('Waterline',[(15,136,.25),(23,138,.66),(31,137,.8),(34,135,.16)],lip,.25)
 stroke('Brow',[(9,112,.55),(16,109.4,1.35),(26,108.6,1.45),(37,111,.2)],hair[0],.38)
 stroke('Nostril',[(2.4,152,.1),(3.5,151.6,.36),(5,151.5,.1)],rose,.1)
line('Lip cut',[(x,165+.041*x*x,front(x,165+.041*x*x)-.06,.75-.012*x*x) for x in range(-6,7)],lip)
group('02   |   Indigo bob')
loft('髪芯',[(37,4,4,0,0),(42,3,4,23,25),(55,1,5,46,51),(80,0,4,60,62),(115,0,12,62,59),(142,0,24,58,43),(165,0,33,51,35),(184,0,39,37,26),(191,0,39,0,0)],hair[0])
# Continuous ridged crown, with a swept part offset towards the fringe.
def crown(a,t):
 s=sin(t);c=cos(t)
 e=min(1,t/1.45)
 q=a+.47*(1-e)**2+.13*sin(2*a+t*1.9)+.05*sin(3*a-t)
 phase=22*a+.56*sin(7*a+t*2)+.85*sin(3*a-1.7*t)
 broad=sin(phase+.35*sin(phase))
 furrow=((1-cos(phase))*.5)**5
 part=min(1,t*5)
 film=part*(1.12*broad-1.22*furrow+.32*cos(2*phase-3*t)*sin(a*11)**2+.69*sin(a*9+t))
 # integer-frequency micro ridges remain continuous at the angular seam
 film+=part*(.22*sin(65*a+2*sin(7*a)+t*4)+.12*sin(99*a+t*7))
 if t>1.17:film*=max(0,(1.62-t)/.45)
 fall=max(0,t-1.13)**2*49
 width=(68+film)*s-fall
 fore=(70+film)*s-fall
 x=8*(1-e)**1.7+width*sin(q)
 d=2-13*(1-e)**1.7-fore*cos(q)
 y=26.7+66*(1-c)-film*c+2.1*exp(-(t/.12)**2)+1.15*sin(q*2+.6)*s
 return (x,y,d)
NC=484
dome=grid('Crown • hair flow',[[crown(tau*i/NC,t) for i in range(NC)] for t in [.003]+[j*.026 for j in range(1,66)]],hair[1],0,0,True)
for h in (hair[2],hair[3],hair[4]):dome.data.materials.append(h)
for f in dome.data.polygons:
 i=f.index%NC;a=tau*(i+.5)/NC
 f.material_index=[0,1,0,2,0,2,1,0,3,0,1][int((22*a+.56*sin(7*a)+.85*sin(3*a))/tau)%11]
for i in range(43):
 a=tau*i/43+.024*sin(i*6.7)
 t0=.06+.23*(.5+.5*sin(i*13))
 t1=1.38+.15*sin(i*5.43)
 path=[]
 for j in range(32):
  t=t0+(t1-t0)*j/31
  x,y,d=crown(a+.009*sin(t*4+i),t)
  path.append((x,y-.095,d,.018+(.22+.10*(i%2))*sin(pi*j/31)**.61))
 line('Parting stroke',path,hair[6 if i%3 else 7])

def lock(L,c,ang=0):
 if ang==0:L=[(x,y,d+1+3*exp(-((y-95)/35)**2),w) for x,y,d,w in L]
 u,v=cos(ang),sin(ang)
 def pt(p,a,f=1):
  x,y,d,w=p;h=min(w*.73,7.9)*(1+.115*cos(4*a+.23*y/15)+.052*sin(8*a))
  return x+u*w*sin(a)-v*h*cos(a)*f,y,d+v*w*sin(a)+u*h*cos(a)*f
 grid('絹 • %02d'%c,[[pt(p,tau*i/32) for i in range(32)] for p in L],hair[c],2,0,True)
 for a in [-1.03,-.77,-.19,.38,.56]:
  def surf(i,t):
   P=[V(pt(p,a,1.10)) for p in L]
   return tuple(((1-t)**3*P[i-1]+(4-6*t*t+3*t**3)*P[i]+(1+3*t+3*t*t-3*t**3)*P[i+1]+t**3*P[i+2])/6)
  line('Silk line',[(*surf(i,t),.08 if (i,t) in [(1,0),(len(L)-3,1)] else (.48 if a==-1.03 else .23)) for i in range(1,len(L)-2) for t in ([0,.5,1] if i==len(L)-3 else [0,.5])],hair[6 if a<0 else 7])
  if len(L)>=6 and a>0:
   line('Glint',[(*surf(2,t),r) for t,r in [(.06+a*.5,.04),(.22+a*.5,.95),(.49+a*.5,.05)]],hair[7])

for i in range(23):
 a=1.47+i*(tau-2.94)/22
 L=[]
 for j,(y,r,w) in enumerate([(31,5,4),(34,22,11),(50,47,15),(83,63,15),(120,67,16),(155,66,13),(183,59,8),(199,51,1.35)]):
  q=a+.13*sin(i*4+j*.6)+.46*(j/7)**4
  L.append((r*sin(q)+5*(1-j/7),y+sin(i*7)*j*.85,5-r*cos(q)*1.01,w))
 lock(L,1+i%4,a)
for s in [-1,1]:
 for j in range(4):
  lock(mirror(s,[(s*9,36+j, -18,3),(28+j*3,42,-35+j*6,13),(47+j*3,70,-44+j*9,13),(57+j*4,112,-43+j*6,10),(50+j*6,161,-34+j*7,9),(45+j*7,190,-25+j*7,5),(38+j*9,201-j*2,-28+j*10,.1)]),[2,3,1,4][j],s*.72)
 line('遊び毛',mirror(s,[(8,33,-12,.1),(47,48,-25,.7),(73,104,-19,1),(82,150,-8,.67),(69,167,-5,.05)]),hair[0])
 line('遊び毛',mirror(s,[(62,87,-15,.1),(80,151,-14,1),(77,180,-12,.8),(66,185,-10,.1)]),hair[0])
for L,c in [
 ([(7,39,-30,2),(22,48,-49,10),(35,75,-60,14),(45,119,-47,8),(43,154,-43,6),(28,164,-49,.1)],3),
 ([(6,43,-37,2),(17,56,-63,10),(25,81,-68,8),(36,104,-60,4),(41,120,-51,.1)],1),
 ([(11,38,-31,2),(-6,43,-50,16),(-29,63,-59,18),(-41,104,-56,16),(-43,146,-49,9),(-35,163,-47,.1)],3),
 ([(10,49,-48,3),(-4,60,-67,23),(-18,89,-70,23),(-31,110,-68,14),(-37,126,-60,5),(-37,140,-55,.1)],1),
 ([(7,52,-55,2),(6,74,-73,12),(-4,106,-77,14),(-16,126,-73,7),(-33,137,-65,.1)],2),
 ([(9,62,-61,1),(12,88,-75,5),(7,121,-74,4),(-13,135,-68,.1)],3),
 ([(9,41,-40,2),(-12,44,-54,9),(-34,70,-67,12),(-48,116,-60,11),(-43,154,-55,5),(-32,164,-52,.1)],2)]:lock(L,c)
line('跳ね毛',[(9,39,-8,1),(5,20,-13,1.55),(-20,15,-14,.92),(-60,39,-17,.45),(-77,73,-20,.45),(-67,75,-21,.05)],hair[3])
line('前髪',[(-39,118,-82,.1),(-15,105,-84,.68),(5,72,-79,.1)],hair[6])
b.context.view_layer.update()
dg=b.context.evaluated_depsgraph_get()
# Carry fine strands from the crown onto the underlying locks along their flow.
from mathutils.bvhtree import BVHTree
shells=[BVHTree.FromObject(o,dg) for o in C.objects if o.type=='MESH' and o.name.startswith(('絹','Crown'))]
for i in range(46):
 a=tau*(i+.23*sin(i*3.16))/46
 path=[]
 t0=.27+.34*(.5+.5*cos(i*7.07));t1=1.74+.44*(.5+.5*sin(i*4.12))
 for j in range(42):
  t=t0+(t1-t0)*j/41
  x,y,d=crown(a,min(t,1.26))
  if t>1.26:
   q=atan2(x,-d)+(.12*sin(3*a+t)+.115)*(t-1.26)
   y+=(t-1.26)*77;x=69*sin(q);d=-69*cos(q)
  ray=pos(x,y,d)-pos(0,106,1);ray.normalize()
  start=pos(0,106,1)+ray*(k*135)
  hits=[(v[3],v[0]) for tree in shells if (v:=tree.ray_cast(start,-ray))[0] is not None]
  if not hits:break
  dist,p=min(hits,key=lambda h:h[0])
  if dist>95*k or (path and abs(dist-prev)>4.85*k):break
  prev=dist;path.append((p+ray*.08*k)/k)
 if len(path)>12:
  line('Satin filament',[(p.x,997-p.z,p.y,.025+(.21+.1*(i%3))*abs(sin(pi*j/(len(path)-1)))**.64) for j,p in enumerate(path)],hair[7 if i%3==1 else 6])
del shells
def glint(x,y,r):
 hit,p,*_=S.ray_cast(dg,pos(x,y,-120),(0,1,0))
 return x,y,p.y/k-.22,r
for i in range(7):
 line('Fringe glimmer',[glint(5-i*3,62+i%3*3,.02),glint(-i*3,73+i%3*2,.32+i%2*.36),glint(-4-i*3,83-i%3,.03)],hair[7])
for s in [-1,1]:
 for i in range(3):
  line('Loose curl',mirror(s,[(56+i*4,90,-44,.1),(66+i*4,148,-34,1.15),(60+i*5,189,-24,.94),(47+i*6,201,-15,.05)]),hair[3])
 line('Nape',mirror(s,[(37,153,15,3),(39,179,23,4),(31,199,24,.1)]),hair[5])
group('03   |   Tailoring')
body=[(195,0,0,20,23),(214,0,0,34,33),(229,0,0,78,43),(238,0,0,85,46),(252,0,0,84,50),(275,0,-1,77,57),(308,0,-7,70,60),(338,0,-5,61,51),(372,0,0,57,47),(409,0,2,69,55),(481,0,3,90,65),(496,0,3,92,65),(498,0,3,92,65)]
def smoothbody(B):
 out=[]
 for i,(a,c) in enumerate(zip(B,B[1:])):
  for j in range(5):
   t=j/5
   out.append(tuple(q+.5*t*(r-p+t*(2*p-5*q+4*r-s+t*(3*(q-r)+s-p))) for p,q,r,s in zip(B[max(i-1,0)],a,c,B[min(i+2,len(B)-1)])))
 return out+[B[-1]]
body=smoothbody(body)
def depth(x,y):
 for a,c in zip(body,body[1:]):
  if y<=c[0]:
   t=max(0,(y-a[0])/(c[0]-a[0]));d,w,h=[a[i]*(1-t)+c[i]*t for i in [2,3,4]]
   return d-(h+fold(abs(x),y,frontF))*sqrt(max(.01,1-(x/w)**2))
 return -60
# Drapery ridges paired with compression valleys
def fold(x,y,L):
 out=0
 for x1,y1,x2,y2,w,h in L:
  u=x2-x1;v=y2-y1;den=u*u+v*v
  t=((x-x1)*u+(y-y1)*v)/den
  if 0<t<1:
   z=((x-x1)*v-(y-y1)*u)/sqrt(den)/w
   if abs(z)<4:out+=h*sin(pi*t)**1.45*(exp(-z*z)-.63*exp(-((z-1.28)/.82)**2))
 return out
frontF=[(12,373,64,338,3.6,2.7),(16,373,61,363,2.6,1.95),(12,377,58,392,3,2),(14,418,56,435,4,1.8),(17,419,65,399,3.4,2.3),(24,481,36,429,4,1.65),(49,245,65,308,3.5,2.45),(69,300,52,341,3,1.9)]
backF=[(63,240,44,323,4,3.8),(54,269,64,317,2.9,3.2),(62,328,31,380,4,3.4),(60,365,24,395,3,2.8),(60,393,29,380,4.4,2.2),(40,402,67,481,4,2.1),(31,221,63,256,3.8,2.5)]
def drape(x,y,d,a,i):
 f=fold(abs(x),y,frontF if cos(a)>0 else backF)
 d-=cos(a)*f
 if y>454:
  y-=(9*(abs(x)/92)**3+max(0,cos(a))**6*19*exp(-((x-3)/6)**2))*((y-454)/44)**2
 return x,y,d
def sleeve(x,y,d,a,i):
 u=sin(a)*s
 v=fold(u*23,y,[(-22,268,16,365,4,2.6),(-19,339,24,390,4,3.4),(-18,395,25,368,3.2,3.6),(-24,389,18,415,3.8,3.3),(-18,447,6,392,3,1.8),(18,474,-6,504,3.5,1.7)])
 v+=sin(a*5+y*.027)*.66
 return x+sin(a)*v,y-3*u*max(0,(y-484)/26),d-cos(a)*v
loft('Blazer',[(y,*interp(body,y)) for y in range(195,499,2)]+[(498,0,3,90,63),(497,0,3,87,60),(493,0,3,85,59),(480,0,3,82,57),(460,0,3,76,52),(448,0,3,71,49)],coat,160,1,drape)
# Standing double-layer collar. Front points fall onto the lapel roll.
def collarPoint(a,t):
 q=abs(a)/2.51
 f=q**4
 r=23.2+17.6*t+3.3*sin(pi*t)
 return r*sin(a)+copysign(6*f,a),188+27*t+f*(21+3*t),r*cos(a)+1.6-f*12
ang=[2.51*(i/45-1) for i in range(91)]
col=grid('Standing collar',[[collarPoint(a,t) for a in ang] for t in (0,.035,.15,.37,.58,.82,.96,1)],coat,2,4.9,False,True)
for t,r,m in [(.015,1.56,edge),(.88,1.08,stitch)]:
 line('Collar piping',[(x+2.1*sin(a),y,d+2.1*cos(a)) for a in ang for x,y,d in [collarPoint(a,t)]],m,r)
def lift(x,y):
 h=min(1,max(0,(325-y)/98))
 return h*(3.9+4.8*min(1,max(0,(abs(x)-19)/29)))

def fabric(n,L,m,s=1,z=3):
 rows=[]
 for (y,l,r),(Y,L2,R2) in zip(L,L[1:]):
  count=ceil((Y-y)/4)
  for j in range(count):
   t=j/count;yy=y+(Y-y)*t;ll=l+(L2-l)*t;rr=r+(R2-r)*t
   rows.append([(x,yy,depth(x,yy)-z*.48) for x in [ll+(rr-ll)*i/8 for i in range(9)]])
 rows.append([(x,Y,depth(x,Y)-z*.48) for x in [L2+(R2-L2)*i/8 for i in range(9)]])
 if n=='Lapel':
  rows=[[(x,y,d-lift(x,y)) for x,y,d in row] for row in rows]
 panel(n,rows,m,s,3.8 if n=='Lapel' else 2.55 if n in ['Flap','襟'] else 1.75)
def seam(n,L,m,r=1,s=1,z=5):
 pts=[]
 for (x,y),(X,Y) in zip(L,L[1:]):
  count=ceil(hypot(X-x,Y-y)/4)
  for j in range(count):
   a=x+(X-x)*j/count;h=y+(Y-y)*j/count;pts.append((a,h,depth(a,h)-z*.48))
 pts.append((X,Y,depth(X,Y)-z*.48))
 if n in ['Piping','Fold','Lapels • topstitch']:
  pts=[(x,y,d-lift(x,y)-.7) for x,y,d in pts]
 line(n,mirror(s,pts),m,r)
fabric('V neck',[(211,-20,20),(235,-33,33),(290,-23,23),(344,0,.5)],vest,z=4)
fabric('Oxford',[(198,-18,18),(225,-28,28),(254,-23,23),(286,-1,1)],shirt,z=7)
fabric('Silk',[(215,-10,10),(216,-11,11),(235,-6,6),(237,-6,6),(266,-11,11),(285,0,1)],tie,z=10)
fabric('Knot',[(215,-10,10),(220,-11,11),(235,-6,6),(236,-6,6)],tie,z=13)
for y in [222,241,254,267]:
 for s in [-1,1]:seam('Argyle',[(0,y+6),(s*7,y-2)],blue,1.25,z=15 if y==222 else 12)
for s in [-1,1]:
 fabric('襟',[(195,17,18),(203,3,24),(208,2,28),(236,21,24)],shirt,s,12)
 R=[(201,23,28),(208,24,34),(215,25,40),(239,26,54),(242,26,55),(249,25,39),(259,24,57),(262,24,57),(297,17,38),(333,5,12),(351,-2,0)]
 fabric('Lapel',R,coat,s,6)
 seam('Piping',[(r,y) for y,l,r in R],edge,1.85,s,6.5)
 seam('Fold',[(l,y) for y,l,r in R],edge,.68,s,8)
 seam('Dart',[(51,299),(44,370),(68,488)],stitch,.56,s,2)
 fabric('Flap',[(408,29,63),(409,29,63),(430,33,68),(432,34,67)],coat,s,5)
 seam('Flap • welt',[(30,409),(34,431),(67,430)],edge,1.03,s,7.3)
 seam('Flap • seam',[(30,409),(63,407)],stitch,.75,s,6)
 sleeveB=[(y,x*s,d,w,h) for y,x,d,w,h in [(228,73,0,2,5),(232,74,0,12,19),(241,75,0,17,29),(260,78,0,17,32),(322,84,0,18,29),(360,89,-1,17,24),(383,90,-2,20,24),(390,91,-3,17,22),(413,95,-4,21,25),(502,106,-5,19,23),(509,106,-5,19,23),(510,106,-5,18,22)]]
 loft('Sleeve',[(y,*interp(sleeveB,y)) for y in range(230,510,2)]+[sleeveB[-1],(510,106*s,-5,15,18),(507,106*s,-5,14,17),(496,105*s,-5,14,16)],coat,72,1,sleeve)

 loft('Cuff',[(y,s*106,-5,w,w*1.18) for y,w in [(504,16),(521,16),(523,15),(523,11)]],shirt)
 for y in [485,498]:ball('Sleeve button',(s*(123 if y==485 else 125),y,0),(2,4,4),button)

# Build the folded lower edges and join the cap and sleeve continuously.
def joincoat():
 import bmesh
 items=[o for o in C.objects if o.name.startswith(('Blazer','Sleeve.0')) or o.name=='Sleeve']
 b.ops.object.select_all(action='DESELECT')
 for ob in items:
  b.context.view_layer.objects.active=ob
  ob.select_set(True)
  ob.modifiers.clear()
  bm=bmesh.new();bm.from_mesh(ob.data)
  boundary=[e for e in bm.edges if e.is_boundary]
  bmesh.ops.holes_fill(bm,edges=boundary,sides=0)
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  bm.to_mesh(ob.data);bm.free()
 b.context.view_layer.objects.active=items[0]
 b.ops.object.join()
 o=items[0];o.name='Blazer • continuous shoulder'
 o.data.remesh_voxel_size=1.21*k
 o.data.use_remesh_preserve_volume=False
 b.ops.object.voxel_remesh()
 me=o.data
 xyz=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',xyz);xyz=xyz.reshape(-1,3)/k
 E=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',E);E=E.reshape(-1,2)
 # Broad smoothing at the armscye, preserving darts and the lower folds.
 x=abs(xyz[:,0]);y=997-xyz[:,2]
 weights=np.clip((x-41)/21,0,1)*np.clip((302-y)/38,0,1)*np.clip((y-204)/19,0,1)
 for iteration in range(2):
  if iteration:edges=E[weights[E].max(1)>0]
  else:edges=E
  a0,a1=edges.T
  D=np.bincount(edges.ravel(),minlength=len(xyz)).clip(1)
  weight=(weights*.84 if iteration else np.full(len(xyz),.52))[:,None]
  for _ in range(80 if iteration else 4):
   avg=np.stack([(np.bincount(a0,xyz[a1,j],minlength=len(xyz))+np.bincount(a1,xyz[a0,j],minlength=len(xyz)))/D for j in range(3)],axis=1)
   xyz+=(avg-xyz)*weight
 me.vertices.foreach_set('co',(xyz*k).astype('f').ravel())
 me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.update()
 print('Unified shoulders',len(me.vertices),len(me.polygons))
 o.select_set(False)
joincoat()

fabric('Welt',[(282,47,65),(290,46,65)],coat,z=4)
seam('Front seam',[(-5,341),(9,365),(9,419),(4,466),(0,496)],edge,.85,z=3)
line('Centre back',[(0,y,d+h+.2) for y,x,d,w,h in body[1:]],stitch,.6)

for s in [-1,1]:
 line('Rear dart',mirror(s,[(54,284,38,.05),(43,357,35,.65),(48,399,40,.5),(66,489,49,.15)]),stitch)

 line('Buttonhole',mirror(s,[(2,370,-51,.5),(10,370,-51,.12)]),stitch)
for y in [370,420]:
 d=depth(0,y)
 ball('Button',(0,y,d-2),(6,6,3),button)
 line('Thread',[(-1,y-1,d-6),(1,y+1,d-6)],stitch,.55)

for s in [-1,1]:
 seam('Pocket stitch',[(32,412),(35,428),(65,427)],stitch,.71,s,7.2)
 seam('Twin welt',[(31,405),(62,404)],edge,1.42,s,3.8)
 seam('Knit border',[(1,299),(16,282),(25,260)],vest,2,s,6)
 seam('Oxford piping',[(5,205),(20,231),(24,234)],stitch,.74,s,14)
 seam('Lapels • topstitch',[(35,215),(50,239),(36,248),(52,261),(38,289),(4,342)],stitch,.68,s,8)
 seam('Side panel',[(60,293),(50,350),(53,392),(71,464)],stitch,.95,s,2)
 for y in [485,498]:
  line('Cross thread',mirror(s,[(124 if y==485 else 126,y-1.4,-1.4),(124 if y==485 else 126,y+1.4,1.4)]),welt,.72)
 for y,w,h,m in [(518,15.8,18.8,shirt),(506,19,23,stitch),(502,19,23,coat)]:
  line('Sleeve hem',[(s*(106+(w+(sin(5*a+y*.027)*.66 if y<510 else 0))*sin(a)),y-(3*sin(a) if y<510 else 0),-5-(h+(sin(5*a+y*.027)*.66 if y<510 else 0))*cos(a)) for a in [tau*i/40 for i in range(41)]],m,1.02)
 for y in [370,420]:
  d=depth(0,y)
  if s==1:
   line('Horn rim',[(5.25*cos(tau*i/36),y+5.25*sin(tau*i/36),d-3.42) for i in range(37)],button,1.15)
   line('Fastener',[(-11,y,d+.15),(-5,y,d-1)],edge,1.25)
  line('Button stitches',[(s*1.6,y-1.6,d-5.2),(-s*1.6,y+1.6,d-5.2)],welt,.76)
seam('Breast piping',[(47,282),(65,282)],edge,1.1,1,6)

group('04   |   Tartan')
palette=[mat('Check '+str(i),h) for i,h in enumerate(['102438','203e51','38586c','53748a','9cb6ca','101e30'])]
U=[(0,0,0),(.17,-.5,1),(.23,.25,2),(.5,1,1),(.69,1,0),(.76,1.2,1),(.83,1.4,5),(.92,-4.1,0),(1,-5.2,0)]
A=[(tau*(i+t)/32,r,c) for i in range(32) for t,r,c in U]
Y=[(452,1),(476,0),(492,1),(511,2),(521,1),(532,0),(542,0),(544,4),(546,0),(548,0),(566,1),(577,2),(587,1),(594,0),(599,0),(601,4),(603,0),(605,0),(606,1),(620,0)]
R=[]
for y,c in Y:
 t=(y-452)/168
 R.append([((74+26*t+r+band)*sin(a),y-10*t*sin(a)**2,2-(54+26*t+r+band)*cos(a)) for a,r,col in A for band in [1.4 if y in (544,546,601,603) else 0]])
# Fold outer pleats back onto the lining with a curved hem; the inner face is open underneath.
def liningRow(y,w,d,pleat,relief):
 return [((w+r*pleat)*sin(a),y-relief*sin(a)**2,2-(d+r*pleat)*cos(a)) for a,r,col in A]
for B in [(620.55,99,79,.98,10),(621,97,77,.85,10),(620.65,94,74,.55,10),(619.4,92,72,.34,10),(616,91,71,.25,10),(611,90,70,.23,10),(598,87,67,.22,9),(575,81,61,.18,8),(560,77,57,.1,7),(549,73,53,.05,6),(546,71,51,0,5)]:
 R.append(liningRow(*B))
o=grid('32 knife pleats',R,palette[0],0,0,True)
for m in palette[1:]:o.data.materials.append(m)
for f in o.data.polygons:
 i,j=divmod(f.index,len(A));c=A[j][2]
 if i>=len(Y)-1:
  f.material_index=5 if i<23 else 0;f.use_smooth=True
 else:
  h=Y[i][1];f.use_smooth=False;f.material_index=5 if c==5 else 4 if h==4 else min(3,c+h)
# Inner underskirt follows a softer fluted rhythm and sits behind the crisp knife folds.
lining=loft('Tartan lining',[(y,0,2,w,h) for y,w,h in [(494,76,55),(538,76,55),(558,75,54),(576,76,55),(590,79,58),(595,80,59),(596,80,59),(596.5,77,56),(594,75,54),(584,73,52),(565,72,51),(549,70,49)]],palette[0],144,1,lambda x,y,d,a,i:(x+1.2*sin(a*16)*sin(a),y-7*sin(a)**2,d-1.2*sin(a*16)*cos(a)))

# Recessed lining joins the upper waistband. Close both rims independently.
import bmesh
for garment in [o,lining]:
 bm=bmesh.new();bm.from_mesh(garment.data)
 caps=bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)['faces']
 for f in caps:f.material_index=0;f.smooth=False
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 bm.to_mesh(garment.data);bm.free()
matNail=mat('Shell pink','fbd4cb')
group('05   |   Limbs')
for s in [-1,1]:
 def leg(n,L,m):loft(n,[(y,s*x,d,w,h) for y,x,d,w,h in L],m)
 leg('Leg',[(558,36,0,34,39),(617,35,-1,29,34),(666,30,-5,22,26),(689,28,-7,22,25),(705,29,-6,20,23),(729,32,0,21,24),(767,34,5,24,25)],skin)
 leg('Knee high',[(748,34,3,21,24),(748,34,3,24,26),(752,34,3,24,26),(783,34,8,26,29),(821,33,12,23,26),(877,27,12,15,20),(909,25,9,12,17),(933,25,6,17,20),(951,26,-3,15,29),(965,27,-12,17,39),(978,27,-13,14,38)],sock)
 # Closed hand with shared web vertices. Nail beds are face regions in the distal loops.
 import bmesh
 P=[];F=[];nailfaces=[]
 def vertex(x,y,z):
  P.append((s*x,y,z));return len(P)-1
 def ring(w):
  return [(0,i) for i in range(w)]+[(i,w) for i in range(4)]+[(4,i) for i in range(w,0,-1)]+[(i,0) for i in range(4,0,-1)]
 def connect(A,B,skip=(),paint=()):
  for i in range(len(A)):
   if i in skip:continue
   j=(i+1)%len(A)
   if i in paint:nailfaces.append(len(F))
   F.append((A[i],A[j],B[j],B[i]))
 palm={}
 layers=[(506,106,9.4,12.6),(521,106,9.2,12.6),(527,107,8.8,13.1),(531,108,8.65,14.1),(536,109.4,8.5,15.4),(541,111,8.1,16.6),(546,113,7.7,17.5),(551,114.8,7.1,18.4),(556,116.4,6.35,18.75),(561,117.5,5.58,18.8),(565,118,5.05,18.7)]
 for l,(yy,cx,th,breadth) in enumerate(layers):
  for u in range(5):
   for j in range(17):
    if l!=10 and u not in [0,4] and j not in [0,16]:continue
    if l==10 and u not in [0,4] and j%4:continue
    if 3<l<7 and j==0 and 0<u<4:continue
    t=j/8-1;r=1-u*.5
    q=max(0,(l-7)/3)
    z=-5.8+breadth*t*(1-(.19-.13*q)*abs(t)**3*r*r)
    x=cx+th*r*(1-(.42-.20*q)*t*t)-1.15*t*t-.7*t
    y=yy-q*(max(0,t)*4.7+max(0,-t)*1.6)-.75*q*r
    if l==10:
     x-=.64*r*cos(j*pi/2)
     y-=.72*cos(j*pi/2)
    palm[l,u,j]=vertex(x,y,z)
  row=[palm[l,u,j] for u,j in ring(16) if (l,u,j) in palm]
  if not l:F.append(tuple(row))
  else:
   for p1,p2 in zip(ring(16),ring(16)[1:]+ring(16)[:1]):
    if 4<=l<=7 and p1[1]==p2[1]==0:continue
    F.append(tuple(palm[a,*p] for a,p in [(l-1,p1),(l,p1),(l,p2),(l-1,p2)]))
 def tip(A,j,cx0,z0,start,length,w,bend,thumb=False):
  # At each ring the dorsal normal follows flexion. The nail occupies the four dorsal faces.
  nailcenter=15 if thumb else 2
  loops=[(.075,1.035),(.17,.978),(.29,.92),(.4,.935),(.48,.9),(.60,.835),(.69,.822),(.738,.81),(.76,.808),(.795,.803),(.86,.79),(.916,.75),(.942,.692),(.957,.628),(.977,.51),(.995,.31),(1.005,.12)]
  if thumb:loops=[(.058,1.22),(.155,1.10),(.28,1.0),(.36,.98),(.46,.91),(.535,.886),(.604,.862),(.644,.856),(.678,.848),(.73,.841),(.81,.825),(.872,.805),(.924,.731),(.949,.675),(.975,.55),(.997,.32),(1.006,.12)]
  for m,(t,rad) in enumerate(loops):
   B=[]
   for i in range(16):
    rel=(i-nailcenter+8)%16-8
    k0=t
    if 7<=m<=9:k0+=.009*min(abs(rel),2)**2
    if 11<=m<=13:k0-=.004*min(abs(rel),2)**2
    a=(i-2)*tau/16
    ca,sa=cos(a),sin(a)
    if thumb:
     phi=1.46*exp(-3.1*k0)-.17*k0
     x=cx0-4.45*sin(k0*pi*.69)+.8*k0
     y=start+length*k0
     z=z0-9.4*(1-exp(-5*k0))+2.1*k0*k0
     ca*=1.02
    else:
     phi=0
     x=cx0+.7*sin(pi*k0)-bend*k0**1.74
     y=start+length*k0
     z=z0+(j-1.25)*1.18*k0
    # Small flush nail lip, with a narrow recess at cuticle.
    lip=([-.22,.28,.41,.41,.38,.25,-.09][m-7] if 7<=m<=13 else 0)
    if abs(rel)>2:lip=0
    elif abs(rel)==2:lip*=.38
    R=w*rad+lip
    dx=R*ca;dz=R*sa
    beta=(-.18 if thumb else atan((1.74*bend*k0**.74-.7*pi*cos(pi*k0))/length))
    B.append(vertex(x+dx*cos(beta),y+dx*sin(beta)+dz*sin(phi),z+dz*cos(phi)))
   connect(A,B,paint=[(nailcenter+n)%16 for n in (-2,-1,0,1)] if 8<=m<=12 else [])
   A=B
  F.append(tuple(A))
 for j,(x,start,length,w,bend) in enumerate([(118.2,563.8,34.2,4.52,5.2),(118.3,565,37,4.65,6.5),(117.8,564,34,4.45,7.6),(116.8,561.3,28.8,4,8.45)]):
  tip([palm[10,u,4*j+i] for u,i in ring(4)],j,x,-19.92+j*9.4,start,length,w,bend)
 tip([palm[3+i,u,0] for u,i in ring(4)],0,111,-21,541,35,5.75,0,True)
 handMesh=mesh('Hand.L' if s>0 else 'Hand.R',P,F,skin,2)
 handMesh.data.materials.append(matNail)
 for fi in nailfaces:handMesh.data.polygons[fi].material_index=1
 bm=bmesh.new();bm.from_mesh(handMesh.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 assert all(e.is_manifold for e in bm.edges)
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 # Redistribute the web loops without blunting distal detail
 smooth=[]
 for vt in bm.verts:
  X,D,Z=vt.co/k;Y=997-Z
  if D<-13 and 526<Y<556:smooth.append((vt,min(1,(Y-526)/8,(556-Y)/7,(-13-D)/6)))
 for _ in range(8):
  delta=[(sum((ed.other_vert(v).co for ed in v.link_edges),V())/len(v.link_edges)-v.co)*.46*t for v,t in smooth]
  for (v,_),dx in zip(smooth,delta):v.co+=dx
 bm.to_mesh(handMesh.data);bm.free()
 b.context.view_layer.update()
 from mathutils.bvhtree import BVHTree
 tree=BVHTree.FromObject(handMesh,b.context.evaluated_depsgraph_get())
 print('Self overlap',handMesh.name,len(tree.overlap(tree)))
 for y in [749,754]:
  line('Ribbed welt',[(s*34+24*sin(a),y+1.3*cos(a),3-26*cos(a)) for a in [tau*i/48 for i in range(49)]],sock,1.18)
group('06   |   Loafers')
for s in [-1,1]:
 def foot(x,y,d):return s*(27+x-.06*d),y,d
 def shoeform(n,L,m):
  return loft(n,[(y,0,d,w,h) for y,d,w,h in L],m,64,2,lambda x,y,d,a,i:foot(x,y,d),.69)
 shoeform('Stacked heel',[(980,12,19,18),(995,12,20,18),(997,12,19,17),(997,12,0,0)],sole)
 shoeform('Outsole',[(979,-29,22,60),(982,-29,25,61),(987,-29,25,61),(989,-52,24,38),(997,-50,23,39),(997,-50,0,0)],sole)
 leather=shoeform('Leather',[(985,-29,23,60),(978,-29,25,60),(967,-31,23,58),(965,-28,23,55),(959,-12,22,42),(944,-4,20,33),(942,0,17,25),(944,0,14,22)],shoe)
 b.context.view_layer.update()
 ev=leather.evaluated_get(b.context.evaluated_depsgraph_get())
 def top(x,d,extra):
  hit,p,normal,index=ev.ray_cast(pos(*foot(x,900,d)),(0,0,-1))
  assert hit,(x,d)
  return foot(x,997-p.z/k-extra,d)
 line('Vamp',[top(x,d,.3) for x,d in [(-18,-43),(-18,-61),(-14,-74),(0,-80),(14,-74),(18,-61),(18,-43)]],welt,1)
 def band(x,t):
  return top(x,-36-t+4*(x/22)**2,1.6)
 xx=list(range(-22,23,2))
 grid('Saddle',[[band(x,t) for x in xx] for t in [0,1,7,13,14]],shoe,2,3)
 for j in [0,14]:
  line('Binding',[band(x,j) for x in xx],sole,1.1)
 line('Stitch',[band(x,4) for x in xx],welt,.6)
 line('Heel seam',[foot(0,y,ev.ray_cast(pos(*foot(0,y,60)),(0,-1,0))[1].y/k) for y in range(946,984,3)],welt,.65)
 line('Piping',[foot(20*sin(tau*i/40),945,27*cos(tau*i/40)) for i in range(41)],welt,.85)
group('07   |   Studio')
def cam(n,a,y,w):
 q=b.data.cameras.new(n);o=b.data.objects.new(n,q);C.objects.link(o);q.type='ORTHO';q.clip_start=.0001;q.ortho_scale=w*k
 target=pos(0,y,0);o.location=target+V((sin(a)*4,-cos(a)*4,0));o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler();return o
cams=[cam(n,a,505,1050) for n,a in zip(['Front','Right','Back','Left'],[0,pi/2,pi,-pi/2])]
portrait=cam('Portrait',.22,153,310)
close=cam('Face',.39,114,225)
side=cam('Profile',pi/2,115,230)
hand=cam('Hand',1.22,552,110);hand.location+=V((111*k,-5*k,0))
torso=cam('Details',.49,350,338)
def inspection(n,target,view,scale):
 camo=cam(n,0,505,scale)
 t=pos(*target)
 camo.location=t+V(view).normalized()*2
 camo.rotation_euler=(t-camo.location).to_track_quat('-Z','Y').to_euler()
 return camo
details=[inspection('Crown',(0,75,0),(.03,-.15,1),200),inspection('Shoulder',(69,248,-10),(.62,-1,.44),145),inspection('Collar',(0,214,0),(.66,-1,.25),170),inspection('Hem',(0,584,2),(.33,-1,-.63),249),inspection('Tailoring',(0,418,0),(.4,-1,-.42),280)]

S.camera=cams[0]
S.render.resolution_x=960;S.render.resolution_y=2520
for screen in b.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   p=area.spaces.active;p.overlay.show_overlays=False;p.shading.color_type='MATERIAL';p.shading.light='FLAT';p.shading.show_cavity=True;p.shading.cavity_type='WORLD';p.shading.curvature_ridge_factor=.6;p.region_3d.view_location=pos(0,505,0);p.clip_start=.0001;p.region_3d.view_distance=.29;p.region_3d.view_rotation=cams[0].rotation_euler.to_quaternion();p.region_3d.view_perspective='ORTHO'
def render(q,w,h):
 S.camera=q;S.render.resolution_x=w;S.render.resolution_y=h;S.render.filepath=os.path.abspath(q.name+'.png');b.ops.render.render(write_still=True)
faceObj=b.data.objects['輪郭']
attr=faceObj.data.attributes.new('Flush','FLOAT','POINT')
for v in faceObj.data.vertices:
 x,d,z=v.co/k
 attr.data[v.index].value=.39*exp(-((abs(x)-28)/14)**2-((997-z-145)/6.8)**2) if d<-20 else 0
S.world.node_tree.nodes['Background'].inputs[0].default_value=(.86,.89,.95,1)
for name,angle,en in [('Window',(.36,-.83,.57),1.38),('Bounce',(-.8,.4,.6),.86)]:
 l=b.data.lights.new(name,'SUN');l.energy=en;l.angle=.86
 ob=b.data.objects.new(name,l);C.objects.link(ob);ob.rotation_euler=V(angle).to_track_quat('Z','Y').to_euler()
S.view_settings.exposure=-.36;S.cycles.samples=5;S.cycles.use_denoising=True;S.cycles.max_bounces=2
if 'final' in sys.argv:
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Miyagi_V5.blend'))
 render(cams[0],740,1942)
 render(close,1050,1050)
 render(portrait,1600,1600)
elif 'hands' in sys.argv:
 for ob in S.objects:
  if ob.type!='CAMERA' and ob.name not in ['Hand.L','Cuff.001']:ob.hide_render=True
 for i,angle in enumerate([pi/2,0,-pi/2,1.05]):
  q=cam('Inspect'+str(i),angle,559,99)
  q.location+=V((113*k,-7*k,0))
  render(q,460,600)
elif 'bake' not in sys.argv:
 S.cycles.samples=6
 render(close,560,560)
 render(cams[0],400,1050)






# Bake evaluated surfaces for an independent solid union in figure space.
if 'bake' in sys.argv:
 import bmesh,pickle
 for o in list(S.objects):
  name=o.name.split('.')[0]
  if name in ('Satin filament','Parting stroke','遊び毛','Loose curl','前髪','Silk line','Glint','Fringe glimmer','跳ね毛','Nape','Lip cut','Nostril'):o.hide_render=True
  if name=='32 knife pleats':o.modifiers.clear()
  if name in ('V neck','Oxford','Silk','Knot','襟','Lapel','Flap','Welt'):
   for mod in o.modifiers:
    if mod.type=='SOLIDIFY':
     mod.thickness=k*(17 if name=='Lapel' else 11);mod.offset=-.82
  if o.type=='CURVE':
   o.data.resolution_u=5
   if name in ('Dart','Side panel','Centre back','Lapels • topstitch','Pocket stitch','Rear dart','Fold','Front seam','Waterline','Crease','Oxford piping','Heel seam','Stitch','Interphalangeal fold','Button stitches','Flap • seam','Flap • welt'):
    o.data.bevel_depth=max(o.data.bevel_depth,1.29*k)
   if name in ('Eyeliner','Canthus','Brow','Lash','Crease','Waterline'):
    for p in o.data.splines[0].bezier_points:p.radius=max(p.radius,1.46)
 group('Print supports')
 line('Forelock bridge',[(9,40,-8,4),(3,22,-10,3.6),(-19,17,-10,3.1),(-52,35,-12,3.15),(-65,62,-11,3.5),(-58,87,-12,4.8)],hair[2])
 for s in [-1,1]:
  for i in range(3):
   lock(mirror(s,[(49,84,-8,6),(64,115,-9+i*8,9),(67,151,-4+i*9,9),(58,186,2+i*8,7),(48,197-4*i,10+i*9,2.5)]),3,s*1.34)
 # beveled oval plinth with stepped rim
 loft('Oval',[(y,0,-20,w,h) for y,w,h in [(992,0,0),(992,121,96),(993,126,100),(997,129,103),(1001,130,104),(1002,131,105),(1004,135,109),(1006,137,111),(1017,137,111),(1021,133,107),(1021,0,0)]],sole,144,2)
 loft('Bead',[(1006,0,-20,135,109),(1008,0,-20,140,114),(1011,0,-20,140,114),(1012,0,-20,135,109)],welt,144,1)
 # lip groove cutter
 for s in [-1,1]:

  pts=[]
  for i in range(41):
   a=tau*i/40;x=24+6.8*sin(a);y=130.7+6.4*cos(a)
   pts.append((s*x,y,front(x,y)-1.85))
  line('Subtract iris',pts,lip,.94)
  ball('Subtract pupil',(s*24,130.1,front(24,130)-3.6),(2.9,3.8,1.9),lip)
 line('Subtract',[(x,164.9+.034*x*x,front(x,164.9+.034*x*x)-.12,1.54-.018*x*x) for x in range(-7,8)],lip)
 b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get()
 # carve grooves following the outside of the hair volume
 locks=[o.evaluated_get(dg) for o in S.objects if o.type=='MESH' and o.name.startswith(('絹','髪芯','Crown'))]
 def groove(path,angle):
  a=sin(angle);c=cos(angle);pts=[]
  for x,y in path:
   start=pos(x*c+120*a,y,x*a-120*c)
   hits=[r[1] for ob in locks if (r:=ob.ray_cast(start,(-a,c,0)))[0]]
   if not hits:continue
   p=min(hits,key=lambda p:(p-start).length)
   X,D,Z=p/k
   pts.append((X+.18*a,997-Z,D-.18*c))
  if len(pts)>4:
   line('Subtract hair',[(*p,.32+1.02*abs(sin(pi*i/(len(pts)-1)))**.5) for i,p in enumerate(pts)],lip)
 def sweep(A,angle):
  groove([(interp(A,y)[0],y) for y in range(A[0][0],A[-1][0]+1,3)],angle)
 for curve in [[(50,6),(70,2),(94,-4),(119,-18),(135,-32)],[(53,-3),(69,-15),(92,-26),(115,-32),(136,-34)],[(46,-6),(72,-31),(107,-41),(144,-40)],[(53,10),(75,22),(100,31),(111,35)],[(54,22),(75,35),(103,43),(142,41)]]:
  sweep(curve,0)
 for angle in [pi/2,-pi/2,pi]:
  for i in range(-3,4):
   x=i*15
   sweep([(43,int(x*.35)),(69,int(x*.82)),(101,x+3),(134,x+6),(165,int(x*.95)),(184,int(x*.78)-4)],angle)
 b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get()
 pieces=[];swatches=[];materials=[]
 def material_id(m):
  if m.name not in materials:materials.append(m.name)
  return materials.index(m.name)
 for o in S.objects:
  if o.hide_render or o.type not in ('CURVE','MESH'):continue
  ev=o.evaluated_get(dg);me=ev.to_mesh()
  bm=bmesh.new();bm.from_mesh(me)
  ed=[e for e in bm.edges if e.is_boundary]
  if ed and o.type=='MESH':
   bmesh.ops.holes_fill(bm,edges=ed,sides=0)
   bm.to_mesh(me)
  bm.free()
  P=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',P)
  P=P.reshape(-1,3)/k
  P[:,2]=997-P[:,2]
  me.calc_loop_triangles()
  T=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',T)
  idx=np.empty(len(me.loop_triangles),'i');me.loop_triangles.foreach_get('material_index',idx)
  swatches.append(np.asarray([material_id(m) for m in o.data.materials],dtype='i')[idx])
  pieces.append((o.name,P[:,[2,0,1]].copy(),T.reshape(-1,3)))
  ev.to_mesh_clear()
 with open('parts.bin','wb') as f:pickle.dump(pieces,f,protocol=5)
 with open('swatches.bin','wb') as f:pickle.dump((materials,swatches),f,protocol=5)
 print('Exported',len(pieces))




