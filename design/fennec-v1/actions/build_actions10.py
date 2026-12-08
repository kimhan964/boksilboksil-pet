"""Actions9: user-approved full-body keys, ordinary RIFE; no installed writes."""
from pathlib import Path
import sys,json,hashlib,ast,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'build2';B.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT/'tools'));import bake_wardrobe_v3 as bake
sys.path.insert(0,str(ROOT/'design/fox-jump-settle-v1'));from build_settle import components
# Load pure helpers only; importing the old builder would rebuild walk assets.
tree=ast.parse((P.parent/'walk5/build_walk7.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['box','eyes']],type_ignores=[]),'<walk helpers>','exec'))
def digest(im):return hashlib.md5(im.tobytes()).hexdigest()
def clean(im):
 a=np.array(im.convert('RGBA'));cc=components(a[:,:,3]>=128);main=max(cc,key=lambda c:c['area']);mask=np.zeros(a.shape[:2],np.uint8)
 for y,x,e in main['runs']:mask[y,x:e]=255
 mask=np.array(Image.fromarray(mask).filter(ImageFilter.MaxFilter(5)))>0
 removed=int(((a[:,:,3]>12)&~mask).sum());a[~mask]=0;a[a[:,:,3]==0]=0
 return Image.fromarray(a),removed
master=Image.open(P.parent/'walk5/build/key_0.png').convert('RGBA');ee=eyes(master);target=float(np.linalg.norm(ee[1]-ee[0]));mid=float(ee[:,0].mean());ground=box(master)[3]-1
def save_resource(im,name):
 dest=ROOT/name;backup=B/'before'/name
 if dest.exists() and not backup.exists():backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dest,backup)
 dest.parent.mkdir(parents=True,exist_ok=True);im.save(dest)
def strip(cels):
 im=Image.new('RGBA',(len(cels)*256,256))
 for i,c in enumerate(cels):im.paste(c,(i*256,0))
 return im
def review(cels,name):
 im=Image.new('RGB',(2048,540*((len(cels)+3)//4)),'#fff8ed');d=ImageDraw.Draw(im)
 for i,c in enumerate(cels):
  x=i%4*512;y=i//4*540;z=c.resize((512,512),Image.Resampling.NEAREST);im.paste(z,(x,y+28),z);d.line((x,y+28+ground*2,x+511,y+28+ground*2),fill='#789b83');d.text((x+8,y+7),str(i),fill='black')
 im.save(B/('review_'+name+'.png'))
def unmatte(im):
 rgb=np.asarray(im.convert('RGB'),dtype=float);r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2];spill=np.minimum(r-g,b-g)
 alpha=np.ones(r.shape);outside=spill>60;alpha[outside]=1-np.clip(spill[outside]/255,0,1);alpha[alpha<.025]=0
 safe=np.maximum(alpha,.001);rgba=np.empty((*alpha.shape,4),dtype=np.uint8)
 rgba[:,:,0]=np.clip((r-(1-alpha)*255)/safe,0,255);rgba[:,:,1]=np.clip(g/safe,0,255);rgba[:,:,2]=np.clip((b-(1-alpha)*255)/safe,0,255);rgba[:,:,3]=np.rint(alpha*255);rgba[alpha==0]=0
 return Image.fromarray(rgba)
def ghost(im):
 a=np.array(im)[:,:,3];interior=np.array(Image.fromarray(((a>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0
 return int((interior&(a>12)&(a<230)).sum())

LM={
'carry':[(282,217,368,215),(261,217,348,215),(282,232,369,230),(262,239,349,237)],
'struggle':[(291,235,380,229),(267,227,354,222),(287,228,378,223),(265,235,355,230)],
'dizzy':[(266,292,356,286),(238,266,324,226),(264,268,340,220),(258,228,348,222)]}
keys={};report={'reference_height':197,'root':[128,232],'registration':{},'actions':{}}
for name,lms in LM.items():
 sheet=Image.open(P/(name+'_1.png')).convert('RGBA');keys[name]=[];report['registration'][name]=[]
 for i,lm in enumerate(lms):
  im,removed=clean(sheet.crop((i%2*512,i//2*512,i%2*512+512,i//2*512+512)))
  pts=np.array(lm,float).reshape(2,2);sc=target/float(np.linalg.norm(pts[1]-pts[0]));z=im.resize((round(512*sc),round(512*sc)),Image.Resampling.LANCZOS)
  xy=(round(mid-pts[:,0].mean()*sc),ground-(box(z)[3]-1));out=Image.new('RGBA',(256,256));out.paste(z,xy);bb=box(out);assert min(bb[:2])>1 and max(bb[2:])<255,(name,i,bb)
  out.save(B/(name+'-key'+str(i)+'.png'));keys[name].append(out);report['registration'][name].append(dict(eyes=lm,scale=sc,translation=xy,bounds=bb,removed=removed))
idle=Image.open(ROOT/'assets/fennec-v1/adult-idle.png').convert('RGBA')
def flow(a,b,n,folder):
 bake.interpolate(a,b,n,folder)
 return [a]+[unmatte(Image.open(folder/'out'/f'{i+1:08d}.png')) for i in range(1,n)]+[b]
def filter_frames(raw,name):
 # Monotonic nearest-clean retiming: never reverse an action to evade the two-frame hold limit.
 n=len(raw);anchors=list(range(0,n,3)) if name=='carry' else (list(range(0,n,15)) if name=='struggle' else ([0,8,n-1] if name=='hold-pickup' else [0,n-1]))
 if n-1 not in anchors:anchors.append(n-1)
 rejected=set(range(5,12)) if name.startswith('hold-release') else set()
 good=[j for j,x in enumerate(raw) if ghost(x)<=20 and j not in rejected];states={(-1,0):(0,[])}
 for i in range(n):
  lo=max(x for x in anchors if x<=i);hi=min(x for x in anchors if x>=i)
  choices=[i] if i in anchors else [j for j in good if lo<=j<=hi]
  nxt={}
  for j in choices:
   if j not in good:continue
   for (prev,run),(cost,route) in states.items():
    if j<prev:continue
    r=run+1 if prev>=0 and digest(raw[j])==digest(raw[prev]) else 1
    if r>2:continue
    v=(cost+(j-i)**2,route+[j]);key=(j,r)
    if key not in nxt or v[0]<nxt[key][0]:nxt[key]=v
  assert nxt,(name,i,'insufficient clean monotonic frames')
  states=nxt
 route=min(states.values(),key=lambda v:v[0])[1];out=[raw[j] for j in route];replaced=[[i,j] for i,j in enumerate(route) if i!=j]

 maxrun=run=1
 for i in range(1,len(out)):run=run+1 if digest(out[i])==digest(out[i-1]) else 1;maxrun=max(maxrun,run)
 assert maxrun<=2,(name,maxrun)
 report['actions'][name]={'count':len(out),'max_consecutive_identical':maxrun,'unique':len(set(digest(c) for c in out)),'maximum_ghost':max(map(ghost,out)),'replacements':replaced,'visual_rejected_source_indices':sorted(rejected)}
 return out
def atlas(cels,cols,rows):
 im=Image.new('RGBA',(cols*256,rows*256))
 for i,c in enumerate(cels):im.paste(c,(i%cols*256,i//cols*256))
 return im
poses=[idle]+keys['carry']+[idle];carry=[]
for i in range(5):
 print('CARRY RIFE',i,flush=True);r=flow(poses[i],poses[i+1],12,B/'rife/carry'/str(i));carry += [r[0],r[4],r[8]]
carry=filter_frames(carry+[idle],'carry');review(carry,'carry')
mp=ROOT/'assets/species-v3/fox/manifest.json';backup=B/'before/assets/species-v3/fox/manifest.json';backup.parent.mkdir(parents=True,exist_ok=True)
if not backup.exists():shutil.copy2(mp,backup)
m=json.loads(mp.read_text())
for age in ['adult','baby']:
 save_resource(strip(carry),f'assets/species-v3/fox/{age}-carry.png')
 m['stages'][age]['sequences']['carry']={'file':age+'-carry.png','count':16,'columns':16,'duration':1.4,'anchors':[{'mouth':[144,167],'hand':[145,187]} for _ in carry],'root':[128,232],'fixed_cels':True}
mp.write_text(json.dumps(m,indent=2))
struggle=[]
for i in range(4):
 print('STRUGGLE RIFE',i,flush=True);struggle+=flow(keys['struggle'][i],keys['struggle'][(i+1)%4],15,B/'rife/struggle'/str(i))[:-1]
struggle=filter_frames(struggle,'struggle');review(struggle,'struggle');review(keys['dizzy'],'dizzy')
sm={'version':1,'species':'fox','method':'approved four complete poses; ordinary RIFE; adult/baby shared art','stages':{}}
for age in ['adult','baby']:
 save_resource(atlas(struggle,8,8),f'assets/struggle-v1/fox/{age}.png');save_resource(strip(keys['dizzy']),f'assets/dizzy-v1/fox/{age}.png')
 sm['stages'][age]={'file':age+'.png','count':60,'columns':8,'reference_height':197,'cycle_seconds':1.4,'root':[128,232],'grip':[128,164]}
p=ROOT/'assets/struggle-v1/fox/manifest.json';bk=B/'before/assets/struggle-v1/fox/manifest.json';bk.parent.mkdir(parents=True,exist_ok=True)
if not bk.exists():shutil.copy2(p,bk)
p.write_text(json.dumps(sm,indent=2))
# Reuse the existing bridge builder with identity normalization and corrected magenta unmatte.
import build_hold_transitions as hold
hold.unmatte=unmatte
for age in ['adult','baby']:
 folder=ROOT/'design/hold-transitions-v1/fox'/age;folder.mkdir(parents=True,exist_ok=True)
 pp={'idle':idle,'carry':carry[6],**{f'kick{i}':struggle[i*15] for i in range(4)},'dizzy0':keys['dizzy'][0],'dizzy3':keys['dizzy'][3]}
 for n,im in pp.items():save_resource(im,str((folder/(n+'.png')).relative_to(ROOT)))
 posefile=folder/'poses.json';bk=B/'before'/posefile.relative_to(ROOT);bk.parent.mkdir(parents=True,exist_ok=True)
 if posefile.exists() and not bk.exists():shutil.copy2(posefile,bk)
 posefile.write_text(json.dumps({n:{'height':200,'scale':[1,1],'anchor':[128,232]} for n in pp},indent=2))
 # Preserve old orange bridge atlases before the reused baker writes them.
 for name in hold.PAIRS:
  p=ROOT/f'assets/hold-transitions-v1/fox/{age}/{name}.png';bk=B/'before'/p.relative_to(ROOT);bk.parent.mkdir(parents=True,exist_ok=True)
  if p.exists() and not bk.exists():shutil.copy2(p,bk)
 if age=='adult':hold.build_case(('fox',age))
 for name in hold.PAIRS:
  p=ROOT/f'assets/hold-transitions-v1/fox/adult/{name}.png';im=Image.open(p).convert('RGBA');cels=[im.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256)) for i in range(17)]
  if age=='adult':
   start,end=hold.PAIRS[name];cels[0]=pp[start];cels[-1]=pp[end]
   if name=='pickup':cels=flow(idle,keys['carry'][0],8,B/'rife/pickup/0')[:-1]+flow(keys['carry'][0],keys['carry'][1],8,B/'rife/pickup/1')
   cels=filter_frames(cels,'hold-'+name);atlas(cels,8,3).save(p);review(cels,'hold_'+name)
  else:shutil.copy2(p,ROOT/f'assets/hold-transitions-v1/fox/baby/{name}.png')
report['actions']['dizzy']={'count':4,'unique':4,'max_consecutive_identical':1,'maximum_ghost':max(map(ghost,keys['dizzy']))}
report['status']='BUILT_PENDING_REVIEW';(B/'build-report.json').write_text(json.dumps(report,indent=2));print('ACTIONS10 BUILD DONE',flush=True)
