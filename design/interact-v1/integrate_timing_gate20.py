from pathlib import Path
P=Path(__file__).resolve().parent
f=P/'run20.py';s=f.read_text(encoding='utf-8-sig')
s=s.replace(" extras=[run(n) for n in ['interact20_test'", " timing_baseline=run('pointer_timing20_test',True)\n extras=[run(n) for n in ['interact20_test'")
s=s.replace(" a=json.loads((P/'idle19_test-baseline.json').read_text());b=", " old_trace=json.loads((P/'pointer_timing20_test-baseline.json').read_text());new_trace=json.loads((P/'pointer_timing20_test-candidate.json').read_text())\n timing={'status':'PASS' if timing_baseline['passed'] and old_trace==new_trace else 'FAIL','baseline_samples':len(old_trace),'candidate_samples':len(new_trace),'different_sample_indices':[i for i,(a,b) in enumerate(zip(old_trace,new_trace)) if a!=b]}\n (P/'timing-comparison.json').write_text(json.dumps(timing,indent=2))\n if timing['status']!='PASS':regressions.append('pointer_timing_sample_comparison')\n a=json.loads((P/'idle19_test-baseline.json').read_text());b=")
s=s.replace("'extra_tests':extras,'candidate_sha256'", "'extra_tests':extras,'timing_comparison':timing,'candidate_sha256'")
f.write_text(s,encoding='utf-8')
