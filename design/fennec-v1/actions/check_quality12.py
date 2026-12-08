from pathlib import Path
import json,hashlib
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'build4';D=B/'deployment12'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
audit=load(D/'patch-audit.json');proof=load(B/'build-report.json');records=load(B/'render-records.json');tests=load(B/'test-results.json');full=load(B/'allactions-audit.json')
assert len(tests)==7 and all(t['passed'] for t in tests)
assert full['cases']==105 and len(full['records'])==210 and all(r['samples']==61 for r in full['records'])
kinds=['rest','tea','read','nap','groom','music','play']
atlas=Image.open(ROOT/'assets/home-v2/fox/adult.png').convert('RGBA')
assert atlas.size==(1536,1792) and atlas.tobytes()==Image.open(ROOT/'assets/home-v2/fox/baby.png').convert('RGBA').tobytes()
manifest=load(ROOT/'assets/home-v2/fox/manifest.json')
out=Image.new('RGB',(12*256,7*280),'#fff8ed');draw=ImageDraw.Draw(out)
for row,kind in enumerate(kinds):
 assert proof['actions'][kind]['unique']==6
 for i in range(6):
  cel=atlas.crop((i*256,row*256,(i+1)*256,(row+1)*256));assert cel.tobytes()==Image.open(B/f'key_{kind}_{i}.png').convert('RGBA').tobytes()
  r=proof['registration'][kind][i];assert abs(r['registered_eye_distance']-proof['eye_distance'])<.001
  assert abs((r['eyes'][0]+r['eyes'][2])/2*r['scale']+r['translation'][0]-proof['eye_mid_x'])<=.51
  assert abs(r['source_sole']*r['scale']+r['translation'][1]-233)<=.51
  assert min(r['bounds'][:2])>1 and max(r['bounds'][2:])<255
  for age_index,age in enumerate(['adult','baby']):
   meta=manifest['stages'][age];assert meta['reference_height']==197 and meta['sequences'][kind][i]['anchor']==[128,232]
   rec=records[age+'/'+kind][i];assert rec['index']==i and rec['bank']==kind
   assert rec['direct_cell_selection']==(kind in ['rest','music'] and i==5)
   im=Image.open(B/rec['file']).convert('RGBA');assert im.getbbox()
   im=im.crop((104,112,232,240)).resize((256,256),Image.Resampling.NEAREST);x=(age_index*6+i)*256;y=row*280;out.paste(im,(x,y+24),im);draw.text((x+5,y+5),f'{age} {kind} {i+1}'+(' [direct]' if rec['direct_cell_selection'] else ''),fill='black')
out.save(B/'render_home.png');out.resize((1536,980)).save(B/'render_small.png')
idle={age:[r['id'] for r in full['records'] if r['age']==age and r['idle_only']] for age in ['adult','baby']}
assert idle['adult']==idle['baby']
expected=['album/idle','state/idle','outfit/1','outfit/2','outfit/3']
fallback=[n for n in idle['adult'] if n not in expected]
(B/'idle-summary.json').write_text(json.dumps({'idle_only':idle,'normal_idle_probes':[n for n in idle['adult'] if n in expected],'remaining_fallback':fallback,'fallback_count':len(fallback),'candidate_sha256':audit['candidate_sha256']},indent=2))
quality={'status':'PENDING_VISUAL_REVIEW','candidate_sha256':sha(D/'DesktopFriends.candidate12.pck'),'source_build_sha256':sha(B/'build-report.json'),'tests':tests,'gpu':records['metadata'],'structural_checks':'PASS','audit_cases':210,'remaining_idle_fallback':len(fallback)}
assert quality['candidate_sha256']==audit['candidate_sha256']
if (B/'visual-review.json').exists():
 visual=load(B/'visual-review.json');assert visual['candidate_sha256']==quality['candidate_sha256'] and visual['build_report_sha256']==quality['source_build_sha256']
 quality.update(status='PASS',visual_review=visual['status']);assert quality['visual_review']=='PASS'
artifacts=['review_home.png','render_home.png','render-records.json','allactions-audit.json','idle-summary.json','test-results.json']+[t['name']+'-test.log' for t in tests]+(['visual-review.json'] if (B/'visual-review.json').exists() else [])
quality['artifact_sha256']={n:sha(B/n) for n in artifacts}
names=['build_home12.py','prepare_patch12.py','run_validation12.py','render_home12.gd','audit_actions12.gd','check_quality12.py','install_prepared12.py','build4/landmarks.json','build4/extraction.json','build4/cases.json']+['home_'+n+'_1.png' for n in kinds]
sources=['design/fennec-v1/actions/'+n for n in names]+['tests/'+n+'.gd' for n in ['fennec_actions12_test','fennec_actions12_previous_test','fennec_actions11_hold_test','fennec_actions10_boundaries_test','walk_gait_v1_test']]
quality['source_sha256']={n:sha(ROOT/n) for n in sources}
(B/'validation.json').write_text(json.dumps(quality,indent=2));print('ACTIONS12 QUALITY',quality['status']);print('IDLE',json.dumps(idle));print('FALLBACK',len(fallback),fallback)
