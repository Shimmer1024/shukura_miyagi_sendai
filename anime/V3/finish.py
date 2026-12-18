import sys,subprocess as sp,os,time
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
N=int(sys.argv[1]) if len(sys.argv)>1 else 960
output='危险派对_V3.mp4' if N==960 else 'Preview.mp4'
if N==960:
 while True:
  count=sum(1 for p in Path('frames').glob('????.png') if p.stat().st_size>10000)
  if count>=N:break
  if Path('pause.txt').exists():sys.exit('Paused')
  time.sleep(15)
for i in range(1,N+1):
 assert Path('frames/%04d.png'%i).is_file(),i
fade=',fade=t=out:st=31.46:d=0.54' if N==960 else ''
graph="[0:v]format=gbrp,split[scene][high];[high]scale=480:270,lutrgb=r='max(0,val-183)*3':g='max(0,val-183)*3':b='max(0,val-183)*3',gblur=sigma=4.2,scale=1920:1080,format=gbrp[haze];[scene][haze]blend=all_mode=screen:all_opacity=0.23,scale=1920:1080:out_color_matrix=bt709,format=yuv420p"+fade+"[v]"
args=['ffmpeg','-hide_banner','-loglevel','warning','-y','-filter_complex_threads','6','-framerate','30','-start_number','1','-i','frames/%04d.png','-i','Music.m4a','-filter_complex',graph,'-map','[v]','-map','1:a:0','-t',str(N/30),'-c:v','libx264','-threads','10','-preset','fast','-crf','14','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-c:a','copy','-movflags','+faststart','-metadata','title=Miyagi × Sendai | 危险派对','encode.part.mp4']
sp.run(args,check=True)
os.replace('encode.part.mp4',output)
sp.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,avg_frame_rate,nb_frames,duration',output],check=True)




