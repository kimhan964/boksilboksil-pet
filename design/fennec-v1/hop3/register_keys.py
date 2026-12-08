from pathlib import Path
from collections import deque
import json,sys
import numpy as np
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;S=P.parents[2]
src=(P.parent/'adult-build-v2/build_adult.py').read_text();exec(src[:src.index("names=['idle'")]);OUT=P
def measure(im):
 a=np.array(im);b=box(im);h=b[3]-b[1];w=b[2]-b[0];dark=(a[:,:,:3].max(2)<85)&(a[:,:,3]>230);cc=[]
 for c in components(dark):
  x,y,xx,yy=c['box'];cw=xx-x;ch=yy-y
  if h*h*.0006<c['area']<h*h*.03 and .45<cw/max(1,ch)<1.7 and cw<w*.22 and ch<h*.2 and b[1]+h*.18<c['cy']<b[1]+h*.82:cc.append(c)
 pairs=[(c['area']+d['area'],c,d) for c in cc for d in cc if w*.1<d['cx']-c['cx']<w*.5 and abs(c['cy']-d['cy'])<h*.1 and max(c['area'],d['area'])/min(c['area'],d['area'])<2]
 assert pairs,[(c['area'],c['box']) for c in cc]
 _,c,d=max(pairs,key=lambda v:v[0]);return {'bbox':b,'eyes':[[c['cx'],c['cy']],[d['cx'],d['cy']]]}
sheet=Image.open(P.parent/'hop/air_v2_a.png').convert('RGB');idle=Image.open(S/'assets/fennec-v1/adult-idle.png').convert('RGBA');idle.save(P/'idle.png');master=measure(idle);eyes=np.array(master['eyes']);distance=float(np.linalg.norm(eyes[1]-eyes[0]));mid=eyes.mean(0)
info={'master':master,'eye_distance':distance,'eye_mid':mid.tolist(),'keys':{}};out=Image.new('RGB',(1280,300),'white');draw=ImageDraw.Draw(out)
for i,name in enumerate(['crouch','stretch','air','land']):
 rgb=np.array(sheet.crop((i%2*512,i//2*512,i%2*512+512,i//2*512+512)));near=(rgb.min(2)>=235)&(np.ptp(rgb.astype(int),axis=2)<=25);seen=np.zeros((512,512),bool);q=deque()
 for y in range(512):
  for x in [0,511]:
   if near[y,x]:seen[y,x]=True;q.append((y,x))
 for x in range(512):
  for y in [0,511]:
   if near[y,x] and not seen[y,x]:seen[y,x]=True;q.append((y,x))
 while q:
  y,x=q.popleft()
  for yy,xx in [(y-1,x),(y+1,x),(y,x-1),(y,x+1)]:
   if 0<=yy<512 and 0<=xx<512 and near[yy,xx] and not seen[yy,xx]:seen[yy,xx]=True;q.append((yy,xx))
 a=np.dstack([rgb,np.where(seen,0,255).astype('uint8')]);im=Image.fromarray(a);im.save(P/(name+'-matte.png'));rec=measure(im);ee=np.array(rec['eyes']);scale=distance/float(np.linalg.norm(ee[1]-ee[0]));z=im.resize((round(512*scale),round(512*scale)),Image.Resampling.LANCZOS);dx=round(mid[0]-ee[:,0].mean()*scale);dy=233-(box(z)[3]-1);c=Image.new('RGBA',(256,256));c.paste(z,(dx,dy));c.save(P/(name+'-registered.png'));reg=measure(c);info['keys'][name]=dict(raw=rec,scale=scale,registered=reg,translation=[dx,dy],white_interior_pixels=int(((rgb.min(2)>240)&~seen).sum()));out.paste(c,(i*256,25),c);draw.text((i*256,0),name,fill='black')
out.paste(idle,(1024,25),idle);draw.text((1024,0),'master idle',fill='black');out.save(P/'registered.png');(P/'registration.json').write_text(json.dumps(info,indent=2));print(json.dumps(info,indent=2))
