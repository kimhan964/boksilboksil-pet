"""Actions11: user-approved full-body keys, ordinary RIFE; no installed writes."""
from pathlib import Path
import sys,json,hashlib,ast,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'build3';B.mkdir(exist_ok=True)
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


LM=json.loads((B/'landmarks.json').read_text());keys={};report={'reference_height':197,'root':[128,232],'eye_distance':target,'eye_mid_x':mid,'registration':{},'actions':{}}
for name,lms in LM.items():
 sheet=Image.open(P/(name+'_1.png')).convert('RGBA');assert sheet.size==(1024,1024);keys[name]=[];report['registration'][name]=[]
 for i,lm in enumerate(lms):
  region=[i%2*512,i//2*512,i%2*512+512,i//2*512+512];eye_shift=np.array([0,0])
  if (name,i)==('stretch',2):region[1]-=16;eye_shift=np.array([0,16])
  if (name,i)==('stumble',0):region[2]+=16
  im,removed=clean(sheet.crop(region));source_bounds=box(im)
  pts=np.array(lm,float).reshape(2,2)+eye_shift;sc=target/float(np.linalg.norm(pts[1]-pts[0]));sc={("look",2):.455,("sniff",0):.455,("sniff",1):.455,("sniff",2):.455,("sniff",3):.455,("stumble",1):.475}.get((name,i),sc);z=im.resize((round(im.width*sc),round(im.height*sc)),Image.Resampling.LANCZOS)
  xy=(round(mid-pts[:,0].mean()*sc),ground-(box(z)[3]-1));out=Image.new('RGBA',(256,256));out.paste(z,xy);bb=box(out);assert min(bb[:2])>1 and max(bb[2:])<255,(name,i,bb)
  out.save(B/(name+'-key'+str(i)+'.png'));keys[name].append(out);report['registration'][name].append(dict(eyes=pts.reshape(-1).tolist(),source_region=region,recovered_cell_overflow=(name,i) in [("stretch",2),("stumble",0)],source_size=im.size,scale=sc,translation=xy,bounds=bb,source_bounds=source_bounds,registered_eye_distance=float(np.linalg.norm(pts[1]-pts[0]))*sc,projection_scale_override=(name=="sniff" or (name=="look" and i==2) or (name=="stumble" and i==1)),removed=removed))
idle=Image.open(ROOT/'assets/fennec-v1/adult-idle.png').convert('RGBA')
def interpolate_clean(a,b,steps,folder,name,segment):
 dense=max(24,steps*2);bake.interpolate(a,b,dense,folder)
 raw=[a]+[unmatte(Image.open(folder/'out'/f'{i+1:08d}.png')) for i in range(1,dense)]+[b]
 bad=set();vf=B/'visual-reject.json'
 if vf.exists():bad=set(json.loads(vf.read_text()).get(name,{}).get(str(segment),[]))
 good=[j for j,x in enumerate(raw) if ghost(x)<=20 and j not in bad];dig=[digest(x) for x in raw];states={(-1,0):(0,[])}
 for i in range(steps+1):
  choices=[0] if i==0 else ([dense] if i==steps else [j for j in good if j<dense])
  nxt={}
  for j in choices:
   if j not in good:continue
   for (prev,run),(cost,route) in states.items():
    if j<prev:continue
    r=run+1 if prev>=0 and dig[j]==dig[prev] else 1
    if r>2:continue
    v=(cost+(j-i*dense/steps)**2,route+[j]);key=(j,r)
    if key not in nxt or v[0]<nxt[key][0]:nxt[key]=v
  assert nxt,(name,segment,i,'insufficient clean monotonic frames')
  states=nxt
 route=min(states.values(),key=lambda v:v[0])[1]
 return [raw[j] for j in route[:-1]],[{'segment':segment,'source_index':j,'dense':dense,'ghost':ghost(raw[j])} for j in route[:-1]]
def atlas(cels):
 out=Image.new('RGBA',(2048,2048))
 for i,c in enumerate(cels):out.paste(c,(i%8*256,i//8*256))
 return out
def save_json(value,name):
 dest=ROOT/name;bk=B/'before'/name;bk.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists() and not bk.exists():shutil.copy2(dest,bk)
 dest.write_text(json.dumps(value,indent=2))
manifest=json.loads((ROOT/'assets/species-v3/fox/manifest.json').read_text());other=json.loads((ROOT/'assets/species-v3/raccoon/manifest.json').read_text());slap={}
for name in LM:
 marks=[0,15,30,40,50,59] if name=='stumble' else ([0,12,24,36,48,59] if name=='sneeze' else [0,3,6,9,12,15]);poses=[idle]+keys[name]+[idle];cels=[];frames=[]
 for j in range(5):
  print('RIFE',name,j,flush=True);cc,ff=interpolate_clean(poses[j],poses[j+1],marks[j+1]-marks[j],B/'rife'/name/str(j),name,j);cels+=cc;frames+=ff
 cels.append(idle);frames.append({'segment':5,'source_index':0,'dense':0,'ghost':ghost(idle)})
 # Explicit visual review: doubled mouth contour and pink paw-edge interpolation traces.
 for dst,src in {'stretch':{7:6},'toy':{5:6,7:8}}.get(name,{}).items():
  cels[dst]=cels[src].copy();frames[dst]=dict(frames[src],visual_hold_from=src)
 run=maximum=1
 for i in range(1,len(cels)):run=run+1 if digest(cels[i])==digest(cels[i-1]) else 1;maximum=max(maximum,run)
 assert maximum<=2,(name,maximum)
 report['actions'][name]={'count':len(cels),'key_indices':marks,'frames':frames,'max_consecutive_identical':maximum,'unique':len(set(digest(x) for x in cels)),'maximum_ghost':max(map(ghost,cels)),'endpoint_idle':cels[0].tobytes()==cels[-1].tobytes()==idle.tobytes()}
 review(cels,name)
 for age in ['adult','baby']:
  if len(cels)==16:
   save_resource(strip(cels),f'assets/species-v3/fox/{age}-{name}.png')
   manifest['stages'][age]['sequences'][name]={'file':age+'-'+name+'.png','count':16,'columns':16,'duration':other['stages'][age]['sequences'][name]['duration'],'anchors':[{'mouth':[144,167],'hand':[145,190]} for _ in cels],'root':[128,232],'fixed_cels':True}
  else:save_resource(atlas(cels),f'assets/slapstick-varco-v1/fox/{age}-{name}.png')
 if len(cels)==60:slap[name]={'frames':60,'distinct':report['actions'][name]['unique'],'clipped':0,'neutral_endpoints':True,'key_indices':marks}
save_json(manifest,'assets/species-v3/fox/manifest.json')
for age in ['adult','baby']:save_json({'reference_height':197,'root':[128,232],'cell_size':256,'columns':8,'count':60,'method':'Approved complete keys, ordinary RIFE v4.6, monotonic ghost rejection and <=2 holds','validation':slap},f'assets/slapstick-varco-v1/fox/{age}.json')
report['status']='BUILT_PENDING_REVIEW';(B/'build-report.json').write_text(json.dumps(report,indent=2));print('ACTIONS11 BUILD DONE',flush=True)
