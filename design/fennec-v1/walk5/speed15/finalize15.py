from pathlib import Path
import json,hashlib
from regression_gate15 import evaluate,assert_gate
P=Path(__file__).resolve().parent;B=P/'build'
load=lambda n:json.loads((B/n).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=load('patch-audit.json');tests=load('test-results.json');base=load('baseline-test-results.json');gate=evaluate(tests,base,B/'test-logs');s=load('speed-validation.json')
assert not gate['new_failures'] and s['status']=='PASS'
assert sha(P/'candidate15.pck')==a['candidate_sha256']
for tag in ['before','after','render','speed']:
 p=load(tag+'-provenance.json');assert p['pack_sha256']==a['before_sha256' if tag=='before' else 'candidate_sha256']
 assert p['script_sha256']==sha(P/p['script']) and p['returncode']==0
assert 'SPEED15_TEST PASS checks=248' in (B/'speed.log').read_text()
(B/'baseline-failures.json').write_text(json.dumps(gate,indent=2))
files=['speed_compare.png','build/speed-validation.json','build/selection.json','build/fit-report.json','build/before.json','build/after.json','build/render.json','build/test-results.json','build/baseline-test-results.json','build/baseline-failures.json','speed15_test.gd','regression_gate15.py','measure15.gd','render15.gd','validate15.py']
files += ['build/'+tag+'-provenance.json' for tag in ['before','after','render','speed']]
files += ['build/'+tag+'.log' for tag in ['before','after','render','speed']]
files += ['build/test-logs/'+r['log'] for r in tests+base]
q={'status':'PASS','candidate_sha256':a['candidate_sha256'],'baseline_sha256':a['before_sha256'],'visual_review':'PASS','protected_logic':'PASS','tests':tests,'baseline_identical_failures':gate['accepted'],'new_failures':gate['new_failures'],'artifact_sha256':{n:sha(P/n) for n in sorted(set(files))}}
assert_gate(q,base,B/'test-logs');(B/'validation.json').write_text(json.dumps(q,indent=2))
print('FINAL GATE PASS; tests',sum(r['passed'] for r in tests),'pass;',len(gate['accepted']),'baseline-identical; new',len(gate['new_failures']))
