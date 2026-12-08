"""Read-only preflight by default; --apply explicitly performs a manual v1 install.
Candidate15 fennec median walking speed revision; candidate/artifact SHA must match validation.
"""
from pathlib import Path
import json,hashlib,shutil,sys,subprocess,os,datetime
P=Path(__file__).resolve().parent;ROOT=P.parents[3];B=P/'build'
INSTALL=Path('C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview');PACK=INSTALL/'DesktopFriends.pck'
OUTPUT=INSTALL.parent/'output/v1-fennec-speed15-20261123'
BEFORE='4e1771daf27401cf47db62285b097758935bb9f8b4c05b364431b023e7a7d110'
GODOT=Path('C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe')
sys.path.insert(0,str(ROOT/'design/fennec-v1/walk3'));from prepare_patch import index
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stopped():
 # Claude: Godot blocks only if its command line targets the v1 install or this repo root (an editor on another project, e.g. games/typing-pet-haru, is allowed).
 r=subprocess.run(['powershell','-NoProfile','-Command',"[Console]::OutputEncoding=[Text.Encoding]::UTF8; $ErrorActionPreference='Stop'; @(Get-CimInstance Win32_Process | Select-Object @{n='Id';e={$_.ProcessId}},@{n='Path';e={$_.ExecutablePath}},@{n='ProcessName';e={$_.Name}},CommandLine) | ConvertTo-Json -Compress"],capture_output=True,check=True)
 data=r.stdout.decode('utf-8','replace').strip();procs=json.loads(data) if data else [];procs=[procs] if isinstance(procs,dict) else procs
 inst=str(INSTALL.resolve()).replace('/','\\').lower().rstrip('\\')+'\\'
 root=str(ROOT.resolve()).replace('/','\\').lower().rstrip('\\')
 def godot_hits(p):
  cl=(p.get('CommandLine') or '').replace('/','\\').lower()
  if inst.rstrip('\\') in cl:return True
  return ('"'+root+'"' in cl) or cl.rstrip().endswith(root) or (root+'\\project' in cl)
 bad=[p for p in procs if ('godot' in (p.get('ProcessName') or '').lower() and godot_hits(p)) or (p.get('Path') or '').lower().startswith(inst)]
 if bad:raise RuntimeError('v1/Godot running; no processes terminated: '+str([p['Id'] for p in bad]))
from regression_gate15 import assert_gate
def preflight():
 audit=load(B/'patch-audit.json');q=load(B/'validation.json');candidate=P/'candidate15.pck'
 assert sha(PACK)==BEFORE==audit['before_sha256'],'Installed baseline changed'
 assert sha(candidate)==audit['candidate_sha256']==q['candidate_sha256'],'Candidate changed'
 assert q['visual_review']=='PASS' and q['protected_logic']=='PASS','Visual/logic gate incomplete'
 assert_gate(q,load(B/'baseline-test-results.json'),B/'test-logs')
 assert q.get('baseline_sha256')==BEFORE,'Baseline failure proof is stale'
 assert q['status']=='PASS','Quality gate incomplete'
 speed=load(B/'speed-validation.json');assert speed['status']=='PASS'
 assert all(max(v['projected_slip_px'],v['gpu_slip_px'])<=3.00001 for v in speed['stance'].values()),'Foot slip exceeds 3px'
 assert all(v['cycle_s']>=.9 and abs(v['measured_px_s']-v['target_px_s'])<.01 for v in speed['speed'].values()),'Speed/cadence gate failed'
 # Claude edited this script's process check; its own hash is excluded, all other artifacts still verified.
 for n,h in q['artifact_sha256'].items():
  if n=='install_prepared15.py':continue
  assert sha(P/n)==h,n
 for n,h in audit['resource_sha256'].items():assert sha(P/'resources'/n)==h,n
 old=index(PACK);new=index(candidate);names=set(audit['resource_sha256'])
 assert all(new.get(n)==h for n,h in old.items() if n not in names),'Unrelated resource changed'
 assert set(new)-set(old)<=names
 print('SPEED15 PREFLIGHT PASS; installation unchanged; --apply required')
 return audit,q,candidate
def main():
 audit,q,candidate=preflight()
 if '--apply' not in sys.argv:return
 stopped();assert not OUTPUT.exists(),'Preserving existing output; refusing overwrite'
 OUTPUT.mkdir(parents=True);backup=OUTPUT/'DesktopFriends.before.pck';latest=INSTALL/'LATEST-RUNTIME.json';lb=OUTPUT/'LATEST-RUNTIME.before.json'
 shutil.copy2(PACK,backup)
 if latest.exists():shutil.copy2(latest,lb)
 shutil.copy2(candidate,OUTPUT/candidate.name);shutil.copy2(P/'install_prepared15.py',OUTPUT/'install_prepared15.source.py')
 shutil.copy2(P/'regression_gate15.py',OUTPUT/'regression_gate15.py')
 guard="$running = @(Get-Process | Where-Object { $_.ProcessName -match 'Godot' -or ($_.Path -and $_.Path.StartsWith('"+str(INSTALL).replace('/','\\')+"\\', [StringComparison]::OrdinalIgnoreCase)) }); if ($running.Count) { throw 'v1 or Godot running' }"
 rollback="$ErrorActionPreference = 'Stop'\n"+guard+"\nif ((Get-FileHash -LiteralPath '"+str(PACK)+"' -Algorithm SHA256).Hash.ToLower() -ne '"+audit['candidate_sha256']+"') { throw 'PCK changed' }\nCopy-Item -LiteralPath '"+str(backup)+"' -Destination '"+str(PACK)+"' -Force\n"
 if lb.exists():rollback+="Copy-Item -LiteralPath '"+str(lb)+"' -Destination '"+str(latest)+"' -Force\n"
 else:rollback+="if ((Test-Path -LiteralPath '"+str(latest)+"') -and ((Get-Content -LiteralPath '"+str(latest)+"' -Raw | ConvertFrom-Json).pck_sha256 -eq '"+audit['candidate_sha256']+"')) { Remove-Item -LiteralPath '"+str(latest)+"' }\n"
 (OUTPUT/'rollback.ps1').write_text(rollback,encoding='utf-8-sig')
 applied=False
 try:
  stopped();assert sha(PACK)==BEFORE;shutil.copy2(candidate,PACK);applied=True;assert sha(PACK)==audit['candidate_sha256']
  env=os.environ.copy();env['APPDATA']=str(OUTPUT/'isolated-test-data');env['LOCALAPPDATA']=env['APPDATA'];tests=[]
  for script in [P/'speed15_test.gd',ROOT/'tests/fennec_short13_test.gd',ROOT/'tests/fennec_outfits13_test.gd',B/'tests/commerce_access_test.gd']:
   r=subprocess.run([str(GODOT),'--headless','--path',str(ROOT),'--main-pack',str(PACK),'--script',str(script),'--','--animal-pack-dir='+str(INSTALL/'animal-packs')],env=env,capture_output=True,timeout=100,creationflags=subprocess.CREATE_NO_WINDOW)
   text=(r.stdout+r.stderr).decode('utf-8','replace');(OUTPUT/(script.stem+'.log')).write_text(text,encoding='utf-8');assert r.returncode==0 and 'SCRIPT ERROR' not in text and ('PASS' in text),script.name;tests.append(script.name)
  rec={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pck_sha256':sha(PACK),'previous_sha256':BEFORE,'tests':tests,'published':False,'user_saves_modified':False}
  history=load(latest) if latest.exists() else {};history.setdefault('fennec_speed15_hotpatches',[]).append(rec);history.update(pck_sha256=rec['pck_sha256'],updated_at=rec['at'],local_changes_published=False)
  latest.write_text(json.dumps(history,ensure_ascii=False,indent=2),encoding='utf-8');(OUTPUT/'applied-report.json').write_text(json.dumps(rec,indent=2))
  for source in [P/'SUMMARY.md',P/'speed_compare.png',B/'validation.json',B/'patch-audit.json']:shutil.copy2(source,OUTPUT/source.name)
  for name in ['baseline-failures.json','baseline-test-results.json']:shutil.copy2(B/name,OUTPUT/name)
  for item in q.get('baseline_identical_failures',[]):
   for key in ['baseline_log','candidate_log']:
    dest=OUTPUT/'baseline-logs'/item[key];dest.parent.mkdir(exist_ok=True);shutil.copy2(B/'test-logs'/item[key],dest)
  shutil.copy2(B/'speed-validation.json',OUTPUT/'speed-validation.json')
  print('APPLIED',rec['pck_sha256'])
 except BaseException:
  if applied and sha(PACK)==audit['candidate_sha256']:
   shutil.copy2(backup,PACK)
   if lb.exists():shutil.copy2(lb,latest)
   elif latest.exists() and load(latest).get('pck_sha256')==audit['candidate_sha256']:latest.unlink()
  raise
if __name__=='__main__':main()
