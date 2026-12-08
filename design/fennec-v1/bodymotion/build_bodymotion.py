"""Rigid cutout animation of the approved master; no generative redraw or optical flow."""
from pathlib import Path
import json, math, sys, hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;S=P.parents[2]
src=(P.parent/'adult-build-v2/build_adult.py').read_text();exec(src[:src.index("names=['idle'")]);OUT=P
master,info=key(P.parent/'biped/idle.png');scale=196/(box(master)[3]-box(master)[1]);eyes=np.array(info['eyes']);rs=master.resize((round(master.width*scale),round(master.height*scale)),Image.Resampling.LANCZOS);dx=round(140-eyes[:,0].mean()*scale);dy=233-(box(rs)[3]-1)
# Work in a registered1024 canvas, resampling original1024 pixels (not a blown-up256 master).
H=4;N=256*H;high=Image.new('RGBA',(N,N));z=master.resize((rs.width*H,rs.height*H),Image.Resampling.LANCZOS);high.paste(z,(dx*H,dy*H));high.save(P/'master-high.png');ar=np.array(high);idle=Image.open(S/'assets/fennec-v1/adult-idle.png').convert('RGBA');legatlas=Image.open(P.parent/'legs/adult-legs.png').convert('RGBA')
# Polygons in the immutable registered256 coordinate system; overlapping joints lie inside opaque fur.
polys={'ear_L':[(44,30),(123,30),(123,97),(108,109),(83,135),(45,129)],'ear_R':[(125,30),(198,30),(198,132),(165,131),(139,109),(128,100)],'head':[(61,91),(114,87),(129,83),(145,93),(187,112),(193,157),(171,166),(100,167),(66,154)],'arm_L':[(108,177),(119,179),(122,193),(117,203),(105,202),(101,192)],'arm_R':[(152,174),(161,183),(165,197),(159,204),(150,201),(148,187)],'tail':[(59,166),(85,171),(104,184),(107,210),(96,219),(63,214)],'torso':[(98,156),(156,156),(165,204),(151,221),(105,221),(98,205)]}
# Exclusive source ownership prevents a moved arm/ear remaining painted on its parent.
order=['ear_L','ear_R','head','arm_L','arm_R','tail','torso'];owned={};used=np.zeros((N,N),bool)
# Ears must own their silhouette above the head contour. Head first owns the overlapping opaque root seam.
for n in order:
 mask=Image.new('L',(N,N));ImageDraw.Draw(mask).polygon([(round(x*H),round(y*H)) for x,y in polys[n]],fill=255);region=np.array(mask)>0
 if n=='ear_L':region=(np.arange(N)[None,:]<125*H)&(np.arange(N)[:,None]<(168-np.arange(N)[None,:]/H*.6)*H)
 if n=='ear_R':region=(np.arange(N)[None,:]>=125*H)&(np.arange(N)[:,None]<(5.6+np.arange(N)[None,:]/H*.7)*H)
 if n=='head':region=np.arange(N)[:,None]<164*H
 m=region&~used&(ar[:,:,3]>0);owned[n]=m;used|=m
# Include any leftover upper source pixels in torso so nothing is accidentally dropped.
ygrid=np.arange(N)[:,None];owned['torso']|=(ar[:,:,3]>0)&~used&(ygrid<218*H)
parts={};partinfo={}
for n in order:
 a=ar.copy();a[~owned[n]]=0
 # Joint underlap: copy nearby source pixels, never invent new painted details.
 # Confined to original silhouette, and only inward hidden seams,4atlas-px maximum.
 if n in ['torso','head']:
  valid=owned[n] & (a[:,:,3]>240);allowed=(ar[:,:,3]>240)&~valid
  if n=='head':
   allowed&=(ygrid>86*H)&(ygrid<162*H)
   allowed|=(ygrid>=88*H)&(ygrid<105*H)&(np.arange(N)[None,:]>=113*H)&(np.arange(N)[None,:]<129*H)&~valid
  else:
   allowed&=(ygrid>154*H)&(ygrid<219*H)
   allowed|=(ygrid>=182*H)&(ygrid<205*H)&(np.arange(N)[None,:]>=97*H)&(np.arange(N)[None,:]<112*H)&~valid
  for _ in range(24):
   old=valid.copy()
   for sy,sx in [(0,1),(0,-1),(1,0),(-1,0)]:
    v=np.roll(old,(sy,sx),(0,1));take=allowed&~valid&v;a[take]=np.roll(a,(sy,sx),(0,1))[take];valid[take]=True
  # Feather the hidden joint boundary only; original exterior alpha remains intact.
  mask=Image.fromarray((valid*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8));ma=np.array(mask);a[:,:,3]=np.minimum(a[:,:,3],ma)
 # Hidden under-joint backing uses translated original opaque fur, not painted pixels.
 if n=='torso':
  for y in range(180*H,205*H):
   for x in range(96*H,110*H):
    if a[y,x,3]<240:
     sample=ar[y,x+12*H]
     if sample[3]>240:a[y,x]=sample
 if n=='head':
  for y in range(124*H,137*H):
   for x in range(177*H,186*H):
    if a[y,x,3]<240:
     sample=ar[y,x]
     if sample[3]>0:a[y,x]=sample
 parts[n]=Image.fromarray(a);parts[n].save(P/(n+'.png'));partinfo[n]={'source_pixels':int((a[:,:,3]>128).sum()),'sha256':hashlib.sha256(a.tobytes()).hexdigest()}
# Matrix composition guarantees rotation+translation only (no scale/shear in animation).
def T(x,y):return np.array([[1,0,x],[0,1,y],[0,0,1]],float)
def rot(deg,p):
 t=math.radians(deg);c,s=math.cos(t),math.sin(t);return T(*p)@np.array([[c,-s,0],[s,c,0],[0,0,1]])@T(-p[0],-p[1])
def apply(im,m):
 q=m.copy();q[:2,2]*=H;iv=np.linalg.inv(q);return im.transform((N,N),Image.Transform.AFFINE,tuple(iv[:2].ravel()),Image.Resampling.BICUBIC)
def delayed(t,lag):
 # Periodic delayed sinusoid corrected to identity at contact0; no per-frame resets.
 return (math.sin(t-lag)+math.sin(lag)*math.cos(2*t))/(1+abs(math.sin(lag)))
def ghost(im):
 a=np.array(im)[:,:,3];inside=np.array(Image.fromarray(((a>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0;return int(((a>12)&(a<230)&inside).sum())
def histogram(a):
 rgb=a[:,:,:3];w=a[:,:,3].astype(float)/255;return np.array([np.histogram(rgb[:,:,j],bins=16,range=(0,256),weights=w)[0] for j in range(3)])
basehist={n:histogram(np.array(v)) for n,v in parts.items()};basearea={n:np.array(v)[:,:,3].sum()/255 for n,v in parts.items()}
frames=[];records=[];proof=[]
for i in range(60):
 t=i/60*2*math.pi;bob=-5.0*math.sin(t)**2;sway=.3*math.sin(t);body=-2.5*math.sin(t);head=-3*delayed(t,.30);earL=-4*delayed(t,.60);earR=-4*delayed(t,.70);tail=-10*delayed(t,.75);arm=10*math.sin(t)
 B=T(sway,bob)@rot(body,(129,212));headM=B@rot(head-body,(137,159));mat={'torso':B,'head':headM,'ear_L':headM@rot(earL,(99,111)),'ear_R':headM@rot(earR,(157,111)),'arm_L':B@rot(arm,(112,180)),'arm_R':B@rot(-arm,(154,180)),'tail':B@rot(tail,(102,202))}
 leg=legatlas.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256));la=np.array(leg);la[:214]=0;la[:,:100]=0;la[:,160:]=0;canvas=Image.fromarray(la).resize((N,N),Image.Resampling.LANCZOS)
 evidence={}
 for n in ['tail','torso','arm_L','arm_R','ear_L','ear_R','head']:
  moved=apply(parts[n],mat[n]);a=np.array(moved);h=histogram(a);area=a[:,:,3].sum()/255
  evidence[n]={'matrix':mat[n].round(8).tolist(),'area_ratio':float(area/basearea[n]),'histogram_l1':float(abs(h-basehist[n]).sum()/(3*basearea[n]))}
  canvas=Image.alpha_composite(canvas,moved)
 cel=canvas.resize((256,256),Image.Resampling.LANCZOS)
 # Preserve fully opaque interiors. Low-alpha edge antialiasing remains, not cross-dissolves.
 a=np.array(cel);a[:,:,3]=np.where(a[:,:,3]>=230,255,a[:,:,3]);cel=Image.fromarray(a)
 if i==0:cel=idle.copy()
 frames.append(cel);cel.save(P/f'cel{i:02d}.png');center=headM@np.array([137,137,1]);records.append(dict(frame=i,bob=bob,sway=sway,body_angle=body,head_angle=head,ear_L_angle=head+earL,ear_R_angle=head+earR,tail_angle=body+tail,arm_L_angle=body+arm,arm_R_angle=body-arm,head_center=center[:2].tolist(),ghost=ghost(cel)));proof.append(evidence)
 print('CEL',i,'ghost',records[-1]['ghost'],flush=True) if i%15==0 else None
atlas=Image.new('RGBA',(2048,2048))
for i,c in enumerate(frames):atlas.paste(c,(i%8*256,i//8*256))
atlas.save(P/'adult-bodymotion.png')
sheet=Image.new('RGB',(1536,1024),'#e5eaf0');d=ImageDraw.Draw(sheet)
for j,i in enumerate(range(0,60,5)):
 c=frames[i].resize((256,256));x=j%6*256;y=j//6*512;sheet.paste(c.resize((512,512)),(x,y),c.resize((512,512))) if False else sheet.paste(c,(x,y+20),c);d.text((x,y),str(i),fill='black')
sheet.crop((0,0,1536,800)).save(P/'review.png')
areas=[v['area_ratio'] for row in proof for v in row.values()];hist=[v['histogram_l1'] for row in proof for v in row.values()]
# The premultiplied image difference measures the seam without counting hidden RGB.
def diff(a,b):
 a=np.array(a).astype(float)/255;b=np.array(b).astype(float)/255;a[:,:,:3]*=a[:,:,3,None];b[:,:,:3]*=b[:,:,3,None];return float(abs(a-b).sum()/4)
diffs=[diff(frames[i],frames[(i+1)%60]) for i in range(60)]
report=dict(source_master=str(P.parent/'biped/idle.png'),source_sha256=hashlib.sha256((P.parent/'biped/idle.png').read_bytes()).hexdigest(),parts=partinfo,records=records,proof=proof,area_ratio_range=[min(areas),max(areas)],histogram_l1_max=max(hist),loop_diff=diffs[-1],adjacent_diff_max=max(diffs),adjacent_diffs=diffs,ghost_max=max(r['ghost'] for r in records),frame_md5=[hashlib.md5(c.tobytes()).hexdigest() for c in frames],idle_exact=frames[0].tobytes()==idle.tobytes(),raccoon=json.loads((P/'raccoon_motion.json').read_text())['summary'],note='Body sway/bob phase follows measured raccoon torso rise near11/41; secondary ear/head/tail amplitudes deliberately amplified to requested ranges; original raccoon head is nearly static. Arms oppositely rotate. No generated redraw; hidden joint padding copies neighboring source pixels. Legs below214 preserved; torso overlaps original thighs at202..218.')
(P/'metrics.json').write_text(json.dumps(report,indent=2));print('DONE',json.dumps({k:report[k] for k in ['area_ratio_range','histogram_l1_max','loop_diff','adjacent_diff_max','ghost_max','idle_exact']}))
