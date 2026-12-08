from pathlib import Path
import sys,json,shutil,hashlib
P=Path(__file__).resolve().parent;ROOT=P.parents[1];B=P/'build';S=P/'resources';PACK=Path('C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview/DesktopFriends.pck');BEFORE='fca402a85cb47073a414c594804c79a27355336ace1c1a5a06620bf264dc008e'
sys.path.insert(0,str(ROOT/'design/fennec-v1/walk3'));from prepare_patch import index
sys.path.insert(0,str(ROOT/'tools'));import hotpatch_pack
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(PACK)==BEFORE
candidate=P/'candidate14.pck'
if candidate.exists():
 i=1
 while (B/('candidate14-r'+str(i)+'.pck')).exists():i+=1
 candidate.rename(B/('candidate14-r'+str(i)+'.pck'))
 journal=P/'candidate14.pck.ui-cute14-20261118-journal.json'
 if journal.exists():journal.rename(B/('candidate14-r'+str(i)+'-journal.json'))
shutil.copy2(PACK,candidate);names=[p.relative_to(S).as_posix() for p in S.rglob('*') if p.is_file()];hotpatch_pack.SOURCE=S;hotpatch_pack.patch(candidate,names,'ui-cute14-20261118')
old=index(PACK);new=index(candidate);changed=[n for n in old if old[n]!=new.get(n)];added=sorted(set(new)-set(old));assert set(changed+added)<=set(names)
audit={'before_sha256':BEFORE,'candidate_sha256':sha(candidate),'changed':changed,'added':added,'resource_sha256':{n:new[n] for n in names},'untouched_resources':sum(new.get(n)==h for n,h in old.items()),'all_other_resources_unchanged':True,'pack_increase_bytes':candidate.stat().st_size-PACK.stat().st_size};(B/'patch-audit.json').write_text(json.dumps(audit,indent=2));print('CANDIDATE14',audit['candidate_sha256'],audit['pack_increase_bytes'])
