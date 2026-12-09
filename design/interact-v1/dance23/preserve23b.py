from pathlib import Path
import json,hashlib
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
protected=json.loads((P/'protected23.json').read_text(encoding='utf-8'))
local=json.loads((P/'evidence23b/protected.json').read_text())
differences=[n for n,h in protected.items() if not Path(n).is_file() or sha(Path(n))!=h]
differences += [n for n,h in local.items() if sha(P/n)!=h]
installed=P.parents[3]/'복슬복슬펫/0.33.0-small-preview/DesktopFriends.pck'
baseline=sha(installed)
assert baseline=='a7a8265aeb5e8dda7c5a4b131a6995b993b8d06391f8e4e47f842cd6f08fca46'
report=dict(status='PASS' if not differences else 'FAIL',protected_request21_files=len(protected),protected_local_files=len(local),differences=differences,installed_sha256=baseline)
from pck19 import index
old=index(P/'candidate23.pck');new=index(P/'candidate23b.pck')
changed=sorted(n for n in old if old[n]!=new.get(n))
assert set(old)==set(new) and changed==['scripts/desktop_pet.gd','scripts/desktop_pet_motion.gd']
report['changed_from_candidate23']=changed
report['candidate23b_sha256']=sha(P/'candidate23b.pck')
(P/'evidence23b/preservation.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(report)
