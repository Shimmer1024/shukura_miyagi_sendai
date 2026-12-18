def Z(a):return Q((0,0,1),radians(a))
def Y(a):return Q((0,1,0),radians(a))
def X(a):return Q((1,0,0),radians(a))
def ease(u):
 u=max(0,min(1,u));return u*u*(3-2*u)
def path(t,keys):
 for n,(h,*a) in enumerate(keys[1:]):
  if t<=h:
   k,*z=keys[n];u=ease((t-k)/(h-k));return [i+(j-i)*u for i,j in zip(z,a)]
 return keys[-1][1:]
# Coordinates in mm. Facing is measured from the audience.
marks=[(-1,29,0,-82),(2.7,30,0,-79),(4.8,50,-23,-35),(7,0,-67,-6),(9.4,-61,-17,-22),(11.6,-56,-1,-55),(13.8,-43,0,-86),(15.9,-37,0,-89),(17.4,-43,0,-87),(19,-57,12,-60),(21,0,65,-2),(23.6,77,4,8),(25,84,0,0),(30,84,0,0),(32,72,8,35),(34,62,2,79),(36,31,-2,90),(37.5,20.6,-.7,90),(41,20.6,-.7,90),(42.6,34,-.7,90),(43,39,-.7,90),(45,70,0,41),(47,80,0,8),(50,83,0,0),(54,76,-6,7),(57,67,0,60),(59,64,0,80),(61,67,0,66),(63,60,0,30),(65,52,0,28),(70,52,0,28)]
def formation(t,D):
 x,y,a=path(t,marks)
 spin=360*(ease((t-25.65-.68*(D==1))/3.08)+ease((t-70)/3)+ease((t-93-0.55*D)/3)+ease((t-127)/3))
 return V((x*D,y*D,0)),(spin-a)*D
# shoulder elevation, arc towards front, elbow flexion, hinge plane, wrist
poses=dict(
 low=(9,17,13,0,1),trail=(23,-26,18,-9,8),open=(78,6,9,5,-8),wing=(56,8,16,19,-13),
 sky=(139,12,14,28,8),up=(121,15,48,56,-10),wave=(67,12,77,69,16),
 curl=(33,39,113,21,14),heart=(28,68,106,-25,6),fold=(42,65,79,-47,-5),
 point=(79,79,13,0,3),reach=(61,78,19,-10,10),offer=(37,68,44,0,-12),
 crown=(109,35,69,22,10),sweep=(57,53,28,-10,-6),drop=(24,55,16,2,-16),
 frame=(59,42,80,25,16),jazz=(82,31,68,54,-15),bend=(21,-15,76,-15,10),
 high=(112,54,26,24,-7),side=(92,4,9,0,12))
# outside and inside arm tracks
phrases=[
'low.low trail.low drop.curl heart.low wing.offer open.reach sky.drop wave.heart',
'heart.fold frame.curl sweep.wing trail.open low.point bend.offer curl.low sky.reach',
'wing.point trail.reach open.offer wave.drop frame.low curl.heart heart.fold wing.wing',
'side.side sky.up crown.crown heart.heart low.trail wing.wing open.open curl.curl',
'wave.heart wing.offer trail.reach low.point bend.offer wing.low heart.low heart.heart',
'trail.trail wing.offer wave.curl side.wing sky.drop wave.heart fold.heart curl.frame',
'point.wing sweep.open curl.wave drop.up heart.crown wing.frame open.wing wave.low',
'low.offer trail.reach wing.point high.offer wave.low curl.heart low.reach open.sweep',
'wing.drop frame.curl heart.fold frame.curl sweep.point open.open wing.wing heart.heart',
'low.trail trail.low open.wing sky.wave crown.curl heart.low wing.offer low.reach',
'trail.offer wing.low heart.heart curl.low open.drop wave.offer side.reach frame.low',
'heart.curl heart.fold reach.sweep high.wing wave.wave curl.curl low.low wing.trail',
'side.open up.wave heart.fold drop.wing sweep.heart open.curl wing.low trail.trail',
'heart.low wave.drop sky.offer open.wing wing.low curl.heart heart.fold sweep.drop',
'wave.wing high.curl wing.offer low.point trail.reach wing.offer open.reach sky.drop',
'wing.offer heart.curl fold.heart sweep.wing point.open frame.wave sky.sky curl.curl',
'low.trail wing.wing open.open wave.heart up.curl heart.fold frame.low wing.offer',
'trail.point low.reach wing.offer wave.drop open.low sky.offer crown.bend wave.curl',
'wing.heart wing.heart wing.heart wing.heart wing.heart wing.heart wing.heart wing.heart']
seq=[a.split('.') for p in phrases for a in p.split()]
def gesture(t,i,D):
 t=max(0,min(t,65))
 if 2<t<11 or 43<t<54 or 86<t<93 or 122<t<127:
  t-=.45*(D==1)*min(1,min(abs(t-h) for h in (2,11,43,54,86,93,122,127))*2)
 u=int(t);f=ease(t-u)
 def pick(j):
  p=seq[min(j,len(seq)-1)]
  if 43<=j<55 and D==1:p=p[::-1]
  replies={
   1:'bend.low',2:'heart.offer',3:'wave.drop',4:'high.sweep',5:'wing.curl',6:'low.frame',7:'trail.bend',
   8:'crown.curl',9:'wave.low',10:'wing.drop',11:'curl.offer',12:'trail.sweep',13:'open.reach',
   14:'wing.reach',15:'wave.reach',16:'sky.reach',17:'wing.reach',18:'trail.offer',19:'heart.low',
   20:'curl.bend',21:'low.trail',22:'frame.curl',23:'wave.wing',24:'high.open',
   25:'jazz.wave',26:'heart.curl',27:'trail.low',28:'wing.offer',29:'side.wing',30:'high.wave',
   46:'offer.frame',47:'up.sweep',48:'wave.heart',49:'curl.drop',50:'wing.frame',51:'high.sweep',
   52:'crown.curl',53:'wave.open',54:'side.wing'}
  if j in replies:
   p=replies[j].split('.')
   if D==1 and (j<12 or 20<=j<25 or 46<=j<=52):p=p[::-1]
  return poses[p[i]]
 return [a+(z-a)*f for a,z in zip(pick(u),pick(u+1))]
def dance(t,D):
 center,yaw=formation(t,D);R=Z(yaw)
 u=min(t,65);end=ease((65-t)/2)
 hug=ease((t-34)/3.5)*ease((44-t)/3)
 wrap=ease((t-32)/2.65)*ease((46-t)/2.6)
 end*=1-hug
 w=pi*u;beat=cos(2*w);sw=sin(w*.5+.25*D)
 lean=sin(w*.5-.4)*end
 # Travel step, alternating planted feet
 local=V((5.6*sw,1.6*sin(w),-4.6-2*beat-1.3*cos(w)))*end+V((1*D,0,-3))*(1-end)
 if 111<t<116:local.z-=6*sin(pi*(t-111)/5)**2
 if 136<t<144 and D==1:local.z-=7*sin(pi*(t-136)/8)**2
 offset=center+R@local.lerp(V((0,0,-2+.65*sin(w*.5))),hug)
 front=0
 P={'root':R}
 twist=10*sin(w*.5+.8)*end
 bow=5*sin(w+.15)*end
 if 136<t<144:bow+=(-18 if D<0 else 22)*sin(pi*(t-136)/8)**2
 P['chest']=Z(twist)@Y(6*lean)@X(-bow)
 P['head']=Z(-twist*.68+8*sin(w*.25+.75)*end+9*D*(1-end))@Y(-4*lean+4*D*cos(w)*end)@X(3*beat*end+bow*.33)
 P['chest']=P['chest'].slerp(Y(2.7)@X(6.2+.7*sin(w*.5)),hug)
 P['head']=P['head'].slerp(Y(12)@Z(14)@X(1+sin(w*.55)),hug)
 meet=ease((t-11.6)/2)*ease((19.2-t)/1.85)
 if meet:
  P['chest']=P['chest'].slerp(Y(3*sin(w*.5))@X(3*sin(w*.5+.9)),meet)
  P['head']=P['head'].slerp(Y(-6*cos(w*.5))@X(4*cos(w*.5+.4))@Z(5*D),meet)
 # answering accents and the counterbalance
 accent=ease((t-1)/1.8)*ease((10-t)/2)+ease((t-20)/2)*ease((26-t)/2)+ease((t-46)/1.5)*ease((54-t)/1.7)
 P['chest']=P['chest']@Y(6*D*accent*cos(.5*w))@X(4*accent*sin(w-.5))
 P['head']=P['head']@Z(13*accent*sin(w*.5+.6))@Y(-5*D*accent*cos(.5*w-.55))
 P['hair']=X(5+5*sin(w-.6)*end)@Y(-7*sin(.5*w-.9)*end)@Z(4*lean)
 P['skirt']=Y(1.8*sw*end)@Z(3.5*sin(w*.5-.7)*end)@X(-1.5)
 for h in range(8):
  a=h*pi/4
  flare=6.8-8*hug+end*(2+1.4*sin(w-.6+h*pi*.25)+6*exp(-((t-27.6)/1.1)**2))
  P['panel'+str(h)]=Q((sin(a),-cos(a),0),radians(flare))

 for d,k in [(-1,'R'),(1,'L')]:
  A,H,B,C,W=gesture(t,0 if d==D else 1,D)
  P['arm'+k]=Z(-d*H)@Y(-d*A)
  P['elbow'+k]=Q((-cos(radians(C)),-d*sin(radians(C)),0),radians(B))
  P['hand'+k]=X(W+6*sin(w-.6)*end)@Y(d*9*cos(w-.6)*end)@Z(d*(14+13*sw))
  if wrap>0:
   # The high and low arms run on separate paths around the partner
   high=D==1
   close=ease((t-36.4)/1.1)*ease((42-t)/1.0)
   tr=P['chest'];spread=1-close
   A=V((0,0,105))+tr@V((15*d,0,42))
   target=V((d*((32 if high else 28)+10*spread)-1,-28 if high else -25,158 if high else 131))
   aa=V((d*3,-.3,-26))
   arm=aa.rotation_difference(tr.inverted()@(target-A))
   B=A+tr@arm@aa
   bb=V((3*d,-.7,-25))
   fore=bb.rotation_difference(tr.inverted()@(V((d*((25.8 if high else 20.4)+18*spread)-2,-51,152 if high else 119))-B))
   C=B+tr@fore@bb
   palm=V((d,-1,-16)).rotation_difference(tr.inverted()@(V((d*((11 if high else 6)+22*spread)-2,(-52.6 if high else -60.5)-9*spread,146 if high else 116))-C))
   palm=palm@Z(56*d*close)
   P['arm'+k]=P['arm'+k].slerp(arm,wrap)
   P['elbow'+k]=P['elbow'+k].slerp(arm.inverted()@fore,wrap)
   P['hand'+k]=P['hand'+k].slerp(fore.inverted()@palm,wrap)
  coll=Y(-d*min(15,A*.115)*(1-wrap)-d*wrap*(5 if D==1 else 2))
  P['collar'+k]=coll
  P['arm'+k]=coll.inverted()@P['arm'+k]
  P['bend'+k]=Q().slerp(P['elbow'+k],.5)
  if meet and d==-D:
   # Meet at a common moving plane. Solve shoulder and elbow, then orient the palm.
   tr=P['chest'];coll=P['collar'+k]
   A=offset+R@(V((0,0,105))+tr@(V((6*d,0,42))+coll@V((9*d,0,0))))
   rise=ease((t-13.5)/2.4)*ease((18.4-t)/2.3)
   gap=4.65+17*(1-ease((t-12.48)/1.13)*ease((18.52-t)/1.22))
   C=V((-D*gap,-15+4*sin(w*.5),127+32*rise))
   axis=(C-A).normalized();length=min(51.25,(C-A).length)
   along=(length**2+685.09-634.49)/(2*length)
   pole=V((0,-.45,-1));pole=(pole-axis*pole.dot(axis)).normalized()
   B=A+axis*along+pole*sqrt(max(.01,685.09-along**2))
   arm=V((3*d,-.3,-26)).rotation_difference((R@tr@coll).inverted()@(B-A))
   fore=V((3*d,-.7,-25)).rotation_difference((R@tr@coll).inverted()@(C-B))
   tip=V((D*.314,-.32+.2*rise,1)).normalized();normal=V((D,0,0));normal=(normal-tip*normal.dot(tip)).normalized()
   x=-d*normal;z=-tip;goal=Matrix((x,z.cross(x),z)).transposed().to_quaternion()
   wrist=(R@tr@coll@fore).inverted()@goal
   P['arm'+k]=P['arm'+k].slerp(arm,meet)
   P['elbow'+k]=P['elbow'+k].slerp(arm.inverted()@fore,meet)
   P['bend'+k]=Q().slerp(P['elbow'+k],.5)
   P['hand'+k]=P['hand'+k].slerp(wrist,meet)
  # Lag the longer strands by a fraction of a beat
  flick=exp(-((t-27.8)/1.18)**2)
  P['locks'+k]=X(3+2.5*sin(w-.7)*end+(16*wrap if D==1 else 0))@Y((3.7*sin(.5*w-.9)+d*1.7*sin(w-.4))*end)@Z(-D*9*flick)
  P['tips'+k]=X((4+3*sin(w-1.4))*end+(12*wrap if D==1 else 0))@Y(4.5*sin(.5*w-1.5)*end)@Z(-D*9*flick)
  if D==1:P['coat'+k]=X(-2-1.2*sin(w-.7)*end)@Y(-d*(1.3+2.6*flick+.85*sin(w*.5))*end)
  # World-space stance targets with analytic two-link IK
  q=t+(d==1);i=floor(q/2)*2-(d==1);a=t-i
  def foot(h):
   pos,ang=formation(h,D)
   return pos+Z(ang)@V((d*(13+4*sin(h*pi/4)),5*cos(h*pi/4),7))
  target=foot(i)+ (foot(i+2)-foot(i))*ease(a-1)
  lift=sin(pi*max(0,a-1))**2*end
  kick=(int(i)%8 in (2,6)) and (23<t<32 or 43<t<56 or 87<t<99 or 123<t<135)
  target=target.lerp(center+R@V((d*10,1,7)),hug)
  target+=R@V((d*3*lift,(-21 if kick else -4)*lift,(12 if kick else 6)*lift))
  # Pivot steps keep the supporting foot directly below the body on fast crossings
  delta=R.inverted()@(target-offset)-V((7*d,0,88))
  delta.x=max(-21,min(21,delta.x));delta.y=max(-29,min(29,delta.y))
  lim=sqrt(max(1,80.98**2-delta.z**2));fac=min(1,lim/max(.001,hypot(delta.x,delta.y)));delta.x*=fac;delta.y*=fac
  L=min(80.99,delta.length);axis=delta.normalized()
  pole=V((d*.14,-1,0));pole=(pole-axis*pole.dot(axis)).normalized()
  along=(L*L+41**2-40**2)/(2*L)
  knee=axis*along+pole*sqrt(max(0,41**2-along**2))
  front=max(front,-knee.y)
  hip=V((0,0,-1)).rotation_difference(knee)
  shin=V((-d,0,-40)).rotation_difference(delta-knee)
  for h in ([5,4] if d<0 else [7,0]):
   a=h*pi/4
   push=max(0,knee.x*cos(a)+knee.y*sin(a)-6)
   P['panel'+str(h)]=P['panel'+str(h)]@Q((sin(a),-cos(a),0),radians(min(22,1.38*push)))
  P['hip'+k]=hip;P['knee'+k]=hip.inverted()@shin
  P['foot'+k]=shin.inverted()@Z(6*d)@X(lift*(-16 if kick else 9))
 for h in [5,7]:
  a=h*pi/4;P['panel'+str(h)]=P['panel'+str(h)]@Q((sin(a),-cos(a),0),radians(max(0,min(8,(front-8)*.6))))
 P['panel6']=P['panel6']@X(-max(0,min(21,(front-7)*1.02)))
 return offset,P
# shot, subject (zero = pair), camera distance, azimuth, target height, crane height
shots=[
(-1,0,615,348,-13,9,102,146,128,173),
(5,0,656,621,12,-11,99,100,172,125),
(10,-1,322,291,8,-4,148,159,176,161),
(12,0,486,362,7,-11,139,148,157,165),
(18,0,646,790,4,-20,100,94,151,281),
(24,0,705,647,-14,10,101,100,191,112),
(30,0,582,466,10,-9,111,132,125,139),
(34,0,530,326,-12,17,124,149,143,167),
(38,0,246,274,-37,-10,160,153,168,161),
(41,0,398,628,-16,15,136,102,151,143),
(46,1,311,250,11,-8,150,156,162,173),
(49,0,690,639,-11,8,103,102,143,193),
(55,0,476,392,15,-9,135,148,145,165),
(61,0,582,641,10,-6,101,101,127,133),
(67,)]
def camera(t):
 for j,k in enumerate(shots[:-1]):
  if t<shots[j+1][0]:break
 h,who,*vals=k;u=(t-h)/(shots[j+1][0]-h);u=.45*u+.55*ease(u)
 dist,angle,z,height=[i+(q-i)*u for i,q in zip(vals[::2],vals[1::2])]
 p=formation(t,who)[0] if who else V((0,0,0))
 cam.location=(p+Z(angle)@V((0,-dist,height)))*.001
 cam.rotation_euler=((p+V((0,0,z)))*.001-cam.location).to_track_quat('-Z','Y').to_euler()
 dof=cam.data.dof
 dof.focus_distance=(hypot(dist,height-z)-(14 if who else 5))*.001
 dof.aperture_fstop=5+14*max(0,min(1,(530-dist)/310))
 dof.keyframe_insert('focus_distance',frame=f);dof.keyframe_insert('aperture_fstop',frame=f)
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
def beat(f):return ((f-1)/30-.215)*1.75

cam=s.camera
for f in range(1,961):camera(beat(endtime(f)))
for rig in [o for o in s.objects if o.type=='ARMATURE']:
 D=1 if rig.name.startswith('Sendai') else -1
 from collections import defaultdict
 values=defaultdict(list)
 for f in range(1,961,2):
  off,P=dance(beat(endtime(f)),D)
  for n,r in P.items():
   if n.startswith('panel'):
    a=int(n[-1])*pi/4
    axis=V((sin(a),-cos(a),0));u=V((cos(a),sin(a),0))
    angle=r.angle*(1 if r.axis.dot(axis)>0 else -1)
    theta=angle*.38;dr=19*(sin(angle)-sin(theta))+17*(cos(angle)-cos(theta))
    loc=(u*dr+V((0,0,-1.65*max(0,angle))))*.001
    values[(n,'location')].append((f,loc))
    r=Q(axis,theta)
   if n=='root':values[(n,'location')].append((f,off*.001))
   vals=values[(n,'rotation_quaternion')]
   if vals and vals[-1][1].dot(r)<0:r.negate()
   vals.append((f,r))
 for fc in fcset(rig):
  if not fc.data_path.startswith('pose.bones'):continue
  n=fc.data_path.split('"')[1];prop=fc.data_path.split('.')[-1]
  if (n,prop) in values:write(fc,0,[(f,q[fc.array_index]) for f,q in values[(n,prop)]])


