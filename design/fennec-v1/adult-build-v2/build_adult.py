import sys,json,math,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
OUT=Path(__file__).resolve().parent; S=OUT.parents[2]; KEYS=OUT.parent/'adult-keys'
sys.path.insert(0,str(S/'tools'));import bake_wardrobe_v3 as bake
sys.path.insert(0,str(S/'design/fox-jump-settle-v1'));from build_settle import components

def box(im):
 y,x=np.where(np.array(im)[:,:,3]>=128);return [int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)]
def translate(im,dx,dy):
 return im.transform(im.size,Image.Transform.AFFINE,(1,0,-dx,0,1,-dy),Image.Resampling.BICUBIC)
def key(path):
 im=Image.open(path);a=np.array(im.convert('RGBA'));alpha=a[:,:,3];rgb=a[:,:,:3].astype(float)
 mode='alpha' if alpha.min()<128 else 'magenta';bg=alpha<13 if mode=='alpha' else (rgb[:,:,0]>220)&(rgb[:,:,1]<50)&(rgb[:,:,2]>220)
 gap=bg.mean(0)>.995;roll=0
 if not gap[0] or not gap[-1]:
  runs=[]
  for start in np.flatnonzero(gap&~np.roll(gap,1)):
   length=0
   while length<len(gap) and gap[(start+length)%len(gap)]:length+=1
   runs.append((length,int(start)))
  if runs:
   length,start=max(runs);roll=-((start+length//2)%len(gap));im=Image.fromarray(np.roll(a,roll,axis=1))
 im=im.convert('RGBA') if mode=='alpha' else bake.key_generated(im)
 a=np.array(im)
 for c in components(a[:,:,3]>12):
  if c['area']<30:
   for y,x,e in c['runs']:a[y,x:e]=0
 im=Image.fromarray(a);b=box(im);h=b[3]-b[1];w=b[2]-b[0]
 dark=(a[:,:,:3].max(2)<85)&(a[:,:,3]>230);cc=[]
 for c in components(dark):
  l,t,r,bt=c['box'];cw=r-l;ch=bt-t
  if 20<c['area']<h*h*.01 and .45<cw/max(ch,1)<2.6 and ch<h*.12 and b[1]+h*.38<c['cy']<b[1]+h*.77:cc.append(c)
 pairs=[]
 for c in cc:
  for d in cc:
   dx=d['cx']-c['cx'];dy=abs(d['cy']-c['cy'])
   if w*.09<dx<w*.38 and dy<h*.07 and max(c['area'],d['area'])/min(c['area'],d['area'])<3:
    pairs.append((dy/h+abs(dx/w-.23),c,d))
 if not pairs:
  print('EYE COMPONENTS',path.name,[(c['area'],c['box'],c['cx'],c['cy']) for c in cc],flush=True)
  raise ValueError('Eyes not detected '+path.name)
 _,c,d=min(pairs,key=lambda p:p[0]);eyes=[[c['cx'],c['cy']],[d['cx'],d['cy']]]
 if path.stem=='jump_3_apex_open': eyes=[[516,524],[678,514]] # visually verified eye centers; automatic detector selected mouth
 return im,dict(mode=mode,roll=roll,bbox=b,eyes=eyes)
names=['idle','walk_00','walk_15','walk_30','walk_45','jump_1_anticip','jump_2_takeoff','jump_3_apex','jump_4_land'];raw={};info={}
names+=['jump_1b','jump_2b']
selected={'walk_30':'walk_30_b','walk_45':'walk_45_b','jump_1b':'jump_1b_b','jump_2b':'jump_2b_b','jump_3_apex':'jump_3_apex_open'}
for n in names:
 path=KEYS/'regen'/(selected[n]+'.png') if n in selected else KEYS/(n+'.png')
 raw[n],info[n]=key(path)
 info[n]['source']=str(path)
# Equal eye spacing removes model camera zoom; one fixed runtime scale thereafter.
idle_h=info['idle']['bbox'][3]-info['idle']['bbox'][1];base=175/idle_h;target_eye=np.diff(np.array(info['idle']['eyes'])[:,0])[0]*base
reg={}
for n in names:
 im=raw[n];eyes=np.array(info[n]['eyes']);scale=target_eye/(eyes[1,0]-eyes[0,0]);rs=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS)
 b=box(rs);dx=144-eyes[:,0].mean()*scale;dy=233-(b[3]-1);c=Image.new('RGBA',(256,256));c.paste(rs,(round(dx),dy));reg[n]=c;info[n].update(scale=scale,registered_bbox=box(c));c.save(OUT/(n+'-registered.png'))
idle=reg['idle'];ref=box(idle)[3]-box(idle)[1];runtime=88*.93/ref;size=np.array([box(idle)[2]-box(idle)[0],ref])*runtime;norm=min(1,80/size[0],84/size[1]);runtime*=norm
# Lower paw measurements: split by neutral body/eye center, exclude left tail.
def paws(im):
 a=np.array(im);m=a[:,:,3]>=128;b=box(im);y0=max(b[1],b[3]-round((b[3]-b[1])*.18));out=[]
 for lo,hi in [(105,143),(143,190)]:
  yy,xx=np.where(m[y0:,lo:hi]);sole=int(yy.max()+y0);yy,xx=np.where(m[max(y0,sole-3):sole+1,lo:hi]);out.append([float(xx.mean()+lo),sole])
 return out
ks=[reg[n] for n in names[1:5]];pm=np.array([paws(c) for c in ks]);half=((pm[0,1,0]-pm[0,0,0])-(pm[2,1,0]-pm[2,0,0]))/2
# Choose actual alternating support order with positive forward paw excursion.
side0=int(np.argmax(pm[1,:,1]));half=abs(half);stride=max(.001,2*half);registered=[]
for i,c in enumerate(ks):
 phase=i*15;side=side0 if phase<30 else 1-side0;target=pm[0,side,0]-half*phase/30 if phase<30 else pm[0,side,0]+half*(2-phase/30)
 registered.append(translate(c,target-pm[i,side,0],233-pm[i,side,1]))
walk=[]
for k in range(4):
 print('RIFE walk',k,flush=True);walk+=bake.interpolate(registered[k],registered[(k+1)%4],15,OUT/'rife'/('walk'+str(k)))
# Measure support displacement, monotonic cumulative travel; correction explicitly registered.
pp=np.array([paws(c) for c in walk]);delta=[]
for i in range(60):
 side=side0 if i<30 else 1-side0;j=(i+1)%60;delta.append(max(0.,pp[i,side,0]-pp[j,side,0]))
travel=np.r_[0,np.cumsum(delta)];measured=float(travel[-1]);curve=travel/max(measured,1e-6)
# Fixed total distance from contact-key geometry; quantify residual rather than assert zero.
world=curve*stride;offsets=[]
for i,c in enumerate(walk):
 side=side0 if i<30 else 1-side0;origin=pp[0,side,0] if i<30 else pp[30,side,0]+world[30]
 dx=origin-world[i]-pp[i,side,0];dy=233-pp[i,side,1];offsets.append([float(dx),float(dy)])
# No sharp root correction is applied blindly; save suggested offsets for review.
raw_walk_ground=[box(c)[3]-1 for c in walk]
walk=[translate(c,0,233-(box(c)[3]-1)) for c in walk]
manifest={'version':14,'species':'fox','candidate':'fennec-adult-only','quality_status':'REJECTED: opposite support not fully resolved; review only','contact_curve_status':'diagnostic only: support identity ambiguous; current fox runtime gates travel_curve off','stages':{'adult':dict(file='adult.png',idle_file='adult-idle.png',count=60,columns=8,reference_height=ref,cycle_seconds=2.05,stride=stride,source_key_count=4,gait='biped',root=[128,233],travel_curve=curve.tolist(),root_offsets=[[0.,float(233-(box(c)[3]-1))] for c in walk])}}
def atlas(cels,path,cols,rows):
 im=Image.new('RGBA',(cols*256,rows*256))
 for i,c in enumerate(cels):im.paste(c,(i%cols*256,i//cols*256))
 im.save(OUT/path)
atlas(walk,'adult.png',8,8);idle.save(OUT/'adult-idle.png');(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2))
# cel0 idle; 1..3 anticipation, 4..10 flight; 11..12 contact; 13..15 recovery.
jkeys=[(0,idle),(1,reg['jump_1_anticip']),(3,reg['jump_1b']),(4,reg['jump_2_takeoff']),(6,reg['jump_2b']),(8,reg['jump_3_apex']),(11,reg['jump_4_land']),(15,idle)]
jump=[]
for (a,ca),(b,cb) in zip(jkeys,jkeys[1:]):
 print('RIFE jump',a,b,flush=True);jump+=bake.interpolate(ca,cb,b-a,OUT/'rife'/('jump'+str(a)))
jump.append(idle.copy())
# Existing jump_gait grounds each cel before applying procedural parabola.
jump=[translate(c,0,233-(box(c)[3]-1)) for c in jump];jump[0]=idle.copy();jump[-1]=idle.copy();atlas(jump,'adult-jump.png',16,1)
settle=jump[12:16];atlas(settle,'adult-jump-settle.png',4,1)
(OUT/'jump-manifest.json').write_text(json.dumps({'stages':{'adult':{'reference_height':ref,'sequences':{'jump':{'file':'adult-jump.png','count':16,'columns':16,'duration':.9}}}},'candidate_only':True,'runtime_calibration':'cel0 == idle: area ratio 1; procedural lift only','key_cels':[0,1,3,4,6,8,11,15],'settle_cels':[12,13,14,15],'timing':{'anticipation':.12,'flight':.42,'landing':.12,'recovery':.24,'idle_hold':.12},'integration_note':'Existing jump_gait replaces cels13+ with signature-selected settle bank; generate matching jump-settle.json signatures before routing.'},indent=2))
def metric(c):
 a=np.array(c);m=a[:,:,3]>=128;b=box(c);y,x=np.where(m);inter=np.array(Image.fromarray(((a[:,:,3]>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0
 trans=(a[:,:,3]>12)&(a[:,:,3]<230);rgb=a[:,:,:3];fur=(rgb[:,:,0]>170)&(rgb[:,:,1]>130)&(rgb[:,:,2]<230)&(a[:,:,3]>240)
 return dict(bbox=b,ground=b[3]-1,centroid=[float(x.mean()),float(y.mean())],interior_translucent=int((trans&inter).sum()),translucent=int(trans.sum()),fur_mean=rgb[fur].mean(0).tolist() if fur.any() else [0,0,0])
def sheet(cels,name,cols=8,scale=2):
 cw=256*scale;ch=cw+24;im=Image.new('RGB',(cols*cw,math.ceil(len(cels)/cols)*ch),'white');d=ImageDraw.Draw(im)
 for i,c in enumerate(cels):
  x=i%cols*cw;y=i//cols*ch;rs=c.resize((cw,cw),Image.Resampling.NEAREST);im.paste(rs,(x,y+24),rs);d.text((x+8,y+5),str(i),fill='black')
 im.save(OUT/name)
sheet(walk,'fennec_adult_walk.png');sheet(jump+[idle],'fennec_adult_jump.png')
sheet([reg[n] for n in names],'registered_keys.png',5,1)
old=Image.open(S/'assets/walk-v14/fox/adult-idle.png').convert('RGBA');oldspec=json.loads((S/'assets/walk-v14/fox/manifest.json').read_text())['stages']['adult'];ob=box(old);oscale=88*.93/oldspec['reference_height'];oscale*=min(1,84/((ob[3]-ob[1])*oscale),80/((ob[2]-ob[0])*oscale))
cmp=Image.new('RGB',(480,180),'white');d=ImageDraw.Draw(cmp)
for i,(c,sc,label) in enumerate([(old,oscale,'Current orange fox'),(idle,runtime,'Fennec candidate')]):
 cr=c.crop(box(c));rs=cr.resize((round(cr.width*sc),round(cr.height*sc)),Image.Resampling.LANCZOS);cmp.paste(rs,(80+i*240,145-rs.height),rs);d.text((20+i*240,155),label,fill='black')
cmp.save(OUT/'runtime_size_comparison.png')
wm=[metric(c) for c in walk];jm=[metric(c) for c in jump];res=[]
for i in range(59):
 if i==29:continue
 side=side0 if i<30 else 1-side0;res.append(abs(pp[i+1,side,0]-pp[i,side,0]+world[i+1]-world[i]))
report=dict(raw_walk_ground=raw_walk_ground,keys=info,runtime_scale=runtime,runtime_idle_wh=((size*norm).tolist()),contact_key_paws=pm.tolist(),contact_stride=stride,measured_nonnegative_travel=measured,uncorrected_slide_max_runtime=max(res)*runtime,uncorrected_slide_mean_runtime=float(np.mean(res))*runtime,registered_slide_note='Suggested offsets cancel measured support centroids by construction; not independent optical verification',rejected_contact_root_offset_max=np.max(np.abs(offsets),axis=0).tolist(),rejected_contact_root_step_max=np.max(np.abs(np.diff(offsets+[offsets[0]],axis=0)),axis=0).tolist(),walk=wm,jump=jm,final_idle_equal=np.array_equal(np.array(jump[-1]),np.array(idle)),status='REJECTED: partial support swap; verify ghosting and jump cadence; no routing')
(OUT/'metrics.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k not in ['keys','walk','jump']},indent=2),flush=True)
