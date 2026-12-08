"""Append optimized scripts to candidate21 using the existing PCK patcher."""
from pathlib import Path
import hashlib,json,shutil,sys
from pck19 import index
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[2]/'tools'))
import hotpatch_pack
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    out=P/'candidate22.pck'
    assert not out.exists(), 'Refusing to overwrite an existing candidate22'
    protected={p.name:sha(p) for p in P.glob('candidate21*.pck')}
    before=index(P/'candidate21.pck')
    names=['scripts/player_interaction.gd','scripts/pet_requests.gd']
    for name in names:
        assert sha(P/'evidence22/original'/Path(name).name)==before[name],name
    shutil.copy2(P/'candidate21.pck',out)
    hotpatch_pack.SOURCE=P/'resources'
    hotpatch_pack.patch(out,names,'optimize22')
    after=index(out)
    changed=sorted(n for n in before if before[n]!=after.get(n))
    assert changed==sorted(names) and set(before)==set(after)
    assert all(sha(P/n)==v for n,v in protected.items())
    audit=dict(candidate_sha256=sha(out),baseline_sha256=protected['candidate21.pck'],protected=protected,changed=changed,unchanged_entries=len(before)-len(changed),assets_unchanged=True)
    (P/'evidence22/patch-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    print(json.dumps(audit,indent=2))
if __name__=='__main__':main()
