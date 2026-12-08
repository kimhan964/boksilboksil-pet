"""Actions9: user-approved full-body keys, ordinary RIFE; no installed writes."""
from pathlib import Path
import sys,json,hashlib,ast,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'build';B.mkdir(exist_ok=True)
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
# Reviewed eye, mouth, hand landmarks in each original 512-square cell (TL,TR,BL,BR).
LM={
'idlejump_2':[(281,234,370,231,332,252,305,350),(265,264,350,263,316,282,276,354),(283,201,371,199,330,220,307,278),(265,239,353,236,311,260,289,322)],
'eat_1':[(283,253,372,251,334,276,331,321),(264,248,349,243,314,269,311,299),(285,244,374,241,338,263,333,300),(261,242,349,237,315,260,303,342)],
'drink_1':[(280,233,369,232,331,252,309,330),(259,232,348,228,310,254,310,289),(287,213,379,210,339,237,336,268),(264,226,352,222,314,246,300,339)],
'sleep_1':[(290,258,384,247,345,279,313,390),(299,342,388,333,348,351,317,392),(313,314,403,303,365,330,328,388),(280,265,374,243,336,275,292,309)],
'pet_1':[(278,217,371,203,334,238,303,350),(264,243,354,202,320,238,300,353),(259,246,345,202,313,242,305,309),(272,222,365,207,330,237,315,347)]}
report={'target_eye_distance':target,'target_eye_mid_x':mid,'ground':ground,'reference_height':197,'registration':{},'actions':{}}
keys={};anchors={}
for name,landmarks in LM.items():
 sheet=Image.open(P/(name+'.png')).convert('RGBA');ks=[];ans=[];reg=[]
 for i,lm in enumerate(landmarks):
  im,removed=clean(sheet.crop((i%2*512,i//2*512,i%2*512+512,i//2*512+512)))
  pts=np.array(lm[:4],float).reshape(2,2);sc=target/float(np.linalg.norm(pts[1]-pts[0]));z=im.resize((round(512*sc),round(512*sc)),Image.Resampling.LANCZOS)
  xy=(round(mid-pts[:,0].mean()*sc),ground-(box(z)[3]-1));out=Image.new('RGBA',(256,256));out.paste(z,xy);bb=box(out);assert min(bb[:2])>1 and max(bb[2:])<255,(name,i,bb)
  out.save(B/(name+'-key'+str(i)+'.png'));ks.append(out)
  ans.append({'mouth':[round(lm[4]*sc+xy[0],3),round(lm[5]*sc+xy[1],3)],'hand':[round(lm[6]*sc+xy[0],3),round(lm[7]*sc+xy[1],3)]})
  reg.append(dict(source_eye_points=pts.tolist(),scale=sc,translation=xy,bounds=bb,removed_pixels=removed,registered_eye_distance=target))
 keys[name]=ks;anchors[name]=ans;report['registration'][name]=reg
idle=keys['idlejump_2'][0];idle_anchor=anchors['idlejump_2'][0]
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
for n in ['assets/fennec-v1/adult-idle.png','design/fennec-v1/walk5/build/adult-idle.png','design/fennec-v1/walk5/build/baby-idle.png']:save_resource(idle,n)
# Preserve the shared 0.9-second clock. Four source poses, same 16-slot bank contract.
jump_order=[0,1,1,1,2,2,2,2,2,2,2,3,3,3,0,0];jump=[keys['idlejump_2'][i] for i in jump_order]
save_resource(strip(jump),'assets/fennec-v1/adult-jump.png');review(jump,'jump');review([idle]*16,'idle')
hop={'method':'actions9 approved idlejump_2, existing jump_gait clock','key_hashes':{str(i):digest(k) for i,k in enumerate(keys['idlejump_2'])},'jump_keys':jump_order,'first_idle_exact':True}
(ROOT/'assets/fennec-v1/hop.json').write_text(json.dumps(hop,indent=2))
mp=ROOT/'assets/species-v3/fox/manifest.json';backup=B/'before/assets/species-v3/fox/manifest.json';backup.parent.mkdir(parents=True,exist_ok=True)
if not backup.exists():shutil.copy2(mp,backup)
manifest=json.loads(mp.read_text());durations={'eat':3.2,'drink':3.2,'sleep':3.6,'pet':2.4}
for action,duration in durations.items():
 poses=[idle]+keys[action+'_1']+[idle];aa=[idle_anchor]+anchors[action+'_1']+[idle_anchor];cels=[];an=[];records=[]
 for k in range(5):
  print('RIFE',action,k,flush=True);flow=bake.interpolate(poses[k],poses[k+1],12,B/'rife12'/action/str(k));cels.append(poses[k]);an.append(aa[k]);records.append({'source':'key','key':k,'ghost':ghost(poses[k])})
  for j in [1,2]:
   nominal=j*4;choices=[]
   for q in (range(1,6) if j==1 else range(7,12)):
    candidate=unmatte(Image.open(B/'rife12'/action/str(k)/'out'/f'{q+1:08d}.png'));g=ghost(candidate)
    if g<=20:choices.append((abs(q-nominal),q,candidate,g))
   held=not choices
   if choices:
    _,q,cel,g=min(choices,key=lambda v:v[0]);t=q/12
   else:
    cel=poses[k if j==1 else k+1].copy();g=-1;t=0 if j==1 else 1
   cels.append(cel);an.append({p:(np.array(aa[k][p])*(1-t)+np.array(aa[k+1][p])*t).tolist() for p in ['mouth','hand']});records.append({'source':'hold' if held else 'rife','interval':k,'t':t,'raw_ghost':g,'ghost':ghost(cel)})
 cels.append(idle);an.append(idle_anchor);records.append({'source':'key','key':5,'ghost':ghost(idle)})
 # Opaque doubled contours also need visual screening; alpha-only metrics miss these.
 for dst,src in {'eat':{1:0},'drink':{10:9},'pet':{8:9},'sleep':{1:0}}.get(action,{}).items():
  cels[dst]=cels[src].copy();an[dst]=dict(an[src]);records[dst]={'source':'visual_hold','source_cel':src,'reason':'faint doubled paw/body contour','ghost':ghost(cels[dst])}
 maxrun=run=1
 for i in range(1,16):run=run+1 if digest(cels[i])==digest(cels[i-1]) else 1;maxrun=max(maxrun,run)
 # Up to two rejected interpolants per interval; authored key is not a replacement.
 assert maxrun<=2,(action,maxrun)
 for age in ['adult','baby']:
  save_resource(strip(cels),'assets/species-v3/fox/'+age+'-'+action+'.png')
  manifest['stages'][age]['reference_height']=197
  manifest['stages'][age]['sequences'][action]={'file':age+'-'+action+'.png','count':16,'columns':16,'duration':duration,'anchors':an,'root':[128,232],'fixed_cels':True}
 review(cels,action);report['actions'][action]={'frames':records,'max_consecutive_identical':maxrun,'unique':len(set(digest(c) for c in cels)),'endpoint_idle':digest(cels[0])==digest(cels[-1])==digest(idle)}
mp.write_text(json.dumps(manifest,indent=2));report['status']='BUILT_PENDING_GPU_AND_VISUAL_REVIEW';(B/'build-report.json').write_text(json.dumps(report,indent=2));print('BUILD_ACTIONS9 DONE',flush=True)
