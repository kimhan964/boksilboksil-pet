from pathlib import Path
import numpy as np,json
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;W=P/'guided_mesh';W.mkdir(exist_ok=True)
ns={'__file__':str(P/'build_walk3.py')};exec((P/'build_walk3.py').read_text().split('sheet=Image.open(P/')[0],ns)
keys=[Image.open(P/'build'/f'key_{i}.png').convert('RGBA') for i in range(4)]
# Each source paw is measured in its own mask; body above y195 remains exact.
def paw(im,side):
 a=np.array(im)[:,:,3]>=128;lo,hi=(80,120) if side==0 else (120,175);y,x=np.where(a[207:235,lo:hi]);bottom=y.max()+207;yy,xx=np.where(a[bottom-3:bottom+1,lo:hi]);return np.array([xx.mean()+lo,float(bottom)])
def deform(im,points,targets):
 pts=np.array(points);delta=np.array(targets)-pts
 def kernel(x,y):
  rr=[]
  for px,py in pts:
   h=np.clip((y-195)/max(1,py-198),0,1);h=h*h*(3-2*h)
   rr.append(np.exp(-((x-px)/23)**4-((y-py)/16)**4)*h)
  return np.stack(rr,-1)
 K=kernel(pts[:,0],pts[:,1]);coef=np.linalg.solve(K,delta)
 yy,xx=np.indices((256,256),dtype=float);sx=xx.copy();sy=yy.copy()
 for _ in range(16):
  d=kernel(sx,sy)@coef;sx=xx-d[:,:,0];sy=yy-d[:,:,1]
 sx=np.clip(sx,0,255);sy=np.clip(sy,0,255);ix=sx.astype(int);iy=sy.astype(int);jx=np.minimum(ix+1,255);jy=np.minimum(iy+1,255);fx=sx-ix;fy=sy-iy
 a=np.array(im).astype(float)/255;a[:,:,:3]*=a[:,:,3:4]
 z=a[iy,ix]*(1-fx)[:,:,None]*(1-fy)[:,:,None]+a[iy,jx]*fx[:,:,None]*(1-fy)[:,:,None]+a[jy,ix]*(1-fx)[:,:,None]*fy[:,:,None]+a[jy,jx]*fx[:,:,None]*fy[:,:,None]
 z[:,:,:3]/=np.maximum(z[:,:,3:4],1e-6);z[z[:,:,3]<.01]=0
 return Image.fromarray(np.clip(np.rint(z*255),0,255).astype('uint8'))
front=paw(keys[0],1)[0];rear=paw(keys[0],0)[0];center=(front+rear)/2;stride=2*(front-rear)
frames=[];measured=[]
for half,passing in enumerate([3,1]):
 side=1 if passing==3 else 0;sp=paw(keys[passing],side);wp=paw(keys[passing],1-side)
 for segment in range(2):
  # Bias the passing pose toward the incoming/outgoing support before RIFE.
  support_x=center+(8 if segment==0 else -8);swing_x=center+(-8 if segment==0 else 8)
  pass_im=deform(keys[passing],[sp,wp],[[support_x,sp[1]],[swing_x,wp[1]]])
  aa,bb=(keys[0],pass_im) if segment==0 else (pass_im,keys[0]);folder=W/'rife'/f'{half}-{segment}';ns['bake'].interpolate(aa,bb,15,folder)
  cells=[aa]+[ns['unmatte_v14'](Image.open(folder/'out'/f'{j+1:08d}.png')) for j in range(1,15)]
  for j,c in enumerate(cells):
   u=j/15;t=(segment+u)/2;target=np.array([front-(front-rear)*t,231.])
   # Track ground-connected sole nearest expected trajectory, independently of left/right identity.
   a=np.array(c)[:,:,3]>=128;band=a[226:235,75:180].any(0);edges=np.diff(np.r_[False,band,False].astype(int));opts=[]
   for l,h in zip(np.where(edges==1)[0]+75,np.where(edges==-1)[0]+75):
    yy,xx=np.where(a[215:235,l:h]);bt=int(yy.max()+215);yy,xx=np.where(a[bt-3:bt+1,l:h]);opts.append(np.array([xx.mean()+l,float(bt)]))
   point=min(opts,key=lambda v:abs(v[0]-target[0]));n=len(frames)
   # Hold the swing region fixed while registering the planted sole.
   swing_guess=np.array([rear+(front-rear)*t, (1-u)*(231 if segment==0 else wp[1])+u*(wp[1] if segment==0 else 231)])
   if np.linalg.norm(swing_guess-point)<9:swing_guess[1]-=12
   out=deform(c,[point,swing_guess],[target,swing_guess]);out.save(W/f'raw_{n:02d}.png');frames.append(out);measured.append(dict(raw=point.tolist(),target=target.tolist(),correction=(target-point).tolist()))
for page in range(2):
 out=Image.new('RGB',(3072,1540),'#fff8ed');d=ImageDraw.Draw(out)
 for j in range(30):
  i=page*30+j;c=frames[i].crop((0,116,256,256)).resize((512,280));x=j%6*512;y=j//6*308;out.paste(c,(x,y+28),c);d.text((x+8,y+7),str(i),fill='black')
 out.save(W/f'legs_{page}.png')
(W/'guided.json').write_text(json.dumps(dict(order=[0,3,0,1],stride=stride,front=front,rear=rear,measurements=measured),indent=2));print('MESH DONE',max(abs(v['correction'][0]) for v in measured))
