from prepare17 import *
import shutil
from inspect17 import INSTALL
sys.path.insert(0,str(ROOT/'tools'));import hotpatch_pack
sys.path.insert(0,str(ROOT/'design/fennec-v1/walk3'));from prepare_patch import index
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
S=P/'resources';(S/'main/assets').mkdir(parents=True,exist_ok=True)
images=json.loads((BASE/'main/assets/image-storage.json').read_text());old_images=json.loads(json.dumps(images));walk=json.loads((BASE/'main/assets/walk-v14/cat/manifest.json').read_text());base_ref=walk['stages']['adult']['reference_height'];report={}
def frames(name,count):return [Image.open(B/'banks'/name/(str(i)+'.png')).convert('RGBA') for i in range(count)]
def key(name,i):return Image.open(B/'keys'/(name+'-'+str(i)+'.png')).convert('RGBA')
def scaled(im,height):
 factor=height/base_ref;bb=box(im);factor=min(factor,226/max(1,232-bb[1]),123/max(1,128-bb[0]),123/max(1,bb[2]-128));z=im.resize((round(256*factor),round(256*factor)),Image.Resampling.LANCZOS);out=Image.new('RGBA',(256,256));out.paste(z,(round(128-128*factor),round(232-232*factor)));return out,factor
def write_json(tag,name,obj):
 p=S/tag/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def save_bank(name,cels,columns,rows=None):
 canvas=Image.new('RGBA',(columns*256,(rows if rows else (len(cels)+columns-1)//columns)*256))
 for i,c in enumerate(cels):canvas.paste(c,(i%columns*256,i//columns*256))
 entry=images['res://'+name];file=entry['file'].removeprefix('res://');dest=S/'cat'/file;dest.parent.mkdir(parents=True,exist_ok=True);canvas.save(dest,lossless=True,quality=100,method=4,exact=True);entry['size']=list(canvas.size);entry['offset']=[0,0];report[name]={'count':len(cels),'columns':columns,'size':list(canvas.size),'sha256':sha(dest)}
def anchors(im):
 try:xy=eyes(im).mean(0)
 except AssertionError:
  bb=box(im);xy=np.array([(bb[0]+bb[2])*.5+16,bb[1]+(bb[3]-bb[1])*.36])
 return {'mouth':(xy+np.array([9,17])).tolist(),'hand':(xy+np.array([4,42])).tolist()}
v3=json.loads((BASE/'cat/assets/species-v3/cat/manifest.json').read_text());struggle=json.loads((BASE/'cat/assets/struggle-v1/cat/manifest.json').read_text())
for age in ['adult','baby']:
 spec=walk['stages'][age];height=spec['reference_height'];cels=[Image.open(B/'contact'/age/(str(i)+'.png')).convert('RGBA') for i in range(60)];rendered=[scaled(c,height)[0] for c in cels];contact=json.loads((B/'contact'/age/'contact.json').read_text());ratio=height/base_ref
 save_bank('assets/walk-v14/cat/'+age+'.png',rendered,8,8);save_bank('assets/walk-v14/cat/'+age+'-idle.png',[scaled(key('idlejump_1',0),height)[0]],1)
 residual=[r['point'][0]+contact['stride']*r['cel']/60 for r in contact['frames']];centers={side:float(np.median([residual[r['cel']] for r in contact['frames'] if r['side']==side])) for side in [0,1]}
 spec['root_offsets']=[[-.75*(residual[r['cel']]-centers[r['side']])*ratio,r['root_offset'][1]*ratio] for r in contact['frames']];spec['travel_curve']=[i/60 for i in range(61)];spec['travel_sample_mode']='cel_hold';spec['source_key_count']=4
 for action in ['idle','walk','jump','eat','drink','pet','carry','look','sniff','wave','stretch','groom','rub','toy']:
  raw=frames(action,16) if action!='walk' else [cels[round(i*59/15)] for i in range(16)];cs=[scaled(c,v3['stages'][age]['reference_height'])[0] for c in raw];seq=v3['stages'][age]['sequences'][action];seq['anchors']=[anchors(c) for c in cs];save_bank('assets/species-v3/cat/'+age+'-'+action+'.png',cs,16)
 cs=[scaled(c,struggle['stages'][age]['reference_height'])[0] for c in frames('struggle',60)];save_bank('assets/struggle-v1/cat/'+age+'.png',cs,8,8)
 for action in ['stumble','sneeze']:
  sm=json.loads((BASE/'cat/assets/slapstick-varco-v1/cat'/(age+'.json')).read_text());cs=[scaled(c,sm['reference_height'])[0] for c in frames(action,60)];save_bank('assets/slapstick-varco-v1/cat/'+age+'-'+action+'.png',cs,8,8)
 for action in ['pickup','idle_entry','carry_entry','release0','release1','release2','release3','recover']:
  save_bank('assets/hold-transitions-v1/cat/'+age+'/'+action+'.png',[scaled(c,200)[0] for c in frames('hold-'+action,17)],8,3)
 save_bank('assets/emotions-v1/cat/'+age+'.png',[scaled(c,height)[0] for c in [key('emotion_1',0),key('emotion_1',1),key('emotion_1',2),key('emotion_2',2)]],4)
 save_bank('assets/dizzy-v1/cat/'+age+'.png',[scaled(c,height)[0] for c in [key('stumble_1',1),key('stumble_1',2),key('stumble_1',2),key('idlejump_2',3)]],4)
write_json('cat','assets/species-v3/cat/manifest.json',v3)
for tag in ['main','cat']:write_json(tag,'assets/walk-v14/cat/manifest.json',walk)
assert all(v==images[k] for k,v in old_images.items() if '/cat/' not in k)
write_json('main','assets/image-storage.json',images)
(B/'resource-report.json').write_text(json.dumps(report,indent=2))
def patch(tag,src,dst):
 if dst.exists():
  folder=B/'revisions';folder.mkdir(exist_ok=True);n=len(list(folder.glob(dst.name+'*')))+1;dst.rename(folder/(dst.name+'.r'+str(n)));journal=dst.with_name(dst.name+'.cat-arms17-journal.json')
  if journal.exists():journal.rename(folder/(journal.name+'.r'+str(n)))
 stage=S/tag;names=[p.relative_to(stage).as_posix() for p in stage.rglob('*') if p.is_file()];shutil.copy2(src,dst);hotpatch_pack.SOURCE=stage;hotpatch_pack.patch(dst,names,'cat-arms17');old=index(src);new=index(dst);changes=[n for n in old if old[n]!=new.get(n)];added=list(set(new)-set(old));assert set(changes+added)<=set(names)
 assert all('/cat/' in n for n in changes+added if n not in ['assets/image-storage.json','assets/animal-packs.json'])
 return {'before_sha256':sha(src),'candidate_sha256':sha(dst),'changed':changes,'added':added,'resource_sha256':{n:new[n] for n in names},'other_resources_unchanged':True}
a=patch('cat',INSTALL/'animal-packs/pet-cat.pck',P/'pet-cat.pck');packs=json.loads((BASE/'main/assets/animal-packs.json').read_text());packs['animals']['cat'].update(size=(P/'pet-cat.pck').stat().st_size,sha256=sha(P/'pet-cat.pck'));write_json('main','assets/animal-packs.json',packs);b=patch('main',INSTALL/'DesktopFriends.pck',P/'candidate17.pck');(B/'patch-audit.json').write_text(json.dumps({'main':b,'cat':a,'other_species_resource_changes':0,'runtime_script_changes':0,'other_image_storage_entries_changed':0},indent=2));print('PACKAGE17',len(report),'images',flush=True)
