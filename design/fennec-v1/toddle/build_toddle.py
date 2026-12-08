from pathlib import Path
import json,sys,math,hashlib,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;S=P.parents[2];G=S.parent/'\ubcf5\uc2ac\ubcf5\uc2ac\ud3ab/output/v1-toddle-20261112';src=(P.parent/'adult-build-v2/build_adult.py').read_text();exec(src[:src.index("names=['idle'")]);OUT=P
idle=Image.open(S/'assets/fennec-v1/adult-idle.png').convert('RGBA');ii=json.loads((P.parent/'adult-build-v2/metrics.json').read_text())['keys']['idle'];scale=ii['scale'];eyes=np.array(ii['eyes']);dx=round(144-eyes[:,0].mean()*scale)
raw,rec=key(P/'idle.png');rs=raw.resize((round(1024*scale),round(1024*scale)),Image.Resampling.LANCZOS);dy=233-(box(rs)[3]-1)
reg={};comparison={}
for name in ['stepA_0','stepA_1','stepB_1']:
 im,record=key(P/(name+'.png'));rs=im.resize((round(1024*scale),round(1024*scale)),Image.Resampling.LANCZOS);c=Image.new('RGBA',(256,256));c.paste(rs,(dx,dy));reg[name]=c;c.save(P/(name+'-registered.png'));aa=np.array(c).astype(float);bb=np.array(idle).astype(float);diff=np.max(abs(aa-bb),2);comparison[name]={'upper_changed_px':int((diff[:214]>20).sum()),'near_paw_changed_px':int((diff[216:235,116:137]>20).sum()),'far_paw_changed_px':int((diff[210:235,138:163]>20).sum()),'mode':record['mode'],'roll':record['roll']}
# Preserve every non-paw idle pixel; all submitted edits lift the far/right paw.
best=min(reg,key=lambda n:(comparison[n]['upper_changed_px'],comparison[n]['near_paw_changed_px']));A=idle.copy();rect=(138,210,165,236);A.paste(reg[best].crop(rect),rect[:2]);B=idle.copy();ar=np.array(idle);br=np.array(B)
# Near/front center paw: move its lower contour up3 atlas pixels, leaving far paw planted.
# Integer copy, no alpha dissolve, clear vacated sole to transparent.
rectB=(116,220,138,236);l,t,r,b=rectB;br[t:b,l:r]=0;br[t:b-3,l:r]=ar[t+3:b,l:r];B=Image.fromarray(br)
A.save(P/'stepA.png');B.save(P/'stepB-synthesized.png');idle.save(P/'registered-idle.png');keys=[idle,A,idle,B];frames=[]
for i in range(4):
 print('RIFE TODDLE',i,flush=True);frames+=bake.interpolate(keys[i],keys[(i+1)%4],15,P/'rife'/str(i))
def ghost(im):
 a=np.array(im)[:,:,3];inside=np.array(Image.fromarray(((a>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0;return int(((a>12)&(a<230)&inside).sum())
scores=[ghost(c) for c in frames];bad=[i for i,v in enumerate(scores) if v>20];clean=[i for i,v in enumerate(scores) if v<=20]
for i in bad:
 j=min(clean,key=lambda k:min(abs(k-i),60-abs(k-i)));frames[i]=frames[j].copy()
# Force exact idle body away from feet: prevents neural eye/outline duplication and camera drift.
for i,c in enumerate(frames):
 a=np.array(c);fixed=np.array(idle);fixed[210:237,114:165]=a[210:237,114:165];frames[i]=Image.fromarray(fixed)
# Gentle upper-body rise1px at A/B, taper to zero above planted paws; no whole-foot lift.
for i,c in enumerate(frames):
 amount=math.sin(i/60*math.tau)**2
 a=np.array(c);out=a.copy()
 for y in range(210):
  shift=amount*min(1.,max(0.,(210-y)/35));sy=y+shift;y0=int(sy);f=sy-y0
  out[y]=np.rint(a[y0].astype(float)*(1-f)+a[min(255,y0+1)].astype(float)*f).astype('uint8')
 frames[i]=Image.fromarray(out)
frames[0]=idle.copy();frames[30]=idle.copy();bad2=[i for i,c in enumerate(frames) if ghost(c)>20]
clean2=[i for i in range(60) if i not in bad2]
for i in bad2:frames[i]=frames[min(clean2,key=lambda k:min(abs(i-k),60-abs(i-k)))].copy()
frames=[translate(c,0,233-(box(c)[3]-1)) for c in frames]
frames[0]=idle.copy();frames[30]=idle.copy()
assert frames[0].tobytes()==idle.tobytes()
# Measure the planted front paw during each half-cycle, including travel.
def paw(im,side):
 m=np.array(im)[:,:,3]>=128;lo,hi=[(116,137),(140,164)][side];yy,xx=np.where(m[218:,lo:hi]);bottom=int(yy.max()+218);yy,xx=np.where(m[bottom-2:bottom+1,lo:hi]);return float(xx.mean()+lo),bottom
stride=3.6;res=[]
for lo,hi,side in [(0,29,0),(30,59,1)]:
 positions=[paw(frames[i],side)[0]+stride*i/60 for i in range(lo,hi+1)];res.append((max(positions)-min(positions))*.465)
# Tiny residual corrections only, smooth linear clock retained; do not freeze whole-body travel.
offsets=[[0.,0.] for _ in frames]
# Preserve installed idle ground and scale. Root is zero at cycle boundaries.
manifest=json.loads((S/'assets/walk-v14/fox/manifest.json').read_text());
for age in ['adult','baby']:
 a=manifest['stages'][age];a.update(stride=stride,contact_stride=stride,cycle_seconds=.38,runtime_cycle_seconds=.38,travel_curve=[i/60 for i in range(61)],root_offsets=offsets,fennec_toddle=True);a.pop('fennec_hold',None);a.pop('prototype_stride_reason',None)
manifest.update(quality_status='TODDLE prototype: idle-derived paw edits, strict alpha score',contact_curve_status='Continuous linear travel; stance drift measured per half-cycle')
files=[]
def save(name,data):
 p=S/name;b=G/'source-before'/name;b.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and not b.exists():shutil.copy2(p,b)
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);q=G/'patch-stage'/name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(data);files.append(name)
import io
atlas=Image.new('RGBA',(2048,2048))
for i,c in enumerate(frames):atlas.paste(c,(i%8*256,i//8*256))
b=io.BytesIO();atlas.save(b,format='PNG');save('assets/fennec-v1/adult.png',b.getvalue());save('assets/walk-v14/fox/manifest.json',json.dumps(manifest,indent=2).encode())
sheet=Image.new('RGB',(8*512,8*536),'white');d=ImageDraw.Draw(sheet)
for i,c in enumerate(frames):x=i%8*512;y=i//8*536;z=c.resize((512,512),Image.Resampling.NEAREST);sheet.paste(z,(x,y+24),z);d.text((x+5,y+5),str(i),fill='black')
sheet.save(P/'toddle_walk.png')
report=dict(selected=best,comparison=comparison,synthesized='B: idle near-front paw lower contour x116:138,y220:236 shifted up3px; cleared vacated sole; no crossfade',ghost_before=scores,replaced=sorted(set(bad+bad2)),ghost_after=[ghost(c) for c in frames],bob_max_atlas_px=1.,ground=[box(c)[3]-1 for c in frames],stride=stride,runtime_cycle=.38,planted_drift_runtime_px=res,idle_exact=frames[0].tobytes()==idle.tobytes(),jump_unchanged=True)
(P/'toddle_metrics.json').write_text(json.dumps(report,indent=2));save('assets/fennec-v1/toddle.json',json.dumps(report,indent=2).encode());(G/'changed-runtime-files.json').write_text(json.dumps(files,indent=2));print(json.dumps(report,indent=2))
