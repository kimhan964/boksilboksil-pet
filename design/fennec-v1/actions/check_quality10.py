"""Bind structural, GPU and visual checks to this exact candidate and sources."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image,ImageFilter
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'build2';D=B/'deployment10'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
proof=load(B/'build-report.json');audit=load(D/'patch-audit.json');quality=load(B/'validation.json');records=load(B/'render-records.json')
assert quality['candidate_sha256']==audit['candidate_sha256']==sha(D/'DesktopFriends.candidate10.pck')
sm=load(ROOT/'assets/struggle-v1/fox/manifest.json');manifest=load(ROOT/'assets/species-v3/fox/manifest.json')
checks={}
for name,cols,count,folder,fn in [('carry',16,16,'species-v3','{age}-carry.png'),('struggle',8,60,'struggle-v1','{age}.png'),('dizzy',4,4,'dizzy-v1','{age}.png')]+[('hold-'+n,8,17,'hold-transitions-v1','{age}/'+n+'.png') for n in ['pickup','idle_entry','carry_entry','release0','release1','release2','release3','recover']]:
 a=Image.open(ROOT/f'assets/{folder}/fox'/fn.format(age='adult')).convert('RGBA');b=Image.open(ROOT/f'assets/{folder}/fox'/fn.format(age='baby')).convert('RGBA');assert a.tobytes()==b.tobytes()
 assert a.size==((2048,2048) if name=='struggle' else (cols*256,((count+cols-1)//cols)*256))
 cels=[a.crop((i%cols*256,i//cols*256,i%cols*256+256,i//cols*256+256)) for i in range(count)];maximum=run=1;ghosts=[]
 for i,c in enumerate(cels):
  al=np.array(c)[:,:,3];y,x=np.where(al>=128);assert min(x)>1 and min(y)>1 and max(x)<254 and max(y)<254,(name,i,'clipping')
  interior=np.array(Image.fromarray(((al>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0;g=int(((al>12)&(al<230)&interior).sum());assert g<=20,(name,i,g);ghosts.append(g)
  if i:run=run+1 if c.tobytes()==cels[i-1].tobytes() else 1;maximum=max(maximum,run)
 assert maximum<=2
 v=proof['actions'][name];route=list(range(count))
 for i,j in v.get('replacements',[]):route[i]=j
 assert route==sorted(route),(name,'backward retiming')
 checks[name]={'count':count,'size':a.size,'maximum_identical':maximum,'maximum_ghost':max(ghosts),'monotonic':True}
for age in ['adult','baby']:
 s=sm['stages'][age];assert s['count']==60 and s['columns']==8 and s['root']==[128,232] and s['grip']==[128,164] and s['reference_height']==197 and s['cycle_seconds']==1.4
 s=manifest['stages'][age]['sequences']['carry'];assert s['count']==s['columns']==16 and len(s['anchors'])==16 and s['duration']==1.4
 for action in ['carry','struggle','dizzy','scenario']:
  rr=records[age+'/'+action];assert len(rr)==({'scenario':93,'struggle':61}.get(action,33));assert all(r['action'] in ['carry','land','dizzy','idle'] for r in rr)
  if action=='struggle':
   # The exact 2.32s boundary may resolve to the final entry cel through floating-point rounding.
   assert all(r['bank']=='struggle-v1' or (i==0 and r['bank']=='hold-carry_entry' and r['index']==16) for i,r in enumerate(rr))
   first=Image.open(ROOT/f'assets/struggle-v1/fox/{age}.png').convert('RGBA').crop((0,0,256,256))
   assert rr[0]['texture_md5']==hashlib.md5(first.tobytes().hex().encode()).hexdigest()
  if action=='scenario':assert set(['hold-pickup','struggle-v1','dizzy','hold-recover'])<=set(r['bank'] for r in rr)
visual=load(B/'visual-review.json');assert visual['build_report_sha256']==sha(B/'build-report.json') and visual['candidate_sha256']==quality['candidate_sha256']
quality.update(structural_checks='PASS',measurements=checks,source_build_sha256=sha(B/'build-report.json'),visual_review=visual['status'])
artifacts=[p.name for p in B.glob('review_*.png')]+[p.name for p in B.glob('render_*.png')]+['render-records.json','actions10-test.log','render-test.log','walk-test.log','test-results.json','visual-review.json','boundaries-test.log','regression-test.log']
quality['artifact_sha256']={n:sha(B/n) for n in artifacts}
sources=['tests/fennec_actions10_test.gd','tests/walk_gait_v1_test.gd','tests/fennec_actions10_boundaries_test.gd','tests/fennec_actions10_regression_test.gd']+['design/fennec-v1/actions/'+n for n in ['render_actions10.gd','build_actions10.py','install_prepared10.py','prepare_patch10.py','check_quality10.py','run_validation10.py','run_extra10.py','compose_render10.py','carry_1.png','struggle_1.png','dizzy_1.png']]
quality['source_sha256']={n:sha(ROOT/n) for n in sources}
quality['status']='PASS' if visual['status']=='PASS' and len(quality['tests'])>=5 and all(x['passed'] for x in quality['tests']) else 'FAIL'
(B/'validation.json').write_text(json.dumps(quality,indent=2));print('ACTIONS10 QUALITY',quality['status']);assert quality['status']=='PASS'
