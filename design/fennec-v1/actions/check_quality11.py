"""Independent candidate, full-body, fixed-key, monotonic and GPU gates."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image,ImageFilter
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'build3';D=B/'deployment11'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
proof=load(B/'build-report.json');audit=load(D/'patch-audit.json');quality=load(B/'validation.json');records=load(B/'render-records.json')
assert quality['candidate_sha256']==audit['candidate_sha256']==sha(D/'DesktopFriends.candidate11.pck')
manifest=load(ROOT/'assets/species-v3/fox/manifest.json');other=load(ROOT/'assets/species-v3/raccoon/manifest.json');idle=Image.open(ROOT/'assets/fennec-v1/adult-idle.png').convert('RGBA')
checks={}
for name,v in proof['actions'].items():
 count=v['count'];cols=16 if count==16 else 8;group='species-v3' if count==16 else 'slapstick-varco-v1'
 a=Image.open(ROOT/f'assets/{group}/fox/adult-{name}.png').convert('RGBA');baby=Image.open(ROOT/f'assets/{group}/fox/baby-{name}.png').convert('RGBA');assert a.tobytes()==baby.tobytes()
 assert a.size==((4096,256) if count==16 else (2048,2048))
 cels=[a.crop((i%cols*256,i//cols*256,i%cols*256+256,i//cols*256+256)) for i in range(count)]
 assert cels[0].tobytes()==cels[-1].tobytes()==idle.tobytes()
 for j,k in enumerate(v['key_indices'][1:-1]):assert cels[k].tobytes()==Image.open(B/f'{name}-key{j}.png').convert('RGBA').tobytes(),(name,k,'authored key changed')
 maximum=run=1;ghosts=[]
 for i,c in enumerate(cels):
  al=np.array(c)[:,:,3];y,x=np.where(al>=128);assert min(x)>1 and min(y)>1 and max(x)<254 and max(y)<254,(name,i,'new clipping')
  interior=np.array(Image.fromarray(((al>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0;g=int(((al>12)&(al<230)&interior).sum());assert g<=20,(name,i,g);ghosts.append(g)
  if i:run=run+1 if c.tobytes()==cels[i-1].tobytes() else 1;maximum=max(maximum,run)
 assert maximum<=2
 route=[f['segment']+(f['source_index']/f['dense'] if f['dense'] else 0) for f in v['frames']];assert route==sorted(route),(name,'backwards')
 for age in ['adult','baby']:
  if count==16:
   m=manifest['stages'][age]['sequences'][name];assert m['count']==m['columns']==16 and m['root']==[128,232] and len(m['anchors'])==16 and m['duration']==other['stages'][age]['sequences'][name]['duration']
  else:
   m=load(ROOT/f'assets/slapstick-varco-v1/fox/{age}.json');assert m['reference_height']==197 and m['root']==[128,232] and m['cell_size']==256 and m['count']==60
  rr=records[age+'/'+name];assert len(rr)==37 and all(r['action']==('silly' if count==60 else name) for r in rr)
  assert [r['index'] for r in rr[33:37]]==v['key_indices'][1:-1],(name,'representatives not authored keys')
  for r,j in zip(rr[33:37],range(4)):
   key=Image.open(B/f'{name}-key{j}.png').convert('RGBA');assert r['texture_md5']==hashlib.md5(key.tobytes().hex().encode()).hexdigest()
 checks[name]={'count':count,'maximum_identical':maximum,'maximum_ghost':max(ghosts),'monotonic':True,'authored_keys_exact':True}
exceptions=[];source_edges=[]
for name,rows in proof['registration'].items():
 for i,r in enumerate(rows):
  assert r['bounds'][3]==234 and abs((r['eyes'][0]+r['eyes'][2])/2*r['scale']+r['translation'][0]-proof['eye_mid_x'])<=.51
  if r['projection_scale_override']:exceptions.append({'action':name,'key':i,'scale':r['scale'],'eye_distance':r['registered_eye_distance']})
  else:assert abs(r['registered_eye_distance']-proof['eye_distance'])<.001
  if min(r['source_bounds'][:2])==0 or r['source_bounds'][2]>=r['source_size'][0] or r['source_bounds'][3]>=r['source_size'][1]:source_edges.append({'action':name,'key':i,'bounds':r['source_bounds']})
assert len(exceptions)==6 and len(source_edges)==0
visual=load(B/'visual-review.json');assert visual['build_report_sha256']==sha(B/'build-report.json') and visual['candidate_sha256']==quality['candidate_sha256']
quality.update(structural_checks='PASS',measurements=checks,source_build_sha256=sha(B/'build-report.json'),visual_review=visual['status'],registration_exceptions=exceptions,existing_source_edge_contacts=source_edges,recovered_source_cell_overflow=[{'action':n,'key':i} for n,rr in proof['registration'].items() for i,r in enumerate(rr) if r['recovered_cell_overflow']])
artifacts=[p.name for p in B.glob('review_*.png')]+['render_all.png','render-records.json','actions11-test.log','render-test.log','walk-test.log','previous-test.log','hold-test.log','boundaries-test.log','test-results.json','visual-review.json']
quality['artifact_sha256']={n:sha(B/n) for n in artifacts}
sources=['tests/fennec_actions11_test.gd','tests/fennec_actions11_previous_test.gd','tests/fennec_actions11_hold_test.gd','tests/fennec_actions10_boundaries_test.gd','tests/walk_gait_v1_test.gd']+['design/fennec-v1/actions/'+n for n in ['render_actions11.gd','build_actions11.py','install_prepared11.py','prepare_patch11.py','check_quality11.py','run_validation11.py','run_extra11.py','build3/landmarks.json']+[n+'_1.png' for n in proof['actions']]]
quality['source_sha256']={n:sha(ROOT/n) for n in sources}
quality['status']='PASS' if visual['status']=='PASS' and len(quality['tests'])==6 and all(t['passed'] for t in quality['tests']) else 'FAIL'
(B/'validation.json').write_text(json.dumps(quality,indent=2));print('ACTIONS11 QUALITY',quality['status'],'registration exceptions',len(exceptions),'existing source edges',len(source_edges));assert quality['status']=='PASS'
