from prepare17 import *
from inspect17 import INSTALL
sys.path.insert(0,str(ROOT/'design/fennec-v1/walk3'));from prepare_patch import index
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((B/'patch-audit.json').read_text())
for tag,original,candidate in [('main',INSTALL/'DesktopFriends.pck',P/'candidate17.pck'),('cat',INSTALL/'animal-packs/pet-cat.pck',P/'pet-cat.pck')]:
 assert sha(original)==a[tag]['before_sha256'] and sha(candidate)==a[tag]['candidate_sha256']
 old=index(original);new=index(candidate);assert old.keys()==new.keys()
 changes=[n for n in old if old[n]!=new[n]];assert changes==a[tag]['changed']
 assert all('/cat/' in n or n in ['assets/image-storage.json','assets/animal-packs.json'] for n in changes)
for name,key in [('image-storage.json',None),('animal-packs.json','animals')]:
 old=json.loads((BASE/'main/assets'/name).read_text());new=json.loads((P/'resources/main/assets'/name).read_text())
 if key:old=old[key];new=new[key]
 assert old.keys()==new.keys()
 assert all(v==new[k] for k,v in old.items() if not (k=='cat' or '/cat/' in k))
other={}
for f in (INSTALL/'animal-packs').glob('*.pck'):
 if f.name=='pet-cat.pck':continue
 assert sha(f)==sha(B/'animal-packs'/f.name);other[f.name]=sha(f)
report=json.loads((B/'resource-report.json').read_text())
for name,r in report.items():
 old=decode(name);assert list(old.size)==r['size'],name
assert len(report)==58
out={'status':'PASS','replaced_images':len(report),'other_species_pack_sha256':other,'non_cat_resource_changes':0,'runtime_script_changes':0,'shared_metadata_changes':'cat entries only','installed_main_sha256':sha(INSTALL/'DesktopFriends.pck'),'installed_cat_sha256':sha(INSTALL/'animal-packs/pet-cat.pck')}
(B/'resource-validation.json').write_text(json.dumps(out,indent=2));print('RESOURCE17 PASS',len(other),'other packs unchanged')
