from pathlib import Path
import hashlib,json,shutil,sys
from pck19 import index
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[2]/'tools'))
import hotpatch_pack
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
NAMES=['scripts/'+n+'.gd' for n in ['desktop_pet','desktop_pet_motion','desktop_pet_view','friend_menu']]
def main():
 out=P/'candidate23b.pck'
 assert not out.exists(), 'Refusing to overwrite candidate23b'
 before=index(P/'candidate22.pck')
 assert sha(P/'candidate22.pck')=='a7a8265aeb5e8dda7c5a4b131a6995b993b8d06391f8e4e47f842cd6f08fca46'
 shutil.copy2(P/'candidate22.pck',out);hotpatch_pack.SOURCE=P/'resources';hotpatch_pack.patch(out,NAMES,'dance23b')
 after=index(out);changed=sorted(n for n in before if before[n]!=after.get(n))
 assert changed==sorted(NAMES) and set(before)==set(after)
 audit=dict(candidate_sha256=sha(out),baseline_sha256=sha(P/'candidate22.pck'),changed=changed,added=[],unchanged_entries=len(before)-len(changed),assets_unchanged=True,resources={n:after[n] for n in NAMES})
 (P/'evidence23b/patch-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
 print(audit)
if __name__=='__main__':main()
