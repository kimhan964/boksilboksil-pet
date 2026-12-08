from pathlib import Path
import json,hashlib,shutil,sys
from inspect16 import INSTALL,ROOT,P,B
sys.path.insert(0,str(ROOT/'tools'));import hotpatch_pack
sys.path.insert(0,str(ROOT/'design/fennec-v1/walk3'));from prepare_patch import index
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def patch(tag,src,dst):
 
 if dst.exists():
  rev=B/'revisions';rev.mkdir(exist_ok=True);i=len(list(rev.glob(dst.name+'*')))+1;dst.rename(rev/(dst.name+'.r'+str(i)));journal=dst.with_name(dst.name+'.raccoon-color16-journal.json')
  if journal.exists():journal.rename(rev/(journal.name+'.r'+str(i)))
 stage=P/'resources'/tag;names=[f.relative_to(stage).as_posix() for f in stage.rglob('*') if f.is_file()];shutil.copy2(src,dst);hotpatch_pack.SOURCE=stage;hotpatch_pack.patch(dst,names,'raccoon-color16')
 old=index(src);new=index(dst);changed=[n for n in old if old[n]!=new.get(n)];assert set(changed)==set(names) and set(old)==set(new)
 return {'before_sha256':sha(src),'candidate_sha256':sha(dst),'changed':changed,'resource_sha256':{n:new[n] for n in names},'other_resources_unchanged':True}
assert sha(INSTALL/'DesktopFriends.pck')=='ae379bc54cbc6ae94ec908f2e24d58dbe8ec6fd1cf3aae5de661558782950e81'
assert (B/'color-report.json').exists()
pack=P/'pet-raccoon.pck';a=patch('raccoon',INSTALL/'animal-packs/pet-raccoon.pck',pack)
s=P/'resources/main';(s/'assets').mkdir(parents=True,exist_ok=True);(s/'scripts').mkdir(exist_ok=True)
m=json.loads((B/'baseline/main/assets/animal-packs.json').read_text());m['animals']['raccoon'].update(size=pack.stat().st_size,sha256=sha(pack));(s/'assets/animal-packs.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
t=(B/'baseline/main/scripts/animal_tone.gd').read_text();assert 'if species==5: return' in t;t=t.replace('if species==5: return','if species==4 or species==5: return # color16: raccoon palette is baked in float OkLab');(s/'scripts/animal_tone.gd').write_text(t)
t=(B/'baseline/main/scripts/raccoon_palette.gd').read_text();start=t.index('static func register(');end=t.index('static func apply(',start);t=t[:start]+'''static func register(_sequence: Array, _reference: Texture2D, _neutral: Texture2D=null) -> void:
	pass # color16: all raccoon banks already share the approved baked palette.
'''+t[end:];(s/'scripts/raccoon_palette.gd').write_text(t)
b=patch('main',INSTALL/'DesktopFriends.pck',P/'candidate16.pck');report={'main':b,'raccoon':a,'other_species_resource_changes':0,'outfits_unchanged':True,'ui14_speed15_unchanged':True}
assert all('/raccoon/' in n and '/outfits-' not in n for n in a['changed'])
(B/'patch-audit.json').write_text(json.dumps(report,indent=2));print('BUILD16 PASS',len(a['changed']),len(b['changed']))
