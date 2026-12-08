"""Build a revision3 candidate from the installed 44e4... pack, never install it."""
from pathlib import Path
import hashlib,json,shutil,subprocess,os,re,sys,struct
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'walk3'))
from prepare_patch import index
P=Path(__file__).resolve().parent;ROOT=P.parents[2];D=P/'build/deployment6';STAGE=D/'resources';IMP=D/'import-project'
PACK=Path('C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview/DesktopFriends.pck')
BEFORE='0bc9f0410f7c2d8d2a8dbad49626201f2687eeb5c0e84f49fe2015553d14b445'
sys.path.insert(0,str(ROOT/'tools'));import hotpatch_pack
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(PACK)==BEFORE,'Installed PCK differs from the authorized baseline'
D.mkdir(exist_ok=True);STAGE.mkdir(exist_ok=True);IMP.mkdir(exist_ok=True)
names=['design/fennec-v1/walk4/build/'+n for n in ['manifest.json','adult.png','baby.png','adult-idle.png','baby-idle.png']]+['scripts/desktop_pet_view.gd','scripts/smooth_species_art.gd','scripts/smooth_species_motion.gd']+['assets/emotions-v1/fox/'+s+'.png' for s in ['adult','baby']]
for name in names:
 dest=STAGE/name;dest.parent.mkdir(parents=True,exist_ok=True)
 if name.endswith('.gd'):
  text=(ROOT/name).read_text(encoding='utf-8').replace('\tpreload("res://scripts/wardrobe_motion_art.gd").apply(self)\n','')
  if name=='scripts/smooth_species_motion.gd':
   with PACK.open('rb') as pf:
    header=pf.read(128);base,directory=struct.unpack_from('<QQ',header,24);pf.seek(directory);count=struct.unpack('<I',pf.read(4))[0]
    for _ in range(count):
     length=struct.unpack('<I',pf.read(4))[0];entry=pf.read(length).rstrip(b'\0').decode();off,size,md5,flags=struct.unpack('<QQ16sI',pf.read(36))
     if entry==name:pf.seek(base+off);text=pf.read(size).decode('utf-8').replace('\r\n','\n').replace('\r','');break
   needle='\t\tprogress=lerpf(float(curve[first]),float(curve[first+1]),position-first)'
   assert needle in text
   text=text if 'travel_sample_mode' in text else text.replace(needle,needle+'\n\t\tif metadata.get("travel_sample_mode", "linear")=="cel_hold":\n\t\t\tprogress=float(curve[first]) # Keep movement and the discrete drawn cel synchronized.')
  dest.write_text(text,encoding='utf-8')
 else:shutil.copy2(ROOT/name,dest)
 if name.endswith('.png'):
  target=IMP/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dest,target);
  if (ROOT/(name+'.import')).exists():shutil.copy2(ROOT/(name+'.import'),IMP/(name+'.import'))
(IMP/'project.godot').write_text('config_version=5\n[application]\nconfig/name="FennecImport6"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
env=os.environ.copy();env['APPDATA']=str(D/'isolated-user-data');env['LOCALAPPDATA']=env['APPDATA'];Path(env['APPDATA']).mkdir(exist_ok=True)
godot='C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe'
run=subprocess.run([godot,'--headless','--editor','--path',str(IMP),'--import'],capture_output=True,env=env,timeout=120)
(D/'import.log').write_bytes(run.stdout+run.stderr);assert run.returncode==0
for name in list(names):
 if not name.endswith('.png'):continue
 meta=name+'.import';shutil.copy2(IMP/meta,STAGE/meta);names.append(meta)
 for path in re.findall(r'"res://([^"\n]+\.ctex)"',(IMP/meta).read_text()):
  dest=STAGE/path;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(IMP/path,dest);names.append(path)
names=sorted(set(names));(D/'patch-paths.json').write_text(json.dumps(names,indent=2))
backup=D/'DesktopFriends.before.pck';candidate=D/'DesktopFriends.candidate6.pck'
# Preserve old workspace candidates before replacement.
if candidate.exists():
 archive=D/'previous-candidates';archive.mkdir(exist_ok=True)
 shutil.copy2(candidate,archive/(sha(candidate)+'.pck'))
 journal=candidate.with_name(candidate.name+'.fennec-biped6-20261117-journal.json')
 if journal.exists():journal.replace(archive/(sha(journal)+'.json'))
shutil.copy2(PACK,backup);shutil.copy2(PACK,candidate);shutil.copy2(PACK.parent/'LATEST-RUNTIME.json',D/'LATEST-RUNTIME.before.json')
hotpatch_pack.SOURCE=STAGE;hotpatch_pack.patch(candidate,names,'fennec-biped6-20261117')
old=index(backup);new=index(candidate);changed=[n for n in old if old[n]!=new.get(n)];added=sorted(set(new)-set(old))
assert set(changed+added)<=set(names)
audit=dict(status='PREPARED_NOT_INSTALLED',before_sha256=BEFORE,candidate_sha256=sha(candidate),changed=changed,added=added,other_species_resource_changes=0,untouched_resources=sum(new.get(n)==h for n,h in old.items()),resource_sha256={n:new[n] for n in names})
(D/'patch-audit.json').write_text(json.dumps(audit,indent=2));print(json.dumps({k:v for k,v in audit.items() if k!='resource_sha256'},indent=2))
