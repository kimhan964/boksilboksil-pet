from PIL import Image,ImageDraw
from pathlib import Path
import json,numpy as np
B=Path('design/fennec-v1/outfits/build');rr=json.loads((B/'render-records.json').read_text())
for wave,name in [(False,'render_outfits.png'),(True,'render_wave.png')]:
 rows=2 if wave else 6;out=Image.new('RGB',(6*256,rows*280),'#fff8ed');d=ImageDraw.Draw(out)
 for r in rr:
  if (r['style']==0)!=wave:continue
  row=(0 if r['age']=='adult' else 1)*(1 if wave else 3)+(0 if wave else r['style']-1)
  col=int(r['requested'][4:])//3 if wave else ['idle','walk0','walk30','eat','sleep','home_tea'].index(r['requested'])
  im=Image.open(B/r['file']).convert('RGBA');im=im.crop((104,112,232,240)).resize((256,256),Image.Resampling.NEAREST);out.paste(im,(col*256,row*280+24),im);d.text((col*256+4,row*280+4),r['age']+' '+str(r['style'])+' '+r['requested']+' -> '+r['actual'],fill='black')
 out.save(B/name)

out=Image.new('RGB',(6*256,4*280),'#fff8ed');d=ImageDraw.Draw(out)
for si,sp in enumerate([4,6]):
 for ai,age in enumerate([2,0]):
  row=si*2+ai
  for style in [1,2,3]:
   for bi,suffix in enumerate(['_bare','']):
    f=B/'other-candidate'/f'{sp}_{age}_{style}_doze{suffix}.png'
    if not f.exists():continue
    im=Image.open(f).convert('RGBA');im=im.crop((96,100,240,244)).resize((256,256),Image.Resampling.NEAREST);col=(style-1)*2+bi
    out.paste(im,(col*256,row*280+24),im);d.text((col*256+4,row*280+4),('raccoon' if sp==4 else 'bear')+' '+('adult' if age==2 else 'baby')+' '+str(style)+(' bare' if bi==0 else ' clothed'),fill='black')
out.save(B/'render_outfits_raccoon_sleep.png')

short=json.loads((B/'short-render-records.json').read_text())
actions=list(dict.fromkeys(r['requested'] for r in short));out=Image.new('RGB',(10*256,len(actions)*280),'#fff8ed');d=ImageDraw.Draw(out)
for r in short:
 row=actions.index(r['requested']);col=(0 if r['age']=='adult' else 5)+r['column'];im=Image.open(B/r['file']).convert('RGBA').crop((88,96,232,240)).resize((256,256),Image.Resampling.NEAREST);out.paste(im,(col*256,row*280+24),im);d.text((col*256+4,row*280+4),r['age']+' '+('walk' if r['column']==0 else r['requested']+' '+str(r['index'])),fill='black')
out.save(B/'render_short_all.png')
