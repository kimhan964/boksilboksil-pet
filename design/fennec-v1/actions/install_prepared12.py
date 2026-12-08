"""Default read-only preflight. --apply is an explicit manual installation.
This preparation session never runs --apply. Refuses stale baseline or failed gates.
"""
from pathlib import Path
import json,hashlib,shutil,sys,subprocess,os,datetime
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'build4';D=B/'deployment12'
INSTALL=Path('C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview');PACK=INSTALL/'DesktopFriends.pck'
OUTPUT=INSTALL.parent/'output/v1-fennec-actions12-20261118'
BEFORE='4dae8f21275d3a26f2d725a3c0ead0020015f12fd74a72e2a3925939d9dfeb74'
GODOT=Path('C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe')
sys.path.insert(0,str(P.parent/'walk3'));from prepare_patch import index
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stopped():
 r=subprocess.run(['powershell','-NoProfile','-Command',"$ErrorActionPreference='Stop'; Get-Process | Where-Object { $_.ProcessName -match 'Godot|DesktopFriends|Boksil' } | Select-Object -ExpandProperty Id"],capture_output=True,text=True,check=True)
 if r.stdout.strip():raise RuntimeError('Game/engine running; will not terminate it: '+r.stdout.strip())
def preflight():
 audit=load(D/'patch-audit.json');quality=load(B/'validation.json');proof=load(B/'build-report.json');candidate=D/'DesktopFriends.candidate12.pck'
 assert sha(PACK)==BEFORE==audit['before_sha256'],'Installed baseline changed'
 assert sha(candidate)==audit['candidate_sha256']==quality['candidate_sha256'],'Candidate changed'
 assert quality['status']=='PASS' and quality.get('visual_review')=='PASS','Quality gate incomplete or failed'
 assert len(quality['tests'])>=7 and all(t['passed'] for t in quality['tests']),'Candidate tests failed'
 assert sha(B/'build-report.json')==quality['source_build_sha256'],'Build proof changed'
 for a,v in proof['actions'].items():
  assert v['max_consecutive_identical']<=2 and v['unique']>=4,a
  assert v['maximum_ghost']<=20,a
 for n,h in quality.get('source_sha256',{}).items():assert sha(ROOT/n)==h,n
 for n,h in quality['artifact_sha256'].items():assert sha(B/n)==h,n
 for n,h in audit['resource_sha256'].items():assert sha(D/'resources'/n)==h,n
 old=index(PACK);new=index(candidate);names=set(audit['resource_sha256'])
 assert all(new.get(n)==h for n,h in old.items() if n not in names),'Unrelated resource changed'
 assert set(new)-set(old)<=names,'Unexpected added resource'
 print('ACTIONS12 PREFLIGHT PASS; no installed files changed; --apply required')
 return audit,quality,candidate

def main():
 audit,quality,candidate=preflight()
 if '--apply' not in sys.argv:return
 stopped();assert not OUTPUT.exists(),'Preserve existing output/backup; refusing overwrite'
 OUTPUT.mkdir(parents=True);backup=OUTPUT/'DesktopFriends.before.pck';latest=INSTALL/'LATEST-RUNTIME.json';latest_backup=OUTPUT/'LATEST-RUNTIME.before.json'
 shutil.copy2(PACK,backup)
 if latest.exists():shutil.copy2(latest,latest_backup)
 shutil.copy2(candidate,OUTPUT/candidate.name);shutil.copy2(P/'install_prepared12.py',OUTPUT/'install_prepared12.source.py')
 # Restore only if installed bytes still match this candidate. Never erase later work.
 rollback=f"$ErrorActionPreference = 'Stop'\n$running = @(Get-Process | Where-Object {{ $_.ProcessName -match 'Godot|DesktopFriends|Boksil' }})\nif ($running.Count -gt 0) {{ throw 'Game running' }}\nif ((Get-FileHash -LiteralPath '{PACK}' -Algorithm SHA256).Hash.ToLower() -ne '{audit['candidate_sha256']}') {{ throw 'PCK changed' }}\nCopy-Item -LiteralPath '{backup}' -Destination '{PACK}' -Force\n"
 if latest_backup.exists():rollback+=f"Copy-Item -LiteralPath '{latest_backup}' -Destination '{latest}' -Force\n"
 (OUTPUT/'rollback.ps1').write_text(rollback,encoding='utf-8-sig')
 applied=False
 try:
  stopped();assert sha(PACK)==BEFORE;shutil.copy2(candidate,PACK);applied=True;assert sha(PACK)==audit['candidate_sha256']
  profile=OUTPUT/'isolated-test-user-data';profile.mkdir();env=os.environ.copy();env['APPDATA']=str(profile);env['LOCALAPPDATA']=str(profile);tests=[]
  for name,marker in [('fennec_actions12_test','ACTIONS12_HOME PASS'),('fennec_actions12_previous_test','ACTIONS12_PREVIOUS_TEST PASS'),('fennec_actions11_hold_test','ACTIONS11_HOLD_TEST PASS'),('fennec_actions10_boundaries_test','FENNEC_BOUNDARIES_TEST'),('walk_gait_v1_test','WALK_GAIT_V1 PASS')]:
   r=subprocess.run([str(GODOT),'--headless','--path',str(ROOT),'--main-pack',str(PACK),'--script',str(ROOT/'tests'/(name+'.gd')),'--','--animal-pack-dir='+str(INSTALL/'animal-packs')],env=env,capture_output=True,timeout=150,creationflags=subprocess.CREATE_NO_WINDOW)
   text=(r.stdout+r.stderr).decode('utf-8',errors='replace');(OUTPUT/(name+'.log')).write_text(text,encoding='utf-8');assert r.returncode==0 and marker in text and 'SCRIPT ERROR' not in text,name;tests.append(name)
  record={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pck_sha256':sha(PACK),'previous_sha256':BEFORE,'patch_resources':list(audit['resource_sha256']),'tests':tests,'quality':quality,'published':False,'user_saves_modified':False}
  history=load(latest) if latest.exists() else {};history.setdefault('fennec_actions12_hotpatches',[]).append(record);history.update(pck_sha256=record['pck_sha256'],updated_at=record['at'],local_changes_published=False);latest.write_text(json.dumps(history,ensure_ascii=False,indent=2),encoding='utf-8')
  (OUTPUT/'applied-report.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
  for n in ['patch-audit.json','patch-paths.json']:shutil.copy2(D/n,OUTPUT/n)
  for n in ['SUMMARY-D.md','validation.json','build-report.json']+list(quality['artifact_sha256']):
   dest=OUTPUT/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(B/n,dest)
  print('APPLIED',record['pck_sha256'])
 except BaseException:
  if applied and sha(PACK)==audit['candidate_sha256']:
   shutil.copy2(backup,PACK)
   if latest_backup.exists():shutil.copy2(latest_backup,latest)
  raise
if __name__=='__main__':main()
