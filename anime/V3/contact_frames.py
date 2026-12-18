import os,sys,bpy as b,time,statistics
s=b.context.scene
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.samples=48;s.cycles.denoiser='OPTIX'
s.cycles.adaptive_threshold=.05
s.cycles.max_bounces=2;s.cycles.glossy_bounces=1
s.render.resolution_percentage=100
s.render.use_persistent_data=True;s.render.image_settings.compression=8
s.render.filepath='//frames/'
s.render.use_simplify=True;s.render.simplify_subdivision_render=1
s.cycles.use_animated_seed=False
s.render.fps=30
s.render.film_transparent=False
s.frame_set(1)

folder=sys.argv[-1]
preview=folder!='frames'
s.cycles.samples=12 if preview else 96
s.cycles.adaptive_threshold=.075 if preview else .03
s.cycles.max_bounces=4;s.cycles.glossy_bounces=2
s.render.simplify_subdivision_render=1 if preview else 2
s.render.resolution_percentage=64 if preview else 100

if folder=='trial':s.render.resolution_percentage=70;s.cycles.samples=28
os.makedirs(folder,exist_ok=True)
cost=[]
for f in [*range(619,650),*range(709,737)]:
 if os.path.exists('pause.txt'):break
 path=os.path.abspath(folder+'/%04d.png'%f)

 if os.path.exists('samples.txt'):s.cycles.samples=int(open('samples.txt').read())
 s.frame_set(f);s.render.filepath=path+'.part.png'
 start=time.time()
 b.ops.render.render(write_still=True)
 os.replace(s.render.filepath,path)
 cost.append(time.time()-start)
 print('FRAME',f,round(cost[-1],2),'recent mean',round(statistics.mean(cost[-30:]),2),flush=True)



