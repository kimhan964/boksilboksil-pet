"""candidate20: default read-only preflight. ONLY Claude may invoke --apply.
Every validation subprocess uses interact-v1 as --path and an isolated profile.
"""
from pathlib import Path
import os,sys,json,hashlib,shutil,subprocess,datetime,ctypes,re
P=Path(__file__).resolve().parent
ROOT=P.parents[1]
INSTALL=ROOT.parent/'복슬복슬펫/0.33.0-small-preview'
OUTPUT=INSTALL.parent/'output/v1-interact20-20261201'
BASELINE='12786576c5058d2f1d8ea8fc74b11984b1e76907267844ab7b9b2d623295c379'
GODOT=Path('C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
load=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))

def norm(path):
 return os.path.normcase(os.path.abspath(str(path))).replace('/','\\').rstrip('\\')

def argv_windows(command):
 if not command:return []
 shell=ctypes.windll.shell32;kernel=ctypes.windll.kernel32
 shell.CommandLineToArgvW.restype=ctypes.POINTER(ctypes.c_wchar_p)
 shell.CommandLineToArgvW.argtypes=[ctypes.c_wchar_p,ctypes.POINTER(ctypes.c_int)]
 count=ctypes.c_int()
 ptr=shell.CommandLineToArgvW(command,ctypes.byref(count))
 if not ptr:raise RuntimeError('Cannot parse process command line')
 try:return [ptr[i] for i in range(count.value)]
 finally:kernel.LocalFree(ctypes.cast(ptr,ctypes.c_void_p))

def blocked(procs):
 root=norm(ROOT);inst=norm(INSTALL)
 within=lambda value:bool(value) and (norm(value)==inst or norm(value).startswith(inst+'\\'))
 bad=[]
 for proc in procs:
  exe=proc.get('ExecutablePath') or ''
  args=argv_windows(proc.get('CommandLine') or '')
  name=str(proc.get('Name') or '').lower()
  if within(exe):
   bad.append(proc);continue
  if 'godot' not in name:continue
  install_ref=any(within(arg) for arg in args if not arg.startswith('--'))
  exact_root=any(os.path.isabs(arg) and norm(arg)==root for arg in args if not arg.startswith('--'))
  equals_path=any(arg.startswith('--path=') and norm(arg[7:])==root for arg in args)
  if install_ref or exact_root or equals_path:bad.append(proc)
 return bad

def native_processes():
 """Read-only Toolhelp snapshot + QueryFullProcessImageName/NtQueryInformationProcess.
 WMI may be denied in the sandbox; this does not request elevation or change a process.
 """
 from ctypes import wintypes as W
 k=ctypes.WinDLL('kernel32',use_last_error=True);nt=ctypes.WinDLL('ntdll')
 class Entry(ctypes.Structure):
  _fields_=[('dwSize',W.DWORD),('cntUsage',W.DWORD),('th32ProcessID',W.DWORD),('th32DefaultHeapID',ctypes.c_size_t),('th32ModuleID',W.DWORD),('cntThreads',W.DWORD),('th32ParentProcessID',W.DWORD),('pcPriClassBase',W.LONG),('dwFlags',W.DWORD),('szExeFile',W.WCHAR*260)]
 class Unicode(ctypes.Structure):
  _fields_=[('Length',W.USHORT),('MaximumLength',W.USHORT),('Buffer',ctypes.c_void_p)]
 k.CreateToolhelp32Snapshot.argtypes=[W.DWORD,W.DWORD];k.CreateToolhelp32Snapshot.restype=W.HANDLE
 k.Process32FirstW.argtypes=[W.HANDLE,ctypes.POINTER(Entry)];k.Process32FirstW.restype=W.BOOL
 k.Process32NextW.argtypes=[W.HANDLE,ctypes.POINTER(Entry)];k.Process32NextW.restype=W.BOOL
 k.OpenProcess.argtypes=[W.DWORD,W.BOOL,W.DWORD];k.OpenProcess.restype=W.HANDLE
 k.CloseHandle.argtypes=[W.HANDLE];k.CloseHandle.restype=W.BOOL
 k.QueryFullProcessImageNameW.argtypes=[W.HANDLE,W.DWORD,W.LPWSTR,ctypes.POINTER(W.DWORD)];k.QueryFullProcessImageNameW.restype=W.BOOL
 nt.NtQueryInformationProcess.argtypes=[W.HANDLE,W.ULONG,ctypes.c_void_p,W.ULONG,ctypes.POINTER(W.ULONG)];nt.NtQueryInformationProcess.restype=W.LONG
 snap=k.CreateToolhelp32Snapshot(2,0)
 if snap==ctypes.c_void_p(-1).value:raise RuntimeError('Cannot enumerate processes')
 result=[]
 try:
  entry=Entry();entry.dwSize=ctypes.sizeof(Entry)
  more=k.Process32FirstW(snap,ctypes.byref(entry))
  while more:
   name=entry.szExeFile;pid=int(entry.th32ProcessID)
   relevant='godot' in name.lower() or 'desktopfriends' in name.lower()
   h=k.OpenProcess(0x1000,False,pid)
   if not h:
    if relevant:raise RuntimeError('Cannot inspect potentially relevant process PID '+str(pid))
   else:
    try:
     length=W.DWORD(32768);buf=ctypes.create_unicode_buffer(length.value)
     if not k.QueryFullProcessImageNameW(h,0,buf,ctypes.byref(length)):
      if relevant:raise RuntimeError('Cannot read executable path PID '+str(pid))
      path=''
     else:path=buf.value
     command=''
     if 'godot' in name.lower():
      size=W.ULONG();nt.NtQueryInformationProcess(h,60,None,0,ctypes.byref(size))
      if size.value<ctypes.sizeof(Unicode):raise RuntimeError('Cannot read Godot command line size PID '+str(pid))
      data=ctypes.create_string_buffer(size.value)
      status=nt.NtQueryInformationProcess(h,60,data,size.value,ctypes.byref(size))
      if status!=0:raise RuntimeError('Cannot read Godot command line PID '+str(pid))
      value=Unicode.from_buffer(data);address=ctypes.addressof(data)
      if not address<=value.Buffer<=address+len(data)-value.Length:raise RuntimeError('Invalid command-line buffer')
      command=ctypes.wstring_at(value.Buffer,value.Length//2)
     result.append({'ProcessId':pid,'ExecutablePath':path,'Name':name,'CommandLine':command})
    finally:k.CloseHandle(h)
   more=k.Process32NextW(snap,ctypes.byref(entry))
 finally:k.CloseHandle(snap)
 return result

def stopped():
 command="[Console]::OutputEncoding=[Text.Encoding]::UTF8; $ErrorActionPreference='Stop'; @(Get-CimInstance Win32_Process | Select-Object ProcessId,ExecutablePath,Name,CommandLine) | ConvertTo-Json -Compress"
 try:
  result=subprocess.run(['powershell','-NoProfile','-Command',command],capture_output=True,check=True)
  procs=json.loads(result.stdout.decode('utf-8','replace') or '[]')
 except (subprocess.CalledProcessError,json.JSONDecodeError):
  procs=native_processes()
 bad=blocked([procs] if isinstance(procs,dict) else procs)
 if bad:raise RuntimeError('v1/exact repository-root Godot is running (not terminated): '+str([v['ProcessId'] for v in bad]))

def preflight(check_processes=True):
 if not __debug__:raise RuntimeError("Do not disable safety assertions with -O")
 # No mkdir, copy, write, launch of Godot, or installation in this function.
 if OUTPUT.exists():raise RuntimeError('Backup/output folder already exists; refusing overwrite: '+str(OUTPUT))
 a=load(P/'patch-audit.json');q=load(P/'validation.json');seal=load(P/'release-seal.json')
 assert a['baseline_sha256']==BASELINE
 assert sha(INSTALL/'DesktopFriends.pck')==BASELINE,'Installed baseline SHA mismatch'
 assert shutil.disk_usage(INSTALL).free >= (INSTALL/'DesktopFriends.pck').stat().st_size+(P/'candidate20.pck').stat().st_size+64*1024*1024,'Insufficient backup space'
 assert sha(P/'candidate20.pck')==a['candidate_sha256']==q['candidate_sha256']==seal['candidate_sha256'],'Candidate SHA mismatch'
 assert q['status']=='PASS' and not q['new_failures'] and not q['nonidle_or_frame0_differences'],'Regression gate failed'
 assert len(q['tests'])==46 and len({(r['name'],r['baseline']) for r in q['tests']})==46,'Incomplete paired suite'
 assert load(P/'installer-tests.json')['status']=='PASS','Installer safety tests failed'
 assert load(P/'visual-review.json')['status']=='PASS','Visual review not approved'
 assert load(P/'geometry-checks.json')['status']=='PASS','Geometry/clothing gate failed'
 assert load(P/'interaction-results.json')['status']=='PASS','Interaction tests failed'
 assert load(P/'requirements-review.json')['status']=='PASS','Unresolved interaction requirements; Claude review required'
 for name,expected in seal['artifacts'].items():
  target=(P/name).resolve();assert target.is_relative_to(P)
  assert sha(target)==expected,'Artifact changed: '+name
 for name,expected in a['animal_pack_sha256'].items():
  assert sha(INSTALL/'animal-packs'/name)==expected,'Animal pack changed: '+name
 # Re-read PCK payload hashes independently. Unrelated UI14, colors, walk18 stay exact.
 sys.path.insert(0,str(P))
 from pck19 import index
 old=index(INSTALL/'DesktopFriends.pck');new=index(P/'candidate20.pck')
 assert set(old)<=set(new)
 assert sorted(n for n in old if old[n]!=new[n])==a['changed']
 assert sorted(set(new)-set(old))==a['added']
 assert set(a['resources'])==set(a['changed']+a['added'])
 for name,expected in a['resources'].items():
  assert new[name]==expected==sha(P/'resources'/name)
 from run20 import signature,evaluate
 rejected,identical,allowlisted=evaluate(q['tests'])
 assert not rejected and identical==q['baseline_identical_failures'] and allowlisted==q['explicit_allowlist'],'Regression evidence changed'
 extras={r['name']:r for r in q['extra_tests']}
 assert set(extras)=={'interact20_test','interact20_revision_test','pointer_carry_stability20_test','pointer_timing20_test'}
 for name,r in extras.items():
  if name=='pointer_carry_stability20_test':
   base=next(t for t in q['tests'] if t['name']=='pointer_carry_stability_test' and t['baseline'])
   assert r['returncode']==0 and signature(r)==signature(base),'Updated pointer contract failed'
  else:assert r['passed'],'Extra suite failed: '+name
 assert load(P/'timing-comparison.json')['status']=='PASS','Pointer timing changed'
 assert load(P/'input-preview-checks.json')['status']=='PASS','Input preview sequence failed'
 assert load(P/'gate-tests.json')['status']=='PASS','Allowlist mutation tests failed'
 if check_processes:stopped()
 print('INTERACT20 PREFLIGHT PASS — read only; installation unchanged')
 return a,q

def rollback(backup,expected_candidate,require_current=True):
 if not __debug__:raise RuntimeError("Do not disable safety assertions with -O")
 target=INSTALL/'DesktopFriends.pck'
 if require_current:
  assert sha(target) in [BASELINE,expected_candidate],'Refusing rollback over unrelated new PCK'
 assert sha(backup/'DesktopFriends.pck')==BASELINE,'Backup corrupted'
 shutil.copy2(backup/'DesktopFriends.pck',target)
 latest=INSTALL/'LATEST-RUNTIME.json'
 if (backup/'LATEST-RUNTIME.json').exists():
  shutil.copy2(backup/'LATEST-RUNTIME.json',latest)
 elif latest.exists():
  # Preserve the failed transaction record instead of deleting it.
  archive=backup.parent/'LATEST-RUNTIME.failed.json'
  if archive.exists():raise RuntimeError('Rollback archive already exists')
  latest.replace(archive)
 assert sha(target)==BASELINE

def isolated_test(pack,output):
 profile=P/'profile'/'post-install';profile.mkdir(parents=True,exist_ok=True)
 env=os.environ.copy();env['APPDATA']=str(profile);env['LOCALAPPDATA']=str(profile)
 for name in ['interact20_test','idle19_test','smooth18_test','commerce_access_test','walk_gait_v1_test']:
  script=P/'idle19_test.gd' if name=='idle19_test' else P/'tests'/(name+'.gd')
  cmd=[str(GODOT),'--headless','--path',str(P),'--main-pack',str(pack),'--script',str(script),'--quit-after','600',
       '--','--animal-pack-dir='+str(INSTALL/'animal-packs'),'--out='+str(P/'post-install-idle.json')]
  with (output/(name+'.log')).open('w',encoding='utf-8') as log:
   # The child exits itself; never terminate another process or kill on timeout.
   proc=subprocess.Popen(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
   code=proc.wait()
  text=(output/(name+'.log')).read_text(encoding='utf-8')
  assert code==0 and 'SCRIPT ERROR' not in text and 'Parse Error' not in text and ('PASS' in text or 'failures=0' in text),name+' failed'
  assert not re.search(r'failures=[1-9]',text),name+' failures'

def write_rollback(a):
 # Standalone rollback uses this exact guard and verified backups, no imports
 # from the working repository and no dependency on the installer staying put.
 import inspect
 prefix="from pathlib import Path\nimport os,sys,json,hashlib,shutil,subprocess,ctypes\n"
 prefix+="ROOT=Path("+repr(str(ROOT))+")\nINSTALL=Path("+repr(str(INSTALL))+")\n"
 prefix+="BASELINE="+repr(BASELINE)+"\nsha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()\n"
 text=prefix+'\n'.join(inspect.getsource(f) for f in [norm,argv_windows,blocked,native_processes,stopped,rollback])
 text+='\nif __name__=="__main__":\n stopped()\n rollback(Path(__file__).resolve().parent/"backup",'+repr(a['candidate_sha256'])+')\n print("INTERACT20 ROLLBACK PASS")\n'
 (OUTPUT/'rollback.py').write_text(text,encoding='utf-8')

def apply():
 a,q=preflight();stopped()
 # Refuse existing directories rather than overwriting backups or resuming silently.
 OUTPUT.mkdir(parents=True,exist_ok=False);backup=OUTPUT/'backup';backup.mkdir()
 shutil.copy2(INSTALL/'DesktopFriends.pck',backup/'DesktopFriends.pck')
 assert sha(backup/'DesktopFriends.pck')==BASELINE
 latest=INSTALL/'LATEST-RUNTIME.json'
 if latest.exists():shutil.copy2(latest,backup/latest.name)
 write_rollback(a) # Recovery exists BEFORE the first installed byte changes.
 try:
  stopped()
  assert sha(INSTALL/'DesktopFriends.pck')==BASELINE,'Baseline changed during backup'
  shutil.copy2(P/'candidate20.pck',INSTALL/'DesktopFriends.pck')
  assert sha(INSTALL/'DesktopFriends.pck')==a['candidate_sha256']
  shutil.copy2(P/'candidate20.pck',OUTPUT/'candidate20.pck')
  rec={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pck_sha256':a['candidate_sha256'],'previous_pck_sha256':BASELINE,'published':False,'user_saves_modified':False,'animal_packs_modified':False,'interaction_version':20}
  history=load(latest) if latest.exists() else {}
  history.setdefault('interact20_hotpatches',[]).append(rec)
  history.update(pck_sha256=rec['pck_sha256'],updated_at=rec['at'],local_changes_published=False)
  latest.write_text(json.dumps(history,ensure_ascii=False,indent=2),encoding='utf-8')
  isolated_test(INSTALL/'DesktopFriends.pck',OUTPUT)
  for name in ['SUMMARY.md','patch-audit.json','validation.json','release-seal.json','install_prepared20.py','render_interactions_1.png','render_interactions_2.png','render_interactions_3.png','render_interactions_4.png','interact_preview.webp']:
   shutil.copy2(P/name,OUTPUT/name)
  (OUTPUT/'applied-report.json').write_text(json.dumps(rec,indent=2),encoding='utf-8')
  print('INTERACT20 APPLIED — local only')
 except BaseException:
  # Also restores a partially copied file, but never bypasses the process guard.
  stopped();rollback(backup,a['candidate_sha256'],require_current=False)
  raise

if __name__=='__main__':
 if sys.argv[1:]==['--apply']:apply()
 elif not sys.argv[1:]:preflight()
 else:raise SystemExit('Usage: install_prepared20.py [--apply]; default is read-only')
