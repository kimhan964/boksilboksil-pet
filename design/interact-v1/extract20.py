from pathlib import Path
import struct,hashlib,shutil
P=Path(__file__).resolve().parent
src=Path('C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview/DesktopFriends.pck')
assert hashlib.sha256(src.read_bytes()).hexdigest()=='12786576c5058d2f1d8ea8fc74b11984b1e76907267844ab7b9b2d623295c379'
with src.open('rb') as f:
 h=f.read(128);base,d=struct.unpack_from('<QQ',h,24);f.seek(d);n=struct.unpack('<I',f.read(4))[0];entries=[]
 for _ in range(n):
  k=struct.unpack('<I',f.read(4))[0];name=f.read(k).rstrip(b'\0').decode();off,size,md5,flags=struct.unpack('<QQ16sI',f.read(36));entries.append((name,off,size,md5))
 for name,off,size,md5 in entries:
  if not (name.startswith(('scripts/','tests/')) or name=='project.godot'):continue
  f.seek(base+off);data=f.read(size);assert hashlib.md5(data).digest()==md5
  dest=P/'baseline'/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
old=P.parent/'idle-v1/install19'
shutil.copy2(old/'project.godot',P/'project.godot')
shutil.copytree(old/'tests',P/'tests',dirs_exist_ok=True)
for name in ['idle19_test.gd','pck19.py']:shutil.copy2(old/name,P/name)
print('extracted installed baseline',len(entries))
