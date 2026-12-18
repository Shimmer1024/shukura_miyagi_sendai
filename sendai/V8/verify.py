import bpy as b,numpy as np,struct,json
from pathlib import Path
root=Path(__file__).resolve().parent
h=b.data.objects['Sendai • smile']
eye=b.data.objects['Eyelids']
def curve(o,key):
 ad=o.data.shape_keys.animation_data
 bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
 fc=next(f for f in bag.fcurves if key in f.data_path)
 return np.array([fc.evaluate(i) for i in range(1,1141)])
w=curve(h,'Expression')
p,q=[np.array([v.co[:] for v in a.data])*1000 for a in h.data.shape_keys.key_blocks]
d=np.linalg.norm(q-p,axis=1)
mask=(p[:,2]<=834*.1986)|(np.abs(p[:,0])>4.4)
assert max(d[mask])<.0001
result=dict(frames=len(w),max_expression=float(max(w)),max_motion_mm=float(max(d)*max(w)),max_outside_mm=float(max(d[mask])*max(w)),protected=int(mask.sum()))
data=(root/'../../anime/V2/Sendai_V7.vmd').read_bytes()
offset=54+111*struct.unpack_from('<I',data,50)[0]
assert data[offset:offset+4]==bytes(4)
keys=[]
for name in ('Blink.L','Blink.R'):
 vals=curve(eye,name)
 assert min(vals)>=-1e-5 and max(vals)<=1.00001
 for f,v in enumerate(vals):
  keys.append(struct.pack('<15sIf',name.encode(),f,v))
out=root/'Sendai_V8.vmd'
out.write_bytes(data[:30]+b'Sendai V8'.ljust(20,b'\0')+data[50:offset]+struct.pack('<I',len(keys))+b''.join(keys)+data[offset+4:])
r=out.read_bytes()
assert r[50:offset]==data[50:offset] and list(struct.iter_unpack('<15sIf',r[offset+4:-16]))==[struct.unpack('<15sIf',k) for k in keys]
result['vmd_eye_samples']=len(keys)
print(result,flush=True)
(root/'check.json').write_text(json.dumps(result,indent=2))
