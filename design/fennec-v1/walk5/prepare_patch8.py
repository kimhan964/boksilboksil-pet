"""Candidate8: patch only the existing fox manifest; preserve every image and script."""
from pathlib import Path
import sys,json,hashlib,shutil
P=Path(__file__).resolve().parent;ROOT=P.parents[2];S=P/'build_slow';D=S/'deployment8';STAGE=D/'resources'
sys.path.insert(0,str(P.parent/'walk3'));from prepare_patch import index
sys.path.insert(0,str(ROOT/'tools'));import hotpatch_pack
PACK=Path('C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview/DesktopFriends.pck')
BEFORE='66edf6bcff1027ea4b246dfcac53cf0b2db2e8753c92b96d303632fe70e30fc0'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(PACK)==BEFORE,'Installed baseline mismatch'
name='design/fennec-v1/walk5/build/manifest.json';names=[name]
before=json.loads((S/'manifest.json.before').read_text());after=json.loads((S/'manifest.json').read_text())
for age in ['adult','baby']:
 assert after['stages'][age]['cycle_seconds']==2.2
 for key,value in before['stages'][age].items():
  if key not in ['cycle_seconds','mean_speed_px_s']:assert after['stages'][age][key]==value,key
D.mkdir(exist_ok=True);target=STAGE/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(S/'manifest.json',target)
backup=D/'DesktopFriends.before.pck';candidate=D/'DesktopFriends.candidate8.pck'
assert not candidate.exists(),'Preserve existing candidate; do not overwrite'
shutil.copy2(PACK,backup);shutil.copy2(PACK,candidate);shutil.copy2(PACK.parent/'LATEST-RUNTIME.json',D/'LATEST-RUNTIME.before.json')
hotpatch_pack.SOURCE=STAGE;hotpatch_pack.patch(candidate,names,'fennec-biped8-20261117')
old=index(backup);new=index(candidate);changed=[n for n in old if old[n]!=new.get(n)];added=sorted(set(new)-set(old))
assert changed==names and not added,(changed,added)
audit=dict(status='PREPARED_NOT_INSTALLED',before_sha256=BEFORE,candidate_sha256=sha(candidate),changed=changed,added=added,other_species_resource_changes=0,all_other_resources_unchanged=True,untouched_resources=sum(new.get(n)==h for n,h in old.items()),resource_sha256={n:new[n] for n in names})
(D/'patch-paths.json').write_text(json.dumps(names,indent=2));(D/'patch-audit.json').write_text(json.dumps(audit,indent=2));print(json.dumps(audit,indent=2))
