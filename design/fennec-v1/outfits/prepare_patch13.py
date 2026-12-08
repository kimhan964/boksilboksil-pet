"""Patch a COPY of the exact installed PCK; keep unrelated installed resources."""
from pathlib import Path
import json,hashlib,struct,shutil,sys,difflib
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'build';D=B/'deployment13';STAGE=D/'resources'
PACK=Path('C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview/DesktopFriends.pck')
BEFORE='a53a8ca90f5bb27b6feee8843cc4595410e62bfb746491c9aeca70e68bd679aa'
sys.path.insert(0,str(P.parent/'walk3'));from prepare_patch import index
sys.path.insert(0,str(ROOT/'tools'));import hotpatch_pack
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def contents(pack):
 with pack.open('rb') as f:
  h=f.read(128);base,di=struct.unpack_from('<QQ',h,24);f.seek(di);count=struct.unpack('<I',f.read(4))[0];entries={}
  for _ in range(count):
   n=struct.unpack('<I',f.read(4))[0];name=f.read(n).rstrip(b'\0').decode();off,size,md,flags=struct.unpack('<QQ16sI',f.read(36));entries[name]=(base+off,size)
  result={}
  for name,(off,size) in entries.items():
   if name.startswith('scripts/') and (name.endswith('.gd') or name.endswith('.gdshader')) or name=='assets/image-storage.json':f.seek(off);result[name]=f.read(size)
  return result
def merge(before,after,installed):
 a=before.splitlines(True);b=after.splitlines(True);s=installed
 for group in reversed(list(difflib.SequenceMatcher(a=a,b=b).get_grouped_opcodes(2))):
  i=group[0][1];j=group[-1][2];k=group[0][3];l=group[-1][4];old=''.join(a[i:j]);new=''.join(b[k:l])
  assert s.count(old)==1,('Installed context mismatch',old[:200]);s=s.replace(old,new,1)

 return s
def main():
 assert sha(PACK)==BEFORE,'Installed baseline changed';D.mkdir(parents=True,exist_ok=True);original=contents(PACK);edits=json.loads((B/'script-edits.json').read_text(encoding='utf-8'))
 names=[]
 for f,e in edits.items():
  n='scripts/'+f;old=original[n].decode('utf-8-sig').replace('\r\n','\n');result=merge(e['before'],e['after'],old)
  target=STAGE/n;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(result,encoding='utf-8');names.append(n)
 resources=json.loads((B/'build-report.json').read_text())['files']+json.loads((P.parent/'actions/short/build/build-report.json').read_text())['files']
 for n in sorted(set(resources)):
  if not n.startswith('assets/') and n not in ['design/fennec-v1/walk5/build/adult-idle.png','design/fennec-v1/walk5/build/baby-idle.png']:continue
  dest=STAGE/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/n,dest);names.append(n)
 # New fox action decoder intentionally reads PNG directly, bypassing old orange storage entries.
 candidate=D/'DesktopFriends.candidate13.pck';backup=D/'DesktopFriends.before.pck'
 if not backup.exists():shutil.copy2(PACK,backup)
 assert not candidate.exists(),'Candidate exists: use a new directory/revision, do not overwrite evidence'
 shutil.copy2(PACK,candidate);hotpatch_pack.SOURCE=STAGE;hotpatch_pack.patch(candidate,names,'fennec-outfits13-20261118')
 old=index(backup);new=index(candidate);changed=[n for n in old if old[n]!=new.get(n)];added=sorted(set(new)-set(old));assert set(changed+added)<=set(names)
 audit=dict(status='PREPARED_NOT_INSTALLED',before_sha256=BEFORE,candidate_sha256=sha(candidate),changed=changed,added=added,other_species_resource_changes=0,all_other_resources_unchanged=True,resource_sha256={n:new[n] for n in names})
 (D/'patch-audit.json').write_text(json.dumps(audit,indent=2));(D/'patch-paths.json').write_text(json.dumps(names,indent=2));print(json.dumps({k:v for k,v in audit.items() if k!='resource_sha256'},indent=2))
if __name__=='__main__':main()
