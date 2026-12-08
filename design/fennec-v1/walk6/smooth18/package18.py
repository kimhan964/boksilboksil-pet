from inspect18 import *
import shutil
sys.path.insert(0,str(ROOT/'design/fennec-v1/walk3'));from prepare_patch import index
sys.path.insert(0,str(ROOT/'tools'));import hotpatch_pack
S=P/'resources';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();source=INSTALL/'DesktopFriends.pck';candidate=P/'candidate18.pck';before=sha(source)
assert before=='058820327b0501d192d4f999aa3ff77b58f85240b36f58f7c3f784c81885e596'
if candidate.exists():
 folder=B/'revisions';folder.mkdir(exist_ok=True);n=len(list(folder.glob('*.pck')));candidate.rename(folder/('candidate18-r'+str(n)+'.pck'))
 j=candidate.with_name(candidate.name+'.smooth18-journal.json')
 if j.exists():j.rename(folder/('journal-r'+str(n)+'.json'))
names=[f.relative_to(S).as_posix() for f in S.rglob('*') if f.is_file()];assert set(names)=={'design/fennec-v1/walk5/build/'+n for n in ['adult.png','baby.png','manifest.json']}
shutil.copy2(source,candidate);hotpatch_pack.SOURCE=S;hotpatch_pack.patch(candidate,names,'smooth18');a=index(source);b=index(candidate);assert a.keys()==b.keys();changed=[n for n in a if a[n]!=b[n]];assert set(changed)==set(names)
audit={'main':{'before_sha256':before,'candidate_sha256':sha(candidate),'changed':changed,'added':[],'resource_sha256':{n:b[n] for n in names}},'animal_pack_sha256':{f.name:sha(f) for f in (INSTALL/'animal-packs').glob('*.pck')},'non_fox_walk_changes':0,'runtime_script_changes':0}
(B/'patch-audit.json').write_text(json.dumps(audit,indent=2));print('PACKAGE18 PASS only 3 fox walk resources')
