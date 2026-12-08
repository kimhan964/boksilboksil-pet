from pathlib import Path
import struct,hashlib,json,sys
P=Path(__file__).resolve().parent;ROOT=P.parents[3];B=P/'build';INSTALL=Path('C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview')
def entries(path):
 with path.open('rb') as f:
  h=f.read(128);base,directory=struct.unpack_from('<QQ',h,24);f.seek(directory);count=struct.unpack('<I',f.read(4))[0];rows=[]
  for _ in range(count):
   n=struct.unpack('<I',f.read(4))[0];name=f.read(n).rstrip(b'\0').decode();off,size,digest,flags=struct.unpack('<QQ16sI',f.read(36));rows.append((name,base+off,size))
  return rows
if __name__=='__main__':
 for tag,path in [('main',INSTALL/'DesktopFriends.pck')]+[(s,INSTALL/'animal-packs'/('pet-'+s+'.pck')) for s in ['cat','raccoon']]:
  rows=entries(path);(B/(tag+'-entries.json')).write_text(json.dumps(rows,indent=2));print(tag,len(rows),hashlib.sha256(path.read_bytes()).hexdigest())
  with path.open('rb') as f:
   for name,off,size in rows:
    if tag!='main' or name.startswith(('scripts/','tests/')) or 'design/fennec-v1/walk5/build/' in name or name.endswith(('image-storage.json','animal-packs.json')):
     f.seek(off);dest=B/'baseline'/tag/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(f.read(size))
  if tag=='main':print('\n'.join(n for n,o,s in rows if 'cat/' in n))
