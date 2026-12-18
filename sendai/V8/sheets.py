from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
root=Path(__file__).resolve().parent
def sheet(file,rows,size):
 out=Image.new('RGB',(len(rows[0])*size,len(rows)*(size+42)),(28,27,35))
 d=ImageDraw.Draw(out)
 font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',18)
 for j,row in enumerate(rows):
  for i,(n,title) in enumerate(row):
   x,y=i*size,j*(size+42)
   out.paste(Image.open(root/(n+'.png')).convert('RGB').resize((size,size),Image.Resampling.LANCZOS),(x,y+42))
   d.text((x+16,y+10),title,font=font,fill='#f8ced6' if 'V8' in title else '#eeeaf2')
 out.save(root/(file+'.jpg'),quality=95,subsampling=0)
sheet('V7_V8',[[('A','V7    /    460'),('C','V8    /    460')],[('B','V7    /    263'),('D','V8    /    263')]],440)
sheet('Blink',[[('Open','0.0'),('Half','0.5'),('Closed','1.0')]],320)
