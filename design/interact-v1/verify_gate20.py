from pathlib import Path
import json,hashlib
from unittest.mock import patch
import run20
P=Path(__file__).resolve().parent
q=json.loads((P/'validation.json').read_text())
checks=0
for name,wanted in [('furniture_placement_test','allowlisted_resource_count_9_to_10'),('pointer_carry_stability_test','allowlisted_stroke_pet_contract_32')]:
 b=next(r for r in q['tests'] if r['name']==name and r['baseline']);c=next(r for r in q['tests'] if r['name']==name and not r['baseline'])
 bs=run20.signature(b);cs=run20.signature(c)
 assert run20.compare(b,c)==wanted,(name,run20.compare(b,c));checks+=1
 variants=[cs+['SCRIPT ERROR: injected regression'],cs+['ERROR: new regression'],[x.replace('failures=32','failures=33').replace('10 resources','11 resources') for x in cs]]
 removable=next(x for x in cs if 'pre-lift rub' in x or '10 resources' in x)
 variants += [[x for x in cs if x!=removable],cs+[removable]]
 for changed in variants:
  with patch.object(run20,'signature',side_effect=lambda r:bs if r is b else changed):assert run20.compare(b,c)=='rejected',(name,changed)
  checks+=1
(P/'gate-tests.json').write_text(json.dumps({'status':'PASS','checks':checks,'scope':'exact exceptions; extra/missing/duplicate diagnostics and wrong counts rejected'},indent=2))
old=json.loads((P/'pointer_timing20_test-baseline.json').read_text());new=json.loads((P/'pointer_timing20_test-candidate.json').read_text())
diffs=[n for n,(a,b) in enumerate(zip(old,new)) if a!=b]
timing={'status':'PASS' if len(old)==len(new) and not diffs else 'FAIL','baseline_samples':len(old),'candidate_samples':len(new),'different_sample_indices':diffs}
(P/'timing-comparison.json').write_text(json.dumps(timing,indent=2));assert timing['status']=='PASS',timing
rejected,identical,allowed=run20.evaluate(q['tests'])
q.update(new_failures=rejected,baseline_identical_failures=identical,explicit_allowlist=allowed,timing_comparison=timing)
assert q['extra_tests'][2]['assertions_passed_with_identical_baseline_diagnostics']
for r in q['extra_tests']:
 if not r['passed'] and not r.get('assertions_passed_with_identical_baseline_diagnostics',False):rejected.append(r['name'])
q['status']='PASS' if not rejected and not q['nonidle_or_frame0_differences'] else 'FAIL'
(P/'validation.json').write_text(json.dumps(q,indent=2))
print('GATE',q['status'],'allowlist',len(allowed),'mutations',checks,'timing samples',len(old))
