"""Monotone minimum-slip travel fit, with unchanged support identities and pixels."""
from pathlib import Path
import json,numpy as np
P=Path(__file__).resolve().parent;W=P/'build5';r=json.loads((P/'build2/build-report.json').read_text());s=81.84/197
old=np.array(r['travel_canvas'])*s;stride=old[-1];points=np.array([z['support_source'][0] for z in r['frames']])*s;segments=[z['support_segment'] for z in r['frames']]
# Difference constraints y[v] <= y[u]+cost, including every pair in each stance.
def solve(slip,step):
 edges=[]
 for i in range(60):edges.extend([(i,i+1,step),(i+1,i,0.)])
 edges.extend([(0,60,stride),(60,0,-stride)])
 for i in range(60):
  for j in range(60):
   if segments[i]==segments[j]:edges.append((i,j,slip-points[j]+points[i]))
 y=np.zeros(61)
 for iteration in range(62):
  changed=False
  for u,v,c in edges:
   if y[v]>y[u]+c+1e-9:y[v]=y[u]+c;changed=True
  if not changed:return y-y[0]
 return None
lower=max((points[j]-points[i],i,j) for i in range(60) for j in range(i,60) if segments[i]==segments[j])
lo=0.;hi=12.
for _ in range(45):
 mid=(lo+hi)/2
 if solve(mid,2.5) is None:lo=mid
 else:hi=mid
travel=solve(hi+1e-6,2.5);assert travel is not None
# Clamp numerical epsilon only, never discard a genuine negative increment.
assert np.diff(travel).min()>-1e-7
travel=np.maximum.accumulate(travel);curve=travel/stride
report=dict(theoretical_monotone_slip_lower_bound_px=lower[0],witness_cels=list(lower[1:]),max_cel_step_px=float(np.diff(travel).max()),min_increment_px=float(np.diff(travel).min()),projected_all_cel_slip_px=max(float(np.ptp(travel[:60][np.array(segments)==seg]+points[np.array(segments)==seg])) for seg in set(segments)),target_met=hi<=3,method='minimum stance range under monotonicity, 2.5px step cap, unchanged stride and support identities; all 60 cels constrained')
r['travel_canvas']=(travel/s).tolist();r['travel_curve']=curve.tolist();r['reverse_travel']=[];r['travel_fit']=report;r['limitations']=['Monotone motion cannot satisfy 3px slip with these unchanged pixels/support identities; see travel_fit witness.'];r['stride_fit']['method']=report['method']
m=json.loads((W/'manifest.json').read_text())
for stage in m['stages'].values():stage['travel_curve']=curve.tolist()
m['method']='Candidate5 unchanged RIFE pixels; monotone bounded-step travel; slip target NOT met'
(W/'manifest.json').write_text(json.dumps(m,indent=2));(W/'build-report.json').write_text(json.dumps(r,indent=2));(W/'travel-fit.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
