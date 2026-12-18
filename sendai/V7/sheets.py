from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
root=Path(__file__).resolve().parent
font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',30)
def sheet(name,views):
 out=Image.new('RGB',(len(views)*800,1600),'#ffffff')
 for j,version in enumerate(['V6','V7']):
  for i,(cam,crop) in enumerate(views):
   with Image.open(root.parent/version/(cam+'.png')) as im:
    assert im.size==(800,800)
    if crop:im=im.crop(crop).resize((800,800),Image.Resampling.LANCZOS)
    out.paste(im,(800*i,j*800))
  draw=ImageDraw.Draw(out)
  draw.rounded_rectangle((14,800*j+14,102,800*j+71),9,fill=['#505364','#87495a'][j])
  draw.text((37,800*j+21),version,font=font,fill='white')
 out.save(root/(name+'.png'))
 out.thumbnail((1440,1050),Image.Resampling.LANCZOS)
 out.save(root/(name+'.jpg'),quality=96)
sheet('V6_V7',[('Straight',None),('Oblique',None),('Low',None)])
sheet('Profile_comparison',[('Oblique',(292,260,736,704)),('Profile',(30,246,474,690)),('ClearOblique',(280,248,724,692))])
sheet('Shape',[('ClearOblique',None),('ClearProfile',None),('ClearFace',None)])
