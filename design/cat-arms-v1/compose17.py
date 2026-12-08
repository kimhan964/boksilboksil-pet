from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
P=Path(__file__).resolve().parent;B=P/'build';rows=json.loads((B/'after-render.json').read_text());actions=[r['requested'] for r in rows if r['file'].startswith('adult')];font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',16)
out=Image.new('RGB',(480*4,360*((len(actions)+3)//4)),'#fff8ee');d=ImageDraw.Draw(out)
for i,act in enumerate(actions):
 x=i%4*480;y=i//4*360;d.text((x+8,y+3),act+' | before / after',font=font,fill='#4a3a33')
 for j,age in enumerate(['adult','baby']):
  for k,tag in enumerate(['before-render','after-render']):
   im=Image.open(B/tag/(age+'_'+act+'.png')).convert('RGBA').crop((60,70,180,190)).resize((240,240),Image.Resampling.NEAREST)
   im=im.resize((160,160),Image.Resampling.NEAREST);out.paste(im,(x+85+k*170,y+23+j*166),im)
  d.text((x+5,y+90+j*166),age,font=font,fill='#4a3a33')
out.save(P/'render17.png');print('COMPOSE17',len(actions)*4,'cells')
