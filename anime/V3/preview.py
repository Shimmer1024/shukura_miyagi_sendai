from PIL import Image
from pathlib import Path
frames=[74,146,212,275,410,660,689,810,941]
sheet=Image.new('RGB',(1936,1096),'#0a0715')
for j,i in enumerate(frames):
 with Image.open(f'frames/{i:04}.png') as im:
  sheet.paste(im.convert('RGB').resize((640,360),Image.Resampling.LANCZOS),(4+j%3*644,4+j//3*364))
sheet.save('Preview.jpg',quality=95,subsampling=0)


