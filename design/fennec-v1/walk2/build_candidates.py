"""Local candidates only; existing whole-cel RIFE, no generated/repainted limbs."""
from pathlib import Path
from collections import deque
import sys, json, csv, shutil, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
P=Path(__file__).resolve().parent
S=P.parents[2]
W=P/'build'; E=P.parent/'emotions/build'
W.mkdir(exist_ok=True); E.mkdir(exist_ok=True)
REJECTED={7,8,22,23,37,38,39,40,41,51,52,53}
# Reviewed neighbors; nearest temporal distance, ties go to the earlier cel.
HOLDS={i:min(set(range(60))-REJECTED,key=lambda j:(abs(i-j),j)) for i in REJECTED}
HOLDS.update({51:50,52:50}) # Explicit user review correction, including old 51 hold.
LIFT_WINDOWS=[(9,23),(40,53)] # clearly lifted cels only, after holds; plateau elsewhere
sys.path.insert(0,str(S/'tools'))
import bake_wardrobe_v3 as bake
sys.path.insert(0,str(S/'design/fox-jump-settle-v1'))
from build_settle import components

def box(im):
 y,x=np.where(np.array(im)[:,:,3]>=128)
 return [int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)]

def matte(im):
 a=np.array(im.convert('RGBA'))
 if a[:,:,3].min()<128:
  a[a[:,:,3]==0]=0
  return Image.fromarray(a),'source alpha preserved'
 rgb=a[:,:,:3]; near=(rgb.min(2)>=235)&(np.ptp(rgb.astype(int),axis=2)<=25)
 seen=np.zeros(near.shape,bool); q=deque()
 for y,x in np.argwhere(near):
  if y in (0,im.height-1) or x in (0,im.width-1): seen[y,x]=True;q.append((y,x))
 while q:
  y,x=q.popleft()
  for yy,xx in [(y-1,x),(y+1,x),(y,x-1),(y,x+1)]:
   if 0<=yy<im.height and 0<=xx<im.width and near[yy,xx] and not seen[yy,xx]:seen[yy,xx]=True;q.append((yy,xx))
 a[seen]=0
 return Image.fromarray(a),'border-connected white flood fill'

def eyes(im):
 a=np.array(im);b=box(im);h=b[3]-b[1];w=b[2]-b[0];cc=[]
 for c in components((a[:,:,:3].max(2)<85)&(a[:,:,3]>230)):
  x,y,xx,yy=c['box'];cw=xx-x;ch=yy-y
  if h*h*.0006<c['area']<h*h*.03 and .45<cw/max(1,ch)<2.2 and cw<w*.22 and ch<h*.2 and b[1]+h*.18<c['cy']<b[1]+h*.82:cc.append(c)
 pairs=[(c['area']+d['area'],c,d) for c in cc for d in cc if w*.1<d['cx']-c['cx']<w*.5 and abs(c['cy']-d['cy'])<h*.1 and max(c['area'],d['area'])/min(c['area'],d['area'])<2]
 assert pairs,[(c['area'],c['box']) for c in cc]
 _,c,d=max(pairs,key=lambda v:v[0]);return np.array([[c['cx'],c['cy']],[d['cx'],d['cy']]])

idle=Image.open(S/'assets/fennec-v1/adult-idle.png').convert('RGBA')
master=eyes(idle);distance=float(np.linalg.norm(master[1]-master[0]));mid=master.mean(0);ground=box(idle)[3]-1

def register(im,ee,scale,sole=ground):
 z=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS)
 xy=(round(mid[0]-ee[:,0].mean()*scale),sole-(box(z)[3]-1))
 c=Image.new('RGBA',(256,256));c.paste(z,xy)
 b=box(c);assert min(b[:2])>1 and max(b[2:])<255,b
 return c,xy

def review(cels,path,cols=10,holds=None,offsets=None):
 out=Image.new('RGB',(cols*512,((len(cels)+cols-1)//cols)*540),'#fff8ed');d=ImageDraw.Draw(out)
 for i,c in enumerate(cels):
  x=i%cols*512;y=i//cols*540
  dy=round(offsets[i][1]*2) if offsets else 0
  z=c.resize((512,512),Image.Resampling.NEAREST);out.paste(z,(x,y+28+dy),z)
  d.line((x,y+28+ground*2,x+511,y+28+ground*2),fill='#789b83')
  d.text((x+8,y+7),str(i)+(' H' if holds and i in holds else ''),fill='black')
 out.save(path)

def pack(cels,path):
 out=Image.new('RGBA',(2048,2048))
 for i,c in enumerate(cels):out.paste(c,(i%8*256,i//8*256))
 out.save(path)

def unmatte_v14(im):
 # Exact walk-v14 threshold: preserve pink ear/ribbon pixels. The wardrobe
 # key_flow helper keys every positive magenta difference, including pink.
 rgb=np.asarray(im.convert('RGB'),dtype=float);r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
 alpha=np.ones(r.shape);spill=np.minimum(r-g,b-g);key=spill>60
 alpha[key]=1-np.clip(spill[key]/255,0,1);alpha[alpha<.025]=0
 safe=np.maximum(alpha,.001);rgba=np.empty((*alpha.shape,4),dtype=np.uint8)
 rgba[:,:,0]=np.clip((r-(1-alpha)*255)/safe,0,255);rgba[:,:,1]=np.clip(g/safe,0,255);rgba[:,:,2]=np.clip((b-(1-alpha)*255)/safe,0,255);rgba[:,:,3]=np.rint(alpha*255);rgba[alpha==0]=0
 return Image.fromarray(rgba)

def leg_metric(c):
 a=np.array(c).astype(float);r,g,b,al=[a[:,:,k] for k in range(4)];yy,xx=np.indices(al.shape)
 roi=(xx>=100)&(xx<166)&(yy>=180)&(yy<234)
 inside=np.array(Image.fromarray(((al>230)*255).astype('uint8')).filter(ImageFilter.MinFilter(3)))>0
 # Optical-flow ghost outlines can be blended into opaque cream, alpha=255.
 faint=(r>80)&(r<215)&(r-g>8)&(g-b>5)&(al>230)
 brown=(r-g>8)&(g-b>5)
 return dict(leg_faint_brown_pixels=int((roi&inside&faint).sum()),leg_translucent_outline_pixels=int((roi&brown&(al>12)&(al<230)).sum()))

sheet=Image.open(P/'biped_2.png');keys=[];registration=[]
for i in range(4):
 im,mode=matte(sheet.crop((i%2*512,i//2*512,i%2*512+512,i//2*512+512)))
 ee=eyes(im);scale=distance/np.linalg.norm(ee[1]-ee[0]);c,xy=register(im,ee,scale)
 c.save(W/f'key_{i}.png');keys.append(c)
 registration.append(dict(index=i,mode=mode,eyes=ee.tolist(),scale=scale,translation=xy,registered_eyes=eyes(c).tolist()))
walk=[]
for i in range(4):
 print('RIFE interval',i,flush=True)
 # Same RIFE v4.6, magenta matte and 2*count sampling as walk-v14.
 folder=W/'rife'/str(i)
 bake.interpolate(keys[i],keys[(i+1)%4],15,folder)
 walk += [keys[i].copy()]+[unmatte_v14(Image.open(folder/'out'/f'{j+1:08d}.png')) for j in range(1,15)]

raw_walk=[c.copy() for c in walk]
raw_metrics=[leg_metric(c) for c in raw_walk]
for i,r in enumerate(raw_metrics):
 k=i//15;t=(i%15)/15
 baseline=(1-t)*raw_metrics[k*15]['leg_faint_brown_pixels']+t*raw_metrics[((k+1)%4)*15]['leg_faint_brown_pixels']
 r['faint_brown_excess']=r['leg_faint_brown_pixels']-baseline
 r['screen_suspect']=r['faint_brown_excess']>40
assert all(raw_metrics[i]['screen_suspect'] for i in REJECTED)
for i,j in HOLDS.items():walk[i]=raw_walk[j].copy()

def smoothstep(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
curve=[sum(.5*smoothstep((i-a)/(b-a)) for a,b in LIFT_WINDOWS) for i in range(61)]
# Measure baked eye/body rise, then add a small whole-body lift only to the
# left-foot interval, whose raw apex actually descends. Never touch limbs.
runtime=81.84/197
eye_y=[float(eyes(walk[i]).mean(0)[1]) for i in [0,15,30,45]]
baked_rise=[((eye_y[0]+eye_y[2])/2-eye_y[1])*runtime,((eye_y[0]+eye_y[2])/2-eye_y[3])*runtime]
offsets={}
for age,growth in [('adult',1.0),('baby',.65)]:
 stage_offsets=[]
 for i in range(60):
  a,b=LIFT_WINDOWS[1];u=(i-a)/(b-a-1)
  lift=1.5*np.sin(np.pi*u)**2 if a<=i<b else 0.
  stage_offsets.append([0.,float(-lift/(runtime*growth))])
 offsets[age]=stage_offsets

# Lower body only: exclude tail, split feet at eye midpoint. Do not move the
# head to force mathematically perfect contacts; report measured residuals.
split=round(mid[0]); regions=[(split-40,split),(split,split+40)]
def paw(c,side):
 a=np.array(c)[:,:,3]>=128;lo,hi=regions[side];y,x=np.where(a[ground-35:ground+5,lo:hi]);sole=int(y.max()+ground-35)
 line=a[sole-3,lo:hi];edges=np.diff(np.r_[False,line,False].astype(int))
 runs=list(zip(np.where(edges==1)[0],np.where(edges==-1)[0]))
 if runs:
  start,end=max(runs,key=lambda r:r[1]-r[0]);return float(lo+(start+end-1)/2),sole
 y,x=np.where(a[sole-3:sole+1,lo:hi]);return float(x.mean()+lo),sole

rows=[]
for i,c in enumerate(walk):
 a=np.array(c);alpha=a[:,:,3];inter=np.array(Image.fromarray(((alpha>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0
 lower=np.indices(alpha.shape)[0]>=ground-35
 translucent=(alpha>12)&(alpha<230)
 bands=[]
 for y in range(ground-20,ground+1):
  line=(alpha[y,split-40:split+40]>=128);edges=np.diff(np.r_[False,line,False].astype(int));bands.append(sum((np.where(edges==-1)[0]-np.where(edges==1)[0])>=3))
 ghost=int((translucent&inter&lower).sum());runs=max(bands)
 rows.append(dict(frame=i,phase=i/60,source_key=i//15 if i%15==0 else -1,interior_translucent=int((translucent&inter).sum()),lower_interior_translucent=ghost,lower_translucent=int((translucent&lower).sum()),max_lower_runs=int(runs),ghost_suspect=bool(int((translucent&inter).sum())>20 or runs>2),ground=box(c)[3]-1,left_x=paw(c,0)[0],left_y=paw(c,0)[1],right_x=paw(c,1)[0],right_y=paw(c,1)[1],pixel_md5=hashlib.md5(c.tobytes().hex().encode()).hexdigest()))
 rows[-1].update(hold_source=HOLDS.get(i,i),held=i in HOLDS,raw_screen_suspect=raw_metrics[i]['screen_suspect'],raw_faint_brown_excess=raw_metrics[i]['faint_brown_excess'],**leg_metric(c))
# Reliable support windows exclude double-contact handoff. Fit a single
# forward stride to all observed stance positions, minimizing squared slip.
windows=[(0,29,0),(30,59,1)]; numerator=denominator=0.;observations=[]
for first,last,side in windows:
 ids=[i for i in range(first,last+1) if paw(walk[i],side)[1]>=ground-2]
 t=np.array(ids)/60;x=np.array([paw(walk[i],side)[0] for i in ids]);tc=t-t.mean();xc=x-x.mean()
 numerator+=float(-np.dot(tc,xc));denominator+=float(np.dot(tc,tc));observations.append((ids,t,x))
unconstrained=numerator/denominator;stride=max(.001,unconstrained)
residual=[]
for ids,t,x in observations:
 world=x+stride*t;residual.append(dict(frames=ids,range_canvas=float(np.ptp(world)),rms_canvas=float(np.std(world))))
manifest=dict(version=14,species='fox',candidate_only=True,quality_status='Review candidate; ghost metrics are heuristics, not semantic approval',method='Four whole poses, eye-normalized registration, existing RIFE v4.6',stages={})
for age in ['adult','baby']:
 pack(walk,W/(age+'.png'));idle.save(W/(age+'-idle.png'))
 speed=16. if age=='adult' else 15.;growth=1. if age=='adult' else .65
 distance=speed*(2.2/1.5)/(runtime*growth)
 manifest['stages'][age]=dict(file=age+'.png',idle_file=age+'-idle.png',count=60,columns=8,reference_height=197,cycle_seconds=2.2,stride=distance,source_key_count=4,gait='biped',root=[128,232],weak_squash_stretch=False,pose_source='varco_biped',root_offsets=offsets[age],travel_curve=curve,lift_windows=LIFT_WINDOWS,mean_speed_px_s=speed,calibrated_growth_scale=growth)
(W/'manifest.json').write_text(json.dumps(manifest,indent=2))
with (W/'per_frame_metrics.csv').open('w',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
report=dict(input_alpha='native alpha; white flood-fill fallback only for opaque inputs',master_eye_distance=distance,master_eye_mid=mid.tolist(),sole=ground,root=[128,232],registration=registration,stride_fit=dict(method='nonnegative least squares, stance x + stride * phase; no root correction',unconstrained=unconstrained,stride=stride,windows=residual),baby='Identical adult artwork, runtime growth_scale only (existing fennec policy)',limitations=['Source contact A/B are nearly identical: fitted forward distance is very small; candidate is closer to marching in place.', 'Residual contact slip is reported, not forcibly cancelled by head/root translation.', 'Alpha and lower-silhouette metrics flag suspects only; they cannot certify anatomical correctness.'],ghost_suspects=[r['frame'] for r in rows if r['ghost_suspect']],frames=rows)
report.update(hold_replacements={str(i):j for i,j in sorted(HOLDS.items())},raw_leg_metrics=raw_metrics,leg_screen=dict(rule='opaque internal brown midtone count minus interpolated authored-key baseline >40; alpha outline count is additional diagnostic',roi=[100,180,166,234],known_rejects_detected=sorted(REJECTED),additional_screen_flags=[i for i,r in enumerate(raw_metrics) if r['screen_suspect'] and i not in REJECTED],note='Conservative screening, not a clean/dirty classifier. Human review overrides false positives; replacement neighbors were visually inspected.'),movement=dict(travel_curve=curve,lift_windows=LIFT_WINDOWS,adult_speed=16,baby_speed=15,baby_growth=.65,baked_apex_rise_adult_px=baked_rise,added_bob_max_px=1.5,mechanism='Existing hop3 travel_curve / root_offsets; smooth_species_motion ends each cycle on contact cel0'))
report['limitations']=['Travel is deliberately art-directed during single-foot lift; planted support may slide in those intervals.', 'Brown-outline screening has false positives; reviewed holds, not automatic screening, select replacements.', 'Left-foot added bob is capped at 1.5px; its net head rise is smaller because the source pose lowers its head.']
(W/'build-report.json').write_text(json.dumps(report,indent=2));review(walk,W/'frames_adult.png',holds=HOLDS,offsets=offsets['adult']);review(keys+[idle],W/'keys_review.png',5)
for page in range(2):
 out=Image.new('RGB',(6*512,5*308),'#fff8ed');d=ImageDraw.Draw(out)
 for j in range(30):
  i=page*30+j;x=j%6*512;y=j//6*308
  c=walk[i].crop((0,116,256,256)).resize((512,280),Image.Resampling.NEAREST)
  # Exact 512x280 lower-half crop; labels occupy a separate 28px header.
  out.paste(c,(x,y+28),c);d.line((x,y+28+(ground-116)*2,x+511,y+28+(ground-116)*2),fill='#789b83')
  d.text((x+8,y+7),str(i)+(' H <- '+str(HOLDS[i]) if i in HOLDS else ''),fill='black')
 out.save(W/f'legs_{page}.png')
if '--walk-only' in sys.argv:
 print(f'WALK rebuilt; {len(HOLDS)} holds; reviewed rejects detected {len(REJECTED)}/{len(REJECTED)}; speeds adult=16 baby=15',flush=True)
 raise SystemExit()

# Emotions: normalize eye spacing, then use one shared target/maximum-height
# scale exactly as build_emotion_assets.cjs. Closed eyes use dark-arc centers.
sheet=Image.open(P.parent/'emotions/sheet_1.png');raw=[];records=[]
for i in range(4):
 im,mode=matte(sheet.crop((i%2*512,i//2*512,i%2*512+512,i//2*512+512)))
 ee=eyes(im);sc=distance/np.linalg.norm(ee[1]-ee[0]);raw.append((im,ee,sc));records.append(dict(index=i,mode=mode,eyes=ee.tolist(),eye_scale=sc,source_bounds=box(im)))
target=197 # fennec's current runtime reference, not legacy orange fox dimensions
maxh=max((box(im)[3]-box(im)[1])*sc for im,ee,sc in raw);maxw=max((box(im)[2]-box(im)[0])*sc for im,ee,sc in raw)
common=min(target/maxh,246/maxw)
emotions=[]
for i,(im,ee,sc) in enumerate(raw):
 c,xy=register(im,ee,sc*common,231);emotions.append(c);records[i].update(scale=sc*common,translation=xy)
strip=Image.new('RGBA',(1024,256))
for i,c in enumerate(emotions):strip.paste(c,(i*256,0))
old=E/'old';old.mkdir(exist_ok=True)
for age in ['adult','baby']:
 dest=S/'assets/emotions-v1/fox'/(age+'.png')
 if not (old/(age+'.png')).exists():shutil.copy2(dest,old/(age+'.png'))
 strip.save(E/(age+'.png'));shutil.copy2(E/(age+'.png'),dest)
(E/'build-report.json').write_text(json.dumps(dict(target=target,scale=common,rule='eye normalization then min(target/max_height,246/max_width), sole at 231; same adult art for baby',order=['surprised','happy','angry','sleepy (indifferent artwork)'],frames=records),indent=2))
review(emotions,E/'review.png',4)
print(json.dumps(dict(stride=stride,stride_fit=residual,ghost_suspects=report['ghost_suspects']),indent=2),flush=True)
