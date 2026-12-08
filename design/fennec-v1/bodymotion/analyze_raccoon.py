from pathlib import Path
import json, math, sys, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
P=Path(__file__).resolve().parent; S=P.parents[2]; O=S.parent/'복슬복슬펫/output/v1-bodymotion-20261114'
# Fit rigid image templates; these are raster estimates, not anatomical motion capture.
a=Image.open(S/'assets/walk-v14/raccoon/adult.png').convert('RGBA')
frames=[a.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256)) for i in range(60)]
polys={'head':[(83,115),(176,111),(194,140),(178,164),(103,163),(79,144)],'torso':[(99,171),(155,180),(170,206),(155,216),(113,214)],'ear_L':[(86,115),(87,84),(100,79),(125,98),(113,116)],'ear_R':[(149,96),(173,78),(182,94),(181,116)],'tail':[(17,172),(39,153),(67,154),(83,173),(79,205),(56,216),(28,201)]}
ref=np.array(frames[0]).astype(float)/255
records=[{'frame':i,'parts':{}} for i in range(60)]
for name,poly in polys.items():
 mask=Image.new('L',(256,256));ImageDraw.Draw(mask).polygon(poly,fill=255);m=(np.array(mask)>0)&(ref[:,:,3]>.9);yy,xx=np.where(m);yy=yy[::3];xx=xx[::3];cx,cy=float(xx.mean()),float(yy.mean());rgb=ref[yy,xx,:3];xx0=xx-cx;yy0=yy-cy
 for i,im in enumerate(frames):
  ar=np.array(im).astype(float)/255;best=(1e9,0,0,0)
  # Integer translation and1degree angle resolution, +/-6 atlas px.
  for angle in range(-8,9):
   t=math.radians(angle);x=xx0*math.cos(t)-yy0*math.sin(t)+cx;y=xx0*math.sin(t)+yy0*math.cos(t)+cy
   for dy in range(-6,7):
    ys=np.clip(np.rint(y+dy).astype(int),0,255)
    for dx in range(-6,7):
     xs=np.clip(np.rint(x+dx).astype(int),0,255);v=ar[ys,xs];err=float(np.mean((v[:,:3]-rgb)**2)+np.mean((1-v[:,3])**2))
     if err<best[0]:best=(err,dx,dy,angle)
  records[i]['parts'][name]={'x':cx+best[1],'y':cy+best[2],'angle':best[3],'mse':best[0]}
 print('FIT',name,flush=True)
summary={}
for n in polys:
 summary[n]={k+'_range':float(np.ptp([r['parts'][n][k] for r in records])) for k in ['x','y','angle']}
 for k in ['x','y','angle']:
  v=np.array([r['parts'][n][k] for r in records]);summary[n][k+'_max_frame']=int(v.argmax());summary[n][k+'_min_frame']=int(v.argmin())
# Direct topmost opaque point within each ear ROI, and tail centroid.
for i,im in enumerate(frames):
 ar=np.array(im);marks={}
 for n,box in [('ear_L',(83,72,127,117)),('ear_R',(143,72,188,117)),('tail',(14,150,80,218))]:
  x0,y0,x1,y1=box;yy,xx=np.where(ar[y0:y1,x0:x1,3]>128);top=yy.min();marks[n]={'tip':[float(xx[yy==top].mean()+x0),int(top+y0)],'centroid':[float(xx.mean()+x0),float(yy.mean()+y0)]}
 records[i]['landmarks']=marks
out={'method':'masked RGB rigid-template search +/-6px, +/-8deg; resolution1px/1deg; deformations and occlusion bias estimates','records':records,'summary':summary,'phase_note':'keys0/30 double support; key15 image-left paw lifts (right support); key45 image-right paw lifts (left support). Fennec legs sheet2 has reverse order; phase shifted half cycle when transferring sway.'}
(P/'raccoon_motion.json').write_text(json.dumps(out,indent=2));print(json.dumps(summary,indent=2))
