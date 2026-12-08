from pathlib import Path
P=Path(__file__).resolve().parent;f=P/'run20.py';s=f.read_text(encoding='utf-8-sig')
old=" jobs=[(n,b) for n in prior+existing+['smooth18_test','idle19_test'] for b in [True,False]]\n with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(lambda a:run(*a),jobs))"
new=""" names=prior+existing+['smooth18_test','idle19_test']
 if '--candidate-only' in sys.argv:
  # Reuse this session's completed baseline only when its exact installed hash matches.
  previous=json.loads((P/'validation.json').read_text())
  audit=json.loads((P/'patch-audit.json').read_text())
  assert hashlib.sha256((INSTALL/'DesktopFriends.pck').read_bytes()).hexdigest()==audit['baseline_sha256']
  baseline=[r for r in previous['tests'] if r['baseline']]
  assert len(baseline)==23 and {r['name'] for r in baseline}==set(names)
  jobs=[(n,False) for n in names]
  with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:results=baseline+list(pool.map(lambda a:run(*a),jobs))
 else:
  jobs=[(n,b) for n in names for b in [True,False]]
  with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(lambda a:run(*a),jobs))"""
assert old in s;s=s.replace(old,new);f.write_text(s,encoding='utf-8')
