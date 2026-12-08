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
REJECTED=set()
# Reviewed neighbors; nearest temporal distance, ties go to the earlier cel.
HOLDS={i:min(set(range(60))-REJECTED,key=lambda j:(abs(i-j),j)) for i in REJECTED}
HOLDS.update({}) # Explicit user review correction, including old 51 hold.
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
 # Standard v14 chroma threshold above the legs preserves pink ears/ribbon;
 # a tighter lower-leg threshold removes magenta boundary contamination.
 rgb=np.asarray(im.convert('RGB'),dtype=float);r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
 spill=np.minimum(r-g,b-g);yy,xx=np.indices(r.shape)
 outside=(spill>60)|((yy>=205)&(spill>10))
 alpha=np.ones(r.shape);alpha[outside]=1-np.clip(spill[outside]/255,0,1);alpha[alpha<.025]=0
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


sheet=Image.open(P/'short_2.png');keys=[];registration=[]
for i in range(4):
 im,mode=matte(sheet.crop((i%2*512,i//2*512,i%2*512+512,i//2*512+512)))
 ee=eyes(im);sc=distance/np.linalg.norm(ee[1]-ee[0]);c,xy=register(im,ee,sc)
 c.save(W/f'key_{i}.png');keys.append(c);registration.append(dict(key=i,scale=sc,translation=xy,eyes=eyes(c).tolist()))
order=[int(v) for v in sys.argv[sys.argv.index("--order")+1].split(",")] if "--order" in sys.argv else [0,1,2,3]
(W/"key_order.json").write_text(json.dumps(order))
(W/'registration.json').write_text(json.dumps(registration,indent=2))
keys=[keys[i] for i in order]
walk=[]
for i in range(4):
 print('RIFE interval',i,flush=True);folder=W/'rife'/str(i)
 bake.interpolate(keys[i],keys[(i+1)%4],60,folder)
 # Two-image RIFE output uses the first 15 for transition; outputs 16..30 repeat endpoint.
 walk += [keys[i].copy()]+[unmatte_v14(Image.open(folder/'out'/f'{j*4+1:08d}.png')) for j in range(1,15)]
for i,c in enumerate(walk):c.save(W/f'raw_{i:02d}.png')
review(keys+[idle],W/'keys_review.png',5)
review(walk,W/'raw_frames.png')
print('RAW DONE',flush=True)
