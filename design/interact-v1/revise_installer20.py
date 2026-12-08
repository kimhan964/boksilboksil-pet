from pathlib import Path
P=Path(__file__).resolve().parent
f=P/'install_prepared20.py';s=f.read_text(encoding='utf-8-sig').replace('Every validation subprocess uses install19','Every validation subprocess uses interact-v1')
a=s.index(' from run20 import signature');b=s.index(' if check_processes:stopped()',a)
s=s[:a]+''' from run20 import signature,evaluate
 rejected,identical,allowlisted=evaluate(q['tests'])
 assert not rejected and identical==q['baseline_identical_failures'] and allowlisted==q['explicit_allowlist'],'Regression evidence changed'
 extras={r['name']:r for r in q['extra_tests']}
 assert set(extras)=={'interact20_test','interact20_revision_test','pointer_carry_stability20_test','pointer_timing20_test'}
 for name,r in extras.items():
  if name=='pointer_carry_stability20_test':
   base=next(t for t in q['tests'] if t['name']=='pointer_carry_stability_test' and t['baseline'])
   assert r['returncode']==0 and signature(r)==signature(base),'Updated pointer contract failed'
  else:assert r['passed'],'Extra suite failed: '+name
 assert load(P/'timing-comparison.json')['status']=='PASS','Pointer timing changed'
 assert load(P/'input-preview-checks.json')['status']=='PASS','Input preview sequence failed'
 assert load(P/'gate-tests.json')['status']=='PASS','Allowlist mutation tests failed'
''' +s[b:]
f.write_text(s,encoding='utf-8')
