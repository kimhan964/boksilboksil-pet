from pathlib import Path
import json,re
P=Path(__file__).resolve().parent
s=(P/'install_prepared23.py').read_text(encoding='utf-8')
for old,new in [('candidate23','candidate23b'),('v1-dance23-','v1-dance23b-'),('release-seal23.json','release-seal23b.json'),('evidence23/','evidence23b/'),("P/'evidence23'","P/'evidence23b'"),("OUTPUT/'evidence23'","OUTPUT/'evidence23b'"),('DANCE23','DANCE23B'),('install_prepared23.py','install_prepared23b.py'),('dance23_hotpatches','dance23b_hotpatches')]:s=s.replace(old,new)
candidate=json.loads((P/'evidence23b/patch-audit.json').read_text())['candidate_sha256']
s=re.sub(r"CANDIDATE='[0-9a-f]+'",'CANDIDATE='+repr(candidate),s)
s=s.replace('in (22,23)',"in (22,'23b')").replace("r['version']==23","r['version']=='23b'")
s=s.replace('dance23_test-23.json','dance23_test-23b.json').replace("dance['sequences']==96","dance['sequences']==480")
s=s.replace("dance['checks']>=277676","dance['checks']>=1769505")
s=s.replace("P/'evidence23b/preview.json'","P/'evidence23/preview.json'")
s=s.replace(" if check_processes:stopped()"," print('DANCE23B ARTIFACT/GATES/DISK PASS; process check pending',flush=True)\n if check_processes:stopped()")
s=s.replace("'dance_version':23","'dance_version':'23b'")
s=s.replace(" assert load(P/'evidence23b/preservation.json')['status']=='PASS'"," assert load(P/'evidence23b/preservation.json')['status']=='PASS'\n assert sha(P/'candidate23.pck')=='cd77ec386c91fbed59be99388def12873b53752863aa0ec3af282a36f8947999'")
(P/'install_prepared23b.py').write_text(s,encoding='utf-8')
s=(P/'seal23.py').read_text(encoding='utf-8').replace('evidence23/','evidence23b/').replace('release-seal23.json','release-seal23b.json')
# Prior preview remains a 23 visual reference, not a rerender of the new scheduler.
s=s.replace("paths|=set(P.glob('evidence23b/*.json'))", "paths|={P/'evidence23/preview.json'}\npaths|=set(P.glob('evidence23b/*.json'))")
(P/'seal23b.py').write_text(s,encoding='utf-8')
s=(P/'preflight23.py').read_text(encoding='utf-8').replace('evidence23/','evidence23b/').replace('install_prepared23.py','install_prepared23b.py').replace('DANCE23 PREFLIGHT','DANCE23B PREFLIGHT')
s=s.replace('apply_executed=False)',"apply_executed=False,nonprocess_checks_passed='DANCE23B ARTIFACT/GATES/DISK PASS' in text,process_blocked='v1/exact repository-root Godot is running' in text)")
(P/'preflight23b.py').write_text(s,encoding='utf-8')
print('prepared23b installer, seal and read-only preflight runners')
