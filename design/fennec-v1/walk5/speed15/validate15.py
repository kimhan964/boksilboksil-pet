from pathlib import Path
import json,numpy as np,hashlib,statistics
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;B=P/'build'
data=json.loads((B/'render.json').read_text());out={}
for name,frames in data['tracks'].items():
 groups={};projected={};items=[]
 for r in frames:
  im=np.array(Image.open(B/r['file']).convert('RGBA'));x,y=r['support'];lo=max(0,int(np.floor(r['roi'][0])));hi=min(im.shape[1],int(np.ceil(r['roi'][1])));top=max(0,int(np.floor(y))-2);bot=min(im.shape[0],int(np.ceil(y))+2)
  ay,ax=np.where(im[top:bot,lo:hi,3]>=128);assert len(ay),(name,r)
  bottom=ay.max();gpu=float((ax[ay==bottom]+lo).mean());groups.setdefault(r['segment'],[]).append(gpu);projected.setdefault(r['segment'],[]).append(x);items.append({'cel':r['cel'],'gpu_x':gpu,'projected_x':x})
 out[name]={'projected_slip_px':max(max(a)-min(a) for a in projected.values()),'gpu_slip_px':max(max(a)-min(a) for a in groups.values()),'items':items}
before=json.loads((B/'before.json').read_text());after=json.loads((B/'after.json').read_text());speeds={}
for age in ['adult','baby']:
 refs=[r for r in before if r['age']==age and r['id']!=5];target=statistics.median(r['formula_px_s'] for r in refs);r=next(r for r in after if r['age']==age and r['id']==5)
 assert abs(r['speed_px_s']-target)<.01
 assert abs(r['cycle_s']-1.4666666666667)<.001 and r['cycle_s']>=.9
 assert min(z['cycle_s'] for z in refs)<=r['cycle_s']<=max(z['cycle_s'] for z in refs)
 speeds[age]={'measured_px_s':r['speed_px_s'],'target_px_s':target,'cycle_s':r['cycle_s']}
for old,new in zip(before,after):
 if old['id']!=5:assert old==new,(old['species'],old['age'])
W=300;H=355;sheet=Image.new('RGB',(W*12,H),'#fff8ee');d=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',13)
for i,r in enumerate(data['strip']):
 im=Image.open(B/r['file']).convert('RGBA');sheet.paste(im,(i*W,40),im)
 for y in [170,310]:d.line((i*W,y,i*W+W-1,y),fill='#a6b9a3',width=1)
 d.text((i*W+7,4),f"t={r['time']:.2f}s  fox x={r['fox_x']:.2f}",font=font,fill='#4a3a33');d.text((i*W+7,21),f"raccoon x={r['raccoon_x']:.2f}",font=font,fill='#4a3a33')
sheet.save(P/'speed_compare.png',optimize=True)
q={'status':'PASS' if all(max(r['projected_slip_px'],r['gpu_slip_px'])<=3.00001 for r in out.values()) else 'FAIL','speed':speeds,'stance':out,'threshold_px':3,'other_species_measurements_unchanged':True}
(B/'speed-validation.json').write_text(json.dumps(q,indent=2))
print(q['status'],speeds,{k:{a:v for a,v in r.items() if a!='items'} for k,r in out.items()})
