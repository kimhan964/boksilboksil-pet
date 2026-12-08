"""Explicit manual handoff for a session with write access to the dev folder.

Default is read-only preflight. --apply performs the user-authorized dev patch.
This script has NOT been run with --apply in the restricted Codex session.
"""
from pathlib import Path
import json,hashlib,shutil,sys,subprocess,os,datetime
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'walk3'))
from prepare_patch import index

ROOT=Path(__file__).resolve().parents[3]
D=Path(__file__).resolve().parent/'build_slow/deployment8'
INSTALL=Path('C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview')
PACK=INSTALL/'DesktopFriends.pck'
OUTPUT=INSTALL.parent/'output/v1-biped-walk8-20261117'
GODOT=Path('C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe')
sys.path.insert(0,str(ROOT/'tools'))
import hotpatch_pack

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def stopped():
 result=subprocess.run(['powershell','-NoProfile','-Command',"$ErrorActionPreference='Stop'; Get-Process | Where-Object { $_.ProcessName -match 'Godot|DesktopFriends|Boksil' } | Select-Object -ExpandProperty Id"],capture_output=True,text=True,check=True)
 if result.stdout.strip():raise RuntimeError('Game/engine running; stop deployment without terminating it: '+result.stdout.strip())

def run_tests(pack,folder):
 env=os.environ.copy();profile=folder/'isolated-test-user-data';profile.mkdir(exist_ok=True)
 env['APPDATA']=str(profile);env['LOCALAPPDATA']=str(profile)
 results=[]
 for name,path,marker in [('fennec',ROOT/'tests/fennec_routing_test.gd','FENNEC_ROUTING PASS'),('walk',ROOT/'tests/walk_gait_v1_test.gd','WALK_GAIT_V1 PASS'),('emotion',D/'emotion_pack_test.gd','EMOTION_TOY_TEST_PASSED'),('revision2',ROOT/'tests/fennec_revision2_test.gd','FENNEC_REVISION2 PASS')]:
  cmd=[str(GODOT),'--headless','--path',str(ROOT),'--main-pack',str(pack),'--script',str(path),'--','--animal-pack-dir='+str(INSTALL/'animal-packs'),'--fennec-proof='+str(D.parent/'build-report.json')]
  result=subprocess.run(cmd,env=env,capture_output=True,timeout=120)
  text=(result.stdout+result.stderr).decode('utf-8',errors='replace');(folder/(name+'-installed-test.log')).write_text(text,encoding='utf-8')
  ok=result.returncode==0 and marker in text and 'SCRIPT ERROR' not in text and 'Compilation failed' not in text
  results.append(dict(test=name,exit=result.returncode,passed=ok))
  if not ok:raise RuntimeError('Installed test failed: '+name)
 return results

def main():
 audit=json.loads((D/'patch-audit.json').read_text());names=json.loads((D/'patch-paths.json').read_text())
 assert sha(PACK)==audit['before_sha256'],'Installed PCK changed since preparation'
 assert sha(D/'DesktopFriends.candidate8.pck')==audit['candidate_sha256']
 for n,digest in audit['resource_sha256'].items():assert sha(D/'resources'/n)==digest,n
 quality=json.loads((D.parent.parent/'build_slow/validation.json').read_text())
 assert quality['candidate_sha256']==audit['candidate_sha256'],'Candidate GPU validation mismatch'
 assert quality['status']=='PASS','Candidate8 quality failed: adult GPU slip exceeds 3px; installation blocked'
 assert all(max(v['projected_slip_px'],v['gpu_sole_slip_px'])<=3 for v in quality['sequences'].values()),'Support slip exceeds 3px'
 print('PREFLIGHT PASS; matching GPU validation; install requires --apply')
 if '--apply' not in sys.argv:return
 stopped()
 assert not OUTPUT.exists(),'Output already exists: inspect it, do not overwrite a backup'
 OUTPUT.mkdir(parents=True)
 backup=OUTPUT/'DesktopFriends.before.pck';latest=INSTALL/'LATEST-RUNTIME.json';latest_backup=OUTPUT/'LATEST-RUNTIME.before.json'
 shutil.copy2(PACK,backup);shutil.copy2(latest,latest_backup)
 # Rollback is available before the first PCK write; refuses a newer PCK.
 rollback=f'''$ErrorActionPreference = 'Stop'
$running = @(Get-Process | Where-Object {{ $_.ProcessName -match 'Godot|DesktopFriends|Boksil' }})
if ($running.Count -gt 0) {{ throw 'Game running; rollback aborted.' }}
$pack = '{PACK}'
if ((Get-FileHash -LiteralPath $pack -Algorithm SHA256).Hash.ToLower() -ne '{audit['candidate_sha256']}') {{ throw 'PCK changed; rollback aborted.' }}
Copy-Item -LiteralPath '{backup}' -Destination $pack -Force
Copy-Item -LiteralPath '{latest_backup}' -Destination '{latest}' -Force
if ((Get-FileHash -LiteralPath $pack -Algorithm SHA256).Hash.ToLower() -ne '{audit['before_sha256']}') {{ throw 'Rollback hash mismatch.' }}
'''
 (OUTPUT/'rollback.ps1').write_text(rollback,encoding='utf-8-sig')
 old=index(PACK);hotpatch_pack.SOURCE=D/'resources'
 try:
  stopped();hotpatch_pack.patch(PACK,names,'fennec-biped8-20261117')
  assert sha(PACK)==audit['candidate_sha256']
  new=index(PACK)
  assert all(new[n]==digest for n,digest in old.items() if n not in names),'Unexpected resource change'
  tests=run_tests(PACK,OUTPUT)
  record=dict(at=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),pck_sha256=sha(PACK),previous_sha256=audit['before_sha256'],patch_resources=names,other_species_resource_changes=0,tests=tests,render_validation=quality,rollback_script=str(OUTPUT/'rollback.ps1'),published=False,user_saves_modified=False)
  history=json.loads(latest.read_text(encoding='utf-8-sig'));history.setdefault('fennec_biped_walk8_hotpatches',[]).append(record)
  history.update(updated_at=record['at'],pck_sha256=record['pck_sha256'],local_changes_published=False)
  latest.write_text(json.dumps(history,ensure_ascii=False,indent=2),encoding='utf-8')
  (OUTPUT/'applied-report.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
  shutil.copy2(D/'patch-audit.json',OUTPUT/'patch-audit.json')
  shutil.copy2(D.parent.parent/'build_slow/validation.json',OUTPUT/'render-validation.json')
  journal=PACK.with_name(PACK.name+'.fennec-biped8-20261117-journal.json')
  shutil.copy2(journal,OUTPUT/journal.name)
  print('APPLIED',record['pck_sha256'])
 except BaseException:
  shutil.copy2(backup,PACK);shutil.copy2(latest_backup,latest)
  raise

if __name__=='__main__':main()
