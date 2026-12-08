from inspect18 import *
from regression_gate18 import evaluate,assert_gate
load=lambda n:json.loads((B/n).read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=load('patch-audit.json');tests=load('test-results.json');base=load('baseline-test-results.json');gate=evaluate(tests,base,B/'test-logs');assert not gate['new_failures'],gate
for n in ['speed-validation.json','resource-validation.json','visual-review.json','outfit-validation.json']:assert load(n)['status']=='PASS',n
for tag in ['before','after']:
 p=load(tag+'-render-provenance.json');assert p['main_sha256']==a['main']['before_sha256' if tag=='before' else 'candidate_sha256']
 assert p['cat_sha256']==a['animal_pack_sha256']['pet-cat.pck']
for tag in ['contact','smooth18_test','after-diagnose','test']:assert load(tag+'-provenance.json')['main_sha256']==a['main']['candidate_sha256']
legacy=(B/'original-gait.log').read_text(encoding='utf-8');assert legacy.count('WALK_GAIT_V1_FAIL ')==2 and 'failures=2' in legacy
assert 'SMOOTH18_TEST PASS checks=2412' in (B/'smooth18_test.log').read_text()
(B/'baseline-failures.json').write_text(json.dumps(gate,indent=2))
files=['smooth18.png','smooth18_before.gif','smooth18_after.gif','smooth18_before.webp','smooth18_after.webp','build18.py','fit18.py','proof18.py','package18.py','verify18.py','diagnose18.gd','render18.gd','render_contact18.gd','smooth18_test.gd','validate18.py','regression_gate18.py','test_installer18.py','finalize18.py']
files+=['build/'+n for n in ['diagnosis.json','retiming.json','curve-fit.json','contact-proof.json','speed-validation.json','resource-validation.json','visual-review.json','outfit-validation.json','patch-audit.json','test-results.json','baseline-test-results.json','baseline-failures.json','smooth18_test.log','contact.json','contact.log','contact-provenance.json','before-render.json','after-render.json','before-render-provenance.json','after-render-provenance.json','before-diagnose.json','after-diagnose.json','tests/walk_gait_v1_test.gd','test-provenance.json','original-gait.log','before-gait.log']]
files+=['build/test-logs/'+r['log'] for r in tests+base]
q={'status':'PASS','visual_review':'PASS','main_sha256':a['main']['candidate_sha256'],'baseline_sha256':a['main']['before_sha256'],'tests':tests,'baseline_identical_failures':gate['accepted'],'new_failures':gate['new_failures'],'artifact_sha256':{n:sha(P/n) for n in sorted(set(files))},'installer_self_hash_excluded':True,'gait_test_contract_update':'Only fox cel_hold expectation changed to linear for smooth18; all remaining checks retained'}
assert_gate(q,base,B/'test-logs');(B/'validation.json').write_text(json.dumps(q,indent=2));print('SMOOTH18 GATE PASS',sum(r['passed'] for r in tests),len(gate['accepted']))
