from pathlib import Path
import json,statistics,numpy as np
from PIL import Image
P=Path(__file__).resolve().parent;B=P/'build'
rows=json.loads((B/'before.json').read_text());original=json.loads((B/'baseline/design/fennec-v1/walk5/build/manifest.json').read_text())
proof=json.loads((P.parent/'build/build-report.json').read_text())
bank=Image.open(B/'baseline/design/fennec-v1/walk5/build/adult.png').convert('RGBA')
points=[];segments=[]
for i in range(60):
 c=bank.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256));a=np.array(c);mask=a[:,:,3]>=128;yy,xx=np.indices(mask.shape);roi=mask&(yy>205)&(xx>85)&(xx<175);bottom=int(yy[roi].max());sole=roi&(yy>=bottom-2);runs=np.diff(np.r_[False,sole.any(0),False].astype(int));parts=[]
 for lo,hi in zip(np.where(runs==1)[0],np.where(runs==-1)[0]):
  sy,sx=np.where(sole[:,lo:hi]);sx=sx+lo
  if len(sx)>=4:parts.append((sy,sx))
 sy,sx=max(parts,key=lambda z:z[1].mean()) if 24<=i<39 else min(parts,key=lambda z:z[1].mean())
 point=float(sx.mean());assert abs(point-proof['frames'][i]['support_source'][0])<1e-6
 points.append(point);segments.append(0 if i<24 else 1 if i<39 else 2)
def slip(travel,p):
 return max(float(np.ptp((p+travel[:60])[np.array(segments)==s])) for s in range(3))
def fit(stride,p,cap=1.5):
 edges=[e for i in range(60) for e in [(i,i+1,stride*cap/60),(i+1,i,0.)]]+[(0,60,stride),(60,0,-stride)]
 pairs=[(i,j,p[i]-p[j]) for i in range(60) for j in range(60) if segments[i]==segments[j]]
 uv=np.array([(e[0],e[1]) for e in edges+pairs]);u=uv[:,0];v=uv[:,1];base=np.array([e[2] for e in edges+pairs])
 def solve(bound):
  c=base.copy();c[len(edges):]+=bound;y=np.zeros(61)
  for _ in range(63):
   old=y.copy();np.minimum.at(y,v,old[u]+c)
   if np.max(abs(old-y))<1e-8:return y-y[0]
  return None
 lo=0.;hi=30.
 for _ in range(27):
  mid=(lo+hi)/2
  if solve(mid) is None:lo=mid
  else:hi=mid
 t=solve(hi+1e-6);return t,slip(t,p)
report={}
for age in ['adult','baby']:
 ref=[r for r in rows if r['age']==age and r['id']!=5];fox=next(r for r in rows if r['age']==age and r['id']==5)
 target=statistics.median(r['formula_px_s'] for r in ref);scale=fox['scale'];p=np.array(points)*scale
 old=original['stages'][age];oldcurve=np.array(old['travel_curve']);duration=fox['cycle_s'];stride=target*duration
 tries=[]
 for label,cycle in [('a',duration),('b_min_other_cycle',min(r['cycle_s'] for r in ref)),('diagnostic_0.9',.9)]:
  distance=target*cycle;t,res=fit(distance,p)
  tries.append({'method':label,'cycle_s':cycle,'stride_px':distance,'speed_px_s':target,'unchanged_curve_slip_px':slip(oldcurve*distance,p),'refit_slip_px':res,'travel_px':t.tolist()})
 report[age]={'target_px_s':target,'scale':scale,'before':fox,'trials':tries}
(B/'fit-report.json').write_text(json.dumps(report,indent=2))
for age,r in report.items():print(age,[(t['method'],t['cycle_s'],t['unchanged_curve_slip_px'],t['refit_slip_px']) for t in r['trials']])
