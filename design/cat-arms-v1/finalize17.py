from pathlib import Path
import json,hashlib
from regression_gate17 import evaluate,assert_gate
from inspect17 import P,B
load=lambda n:json.loads((B/n).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=load('patch-audit.json');tests=load('test-results.json');base=load('baseline-test-results.json');gate=evaluate(tests,base,B/'test-logs');assert not gate['new_failures'],gate
assert load('speed-validation.json')['status']=='PASS'
assert load('resource-validation.json')['status']=='PASS'
for tag in ['before','after']:
 p=load(tag+'-render-provenance.json')
 for kind in ['main','cat']:assert p[kind+'_sha256']==a[kind]['before_sha256' if tag=='before' else 'candidate_sha256']
 log=(B/(tag+'-render.log')).read_text(encoding='utf-8');assert not [s for s in log.splitlines() if s.startswith(('ERROR:','SCRIPT ERROR:')) and 'root certificate' not in s]
for kind in ['main','cat']:assert load('contact-provenance.json')[kind+'_sha256']==a[kind]['candidate_sha256']
assert 'CAT17_TEST PASS decoded=66 jump_banks=2' in (B/'cat17_test.log').read_text()
assert load('visual-review.json')['status']=='PASS'
(B/'baseline-failures.json').write_text(json.dumps(gate,indent=2))
files=['verify_resources17.py','build/resource-validation.json','render17.png','cat17_test.gd','render17.gd','render_contact17.gd','prepare17.py','build_banks17.py','build_settle17.py','contact17.py','package17.py','validate_contact17.py','regression_gate17.py','test_installer17.py','finalize17.py']
files+=['build/'+n for n in ['speed-validation.json','visual-review.json','resource-report.json','patch-audit.json','test-results.json','baseline-test-results.json','baseline-failures.json','cat17_test.log','before-render.log','after-render.log','before-render-provenance.json','after-render-provenance.json','before-render.json','after-render.json','contact-provenance.json','contact.json','contact.log','after-measure.json','before-measure.json']]
files+=['build/test-logs/'+r['log'] for r in tests+base]
q={'status':'PASS','visual_review':'PASS','main_sha256':a['main']['candidate_sha256'],'cat_sha256':a['cat']['candidate_sha256'],'tests':tests,'baseline_identical_failures':gate['accepted'],'new_failures':gate['new_failures'],'artifact_sha256':{n:sha(P/n) for n in sorted(set(files))},'installer_self_hash_excluded':True}
assert_gate(q,base,B/'test-logs');(B/'validation.json').write_text(json.dumps(q,indent=2));print('CAT17 GATE PASS',sum(t['passed'] for t in tests),len(gate['accepted']))
