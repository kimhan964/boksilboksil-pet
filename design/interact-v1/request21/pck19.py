from pathlib import Path
import struct,hashlib
def index(path):
 with path.open('rb') as f:
  header=f.read(128);base,directory=struct.unpack_from('<QQ',header,24)
  f.seek(directory);count=struct.unpack('<I',f.read(4))[0];entries={}
  for _ in range(count):
   n=struct.unpack('<I',f.read(4))[0];name=f.read(n).rstrip(b'\0').decode()
   off,size,digest,flags=struct.unpack('<QQ16sI',f.read(36));entries[name]=(base+off,size,digest,flags)
  result={}
  for name,(off,size,digest,flags) in entries.items():
   f.seek(off);data=f.read(size)
   assert len(data)==size and hashlib.md5(data).digest()==digest and flags==0,name
   result[name]=hashlib.sha256(data).hexdigest()
  return result
