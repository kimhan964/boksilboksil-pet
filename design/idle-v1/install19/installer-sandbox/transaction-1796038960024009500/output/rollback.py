from pathlib import Path
import os,sys,json,hashlib,shutil,subprocess,ctypes
ROOT=Path('C:\\Users\\rlagk\\Documents\\바탕화면 친구')
INSTALL=Path('C:\\Users\\rlagk\\Documents\\바탕화면 친구\\design\\idle-v1\\install19\\installer-sandbox\\transaction-1796038960024009500\\install')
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
