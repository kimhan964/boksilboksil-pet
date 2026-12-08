"""Independent structural/provenance gates; visual review is recorded separately."""
from pathlib import Path
import json,hashlib,ast
import numpy as np
from PIL import Image,ImageFilter
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'build'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
proof=json.loads((B/'build-report.json').read_text());records=json.loads((B/'render-records.json').read_text(encoding='utf-8'));quality=json.loads((B/'validation.json').read_text());audit=json.loads((B/'deployment9/patch-audit.json').read_text())
assert quality['candidate_sha256']==audit['candidate_sha256']==sha(B/'deployment9/DesktopFriends.candidate9.pck')
manifest=json.loads((ROOT/'assets/species-v3/fox/manifest.json').read_text());idle=Image.open(ROOT/'assets/fennec-v1/adult-idle.png').convert('RGBA')
measurements={}
for action in ['eat','drink','sleep','pet']:
 a=Image.open(ROOT/f'assets/species-v3/fox/adult-{action}.png').convert('RGBA');baby=Image.open(ROOT/f'assets/species-v3/fox/baby-{action}.png').convert('RGBA');assert a.size==(4096,256) and a.tobytes()==baby.tobytes()
 cels=[a.crop((i*256,0,(i+1)*256,256)) for i in range(16)];assert cels[0].tobytes()==cels[-1].tobytes()==idle.tobytes();run=maximum=1;ghosts=[];bottoms=[]
 for i,c in enumerate(cels):
  arr=np.array(c);al=arr[:,:,3];y,x=np.where(al>=128);assert min(x)>1 and min(y)>1 and max(x)<254 and max(y)<254
  interior=np.array(Image.fromarray(((al>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0;g=int(((al>12)&(al<230)&interior).sum());assert g<=20;ghosts.append(g);bottoms.append(int(y.max()))
  if i:run=run+1 if c.tobytes()==cels[i-1].tobytes() else 1;maximum=max(maximum,run)
 assert maximum<=2
 for age in ['adult','baby']:
  v=manifest['stages'][age];s=v['sequences'][action];assert s['count']==s['columns']==16 and len(s['anchors'])==16 and v['reference_height']==197
  for anchor in s['anchors']:
   for key in ['mouth','hand']:assert all(0<float(x)<256 for x in anchor[key])
  rendered=records[age+'/'+action];assert len(rendered)==33 and all(r['action']==action for r in rendered)
  scales=[r['scale'][1] for r in rendered];assert max(scales)-min(scales)<1e-6
 measurements[action]={'maximum_identical_cels':maximum,'maximum_ghost_pixels':max(ghosts),'ground_range':max(bottoms)-min(bottoms),'source_unique':len(set(c.tobytes() for c in cels))}
quality.update(structural_checks='PASS',measurements=measurements,source_build_sha256=sha(B/'build-report.json'))
quality['artifact_sha256']={n:sha(B/n) for n in ['review_'+a+'.png' for a in ['idle','jump','eat','drink','sleep','pet']]+['render_'+a+'.png' for a in ['idle','jump','eat','drink','sleep','pet']]+['render-records.json','actions9-test.log','render-test.log','walk-test.log','test-results.json']}
quality['source_sha256']={n:sha(ROOT/n) for n in ['tests/fennec_actions9_test.gd','tests/walk_gait_v1_test.gd','design/fennec-v1/actions/render_actions9.gd','design/fennec-v1/actions/build_actions9.py','design/fennec-v1/actions/install_prepared9.py']}
# This marker is created only after inspecting the current full-body and GPU images.
visual=json.loads((B/'visual-review.json').read_text());assert visual['build_report_sha256']==sha(B/'build-report.json') and visual['candidate_sha256']==quality['candidate_sha256'];quality['visual_review']=visual['status'];quality['status']='PASS' if visual['status']=='PASS' and all(x['passed'] for x in quality['tests']) else 'FAIL'
(B/'validation.json').write_text(json.dumps(quality,indent=2));print(json.dumps(quality['measurements'],indent=2));assert quality['status']=='PASS'
