from pathlib import Path
import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;B=P/'build';font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',12)
sheet=Image.new('RGB',(2400,560),'#fff8ee');d=ImageDraw.Draw(sheet)
for row,tag in enumerate(['before','after']):
 records=json.loads((B/(tag+'-render.json')).read_text());images=[]
 for i,r in enumerate(records):
  raw=Image.open(B/(tag+'-render')/r['file']).convert('RGBA');im=Image.new('RGB',(400,515),'#fff8ee');dr=ImageDraw.Draw(im)
  for x in range(0,400,10):dr.line((x,35,x,515),fill='#eee8df')
  for y in [145,265,385,505]:dr.line((0,y,399,y),fill='#a5b9a3')
  im.paste(raw,(0,35),raw);dr.text((5,3),tag+' | adult / baby | t='+format(r['time'],'.3f')+'s',font=font,fill='#4a3a33');dr.text((5,19),'rows: none / cape / vest / sweater; restart at 3s',font=font,fill='#4a3a33');images.append(im)
 images[0].save(P/('smooth18_'+tag+'.webp'),save_all=True,append_images=images[1:],duration=[17,17,16]*60,loop=0,lossless=True,quality=100,method=4)
 # 50 fps GIF compatibility preview; WebP above preserves RGB exactly.
 selection=[images[min(179,round(i*60/50))] for i in range(150)]
 selection[0].save(P/('smooth18_'+tag+'.gif'),save_all=True,append_images=selection[1:],duration=20,loop=0,disposal=2,optimize=False)
 for col,i in enumerate(range(28,40)):
  r=records[i];raw=Image.open(B/(tag+'-render')/r['file']).convert('RGBA');x=col*200;y=row*280
  for xx in range(0,200,10):d.line((x+xx,y+30,x+xx,y+270),fill='#e5dfd5')
  for age in range(2):
   crop=raw.crop((age*200,0,age*200+200,120));sheet.paste(crop,(x,y+30+age*120),crop);d.line((x,y+140+age*120,x+199,y+140+age*120),fill='#7b987d')
  d.text((x+4,y+3),tag+' t='+format(r['time'],'.3f')+'s',font=font,fill='#4a3a33');d.text((x+4,y+17),'x='+format(r['actors'][0]['x'],'.3f')+' adult / baby',font=font,fill='#4a3a33')
sheet.save(P/'smooth18.png')
print('COMPOSE18 PASS 12 consecutive 60fps frames; 3-second before/after movies with outfits')
