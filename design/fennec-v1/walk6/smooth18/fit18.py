from pathlib import Path
import json,numpy as np
P=Path(__file__).resolve().parent;B=P/'build';S=P/'resources';D='design/fennec-v1/walk5/build/'
meta=json.loads((S/D/'manifest.json').read_text());proof=json.loads((B/'contact-proof.json').read_text())['frames'];runtimes=json.loads((B/'before-diagnose.json').read_text(encoding='utf-8'));segments=np.array([x['support_segment'] for x in proof]);points=np.array([x['support_source'][0] for x in proof]);x=np.arange(241)/240.;basis=np.array([fn(2*np.pi*k*x)-(1 if fn==np.cos else 0) for k in range(1,5) for fn in [np.sin,np.cos]]).T;report={}
for age in ['adult','baby']:
 r=next(v for v in runtimes if v['species']==5 and v['age']==age);scale=r['scale'];stride=meta['stages'][age]['stride']*scale;pos=points*scale+np.arange(60)/60*stride;bb=basis[::4][:60];ii,jj=np.where((segments[:,None]==segments[None,:])&(~np.eye(60,dtype=bool)));A=bb[ii]-bb[jj]
 derivative=np.diff(basis,axis=0);aa=A;length=np.sqrt(np.sum(aa*aa,axis=1));aa/=length[:,None];norm=np.ones(len(aa))
 for bound in [2.35,2.5,2.65]:
  limits=(bound-(pos[ii]-pos[jj]))/length;c=np.zeros(8)
  # Alternating projections in a low-frequency periodic velocity basis.
  for iteration in range(80000):
   violation=aa@c-limits;j=int(np.argmax(violation))
   if violation[j]<1e-7:break
   c-=violation[j]/max(1e-12,norm[j])*aa[j]
  if (aa@c-limits).max()<1e-5:break
 travel=stride*x+basis@c;corrected=points*scale+travel[::4][:60];slip=max(float(np.ptp(corrected[segments==s])) for s in [0,1,2]);print(age,'bound',bound,'slip',slip,'velocity',np.diff(travel).min()*240/stride,np.diff(travel).max()*240/stride,flush=True)
 assert (aa@c-limits).max()<1e-5
 # Dense curve: continuous interpolation in runtime, independent of pose count.
 meta['stages'][age]['travel_curve']=np.linspace(0,1,61).tolist();offset=basis[::4][:60]@c;meta['stages'][age]['root_offsets']=[[float(offset[i]/scale),root[1]] for i,root in enumerate(meta['stages'][age]['root_offsets'])];report[age]={'projected_slip':slip,'velocity_ratio_range':[float(np.diff(travel).min()*240/stride),float(np.diff(travel).max()*240/stride)],'coefficients':c.tolist(),'root_x_range_px':[float(offset.min()),float(offset.max())],'max_root_step_px':float(np.max(abs(np.diff(np.r_[offset,offset[0]]))))}
(S/D/'manifest.json').write_text(json.dumps(meta,indent=2));(B/'curve-fit.json').write_text(json.dumps(report,indent=2))
