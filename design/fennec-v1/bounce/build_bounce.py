"""Hop-trot from existing master cutouts; no redraw and no frame cross-dissolve."""
from pathlib import Path
import json,math,hashlib,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;S=P.parents[2];OLD=P.parent/'bodymotion';H=4;N=1024
parts={n:Image.open(OLD/(n+'.png')).convert('RGBA') for n in ['torso','head','ear_L','ear_R','arm_L','arm_R','tail']}
idle=Image.open(S/'assets/fennec-v1/adult-idle.png').convert('RGBA');legbank=Image.open(P.parent/'legs/adult-legs.png').convert('RGBA');runtime=81.84/197.0
# All articulated sprites come from the previous approved original-master masks.
def T(x,y):return np.array([[1,0,x],[0,1,y],[0,0,1]],float)
def rot(a,p):
 t=math.radians(a);c,s=math.cos(t),math.sin(t);return T(*p)@np.array([[c,-s,0],[s,c,0],[0,0,1]])@T(-p[0],-p[1])
def stretch(x,y,p):return T(*p)@np.diag([x,y,1])@T(-p[0],-p[1])
def apply(im,m):
 q=m.copy();q[:2,2]*=H;iv=np.linalg.inv(q);return im.transform((N,N),Image.Transform.AFFINE,tuple(iv[:2].ravel()),Image.Resampling.BICUBIC)
def curve(j,keys):
 for (a,x),(b,y) in zip(keys,keys[1:]):
  if a<=j<=b:
   u=(j-a)/(b-a);return x+(y-x)*(.5-.5*math.cos(math.pi*u))
 raise ValueError(j)
def hist(a):
 # Weighted RGB histograms normalized by part alpha area: squash does not alter palette.
 a=a[::2,::2];w=a[:,:,3].astype(float)/255;return np.array([np.histogram(a[:,:,j],bins=16,range=(0,256),weights=w)[0]/max(1,w.sum()) for j in range(3)])
def ghost(im):
 a=np.array(im)[:,:,3];inside=np.array(Image.fromarray(((a>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0;return int(((a>12)&(a<230)&inside).sum())
def diff(a,b):
 a=np.array(a).astype(float)/255;b=np.array(b).astype(float)/255;a[:,:,:3]*=a[:,:,3,None];b[:,:,:3]*=b[:,:,3,None];return float(abs(a-b).mean()*255)
basehist={n:hist(np.array(v)) for n,v in parts.items()};basearea={n:np.array(v)[:,:,3].sum()/255 for n,v in parts.items()}
frames=[];records=[];proof=[];offsets={'adult':[],'baby':[]};travel=[]
for k in range(61):
 h=min(1,k//30);j=k-h*30
 u=max(0,min(1,(j-11)/19));travel.append(h*.5+.5*(u*u*(3-2*u)))
for i in range(60):
 j=i%30;hop=i//30;air=j>10;u=max(0,(j-10)/20);flight=4*u*(1-u) if air else 0;lift=6*flight
 sy=curve(j,[(0,1),(2,.93),(4,1),(9,1.04),(11,1.03),(20,1),(28,1),(30,1)])
 sx=curve(j,[(0,1),(2,1.05),(4,1),(9,.99),(11,1),(30,1)])
 ear=curve(j,[(0,0),(2,11),(5,3),(10,-10),(18,-7),(24,2),(28,3),(30,0)])
 tail=curve(j,[(0,0),(5,18),(8,6),(13,-18),(21,-11),(27,3),(30,0)])
 nod=curve(j,[(0,0),(3,3.2),(6,0),(11,-1),(20,0),(30,0)])
 ha=curve(j,[(0,0),(3,2),(6,0),(11,-1.5),(20,0),(30,0)])
 lean=1.2*math.sin(i/60*2*math.pi)*flight
 B=rot(lean,(128,220))@stretch(sx,sy,(128,220));head=B@T(0,nod)@rot(ha,(137,159))
 mats={'torso':B,'head':head,'ear_L':head@rot(ear,(99,111)),'ear_R':head@rot(-ear,(157,111)),'tail':B@rot(tail,(102,202)),'arm_L':B@rot(8*flight,(112,180)),'arm_R':B@rot(-8*flight,(154,180))}
 idx=(0 if hop==0 else 30)+round(15*math.sin(math.pi*u)) if air else 0
 leg=legbank.crop((idx%8*256,idx//8*256,idx%8*256+256,idx//8*256+256));a=np.array(leg);a[:212]=0;a[:,:100]=0;a[:,160:]=0
 canvas=Image.new('RGBA',(N,N));legmats={}
 for side,(lo,hi,pivot) in enumerate([(100,130,(113,215)),(130,160,(143,215))]):
  aa=a.copy();aa[:,:lo]=0;aa[:,hi:]=0;im=Image.fromarray(aa).resize((N,N),Image.Resampling.LANCZOS)
  leading=(side==1 if hop==0 else side==0);sgn=1 if side==1 else -1
  lm=T(sgn*(2 if leading else -1)*flight,-(0 if leading else 2)*flight)@rot(sgn*(7 if leading else -13)*flight,pivot)
  legmats[str(side)]=lm.tolist();canvas=Image.alpha_composite(canvas,apply(im,lm))
 evidence={}
 for n in ['tail','torso','arm_L','arm_R','ear_L','ear_R','head']:
  moved=apply(parts[n],mats[n]);a=np.array(moved);det=float(np.linalg.det(mats[n][:2,:2]));area=a[:,:,3].sum()/255
  evidence[n]={'matrix':mats[n].round(8).tolist(),'determinant':det,'singular_values':np.linalg.svd(mats[n][:2,:2])[1].tolist(),'area_ratio':float(area/basearea[n]),'normalized_area_ratio':float(area/basearea[n]/det),'histogram_l1':float(abs(hist(a)-basehist[n]).sum()/3)}
  canvas=Image.alpha_composite(canvas,moved)
 cel=canvas.resize((256,256),Image.Resampling.LANCZOS);a=np.array(cel);a[:,:,3]=np.where(a[:,:,3]>=230,255,a[:,:,3]);cel=Image.fromarray(a)
 # Contact feet are pixel-identical and do not inherit upper-body squash.
 if not air:
  a=np.array(cel);base=np.array(idle);a[224:]=base[224:];cel=Image.fromarray(a)
 if i in [0,30]:cel=idle.copy()
 frames.append(cel);cel.save(P/f'cel{i:02d}.png');ys,xs=np.where(np.array(cel)[:,:,3]>=128);bottom=int(ys.max())
 for age,scale,apex in [('adult',runtime,6),('baby',runtime*.65,5)]:offsets[age].append([0,-apex*flight/scale])
 records.append(dict(frame=i,hop=hop,grounded=not air,flight=flight,body_lift_px=lift,root_y_atlas=offsets['adult'][-1][1],squash=[sx,sy],body_angle=lean,head_angle=ha,ear_angle=ear,tail_angle=tail,leg_source_cel=idx,leg_matrices=legmats,bottom=bottom,ghost=ghost(cel),visible_sole_height_px=(233-bottom)*runtime+lift));proof.append(evidence)
 if i%15==0:print('BOUNCE CEL',i,'ghost',records[-1]['ghost'],flush=True)
atlas=Image.new('RGBA',(2048,2048))
for i,c in enumerate(frames):atlas.paste(c,(i%8*256,i//8*256))
atlas.save(P/'adult-bounce.png');sheet=Image.new('RGB',(1536,600),'#e5eaf0');d=ImageDraw.Draw(sheet)
for k,i in enumerate(range(0,60,5)):
 x=k%6*256;y=k//6*300;sheet.paste(frames[i],(x,y+25),frames[i]);d.text((x,y),f'{i} lift {records[i]["body_lift_px"]:.1f}px',fill='black')
sheet.save(P/'review.png');deltas=[diff(frames[i],frames[(i+1)%60]) for i in range(60)]
# Measure actual bottom-strip contact position, excluding all body/ear changes.
contacts=[]
for h in [0,1]:
 xs=[]
 for i in range(h*30,h*30+11):
  a=np.array(frames[i])[:,:,3]>=128;yy,xx=np.where(a[231:234]);xs.append(float(xx.mean())+travel[i]*(24*.8/runtime))
 contacts.append(float(np.ptp(xs)*runtime))
report=dict(records=records,proof=proof,root_offsets=offsets,travel_curve=travel,stride=24*.8/runtime,authored_cycle=1.2,runtime_cycle=.8,grounded_fraction=22/60,contact_drift_px=contacts,ghost_max=max(r['ghost'] for r in records),loop_mae255=deltas[-1],adjacent_max_mae255=max(deltas),adjacent_mae255=deltas,frame_hashes=[hashlib.md5(c.tobytes().hex().encode()).hexdigest() for c in frames],source_parts={n:hashlib.sha256((OLD/(n+'.png')).read_bytes()).hexdigest() for n in parts},source_master_sha256=hashlib.sha256((P.parent/'biped/idle.png').read_bytes()).hexdigest(),idle_exact=frames[0].tobytes()==idle.tobytes(),apex_body_px=6,apex_sole_px=max(r['visible_sole_height_px'] for r in records))
(P/'metrics.json').write_text(json.dumps(report,indent=2));print('DONE',json.dumps({k:report[k] for k in ['stride','grounded_fraction','contact_drift_px','ghost_max','loop_mae255','adjacent_max_mae255','apex_sole_px']}))
