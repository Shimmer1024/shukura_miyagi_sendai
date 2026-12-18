from pathlib import Path
import runpy,numpy as np
m=runpy.run_path('../../skills_and_workflow/blender_mmd_tools/mmd_tools/core/vmd/__init__.py')
for path in Path('.').glob('*.vmd'):
 c=m['File']();c.load(filepath=str(path))
 for n,keys in c.boneAnimation.items():
  if n[:-1] not in ('arm','elbow','hand','bend'):continue
  q=np.array([a.rotation for a in keys]);delta=np.degrees(2*np.arccos(np.clip(abs(np.sum(q[:-1]*q[1:],axis=1)),0,1)))
  print(path,n,round(max(delta),1),np.argmax(delta)*2+1,'hug',round(max(delta[287:381]),2),np.argmax(delta[287:381])*2+575)
 for n,keys in c.shapeKeyAnimation.items():print(n,len(keys),[(i,keys[i-1].weight) for i in [640,667,797,817,829,952]])
