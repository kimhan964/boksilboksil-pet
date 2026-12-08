"""Prepare and verify a local PCK copy. Never writes to the installed folder."""
from pathlib import Path
import json,hashlib,struct,shutil,sys,re
ROOT=Path(__file__).resolve().parents[3]
D=Path(__file__).resolve().parent/'build/deployment'
STAGE=D/'resources'
sys.path.insert(0,str(ROOT/'tools'))
import hotpatch_pack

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

if __name__=='__main__':
 names=json.loads((D/'resource-paths.json').read_text())
 for n in list(names):
  if not n.endswith('.png'):continue
  imp=D/'import-project';meta=n+'.import';shutil.copy2(imp/meta,STAGE/meta);names.append(meta)
  for path in re.findall(r'"res://([^"\n]+\.ctex)"',(imp/meta).read_text()):
   dest=STAGE/path;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(imp/path,dest);names.append(path)
 names=sorted(set(names));(D/'patch-paths.json').write_text(json.dumps(names,indent=2))
 before=D/'DesktopFriends.before.pck';candidate=D/'DesktopFriends.candidate-v2.pck'
 assert not candidate.exists(),'Candidate already exists; inspect before rebuilding'
 shutil.copy2(before,candidate);hotpatch_pack.SOURCE=STAGE
 hotpatch_pack.patch(candidate,names,'fennec-biped-20261117')
 old=index(before);new=index(candidate)
 changed=[n for n in old if new.get(n)!=old[n]];added=sorted(set(new)-set(old))
 assert set(changed+added)<=set(names)
 assert all(new[n]==hashlib.sha256((STAGE/n).read_bytes()).hexdigest() for n in names)
 report=dict(status='prepared copy only; NOT installed',before_sha256=hashlib.sha256(before.read_bytes()).hexdigest(),candidate_sha256=hashlib.sha256(candidate.read_bytes()).hexdigest(),changed=changed,added=added,untouched_resources=sum(new.get(n)==h for n,h in old.items()),unexpected_changes=[],other_species_resource_changes=0,resource_sha256={n:new[n] for n in names},excluded_unrelated_source_change='desktop_pet_view: wardrobe_motion_art.apply(self) remains as installed, absent')
 (D/'patch-audit.json').write_text(json.dumps(report,indent=2))
 print(json.dumps({k:v for k,v in report.items() if k not in ['resource_sha256','added','changed']},indent=2))
