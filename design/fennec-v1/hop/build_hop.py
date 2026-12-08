from pathlib import Path
import json,math,hashlib,sys
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
P=Path(__file__).resolve().parent;S=P.parents[2];sys.path.insert(0,str(S/'tools'));import bake_wardrobe_v3 as bake
src=(P/'register_keys.py').read_text(encoding='utf-8-sig');a=src.index('def measure(');b=src.index("sheet=Image.open",a)
helper=(P.parent/'adult-build-v2/build_adult.py').read_text();exec(helper[:helper.index("names=['idle'")]);OUT=P
exec(src[a:b]);keys={n:Image.open(P/(n+'-registered.png')).convert('RGBA') for n in ['crouch','stretch','air','land']};keys['idle']=Image.open(S/'assets/fennec-v1/adult-idle.png').convert('RGBA');reg=json.loads((P/'registration.json').read_text());target=reg['eye_distance'];old=json.loads((S/'assets/walk-v14/fox/manifest.json').read_text());runtime=81.84/197

def ghost(c):
 a=np.array(c)[:,:,3];inside=np.array(Image.fromarray(((a>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0;return int(((a>12)&(a<230)&inside).sum())
def score(c):
 a=np.array(c);why=[];g=ghost(c)
 if g:why.append('interior_translucent')
 try:
  m=measure(c);ee=np.array(m['eyes']);dist=float(np.linalg.norm(ee[1]-ee[0]));mid=ee.mean(0)
  if abs(dist-target)>1.25:why.append('eye_spacing')
 except Exception:dist=None;mid=[0,0];why.append('eye_detection')
 cc=components((a[:,:,:3].max(2)<85)&(a[:,:,3]>230));eyes=[v for v in cc if 35<v['area']<350 and 90<v['cx']<185 and 80<v['cy']<185 and .5<(v['box'][2]-v['box'][0])/max(1,v['box'][3]-v['box'][1])<1.6]
 if len(eyes)!=2:why.append('eye_component_count')
 if len([v for v in components(a[:,:,3]>128) if v['area']>10])!=1:why.append('detached_outline')
 return dict(ghost=g,eye_distance=dist,eye_mid=list(map(float,mid)),eye_components=len(eyes),rejected=why)
def paws(c):
 a=np.array(c)[:,:,3]>=128;res=[]
 for lo,hi in [(85,128),(128,175)]:
  yy,xx=np.where(a[210:,lo:hi]);bot=int(yy.max()+210);yy,xx=np.where(a[bot-2:bot+1,lo:hi]);res.append([float(xx.mean()+lo),bot])
 return res
# Thirty cels per hop. The long apex hold is authored, not a puppet deformation.
anchors=[(0,'idle'),(2,'land'),(4,'crouch'),(6,'crouch'),(9,'stretch'),(11,'stretch'),(16,'air'),(24,'air'),(27,'land'),(29,'idle'),(30,'idle')]
frames=[];provenance=[];trials=[]
for (lo,na),(hi,nb) in zip(anchors,anchors[1:]):
 n=hi-lo
 if na==nb:attempt=[keys[na].copy() for _ in range(n)]
 else:
  print('RIFE',lo,hi,na,nb,flush=True);attempt=bake.interpolate(keys[na],keys[nb],n,P/'rife'/f'{lo}-{hi}')
 for j,c in enumerate(attempt):
  i=lo+j;s=score(c);is_intermediate=j>0 and na!=nb;reasons=list(s['rejected']) if is_intermediate else []
  # The ear-fold topology cannot be certified by alpha alone: conservatively reject these flows.
  if is_intermediate and 'air' in [na,nb]:reasons.append('ear_fold_uncertain')
  trials.append(dict(frame=i,from_key=na,to_key=nb,score=s,reasons=reasons))
  chosen=na if j/n<.5 else nb
  if is_intermediate and not reasons:kind='rife';used=c
  else:kind='key';chosen=na if not is_intermediate else chosen;used=keys[chosen].copy()
  frames.append(used);provenance.append(dict(kind=kind,key=chosen if kind=='key' else None,from_key=na,to_key=nb,discarded_rife=bool(is_intermediate and reasons),reason=reasons))
assert len(frames)==30
frames=frames+[c.copy() for c in frames];provenance=provenance+[dict(x) for x in provenance];basepaws=paws(keys['idle']);offsets={age:[] for age in ['adult','baby']};footdata=[paws(c) for c in frames]
for age in offsets:
 for i,c in enumerate(frames):
  j=i%30;side=0 if i<30 else 1;last=i-j+10;dx_contact=basepaws[side][0]-footdata[i][side][0]
  if j<=10:dx=dx_contact
  else:
   start=basepaws[side][0]-footdata[last][side][0];u=(j-11)/18;dx=start*(1-u*u*(3-2*u))
  bottom=max(x[1] for x in footdata[i]);dy=233-bottom+old['stages'][age]['root_offsets'][i][1];offsets[age].append([float(dx),float(dy)])
atlas=Image.new('RGBA',(2048,2048));sheet=Image.new('RGB',(8*128,8*148),'white');draw=ImageDraw.Draw(sheet)
for i,c in enumerate(frames):
 atlas.paste(c,(i%8*256,i//8*256));c.save(P/f'cel{i:02d}.png');small=c.resize((128,128),Image.Resampling.LANCZOS);sheet.paste(small,(i%8*128,i//8*148+20),small);draw.text((i%8*128+3,i//8*148+3),f'{i} {provenance[i]["kind"]}',fill='black')
atlas.save(P/'adult-hop.png');sheet.save(P/'cels_sheet.png')
sc=[score(c) for c in frames];contact={}
for age in offsets:
 scale=runtime*(1 if age=='adult' else .65);windows=[]
 for start,side in [(0,0),(30,1)]:
  primary=[(footdata[i][side][0]+offsets[age][i][0])*scale for i in range(start,start+11)];other=[(footdata[i][1-side][0]+offsets[age][i][0])*scale for i in range(start,start+11)];windows.append(dict(support_side=side,primary_drift=float(np.ptp(primary)),other_drift=float(np.ptp(other))))
 contact[age]=windows
report=dict(registration=reg,key_scores={k:score(v) for k,v in keys.items()},key_feet={k:paws(v) for k,v in keys.items()},trials=trials,provenance=provenance,root_offsets=offsets,scores=sc,contact=contact,rife_used=sum(x['kind']=='rife' for x in provenance),key_hold_cels=sum(x['kind']=='key' for x in provenance),discarded_rife=sum(x['discarded_rife'] for x in provenance),eye_distance_range=[min(x['eye_distance'] for x in sc),max(x['eye_distance'] for x in sc)],frame_hashes=[hashlib.md5(c.tobytes().hex().encode()).hexdigest() for c in frames],key_hashes={k:hashlib.md5(v.tobytes().hex().encode()).hexdigest() for k,v in keys.items()},first_idle_exact=frames[0].tobytes()==keys['idle'].tobytes(),source_sheet_sha256=hashlib.sha256((P/'sheet_1_white.png').read_bytes()).hexdigest())
(P/'metrics.json').write_text(json.dumps(report,indent=2));print('DONE',json.dumps({k:report[k] for k in ['rife_used','key_hold_cels','discarded_rife','eye_distance_range','contact']}))
