"""Explicit support/swing correspondences; RIFE operates on independently registered leg layers."""
from pathlib import Path
import numpy as np,json,sys
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;W=P/'guided';W.mkdir(exist_ok=True)
ns={'__file__':str(P/'build_walk3.py')};exec((P/'build_walk3.py').read_text().split('sheet=Image.open(P/')[0],ns)
order=[int(v) for v in sys.argv[sys.argv.index('--order')+1].split(',')] if '--order' in sys.argv else [0,3,0,1]
keys=[Image.open(P/'build'/f'key_{i}.png').convert('RGBA') for i in range(4)]
CUTS=[119,124,119,122];TOP=205

def layer(k,side):
 a=np.array(keys[k]);mask=np.zeros((256,256),bool)
 for y in range(TOP,256):
  split=CUTS[k]
  if k==1:split=round(124-4.5*min(1,(y-205)/10))
  if k==3:split=round(122-6*min(1,(y-205)/11))
  if k==1 and y>220:split=180
  if k==3 and y>223:split=75
  lo,hi=(75,split) if side==0 else (split,180)
  line=a[y,lo:hi,3]>12;e=np.diff(np.r_[False,line,False].astype(int));runs=list(zip(np.where(e==1)[0]+lo,np.where(e==-1)[0]+lo))
  if runs:
   l,h=max(runs,key=lambda r:float(a[y,r[0]:r[1],3].sum()));mask[y,l:h]=True
 a[~mask]=0;return Image.fromarray(a)
def sole(im):
 a=np.array(im)[:,:,3]>=128;y,x=np.where(a);bottom=y.max();yy,xx=np.where(a[max(TOP,bottom-3):bottom+1]);return np.array([xx.mean(),float(bottom)])
def warp(im,point,target,root_x=None,target_root=None):
 # Pin the hip row; align sole with a single affine shear/vertical scale.
 # This is a leg correspondence registration, not whole-body translation.
 dy=max(1.,target[1]-TOP);ratio=(point[1]-TOP)/dy;root_delta=0 if root_x is None else target_root-root_x;shear=(target[0]-point[0]-root_delta)/dy
 return im.transform((256,256),Image.Transform.AFFINE,(1,-shear,shear*TOP-root_delta,0,ratio,TOP*(1-ratio)),Image.Resampling.BICUBIC)
def flow(a,b,folder):
 ns['bake'].interpolate(a,b,15,folder)
 return [a]+[ns['unmatte_v14'](Image.open(folder/'out'/f'{i+1:08d}.png')) for i in range(1,15)]
def root_x(im):
 a=np.array(im)
 for y in range(TOP,TOP+12):
  xx=np.where(a[y,:,3]>=128)[0]
  if len(xx):return float(xx.mean())
 raise ValueError("Missing leg root")
def repair_root(im):
 a=np.array(im)
 for y in range(TOP,TOP+12):
  if (a[y,:,3]>=128).sum()>=8:
   for row in range(TOP,y):a[row]=a[y]
   return Image.fromarray(a)
 raise ValueError('Missing connected leg root')
def body_join(legs,reference):
 out=np.array(legs);ref=np.array(reference);yy,xx=np.indices(out.shape[:2]);protected=xx<80;out[protected]=ref[protected];top=200;bottom=TOP
 # Continuous pelvis texture mesh, with unchanged pixels above y195 and tail.
 bottom_x=np.where(np.array(legs)[bottom,80:180,3]>=128)[0]+80;endlo,endhi=int(bottom_x.min()),int(bottom_x.max()+1)
 for y in range(0,bottom):
  if y<top:out[y]=ref[y];continue
  line=ref[y,:,3]>=128;lo=125;hi=126
  while lo>88 and line[lo-1]:lo-=1
  while hi<175 and line[hi]:hi+=1
  t=(y-top)/(bottom-top);l=round((1-t)*lo+t*endlo);h=round((1-t)*hi+t*endhi)
  out[y]=ref[y];out[y,lo:hi]=0
  out[y,l:h]=np.array(Image.fromarray(ref[y:y+1,lo:hi]).resize((h-l,1),Image.Resampling.BICUBIC))[0]
 return Image.fromarray(out)
contacts=[order[0],order[2]];front=np.mean([sole(layer(k,1))[0] for k in contacts]);rear=np.mean([sole(layer(k,0))[0] for k in contacts]);stride=2*(front-rear)
frames=[];support_points=[]
for half in range(2):
 a,passing,b=order[half*2],order[half*2+1],order[(half*2+2)%4]
 support_side=1 if passing==3 else 0
 poses=[(a,1),(passing,support_side),(b,0)]
 for segment in range(2):
  ka,sa=poses[segment];kb,sb=poses[segment+1];body=flow(keys[ka],keys[kb],W/'rife'/f'{half}-{segment}-body')
  channels=[]
  for role in ['support','swing']:
   la=layer(ka,sa if role=='support' else 1-sa);lb=layer(kb,sb if role=='support' else 1-sb)
   pa,pb=sole(la),sole(lb);anchor=np.array([128.,231.])
   ra,rb=root_x(la),root_x(lb)
   aa=warp(la,pa,anchor,ra,128);bb=warp(lb,pb,anchor,rb,128)
   cells=flow(aa,bb,W/'rife'/f'{half}-{segment}-{role}');channels.append((cells,pa,pb,ra,rb))
  for j in range(15):
   u=j/15;phase=(segment+j/15)/2
   target_support=np.array([front-(front-rear)*phase,231.])
   # Swing moves rear -> front; the authored raised sole supplies its height.
   swing_y=(1-u)*channels[1][1][1]+u*channels[1][2][1]-2
   target_swing=np.array([rear+(front-rear)*phase,swing_y])
   legs=[]
   for role,target in enumerate([target_support,target_swing]):
    cel=repair_root(channels[role][0][j]);point=sole(cel);root_target=(1-u)*channels[role][3]+u*channels[role][4];legs.append(warp(cel,point,target,root_x(cel),root_target))
   out=Image.new('RGBA',(256,256));out.alpha_composite(legs[1]);out.alpha_composite(legs[0]);out=body_join(out,body[j])
   n=len(frames);legs[0].save(W/f'support_{n:02d}.png');out.save(W/f'raw_{n:02d}.png');frames.append(out);support_points.append(target_support.tolist())
ns['review'](frames,W/'review.png')
for page in range(2):
 out=Image.new('RGB',(3072,1540),'#fff8ed');d=ImageDraw.Draw(out)
 for j in range(30):
  i=page*30+j;c=frames[i].crop((0,116,256,256)).resize((512,280));x=j%6*512;y=j//6*308;out.paste(c,(x,y+28),c);d.text((x+8,y+7),str(i),fill='black')
 out.save(W/f'legs_{page}.png')
(W/'guided.json').write_text(json.dumps(dict(order=order,stride=stride,front=front,rear=rear,support_points=support_points),indent=2));print('GUIDED',order,stride,flush=True)
