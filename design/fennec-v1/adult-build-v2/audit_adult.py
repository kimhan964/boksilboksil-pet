import json,csv,sys
from pathlib import Path
import numpy as np
from PIL import Image
p=Path(__file__).resolve().parent;m=json.loads((p/'metrics.json').read_text());s=p.parents[2];sys.path.insert(0,str(s/'design/fox-jump-settle-v1'));from build_settle import components
summary={};csvrows=[]
for kind,name,count,cols in [('walk','adult.png',60,8),('jump','adult-jump.png',16,16)]:
 atlas=Image.open(p/name).convert('RGBA');rows=m[kind];pal0=np.array(m['jump'][0]['fur_mean']);ghost=[];delta=[];clip=[]
 for i,r in enumerate(rows):
  c=atlas.crop((i%cols*256,i//cols*256,i%cols*256+256,i//cols*256+256));a=np.array(c);b=r['bbox'];h=b[3]-b[1]
  mask=(a[:,:,:3].max(2)<85)&(a[:,:,3]>230);cc=[]
  for comp in components(mask):
   l,t,rr,bt=comp['box'];w=rr-l;hh=bt-t
   if 2<comp['area']<h*h*.01 and .45<w/max(hh,1)<2.6 and hh<h*.12 and b[1]+h*.38<comp['cy']<b[1]+h*.77:cc.append(comp)
  r['compact_dark_components_head']=len(cc);r['palette_rgb_distance_from_idle']=float(np.linalg.norm(np.array(r['fur_mean'])-pal0));delta.append(r['palette_rgb_distance_from_idle']);ghost.append(r['interior_translucent'])
  if min(b[:2])<2 or max(b[2:])>254:clip.append(i)
  csvrows.append({'bank':kind,'frame':i,**{k:v for k,v in r.items() if k not in ['bbox','centroid','fur_mean']},'bbox':str(b),'centroid':str(r['centroid'])})
 ground=[r['ground'] for r in rows];summary[kind]={'ground_minmax':[min(ground),max(ground)],'ground_std':float(np.std(ground)),'interior_translucent_max':max(ghost),'ghost_flags_over15':[(i,v) for i,v in enumerate(ghost) if v>15],'palette_rgb_mean_max':[float(np.mean(delta)),max(delta)],'clipped':clip,'max_adjacent_height_delta':max(abs((b['bbox'][3]-b['bbox'][1])-(a['bbox'][3]-a['bbox'][1])) for a,b in zip(rows,rows[1:]))}
assert Image.open(p/'adult.png').size==(2048,2048)
assert Image.open(p/'adult-jump.png').size==(4096,256)
a=Image.open(p/'adult-jump.png');idle=Image.open(p/'adult-idle.png');assert a.crop((15*256,0,16*256,256)).tobytes()==idle.tobytes()
assert all(not summary[k]['clipped'] for k in summary)
summary['raw_walk_ground_std']=float(np.std(m['raw_walk_ground']));summary['raw_walk_ground_range']=[min(m['raw_walk_ground']),max(m['raw_walk_ground'])];summary['validation']='PASS dimensions, count, no clipping, exact final idle; FAIL visual quality';summary['limitations']='Ghost metric is alpha-threshold + 5x5 erosion, not anatomical proof. Compact dark components include mouth/nose/ear marks, not certified eye count. Paw residual is a lower-band centroid proxy and unreliable at occlusion/support switches. No native playback.'
(p/'metrics.json').write_text(json.dumps(m,indent=2));(p/'quality_summary.json').write_text(json.dumps(summary,indent=2))
with (p/'per_cel_metrics.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(csvrows[0]));w.writeheader();w.writerows(csvrows)
print(json.dumps(summary,indent=2))
