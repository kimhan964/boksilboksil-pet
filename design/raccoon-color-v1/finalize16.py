from pathlib import Path
import json,hashlib
from regression_gate16 import evaluate,assert_gate
from inspect16 import P,B
load=lambda n:json.loads((B/n).read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=load('patch-audit.json');tests=load('test-results.json');base=load('baseline-test-results.json');gate=evaluate(tests,base,B/'test-logs');assert not gate['new_failures'],gate
assert load('pixel-validation.json')['status']=='PASS'
for tag in ['before','after']:
 p=load('render-'+tag+'-provenance.json')
 for kind in ['main','raccoon']:assert p[kind+'_sha256']==a[kind]['before_sha256' if tag=='before' else 'candidate_sha256']
 log=(B/('render-'+tag+'.log')).read_text(encoding='utf-8');assert not [s for s in log.splitlines() if s.startswith(('ERROR:','SCRIPT ERROR:')) and 'root certificate' not in s]
assert 'COLOR16_TEST PASS decoded=64 jump_banks=2' in (B/'color16_test.log').read_text()
assert 'SPEED15_TEST PASS checks=248' in (B/'speed15_test.log').read_text()
(B/'baseline-failures.json').write_text(json.dumps(gate,indent=2))
files=['preview.png','render16.png','color16.py','color16_test.gd','render16.gd','verify16.py','regression_gate16.py','install_prepared16.py']
files+=['build/'+n for n in ['palette.json','color-report.json','pixel-validation.json','test-results.json','baseline-test-results.json','baseline-failures.json','color16_test.log','speed15_test.log','render-before.log','render-after.log','render-before-provenance.json','render-after-provenance.json','render-before/records.json','render-after/records.json']]
files+=['build/test-logs/'+r['log'] for r in tests+base]
q={'status':'PASS','visual_review':'PASS','main_sha256':a['main']['candidate_sha256'],'raccoon_sha256':a['raccoon']['candidate_sha256'],'tests':tests,'baseline_identical_failures':gate['accepted'],'new_failures':gate['new_failures'],'artifact_sha256':{n:sha(P/n) for n in sorted(set(files))}}
assert_gate(q,base,B/'test-logs');(B/'validation.json').write_text(json.dumps(q,indent=2));print('COLOR16 GATE PASS',sum(t['passed'] for t in tests),len(gate['accepted']))
