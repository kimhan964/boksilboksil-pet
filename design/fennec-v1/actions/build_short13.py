from pathlib import Path
import sys,json,hashlib,ast,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'short/build';B.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'tools'));import bake_wardrobe_v3 as bake
sys.path.insert(0,str(ROOT/'design/fox-jump-settle-v1'));from build_settle import components
for source,names in [(P.parent/'walk5/build_walk7.py',['box','eyes']),(P/'build_actions11.py',['digest','strip','review','unmatte','ghost','interpolate_clean','atlas'])]:
 tree=ast.parse(source.read_text(encoding='utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),str(source),'exec'))
master=Image.open(P.parent/'walk5/build/key_0.png').convert('RGBA');ee=eyes(master);target=float(np.linalg.norm(ee[1]-ee[0]));mid=float(ee[:,0].mean());ground=box(master)[3]-1
lm=json.loads((B/'landmarks-auto.json').read_text());fix={('drink_1',2):[276.9,213.2,370.4,198.8],('pet_2',2):[259.5,263.8,351.4,220.4],('look_1',1):[264.9,252.2,362.8,235.2],('groom_1',1):[258,246.2,351.7,236.9],('groom_1',2):[279.2,247.2,374.4,238.8],('rub_1',1):[291.4,261.4,375,213.8],('emotion_1',1):[258.4,242.1,351.1,238.7]}
for (n,i),v in fix.items():lm[n][i]=np.array(v).reshape(2,2).tolist()
(B/'landmarks.json').write_text(json.dumps(lm,indent=2))
report={'reference_height':197,'root':[128,232],'eye_distance':target,'eye_mid_x':mid,'registration':{},'actions':{},'files':[]};keys={};anchors={}
def save_resource(im,name):
 dest=ROOT/name;bk=B/'before'/name
 if dest.exists() and not bk.exists():bk.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dest,bk)
 dest.parent.mkdir(parents=True,exist_ok=True);im.save(dest);report['files'].append(name)
def save_json(obj,name):
 dest=ROOT/name;bk=B/'before'/name
 if dest.exists() and not bk.exists():bk.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dest,bk)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(obj,indent=2));report['files'].append(name)
preserved=[]
for pattern in ['assets/home-v2/fox/**/*','assets/dizzy-v1/fox/**/*','assets/species-v3/fox/*-sleep.png','assets/species-v3/fox/*-rest.png','assets/walk-gait-v1/fox/**/*']:
 preserved += [p for p in ROOT.glob(pattern) if p.is_file()]
snapshot={str(p.relative_to(ROOT)).replace(chr(92),'/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in preserved}
if not (B/'preserved.json').exists():(B/'preserved.json').write_text(json.dumps(snapshot,indent=2))
def clean_source(sheet,index):
 im=sheet.crop((index%2*512,index//2*512,index%2*512+512,index//2*512+512));a=np.array(im);rgb=a[:,:,:3].astype(int);white=(rgb.min(2)>=235)&(np.ptp(rgb,axis=2)<=25)
 for c in components(white):
  if 0 in c['box'][:2] or 512 in c['box'][2:]:
   for y,x,e in c['runs']:a[y,x:e]=0
 main=max(components(a[:,:,3]>=128),key=lambda c:c['area']);mask=np.zeros(a.shape[:2],np.uint8)
 for y,x,e in main['runs']:mask[y,x:e]=255
 mask=np.array(Image.fromarray(mask).filter(ImageFilter.MaxFilter(5)))>0;a[~mask]=0
 return Image.fromarray(a)
for name,ptslist in lm.items():
 action=name.rsplit('_',1)[0];keys[action]=[];anchors[action]=[];report['registration'][action]=[]
 for i,pts in enumerate(ptslist):
  im=clean_source(Image.open(P/'short'/(name+'.png')).convert('RGBA'),i);pts=np.array(pts);sc=target/np.linalg.norm(pts[1]-pts[0]);bounds=box(im);sc=min(sc,(mid-4)/max(1,pts[:,0].mean()-bounds[0]),(251-mid)/max(1,bounds[2]-pts[:,0].mean()),(ground-4)/(bounds[3]-bounds[1]));z=im.resize((round(512*sc),round(512*sc)),Image.Resampling.LANCZOS);xy=(round(mid-pts[:,0].mean()*sc),ground-(box(z)[3]-1));out=Image.new('RGBA',(256,256));out.paste(z,xy);bb=box(out);assert min(bb[:2])>1 and max(bb[2:])<255,(name,i,bb)
  out.save(B/(action+'-key'+str(i)+'.png'));keys[action].append(out);report['registration'][action].append(dict(eyes=pts.tolist(),scale=float(sc),translation=xy,bounds=bb,registered_eye_distance=float(np.linalg.norm(pts[1]-pts[0])*sc)))
  eye=pts.mean(0);mouth=eye+np.array([10,22]);hand=eye+np.array([5,65 if i in [0,3] else 36]);anchors[action].append({n:(v*sc+xy).tolist() for n,v in [('mouth',mouth),('hand',hand)]})
idle=keys['idlejump'][0];idle_anchor=anchors['idlejump'][0]
for name in ['assets/fennec-v1/adult-idle.png','design/fennec-v1/walk5/build/adult-idle.png','design/fennec-v1/walk5/build/baby-idle.png']:save_resource(idle,name)
jump_order=[0,1,1,1,2,2,2,2,2,2,2,3,3,3,0,0];jump=[keys['idlejump'][i] for i in jump_order];save_resource(strip(jump),'assets/fennec-v1/adult-jump.png');review(jump,'jump')
save_json({'method':'short idlejump_1; existing jump clock','key_hashes':{str(i):digest(k) for i,k in enumerate(keys['idlejump'])},'jump_keys':jump_order,'first_idle_exact':True},'assets/fennec-v1/hop.json')
for age in ['adult','baby']:save_resource(strip(keys['emotion']),f'assets/emotions-v1/fox/{age}.png')
review(keys['emotion'],'emotion')
manifest=json.loads((ROOT/'assets/species-v3/fox/manifest.json').read_text());other=json.loads((ROOT/'assets/species-v3/raccoon/manifest.json').read_text());banks={};slap={}
for name in [n for n in keys if n not in ['idlejump','emotion']]:
 loop=name=='struggle';marks=[0,15,30,45,60] if loop else ([0,15,30,40,50,59] if name=='stumble' else ([0,12,24,36,48,59] if name=='sneeze' else [0,3,6,9,12,15]));poses=keys[name]+[keys[name][0]] if loop else [idle]+keys[name]+[idle];aa=anchors[name]+[anchors[name][0]] if loop else [idle_anchor]+anchors[name]+[idle_anchor];cels=[];frames=[];an=[]
 for j in range(len(poses)-1):
  print('RIFE',name,j,flush=True);cc,ff=interpolate_clean(poses[j],poses[j+1],marks[j+1]-marks[j],B/'rife'/name/str(j),name,j);cels+=cc;frames+=ff
  for f in ff:
   t=f['source_index']/f['dense'];an.append({p:(np.array(aa[j][p])*(1-t)+np.array(aa[j+1][p])*t).tolist() for p in ['mouth','hand']})
 if not loop:cels.append(idle);frames.append({'ghost':ghost(idle)});an.append(idle_anchor)
 maximum=run=1
 for i in range(1,len(cels)):run=run+1 if digest(cels[i])==digest(cels[i-1]) else 1;maximum=max(maximum,run)
 assert maximum<=2,(name,maximum)
 banks[name]=cels;report['actions'][name]={'count':len(cels),'key_indices':marks,'frames':frames,'max_consecutive_identical':maximum,'unique':len(set(digest(x) for x in cels)),'maximum_ghost':max(map(ghost,cels))};review(cels,name)
 for age in ['adult','baby']:
  if len(cels)==16:
   save_resource(strip(cels),f'assets/species-v3/fox/{age}-{name}.png');manifest['stages'][age]['sequences'][name]={'file':age+'-'+name+'.png','count':16,'columns':16,'duration':other['stages'][age]['sequences'][name]['duration'],'anchors':an,'root':[128,232],'fixed_cels':True}
  elif loop:save_resource(atlas(cels),f'assets/struggle-v1/fox/{age}.png')
  else:save_resource(atlas(cels),f'assets/slapstick-varco-v1/fox/{age}-{name}.png')
 if len(cels)==60 and not loop:slap[name]={'frames':60,'distinct':report['actions'][name]['unique'],'clipped':0,'neutral_endpoints':True,'key_indices':marks}
 (B/'build-report.json').write_text(json.dumps(report,indent=2))
save_json(manifest,'assets/species-v3/fox/manifest.json')
sm=json.loads((ROOT/'assets/struggle-v1/fox/manifest.json').read_text());sm['method']='Approved short struggle_1; ordinary RIFE v4.6; shared adult/baby; original root/grip/cycle preserved';save_json(sm,'assets/struggle-v1/fox/manifest.json')
for age in ['adult','baby']:
 save_json({'reference_height':197,'root':[128,232],'cell_size':256,'columns':8,'count':60,'method':'Approved short keys, ordinary RIFE v4.6, monotonic ghost rejection <=2 holds','validation':slap},f'assets/slapstick-varco-v1/fox/{age}.json')
# Reuse the hold transition pair contract and pose normalization; resample with the same clean RIFE selector.
import build_hold_transitions as hold
poses={'idle':idle,'carry':keys['carry'][1],**{f'kick{i}':keys['struggle'][i] for i in range(4)}}
dizzy=Image.open(ROOT/'assets/dizzy-v1/fox/adult.png').convert('RGBA');poses.update({f'dizzy{i}':dizzy.crop((i*256,0,i*256+256,256)) for i in [0,3]})
for age in ['adult','baby']:
 folder=ROOT/'design/hold-transitions-v1/fox'/age
 for n,im in poses.items():save_resource(im,str((folder/(n+'.png')).relative_to(ROOT)).replace(chr(92),'/'))
 save_json({n:{'height':200,'scale':[1,1],'anchor':[128,232]} for n in poses},str((folder/'poses.json').relative_to(ROOT)).replace(chr(92),'/'))
for name,(a,b) in hold.PAIRS.items():
 print('HOLD',name,flush=True)
 if name=='pickup':
  c1,f1=interpolate_clean(idle,keys['carry'][0],8,B/'rife/hold'/name/'0','hold-'+name,0);c2,f2=interpolate_clean(keys['carry'][0],poses['carry'],8,B/'rife/hold'/name/'1','hold-'+name,1);cels=c1+c2+[poses['carry']];frames=f1+f2
 else:cc,frames=interpolate_clean(poses[a],poses[b],16,B/'rife/hold'/name,'hold-'+name,0);cels=cc+[poses[b]]
 out=Image.new('RGBA',(2048,768))
 for i,im in enumerate(cels):out.paste(im,(i%8*256,i//8*256))
 for age in ['adult','baby']:save_resource(out,f'assets/hold-transitions-v1/fox/{age}/{name}.png')
 report['actions']['hold-'+name]={'count':17,'frames':frames,'first_exact':cels[0].tobytes()==poses[a].tobytes(),'last_exact':cels[-1].tobytes()==poses[b].tobytes(),'maximum_ghost':max(map(ghost,cels))};review(cels,'hold-'+name)
assert json.loads((B/'preserved.json').read_text())=={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in snapshot}
report['files']=sorted(set(report['files']));report['status']='BUILT_PENDING_GPU_REVIEW';(B/'build-report.json').write_text(json.dumps(report,indent=2));print('SHORT13 BUILD DONE',flush=True)
