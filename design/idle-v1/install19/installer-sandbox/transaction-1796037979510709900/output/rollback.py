from pathlib import Path
import os,sys,json,hashlib,shutil,subprocess,ctypes
ROOT=Path('C:\\Users\\rlagk\\Documents\\바탕화면 친구')
INSTALL=Path('C:\\Users\\rlagk\\Documents\\바탕화면 친구\\design\\idle-v1\\install19\\installer-sandbox\\transaction-1796037979510709900\\install')
BASELINE='dd842600456cdda66a29d2ffd4e6c3c0e9bbdf4201883abdfe1189862f48418b'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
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

def stopped():
 command="[Console]::OutputEncoding=[Text.Encoding]::UTF8; $ErrorActionPreference='Stop'; @(Get-CimInstance Win32_Process | Select-Object ProcessId,ExecutablePath,Name,CommandLine) | ConvertTo-Json -Compress"
 result=subprocess.run(['powershell','-NoProfile','-Command',command],capture_output=True,check=True)
 procs=json.loads(result.stdout.decode('utf-8','replace') or '[]')
 bad=blocked([procs] if isinstance(procs,dict) else procs)
 if bad:raise RuntimeError('v1/exact repository-root Godot is running (not terminated): '+str([v['ProcessId'] for v in bad]))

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

if __name__=="__main__":
 stopped()
 rollback(Path(__file__).resolve().parent/"backup",'72168ecf589ac573fc209766fafd6d9ca3933cb2c574bd74199d19210dede80a')
 print("IDLE19 ROLLBACK PASS")
