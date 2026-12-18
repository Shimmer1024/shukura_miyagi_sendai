import pickle
from mathutils.bvhtree import BVHTree
S.view_settings.view_transform='Standard'
base,scale=np.load('scale.npy')
fac=200/199.75
materials,swatches=pickle.load(open('swatches.bin','rb'))
with b.data.libraries.load(os.path.abspath('Miyagi_V5.blend'),link=False) as (src,dst):
 dst.materials=[n for n in materials if n in src.materials]
for n in materials:
 o.data.materials.append(b.data.materials.get(n) or b.data.materials['青墨 1'])
parts=pickle.load(open('parts.bin','rb'))
verts=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',verts)
verts=verts.reshape(-1,3)/fac;verts[:,1]-=4
verts/=scale;verts[:,2]=base-verts[:,2]-.25/scale
indices=np.empty(len(o.data.loops),'i');o.data.loops.foreach_get('vertex_index',indices)
tri=indices.reshape(-1,3)
mids=verts[tri].mean(axis=1)
assign=np.zeros(len(tri),'i')
## closest material from each evaluated surface, in the same coordinate frame as the solid union
if os.path.exists('nearest.npz') and os.path.getmtime('nearest.npz')>os.path.getmtime('Miyagi_V5_200mm.stl'):
 assign=np.load('nearest.npz')['ids']
else:
 P=[];T=[];M=[];K=0
 for (n,p,t),ids in zip(parts,swatches):
  if n.startswith('Subtract'):continue
  P.append(p[:,[1,2,0]])
  T.append(t+K);K+=len(p)
  M.append(ids)
 P=np.vstack(P);T=np.vstack(T);M=np.concatenate(M)
 del parts,swatches
 lo=P[T,2].min(1);hi=P[T,2].max(1)
 for y0,y1 in zip([0,73,140,211,290,390,475,540,630,760,924],[73,140,211,290,390,475,540,630,760,924,1100]):
  sel=(lo<y1+5)&(hi>y0-5)
  p,idx=np.unique(T[sel],return_inverse=True)
  tree=BVHTree.FromPolygons(P[p].tolist(),idx.reshape(-1,3).tolist(),all_triangles=True)
  mask=(mids[:,2]>=y0)&(mids[:,2]<y1)
  near=np.fromiter((tree.find_nearest(pt)[2] for pt in mids[mask].tolist()),dtype='i')
  assign[mask]=M[sel][near]
  del tree
 print('Colours',len(materials),np.bincount(assign),flush=True)
 del P,T,M,lo,hi
 np.savez('nearest.npz',ids=assign)
x,d,y=mids.T
def accent(n,col):
 m=b.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=.32;bs.inputs['Metallic'].default_value=.38
 o.data.materials.append(m);return len(o.data.materials)-1
assign[y>992.6]=accent('Indigo lacquer',(.049,.061,.119))
assign[(y>1006)&(y<1011.5)]=accent('Champagne rim',(.55,.315,.14))
assign[(abs(x)<6.4)&(abs(y-165-.034*x*x)<1.31)&(d< -57)]=materials.index('唇')
o.data.polygons.foreach_set('material_index',assign)
o.data.update()
np.save('paint.npy',assign)
# Print colour is independent of the single connected triangle surface.
# Bake the eye paint from the orthographic unoccluded face, and use sewn coordinates for plaid.
def fabricmap():
 im=b.data.images.new('Woven indigo',width=512,height=1024,alpha=False)
 vv,uu=np.mgrid[0:1024,0:512].astype(float)
 h=630-(vv+.5)*190/1024
 u=(uu+.5)/512
 band=np.select([u<.17,u<.23,u<.5,u<.69,u<.76,u<.83],[0,1,2,1,0,1],default=0)
 row=np.select([h<476,h<492,h<511,h<521,h<532,h<566,h<577,h<587,h<594,h<606],[1,0,1,2,1,0,1,2,1,0],default=1)
 idx=np.minimum(3,band+row)
 idx[(u>=.83)&(u<.92)]=5
 idx[(abs(h-545)<1)|(abs(h-602)<1)]=4
 palette=np.array([b.data.materials['Check '+str(i)].diffuse_color[:] for i in range(6)])
 texels=palette[idx].astype('f')
 im.colorspace_settings.name='Non-Color'
 # Encoding to sRGB before packing into the embedded PNG
 texels[:,:,:3]=np.where(texels[:,:,:3]>.0031308,1.055*texels[:,:,:3]**(1/2.4)-.055,12.92*texels[:,:,:3])
 im.pixels.foreach_set(texels.ravel())
 im.file_format='PNG';im.pack()
 return im
# The original material colours remain available as solid-mode swatches.
inlay=b.data.images.load(os.path.abspath('Face_Inlay.png'));inlay.pack()
uv=o.data.uv_layers.new(name='Inlay & plaid')
coords=np.zeros((len(tri),3,2),'f')
face=(y>=97)&(y<174)&(abs(x)<43)&(d<-34)&np.isin(assign,[materials.index(n) for n in ('杏桃','耳廓','白瓷','睫','暮蓝','虹彩','唇')])
coords[face,:,0]=.5+verts[tri[face],0]/110
coords[face,:,1]=.5-(verts[tri[face],2]-137)/110
# Remove narrow outlines from the STL transfer for skin adjacent to the painted eye.
assign[face]=materials.index('杏桃')
eye=face&(abs(y-131)<7)&(abs(abs(x)-24)<13.2)
assign[eye]=materials.index('白瓷')
assign[eye&(((abs(x)-24)/7.6)**2+((y-130.4)/7.65)**2<1)]=materials.index('暮蓝')
assign[eye&(((abs(x)-24)/4)**2+((y-129.4)/5.25)**2<1)]=materials.index('睫')
assign[eye&(((x-21)**2+(y-127)**2)<3.25)]=materials.index('白瓷')
assign[face&(abs(abs(x)-25)<14)&(abs(y-124-.025*(abs(x)-26)**2)<1.7)]=materials.index('睫')
assign[face&(abs(abs(x)-23)<14)&(abs(y-109-.011*(abs(x)-23)**2)<1.15)]=materials.index('睫')
assign[face&(abs(x)<6)&(abs(y-165-.036*x*x)<.85)]=materials.index('唇')
def attach(mask,img,style):
 for code in np.unique(assign[mask]):
  mat=o.data.materials[code].copy();mat.name=style+' • '+mat.name
  t=mat.node_tree
  tex=t.nodes.new('ShaderNodeTexImage');tex.image=img;tex.location=(-220,-640)
  t.nodes.active=tex
  em=next(a for a in t.nodes if a.type=='BSDF_DIFFUSE')
  if style=='Porcelain':
   t.links.new(tex.outputs[0],em.inputs[0])
  else:
   adjust=t.nodes.new('ShaderNodeGamma');adjust.inputs[1].default_value=2.2
   adjust.location=(10,-610);t.links.new(tex.outputs[0],adjust.inputs[0])
   t.links.new(adjust.outputs[0],em.inputs[0])
  o.data.materials.append(mat)
  assign[mask&(assign==code)]=len(o.data.materials)-1
attach(face,inlay,'Porcelain')
plaid=np.isin(assign,[materials.index('Check '+str(i)) for i in range(6)])
p=verts[tri[plaid]]
width=74+26*(p[:,:,2]-452)/168
theta=np.arctan2(p[:,:,0]/width,(2-p[:,:,1])/(width-20))
height=p[:,:,2]+10*np.sin(theta)**2
dist=np.hypot(p[:,:,0]/width,(p[:,:,1]-2)/(width-20))
outer=dist.mean(axis=1)>.923
plaid[plaid]=outer
u=theta[outer]*32/tau
u-=np.round(u-u[:,0:1])
coords[plaid,:,0]=u
coords[plaid,:,1]=(630-height[outer])/190
attach(plaid,fabricmap(),'Tartan')
uv.data.foreach_set('uv',coords.ravel())
o.data.polygons.foreach_set('material_index',assign)
o.data.update()

# Smooth colour changes independently from the printable relief.
haircodes=[i for i,n in enumerate(materials) if n.startswith('青墨')]
hm=np.isin(assign,haircodes)&(y<215)
hs,ht=np.unique(tri[hm],return_inverse=True)
ht=ht.reshape(-1,3)
levels=np.array([.69,1.,1.1,.82,.76,1.4,.53,1.36])
hue=np.array([levels[int(materials[x][-1])] for x in assign[hm]])
degree=np.bincount(ht.ravel())
shade=np.bincount(ht.ravel(),np.repeat(hue,3))/degree
for _ in range(8):
 avg=shade[ht].mean(axis=1)
 shade=.22*shade+.78*np.bincount(ht.ravel(),np.repeat(avg,3))/degree
X,D,H=verts[hs].T
turn=np.arccos(np.clip((93-H)/66,0,1))
e=np.clip(turn/1.45,0,1)
a=np.arctan2(X-8*(1-e)**1.7,2-13*(1-e)**1.7-D)
theta=a-.47*(1-e)**2
for _ in range(5):
 theta=a-.47*(1-e)**2-.13*np.sin(2*theta+turn*1.9)-.05*np.sin(3*theta-turn)
theta+=.0016*(H-96).clip(0)*np.sin(a*4+.15)+.000011*(H-96).clip(0)**2
phase=22*theta+.56*np.sin(7*theta+turn*2)+.85*np.sin(3*theta-1.7*turn)
amp=np.clip((H-29)/14,0,1)*np.clip((165-H)/64,0,1)
shade*=1+amp*(.068*np.sin(phase)-.24*((1-np.cos(phase))*.5)**9+.075*np.sin(phase*3)+.042*np.sin(phase*5))
shade+=.14*np.exp(-((H-68+6*np.sin(3*a)) / 5)**2)*(.56+.44*np.sin(phase*2))
tints=np.ones(len(verts),dtype='f')
tints[hs]=shade
o.data.attributes.new('Silk',type='FLOAT',domain='POINT').data.foreach_set('value',tints)
hmat=b.data.materials.get('青墨 1').copy();hmat.name='Indigo • fibre'
nodes=hmat.node_tree.nodes;links=hmat.node_tree.links
em=next(a for a in nodes if a.type=='BSDF_DIFFUSE')
attr=nodes.new('ShaderNodeAttribute');attr.attribute_name='Silk';attr.location=(225,295)
mul=nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;mul.inputs[1].default_value=em.inputs[0].default_value
links.new(attr.outputs['Fac'],mul.inputs[2]);links.new(mul.outputs[0],em.inputs[0])
o.data.materials.append(hmat)
assign[hm]=len(o.data.materials)-1
o.data.polygons.foreach_set('material_index',assign)
o.data.update()

b.context.view_layer.objects.active=o
o.select_set(True)
b.ops.object.material_slot_remove_unused()

