from pathlib import Path
import sys,shutil,hashlib,json,time
P=Path(__file__).resolve().parent;ROOT=P.parents[2];S=P/'resources';INSTALL=ROOT.parent/'복슬복슬펫/0.33.0-small-preview'
sys.path.insert(0,str(ROOT/'tools'));import hotpatch_pack
from pck19 import index
BASE='12786576c5058d2f1d8ea8fc74b11984b1e76907267844ab7b9b2d623295c379'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(INSTALL/'DesktopFriends.pck')==BASE
assert sha(P.parent/'candidate20.pck')=='99573dfafcd493a056109af997c5bcee1728f9b40c4015b99dc20f94074ce7f0'
c=P/(sys.argv[1] if len(sys.argv)>1 else 'candidate21.pck')
if c.exists():
 d=P/'revisions';d.mkdir(exist_ok=True);shutil.copy2(c,d/('candidate21-'+sha(c)[:16]+'.pck'))
j=Path(str(c)+'.request21-journal.json')
if j.exists():
 d=P/'revisions';d.mkdir(exist_ok=True);j.rename(d/(j.name+'-'+str(time.time_ns())))
shutil.copy2(INSTALL/'DesktopFriends.pck',c)
names=sorted(f.relative_to(S).as_posix() for f in S.rglob('*.gd'))
hotpatch_pack.SOURCE=S;hotpatch_pack.patch(c,names,'request21')
a=index(INSTALL/'DesktopFriends.pck');b=index(c)
changed=sorted(n for n in a if a[n]!=b.get(n));added=sorted(set(b)-set(a))
assert set(changed+added)==set(names) and set(a)<=set(b)
(P/'patch-audit.json').write_text(json.dumps(dict(baseline_sha256=BASE,candidate_sha256=sha(c),candidate20_sha256=sha(P.parent/'candidate20.pck'),changed=changed,added=added,resources={n:b[n] for n in names},unexpected_changes=[],untouched_entries=sum(a[n]==b[n] for n in a)),indent=2))
print('CANDIDATE21',sha(c))
