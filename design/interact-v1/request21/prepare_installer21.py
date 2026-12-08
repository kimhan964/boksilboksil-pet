from pathlib import Path
P=Path(__file__).resolve().parent
t=(P.parent/'install_prepared20.py').read_text(encoding='utf-8').replace('ROOT=P.parents[1]','ROOT=P.parents[2]').replace('candidate20','candidate21').replace('install_prepared20','install_prepared21').replace('v1-interact20-20261201','v1-request21-20261203').replace('INTERACT20','REQUEST21').replace("'interaction_version':20","'interaction_version':21").replace("'interact20_hotpatches'","'request21_hotpatches'")
start=t.index('def preflight(');end=t.index('\ndef rollback(',start)
t=t[:start]+'''def preflight(check_processes=True):
 if not __debug__:raise RuntimeError('Do not disable safety assertions')
 if OUTPUT.exists():raise RuntimeError('Backup/output folder already exists')
 a=load(P/'patch-audit.json');q=load(P/'validation.json');seal=load(P/'release-seal.json')
 assert sha(INSTALL/'DesktopFriends.pck')==BASELINE==a['baseline_sha256']
 assert sha(P/'candidate21.pck')==a['candidate_sha256']==q['candidate_sha256']==seal['candidate_sha256']
 assert shutil.disk_usage(INSTALL).free>2*(P/'candidate21.pck').stat().st_size+64*1024*1024
 assert q['status']=='PASS' and not q['new_failures'] and not q['nonidle_or_frame0_differences']
 assert len(q['tests'])==46 and len({(r['name'],r['baseline']) for r in q['tests']})==46
 from run20 import evaluate
 rejected,identical,allowed=evaluate(q['tests'])
 assert not rejected and allowed==q['explicit_allowlist']
 for name in ['request-results.json','zero-results.json','preview-results.json','visual-review.json']:
  assert load(P/name)['status']=='PASS',name
 for r in q['extra_tests']:
  assert r['passed'] or r.get('assertions_passed_with_identical_baseline_diagnostics',False)
 assert load(P/'timing-comparison.json')['status']=='PASS'
 for name,expected in seal['artifacts'].items():
  target=(P/name).resolve();assert target.is_relative_to(P)
  assert sha(target)==expected,'Changed artifact: '+name
 from pck19 import index
 old=index(INSTALL/'DesktopFriends.pck');new=index(P/'candidate21.pck')
 assert set(old)<=set(new)
 assert sorted(n for n in old if old[n]!=new[n])==a['changed']
 assert sorted(set(new)-set(old))==a['added']
 for name,expected in a['resources'].items():assert new[name]==expected==sha(P/'resources'/name)
 assert sha(P.parent/'candidate20.pck')==a['candidate20_sha256']
 if check_processes:stopped()
 print('REQUEST21 PREFLIGHT PASS — read only; installation unchanged')
 return a,q

'''+t[end:]
t=t.replace("['interact20_test','idle19_test'","['request21_test','request21_policy_test','interact20_test','idle19_test'")
start=t.index("  for name in ['SUMMARY.md'");end=t.index('\n   shutil.copy2',start)
t=t[:start]+"  for name in ['SUMMARY.md','patch-audit.json','validation.json','release-seal.json','install_prepared21.py','request_preview.webp','request_menu.png']:"+t[end:]
(P/'install_prepared21.py').write_text(t,encoding='utf-8')
