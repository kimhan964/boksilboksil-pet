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
  bottom=ay.max();gpu=float((ax[ay==bottom]+lo).mean());groups.setdefault(str(r.get('cycle',0))+'/'+str(r['segment']),[]).append(gpu);projected.setdefault(str(r.get('cycle',0))+'/'+str(r['segment']),[]).append(x);items.append({'cel':r['cel'],'gpu_x':gpu,'projected_x':x,'cycle':r.get('cycle',0),'segment':r['segment']})
 out[name]={'projected_slip_px':max(max(a)-min(a) for a in projected.values()),'gpu_slip_px':max(max(a)-min(a) for a in groups.values()),'items':items}

for name,r in out.items():
 planted=[v for v in r['items'] if (v['cycle']==0 and v['cel']>=51) or (v['cycle']==1 and v['segment']==0)]
 r['wrap_gpu_slip_px']=float(np.ptp([v['gpu_x'] for v in planted]));r['wrap_projected_slip_px']=float(np.ptp([v['projected_x'] for v in planted]))
before=json.loads((B/'before-diagnose.json').read_text(encoding='utf-8'));after=json.loads((B/'after-diagnose.json').read_text(encoding='utf-8'));speed={}
for a,b in zip(before,after):
 assert abs(a['speed_px_s']-b['speed_px_s'])<.001
 assert abs(b['metadata']['cycle_seconds']-1.0)<.0001 if a['species']==5 else a['metadata']['cycle_seconds']==b['metadata']['cycle_seconds']
 if a['species']!=5:assert a['samples']==b['samples']
 else:
  dx=np.diff([100]+[s['x'] for s in b['samples']]);assert np.sum(dx<1e-5)<=4 and dx.std()/dx.mean()<.1 # cycle-boundary floating-point truncation at 240 samples/cycle
  speed[a['age']]={'measured_px_s':b['speed_px_s'],'target_px_s':a['speed_px_s'],'cycle_s':b['metadata']['cycle_seconds'],'zero_tick_fraction':float(np.mean(dx<1e-5)),'velocity_cv':float(dx.std()/dx.mean())}
q={'status':'PASS' if all(max(v['projected_slip_px'],v['gpu_slip_px'],v['wrap_gpu_slip_px'],v['wrap_projected_slip_px'])<=3.00001 for v in out.values()) else 'FAIL','speed':speed,'stance':out,'threshold_px':3,'metric_scope':'same declared support intervals as speed15, retimed with source poses; horizontal alpha sole centroid'}
(B/'speed-validation.json').write_text(json.dumps(q,indent=2));print(q['status'],{k:(v['projected_slip_px'],v['gpu_slip_px'],v['wrap_gpu_slip_px']) for k,v in out.items()})
