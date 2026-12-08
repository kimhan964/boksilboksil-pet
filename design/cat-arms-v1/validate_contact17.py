from pathlib import Path
import json,numpy as np,hashlib,statistics
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;B=P/'build'
data=json.loads((B/'contact.json').read_text());out={}
for name,frames in data['tracks'].items():
 groups={};projected={};items=[]
 for r in frames:
  im=np.array(Image.open(B/r['file']).convert('RGBA'));x,y=r['support'];lo=max(0,int(np.floor(r['roi'][0])));hi=min(im.shape[1],int(np.ceil(r['roi'][1])));top=max(0,int(np.floor(y))-2);bot=min(im.shape[0],int(np.ceil(y))+2)
  ay,ax=np.where(im[top:bot,lo:hi,3]>=128);assert len(ay),(name,r)
  bottom=ay.max();gpu=float((ax[ay==bottom]+lo).mean());groups.setdefault(r['segment'],[]).append(gpu);projected.setdefault(r['segment'],[]).append(x);items.append({'cel':r['cel'],'gpu_x':gpu,'projected_x':x})
 out[name]={'projected_slip_px':max(max(a)-min(a) for a in projected.values()),'gpu_slip_px':max(max(a)-min(a) for a in groups.values()),'items':items}

before=json.loads((B/'before-measure.json').read_text());after=json.loads((B/'after-measure.json').read_text());speeds={}
for old,new in zip(before,after):
 assert old['id']==new['id'] and old['age']==new['age']
 assert abs(old['speed_px_s']-new['speed_px_s'])<.02 and old['cycle_s']==new['cycle_s']
 if old['id']!=8:assert old==new
 else:speeds[old['age']]={'before_px_s':old['speed_px_s'],'after_px_s':new['speed_px_s'],'cycle_s':new['cycle_s']}
q={'status':'PASS' if all(max(r['projected_slip_px'],r['gpu_slip_px'])<=3.00001 for r in out.values()) else 'FAIL','speed':speeds,'stance':out,'threshold_px':3,'other_species_measurements_unchanged':True}
(B/'speed-validation.json').write_text(json.dumps(q,indent=2))
print(q['status'],speeds,{k:{a:v for a,v in r.items() if a!='items'} for k,r in out.items()})
