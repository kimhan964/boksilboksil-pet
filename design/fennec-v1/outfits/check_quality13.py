from pathlib import Path
import json,hashlib,runpy,sys
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'build';D=B/'deployment13'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sys.path.insert(0,str(ROOT/'design/fox-jump-settle-v1'));from build_settle import components
runpy.run_path(str(P/'assemble13.py'),run_name='__main__')
proof=load(B/'build-report.json');audit=load(D/'patch-audit.json');tests=load(B/'test-results.json');records=load(B/'render-records.json')
assert len(tests)==9 and all(t['passed'] for t in tests)
assert len(proof['files'])==37 and len(records)==48
meta=load(ROOT/'assets/outfits-varco-v1/fox/manifest.json')
for style in ['cape','vest','sweater']:
 colors=[]
 for color in range(6):
  a=Image.open(ROOT/f'assets/outfits-varco-v1/fox/adult-{style}-{color}.png').convert('RGBA');b=Image.open(ROOT/f'assets/outfits-varco-v1/fox/baby-{style}-{color}.png').convert('RGBA')
  assert a.size==(256,256) and a.tobytes()==b.tobytes()
  bb=a.getbbox();assert bb and min(bb[:2])>0 and max(bb[2:])<256
  colors.append(a.tobytes())
 assert len(set(colors))==6
 for age in ['adult','baby']:assert meta[age+'-'+style]['target_box']==list(Image.open(B/'installed-idle.png').getbbox())
 r=proof['registration'][style];assert abs(r['source_sole']*r['scale']+r['translation'][1]-r['ground'])<=.51
 points=np.array(r['source_eyes']);assert abs(np.linalg.norm(points[1]-points[0])*r['scale']-r['eye_distance'])<.001
 assert abs(points[:,0].mean()*r['scale']+r['translation'][0]-r['eye_mid_x'])<=.51
measurements=[]
for r in records:
 a=np.array(Image.open(B/r['file']).convert('RGBA')).astype(int);b=np.array(Image.open(B/r['bare']).convert('RGBA')).astype(int)
 if r['style']==0:
  assert r['actual']=='wave';continue
 diff=np.max(np.abs(a-b),2)>12
 if r['requested']=='sleep':
  assert not diff.any(),('curled fox garment must be hidden',r)
  measurements.append({'age':r['age'],'style':r['style'],'action':'sleep','hidden':True,'changed_pixels':0,'outside_body':0,'face_pixels':0});continue
 outside=int((diff&(b[:,:,3]<4)).sum())
 yy,xx=np.indices(diff.shape)
 face=diff & (xx>r['head_edge'][0]+2 if r['lying'] else yy<r['head_edge'][1]-2)
 item={'age':r['age'],'style':r['style'],'action':r['requested'],'changed_pixels':int(diff.sum()),'outside_body':outside,'face_pixels':int(face.sum())};measurements.append(item)
 assert diff.sum()>=8,item
 assert outside<=2,item
 assert not face.any(),item
 if r['style']==2 and r['requested'] in ['idle','eat']:
  blobs=components(diff);item['largest_component_ratio']=max(c['area'] for c in blobs)/diff.sum();item['left_pixels']=int(diff[:,:160].sum());item['right_pixels']=int(diff[:,160:].sum())
  assert item['largest_component_ratio']>.9,item
  assert min(item['left_pixels'],item['right_pixels'])/diff.sum()>.3,item
 assert r['actual']==('idle' if r['requested']=='home_tea' else ('walk' if r['requested'].startswith('walk') else r['requested'])),item
other=load(B/'other-species.json');assert other['status']=='PASS' and other['candidate_sha256']==audit['candidate_sha256']
short=load(P.parent/'actions/short/build/build-report.json')
for name,rec in short['actions'].items():
 assert rec['maximum_ghost']<=20,(name,rec['maximum_ghost'])
 if 'max_consecutive_identical' in rec:assert rec['max_consecutive_identical']<=2,name
for name,h in load(P.parent/'actions/short/build/preserved.json').items():assert sha(ROOT/name)==h,('preserved',name)
assert len(load(B/'short-render-records.json'))==170
for n in short['files']:
 if not n.startswith('assets/') or '/adult' not in n or not n.endswith('.png'):continue
 baby=n.replace('/adult','/baby')
 if baby not in short['files']:continue
 a=Image.open(ROOT/n);b=Image.open(ROOT/baby);assert a.mode=='RGBA' and a.tobytes()==b.tobytes(),('shared baby',n)
for p in (ROOT/'assets/hold-transitions-v1/fox/adult').glob('*.png'):
 im=Image.open(p);assert im.size==(2048,768);cels=[im.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256)).tobytes() for i in range(17)];run=1
 for i in range(1,17):
  run=run+1 if cels[i]==cels[i-1] else 1;assert run<=2,('hold max2',p.name,i)
assert sha(ROOT/'assets/fennec-v1/adult-idle.png')==proof['idle_sha256']
quality={'short_actions_checks':'PASS','status':'PENDING_VISUAL_REVIEW','candidate_sha256':sha(D/'DesktopFriends.candidate13.pck'),'source_build_sha256':sha(B/'build-report.json'),'tests':tests,'structural_checks':'PASS','render_mask_checks':'PASS','measurements':measurements,'other_species':other}
assert quality['candidate_sha256']==audit['candidate_sha256']
if (B/'visual-review.json').exists():
 v=load(B/'visual-review.json');assert v['candidate_sha256']==quality['candidate_sha256'] and v['build_report_sha256']==quality['source_build_sha256']
 quality.update(status=v['status'],visual_review=v['status'])
artifacts=['render_short_all.png','short-render-records.json','render_outfits.png','render_wave.png','render-records.json','review_outfits.png','test-results.json','other-species.json','render_outfits_raccoon_sleep.png']+[t['name']+'-test.log' for t in tests]+(['visual-review.json'] if (B/'visual-review.json').exists() else [])
quality['artifact_sha256']={n:sha(B/n) for n in artifacts}
sources=['design/fennec-v1/outfits/'+n for n in ['build_outfits13.py','prepare_patch13.py','run_validation13.py','render_outfits13.gd','render_short13.gd','render_other13.gd','check_other13.py','assemble13.py','check_quality13.py','install_prepared13.py','cape_1.png','vest_1.png','sweater_1.png']]+['tests/'+n+'.gd' for n in ['fennec_short13_test','fennec_outfits13_test','fennec_actions12_test','fennec_actions12_previous_test','fennec_actions11_hold_test','fennec_actions10_boundaries_test','walk_gait_v1_test']]
sources+=['design/fennec-v1/actions/build_short13.py','design/fennec-v1/actions/short/build/build-report.json','design/fennec-v1/actions/short/build/preserved.json','design/fennec-v1/actions/short/build/landmarks.json']+[str(p.relative_to(ROOT)).replace(chr(92),'/') for p in (P.parent/'actions/short').glob('*.png')]
quality['source_sha256']={n:sha(ROOT/n) for n in sources}
(B/'validation.json').write_text(json.dumps(quality,indent=2));print('OUTFITS13 QUALITY',quality['status']);print('visible pixels',min(m['changed_pixels'] for m in measurements if not m.get('hidden')),'outside',sum(m['outside_body'] for m in measurements),'face',sum(m['face_pixels'] for m in measurements))
