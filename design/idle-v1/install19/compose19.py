from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,numpy as np
P=Path(__file__).resolve().parent
ids=json.loads((P.parent/'manifest.json').read_text())['species']
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',14)
def compose(name,rows,cols):
 out=Image.new('RGB',(256*len(cols),248*len(rows)), 'white');d=ImageDraw.Draw(out)
 for j,key in enumerate(rows):
  for i,(title,tag,suffix) in enumerate(cols):
   im=Image.open(P/'renders'/tag/(key+'-'+suffix+'.png')).convert('RGB')
   out.paste(im,(i*256,j*248+24));d.text((i*256+5,j*248+4),key+' '+title,font=font,fill='black')
 out.save(P/name);return out
def main():
 rows=[s+'-'+age for s in ids for age in ['adult','baby']]
 im=compose('render_idle.png',rows,[('installed','baseline','zero'),('new frame0','candidate','zero'),('breath max','candidate','breath')])
 out=compose('render_outfits.png',rows,[('cape','candidate','outfit1'),('vest','candidate','outfit2'),('sweater','candidate','outfit3')])
 tr=compose('render_transition.png',rows,[(str(i)+(' idle' if i==0 else ' walk'),'candidate','transition'+str(i)) for i in range(6)])
 for name,image in [('idle',im),('outfits',out),('transition',tr)]:
  for g in range(4):image.crop((0,g*8*248,image.width,(g+1)*8*248)).save(P/(name+'-review-'+str(g)+'.png'))
 stats={}
 for key in rows:
  x=np.array(Image.open(P/'renders/baseline'/(key+'-zero.png'))).astype(int)
  y=np.array(Image.open(P/'renders/candidate'/(key+'-zero.png'))).astype(int)
  z=np.array(Image.open(P/'renders/candidate'/(key+'-breath.png'))).astype(int)
  stats[key]={'frame0_different_pixels':int(np.any(x!=y,axis=-1).sum()),'frame0_max_channel_error':int(np.abs(x-y).max()),'breath_different_pixels':int(np.any(y!=z,axis=-1).sum())}
 (P/'render-pixel-checks.json').write_text(json.dumps(stats,indent=2))
 print('COMPOSE PASS',len(rows),'rows', 'GPU zero max',max(x['frame0_max_channel_error'] for x in stats.values()))
if __name__=='__main__':main()
