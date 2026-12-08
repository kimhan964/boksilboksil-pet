from pathlib import Path
P=Path(__file__).resolve().parent;B=P/'build';S=P/'resources';D='design/fennec-v1/walk5/build/'
import json,numpy as np
from PIL import Image
meta=json.loads((S/D/'manifest.json').read_text());bank=Image.open(S/D/'adult.png').convert('RGBA');timing=json.loads((B/'retiming.json').read_text());rows=[]
for i,t in enumerate(timing['frames']):
 c=bank.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256));a=np.array(c);mask=a[:,:,3]>=128;yy,xx=np.indices(mask.shape);roi=mask&(yy>205)&(xx>85)&(xx<175);bottom=int(yy[roi].max());sole=roi&(yy>=bottom-2);runs=np.diff(np.r_[False,sole.any(0),False].astype(int));parts=[]
 for lo,hi in zip(np.where(runs==1)[0],np.where(runs==-1)[0]):
  sy,sx=np.where(sole[:,lo:hi]);sx=sx+lo
  if len(sx)>=4:parts.append((sy,sx))
 sy,sx=max(parts,key=lambda z:z[1].mean()) if t['support_segment']==1 else min(parts,key=lambda z:z[1].mean())
 rows.append({'support_source':[float(sx.mean()),float(bottom)],'support_bounds':[int(sx.min()),int(sx.max()+1)],'support_segment':(2 if t['support_segment']==1 and float(sx.mean())<125 else t['support_segment'])})
(B/'contact-proof.json').write_text(json.dumps({'frames':rows},indent=2));print('PROOF18 60 contact landmarks')
