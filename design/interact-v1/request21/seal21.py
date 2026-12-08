from pathlib import Path
import json,hashlib,subprocess,sys
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text(encoding='utf-8'))
for name in ['validation.json','request-results.json','zero-results.json','preview-results.json','visual-review.json']:
 assert load(P/name)['status']=='PASS',name
a=load(P/'patch-audit.json');a['animal_pack_sha256']=load(P.parent/'patch-audit.json')['animal_pack_sha256']
parent_seal=load(P.parent/'release-seal.json')
assert all(sha(P.parent/name)==expected for name,expected in parent_seal['artifacts'].items()),'candidate20 artifacts changed'
(P/'patch-audit.json').write_text(json.dumps(a,indent=2))
artifacts={}
for pattern in ['resources/scripts/*.gd','tests/*.gd','*.py','*.gd','*.md','*.json','*.gif','*.webp','request_menu.png','test-logs/*.log']:
 for f in P.glob(pattern):
  if f.name not in ['release-seal.json','preflight-report.json']:artifacts[f.relative_to(P).as_posix()]=sha(f)
(P/'release-seal.json').write_text(json.dumps({'candidate_sha256':sha(P/'candidate21.pck'),'artifacts':artifacts},indent=2))
with (P/'preflight.log').open('w',encoding='utf-8') as log:
 code=subprocess.Popen([sys.executable,'-X','utf8','-B',str(P/'install_prepared21.py')],cwd=P,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW).wait()
text=(P/'preflight.log').read_text(encoding='utf-8');print(text)
(P/'preflight-report.json').write_text(json.dumps({'status':'PASS' if code==0 else 'FAIL','returncode':code,'apply_executed':False,'candidate_sha256':sha(P/'candidate21.pck')},indent=2))
assert code==0
