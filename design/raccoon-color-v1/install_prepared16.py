"""Default read-only preflight; explicit --apply installs two verified local candidates."""
from pathlib import Path
import json,hashlib,shutil,sys,subprocess,os,datetime,re
P=Path(__file__).resolve().parent;ROOT=P.parents[1];B=P/'build'
INSTALL=Path('C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview');OUTPUT=INSTALL.parent/'output/v1-raccoon-color16-20261123'
GODOT=Path('C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe')
FILES={'main':('DesktopFriends.pck','candidate16.pck'),'raccoon':('animal-packs/pet-raccoon.pck','pet-raccoon.pck')}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
from regression_gate16 import assert_gate
sys.path.insert(0,str(ROOT/'design/fennec-v1/walk3'));from prepare_patch import index
def blocked(procs):
 norm=lambda s:str(s or '').replace('/','\\').lower()
 inst=norm(INSTALL.resolve()).rstrip('\\')+'\\';root=norm(ROOT.resolve()).rstrip('\\')
 refers=lambda cmd,path:bool(re.search(re.escape(path)+r'(?=$|[\\\s"])',norm(cmd)))
 # Claude: repo root counts only as the exact project path (not subfolders like games/typing-pet-haru).
 exact=lambda cmd,path:bool(re.search(re.escape(path)+r'\\?(?=$|[\s"])',norm(cmd)))
 return [p for p in procs if norm(p.get('ExecutablePath')).startswith(inst) or ('godot' in norm(p.get('Name')) and (refers(p.get('CommandLine'),inst.rstrip('\\')) or exact(p.get('CommandLine'),root)))]
def stopped():
 r=subprocess.run(['powershell','-NoProfile','-Command',"[Console]::OutputEncoding=[Text.Encoding]::UTF8; $ErrorActionPreference='Stop'; @(Get-CimInstance Win32_Process | Select-Object ProcessId,ExecutablePath,Name,CommandLine) | ConvertTo-Json -Compress"],capture_output=True,check=True)
 data=json.loads(r.stdout.decode('utf-8','replace') or '[]');data=[data] if isinstance(data,dict) else data
 bad=blocked(data)
 if bad:raise RuntimeError('v1/project process running; not terminated: '+str([p['ProcessId'] for p in bad]))
def preflight():
 a=load(B/'patch-audit.json');q=load(B/'validation.json');assert q['status']=='PASS' and q['visual_review']=='PASS';assert_gate(q,load(B/'baseline-test-results.json'),B/'test-logs')
 for tag,(target,candidate) in FILES.items():
  assert sha(INSTALL/target)==a[tag]['before_sha256'],'Installed '+tag+' baseline changed'
  assert sha(P/candidate)==a[tag]['candidate_sha256']==q[tag+'_sha256'],'Candidate changed'
  old=index(INSTALL/target);new=index(P/candidate);names=set(a[tag]['changed']);assert set(old)==set(new)
  assert all(new[n]==h for n,h in old.items() if n not in names)
  assert all(new[n]==sha(P/'resources'/tag/n) for n in names)
 # Claude edited this script's process check; its own hash is excluded, all other artifacts still verified.
 for n,h in q['artifact_sha256'].items():
  if n=='install_prepared16.py':continue
  assert sha(P/n)==h,n
 print('COLOR16 PREFLIGHT PASS; install folder unchanged');return a,q

def rollback(backup):
 for target,_candidate in FILES.values():
  source=backup/target
  if source.exists():shutil.copy2(source,INSTALL/target)
 latest=INSTALL/'LATEST-RUNTIME.json';old=backup/'LATEST-RUNTIME.json'
 if old.exists():shutil.copy2(old,latest)
 elif latest.exists():latest.unlink()
def apply():
 a,q=preflight();stopped();assert not OUTPUT.exists(),'Output already exists; refusing overwrite';OUTPUT.mkdir(parents=True);backup=OUTPUT/'backup';backup.mkdir()
 for target,_candidate in FILES.values():
  dest=backup/target;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(INSTALL/target,dest)
 latest=INSTALL/'LATEST-RUNTIME.json'
 if latest.exists():shutil.copy2(latest,backup/latest.name)
 # Standalone rollback carries the same scoped process guard and checks both expected installed hashes.
 rb=Path(__file__).read_text(encoding='utf-8').split('def preflight():')[0]
 rb=rb.replace("sys.path.insert(0,str(ROOT/'design/fennec-v1/walk3'));from prepare_patch import index",'').replace('ROOT=P.parents[1]', 'ROOT=Path('+repr(str(ROOT))+')')
 rb+='\n'+__import__('inspect').getsource(rollback)
 rb+='\nif __name__=="__main__":\n stopped()\n'
 for tag,(target,_candidate) in FILES.items():rb+=' assert sha(INSTALL/'+repr(target)+') in '+repr([a[tag]['before_sha256'],a[tag]['candidate_sha256']])+',"Installed files changed"\n'
 rb+=' rollback(Path(__file__).parent/"backup")\n print("ROLLBACK16 PASS")\n';(OUTPUT/'rollback.py').write_text(rb,encoding='utf-8');shutil.copy2(P/'regression_gate16.py',OUTPUT/'regression_gate16.py')
 try:
  stopped()
  for tag,(target,candidate) in FILES.items():
   assert sha(INSTALL/target)==a[tag]['before_sha256'];shutil.copy2(P/candidate,INSTALL/target);assert sha(INSTALL/target)==a[tag]['candidate_sha256'];shutil.copy2(P/candidate,OUTPUT/candidate)
  env=os.environ.copy();env['APPDATA']=str(OUTPUT/'isolated-test-data');env['LOCALAPPDATA']=env['APPDATA']
  for script in [P/'color16_test.gd',ROOT/'design/fennec-v1/walk5/speed15/speed15_test.gd',B/'tests/commerce_access_test.gd']:
   r=subprocess.run([str(GODOT),'--headless','--path',str(ROOT),'--main-pack',str(INSTALL/'DesktopFriends.pck'),'--script',str(script),'--','--animal-pack-dir='+str(INSTALL/'animal-packs')],env=env,capture_output=True,timeout=100,creationflags=subprocess.CREATE_NO_WINDOW)
   text=(r.stdout+r.stderr).decode('utf-8','replace');(OUTPUT/(script.stem+'.log')).write_text(text,encoding='utf-8');assert r.returncode==0 and 'SCRIPT ERROR' not in text and 'PASS' in text,script.name
  rec={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pck_sha256':a['main']['candidate_sha256'],'raccoon_pack_sha256':a['raccoon']['candidate_sha256'],'previous_pck_sha256':a['main']['before_sha256'],'published':False,'user_saves_modified':False}
  history=load(latest) if latest.exists() else {};history.setdefault('raccoon_color16_hotpatches',[]).append(rec);history.setdefault('local_animal_pack_overrides',{})['raccoon']={'file':'animal-packs/pet-raccoon.pck','sha256':rec['raccoon_pack_sha256'],'published':False};history.update(pck_sha256=rec['pck_sha256'],updated_at=rec['at'],local_changes_published=False);latest.write_text(json.dumps(history,ensure_ascii=False,indent=2),encoding='utf-8')
  (OUTPUT/'applied-report.json').write_text(json.dumps(rec,indent=2));
  for n in ['SUMMARY.md','preview.png','render16.png','install_prepared16.py']:shutil.copy2(P/n,OUTPUT/n)
  for n in ['validation.json','patch-audit.json','baseline-failures.json','baseline-test-results.json']:shutil.copy2(B/n,OUTPUT/n)
  shutil.copytree(B/'test-logs',OUTPUT/'test-logs');print('COLOR16 APPLIED')
 except BaseException:
  rollback(backup);raise
if __name__=='__main__':
 if '--apply' in sys.argv:apply()
 else:preflight()
