from pathlib import Path
import json,sys,math
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;S=P.parents[2]
src=(P.parent/'adult-build-v2/build_adult.py').read_text();exec(src[:src.index("names=['idle'")]);OUT=P
idle=Image.open(S/'assets/fennec-v1/adult-idle.png').convert('RGBA');base=np.array(idle);reg={};comparison={}
def matte(c):
 a=np.array(c.convert('RGBA'))
 if a[:,:,3].min()<128:
  a[:,:,3]=np.where(a[:,:,3]>=230,255,a[:,:,3]);return Image.fromarray(a)
 rgb=a[:,:,:3];near=(rgb.min(2)>230)&(np.ptp(rgb.astype(int),axis=2)<22);m=Image.fromarray(np.pad((near*255).astype('uint8'),1,constant_values=255)).copy();ImageDraw.floodfill(m,(0,0),128,thresh=0);a[:,:,3]=np.where(np.array(m)[1:-1,1:-1]==128,0,255);return Image.fromarray(a)
def paws(c):
 a=np.array(c)[:,:,3]>=128;result=[]
 for lo,hi in [(95,128),(128,165)]:
  y,x=np.where(a[205:,lo:hi]);bottom=int(y.max()+205);y,x=np.where(a[bottom-3:bottom+1,lo:hi]);result.append([float(x.mean()+lo),bottom])
 return result
for s in range(1,4):
 sheet=Image.open(P/f'sheet_{s}.png');keys=[];info=[]
 for i in range(4):
  c=matte(sheet.crop((i%2*512,i//2*512,i%2*512+512,i//2*512+512)));p=P/f's{s}-raw{i}.png';c.save(p);c,record=key(p);eyes=np.array(record['eyes']);scale=41/(eyes[1,0]-eyes[0,0]);rs=c.resize((round(512*scale),round(512*scale)),Image.Resampling.LANCZOS);canvas=Image.new('RGBA',(256,256));canvas.paste(rs,(round(140-eyes[:,0].mean()*scale),233-(box(rs)[3]-1)));canvas.save(P/f's{s}-registered{i}.png');keys.append(canvas);info.append(dict(paws=paws(canvas),scale=scale,upper_difference=float(np.abs(np.array(canvas).astype(float)[:210]-base.astype(float)[:210]).mean())))
 liftR=info[1]['paws'][0][1]-info[1]['paws'][1][1];liftL=info[3]['paws'][1][1]-info[3]['paws'][0][1];widths=[abs(v['paws'][1][0]-v['paws'][0][0]) for v in info];comparison[s]=dict(keys=info,lift_right=liftR,lift_left=liftL,foot_spread=max(widths),upper_difference=float(np.mean([v['upper_difference'] for v in info])));reg[s]=keys
valid=[s for s in comparison if min(comparison[s]['lift_right'],comparison[s]['lift_left'])>=3];assert valid,comparison
selected=min(valid,key=lambda s:comparison[s]['upper_difference']+max(0,comparison[s]['foot_spread']-35));rawkeys=reg[selected]
# Everything above y214, and all pixels outside the two-leg rectangle, is immutable.
# Feather only the interior leg join; never feather the external silhouette.
X0,X1,Y0,Y1=100,160,214,238
mask=np.zeros((256,256),bool);mask[Y0:Y1,X0:X1]=True
keys=[idle.copy()]
for k in [1,3]:
 a=np.array(rawkeys[k]);out=base.copy();out[Y0:Y1,X0:X1]=a[Y0:Y1,X0:X1]
 for y in range(Y0,Y0+3):
  both=(base[y,:,3]>230)&(a[y,:,3]>230);weight=(y-Y0+1)/4
  for x in range(X0,X1):
   if both[x]:out[y,x]=np.rint(base[y,x].astype(float)*(1-weight)+a[y,x].astype(float)*weight).astype('uint8')
 c=Image.fromarray(out);keys.append(c)
 if k==1:keys.append(idle.copy())
for i,c in enumerate(keys):c.save(P/f'key{i}.png')
frames=[]
for i in range(4):
 print('RIFE LEGS',i,flush=True);frames+=bake.interpolate(keys[i],keys[(i+1)%4],15,P/'rife'/str(i))
def fix(c):
 a=np.array(c);out=base.copy();out[mask]=a[mask];return Image.fromarray(out)
def ghost(c):
 a=np.array(c)[:,:,3];inside=np.array(Image.fromarray(((a>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0;return int(((a>12)&(a<230)&inside&mask).sum())
frames=[fix(c) for c in frames];before=[ghost(c) for c in frames];bad=[i for i,v in enumerate(before) if v>20]
for i in bad:frames[i]=keys[min(range(4),key=lambda j:min(abs(i-j*15),60-abs(i-j*15)))].copy()
frames[0]=idle.copy();frames[30]=idle.copy();diff=[int(np.any(np.array(c)!=base,2)[~mask].sum()) for c in frames];assert max(diff)==0
atlas=Image.new('RGBA',(2048,2048))
for i,c in enumerate(frames):atlas.paste(c,(i%8*256,i//8*256));c.save(P/f'cel{i:02d}.png')
atlas.save(P/'adult-legs.png');sheet=Image.new('RGB',(8*256,8*280),'white');d=ImageDraw.Draw(sheet)
for i,c in enumerate(frames):x=i%8*256;y=i//8*280;sheet.paste(c,(x,y+24),c);d.text((x+5,y+5),str(i),fill='black')
sheet.save(P/'all60.png');old=json.loads((S/'assets/walk-v14/fox/manifest.json').read_text())['stages']['adult']
report=dict(selected_sheet=selected,comparison=comparison,leg_region=[X0,Y0,X1,Y1],upper_changed_pixels=diff,walk0_vs_idle_changed_pixels=int(np.any(np.array(frames[0])!=base,2).sum()),ghost_before=before,ghost_after=[ghost(c) for c in frames],replaced=bad,distinct=len({c.tobytes() for c in frames}),stride=old['stride'],stride_provenance='Retained previous waddle measured foot-excursion calibration per request; new planted-foot drift remeasured in GPU capture',root_offsets=[[0,0] for _ in frames],key_feet=[paws(c) for c in keys]);(P/'metrics.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
