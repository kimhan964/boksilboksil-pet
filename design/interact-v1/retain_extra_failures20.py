from pathlib import Path
P=Path(__file__).resolve().parent
f=P/'verify_gate20.py';s=f.read_text(encoding='utf-8-sig')
s=s.replace("assert q['extra_tests'][2]['assertions_passed_with_identical_baseline_diagnostics']", "assert q['extra_tests'][2]['assertions_passed_with_identical_baseline_diagnostics']\nfor r in q['extra_tests']:\n if not r['passed'] and not r.get('assertions_passed_with_identical_baseline_diagnostics',False):rejected.append(r['name'])")
f.write_text(s,encoding='utf-8')
