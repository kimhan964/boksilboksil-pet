from pathlib import Path
import shutil,hashlib,json,struct,subprocess
P=Path('C:/Users/rlagk/Documents/바탕화면 친구/design/interact-v1/dance23')
S=P.parent/'request21'
assert not P.exists()
P.mkdir()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
protected={str(p):sha(p) for p in S.rglob('*') if p.is_file()}
(P/'protected23.json').write_text(json.dumps(protected,ensure_ascii=False,indent=2),encoding='utf-8')
for name in ['resources','tests']:shutil.copytree(S/name,P/name)
for name in ['project.godot','pck19.py','run20.py','idle19_test.gd','validate22.py','install_prepared22.py']:shutil.copy2(S/name,P/name)
shutil.copy2(S/'candidate22.pck',P/'candidate22.pck')
(P/'evidence23').mkdir()
# Inspect pack-authoritative files that were not part of earlier patches.
with (S/'candidate22.pck').open('rb') as f:
 h=f.read(128);base,directory=struct.unpack_from('<QQ',h,24);f.seek(directory);count=struct.unpack('<I',f.read(4))[0];entries={}
 for _ in range(count):
  n=struct.unpack('<I',f.read(4))[0];name=f.read(n).rstrip(b'\0').decode();off,size,md5,flags=struct.unpack('<QQ16sI',f.read(36));entries[name]=(base+off,size)
 for name in ['scripts/outfit_layer.gd','scripts/desktop_pet_motion.gd','scripts/desktop_pet_view.gd','scripts/desktop_pet.gd','scripts/friend_menu.gd']:
  off,size=entries[name];f.seek(off);data=f.read(size);dest=P/'resources'/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
print('Prepared',P,'protected files',len(protected))
