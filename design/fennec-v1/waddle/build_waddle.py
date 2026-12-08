from pathlib import Path
import json,sys,math,hashlib,io,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;S=P.parents[2]
src=(P.parent/'adult-build-v2/build_adult.py').read_text();exec(src[:src.index("names=['idle'")]);OUT=P
def matte(c):
 a=np.array(c.convert('RGB'));near=(a.min(2)>230)&(np.ptp(a.astype(int),axis=2)<22)
 mask=Image.fromarray(np.pad((near*255).astype('uint8'),1,constant_values=255)).copy();ImageDraw.floodfill(mask,(0,0),128,thresh=0)
 alpha=np.where(np.array(mask)[1:-1,1:-1]==128,0,255).astype('uint8');return Image.fromarray(np.dstack([a,alpha]))
allkeys={};comparison={}
for s in range(1,4):
 sheet=Image.open(P/f'sheet_{s}.png');keys=[];records=[]
 for i in range(4):
  c=matte(sheet.crop((i%2*512,i//2*512,i%2*512+512,i//2*512+512)));p=P/f's{s}-key{i}.png';c.save(p);c,r=key(p);keys.append(c);b=box(c);records.append(dict(bbox=b,height=b[3]-b[1],width=b[2]-b[0],eye_y=float(np.mean(np.array(r['eyes'])[:,1])),eye_distance=float(np.diff(np.array(r['eyes'])[:,0])[0]),eyes=r['eyes'],area=int((np.array(c)[:,:,3]>128).sum())))
 heights=[r['height'] for r in records];areas=[r['area'] for r in records];ey=[r['eye_y'] for r in records];bottom=[r['bbox'][3] for r in records];score=float(np.std(heights)/np.mean(heights)+np.std(areas)/np.mean(areas)+np.std(ey)/np.mean(heights));comparison[str(s)]=dict(records=records,height_range=int(np.ptp(heights)),area_cv=float(np.std(areas)/np.mean(areas)),eye_y_range=float(np.ptp(ey)),ground_range=int(np.ptp(bottom)),score=score);allkeys[s]=keys
best=min(comparison,key=lambda s:comparison[s]['score']);selected=2 if comparison['2']['score']<=comparison[best]['score']*1.1 else int(best)
raw=allkeys[selected];records=comparison[str(selected)]['records'];scale=197/np.median([r['height'] for r in records]);reg=[]
for i,(c,r) in enumerate(zip(raw,records)):
 rs=c.resize((round(512*scale),round(512*scale)),Image.Resampling.LANCZOS);canvas=Image.new('RGBA',(256,256));canvas.paste(rs,(round(140-np.mean(np.array(r['eyes'])[:,0])*scale),232-(box(rs)[3]-1)));reg.append(canvas);canvas.save(P/f'registered-{i}.png')
def feet(c):
 a=np.array(c)[:,:,3]>128;b=box(c);out=[]
 for lo,hi in [(80,135),(135,190)]:
  base=max(b[1],b[3]-round((b[3]-b[1])*.16));y,x=np.where(a[base:,lo:hi]);bottom=int(y.max()+base);y,x=np.where(a[bottom-4:bottom+1,lo:hi]);out.append([float(x.mean()+lo),bottom])
 return out
pm=np.array([feet(c) for c in reg]);excursions=np.ptp(pm[:,:,0],axis=0);stride=2*float(max(excursions));raccoon=json.loads((S/'assets/walk-v14/raccoon/manifest.json').read_text())['stages']['adult'];proportional=raccoon['stride']*197/raccoon['reference_height']
frames=[]
for i in range(4):
 print('RIFE WADDLE',i,flush=True);frames+=bake.interpolate(reg[i],reg[(i+1)%4],15,P/'rife'/str(i))
def ghost(c):
 a=np.array(c)[:,:,3];inside=np.array(Image.fromarray(((a>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0;return int(((a>12)&(a<230)&inside).sum())
scores=[ghost(c) for c in frames];bad=[i for i,x in enumerate(scores) if x>20]
for i in bad:frames[i]=reg[min(range(4),key=lambda k:min(abs(k*15-i),60-abs(k*15-i)))].copy()
offsets=[[0,float(232-(box(c)[3]-1))] for c in frames];offsets[0]=[0,0]
atlas=Image.new('RGBA',(2048,2048))
for i,c in enumerate(frames):atlas.paste(c,(i%8*256,i//8*256));c.save(P/f'cel{i:02d}.png')
atlas.save(P/'adult-waddle.png');sheet=Image.new('RGB',(8*256,8*280),'white');d=ImageDraw.Draw(sheet)
for i,c in enumerate(frames):x=i%8*256;y=i//8*280;sheet.paste(c,(x,y+24),c);d.text((x+5,y+5),str(i),fill='black')
sheet.save(P/'all60.png');report=dict(selected_sheet=selected,comparison=comparison,scale=scale,feet=pm.tolist(),foot_excursions=excursions.tolist(),stride=stride,raccoon_reference_scaled_stride=proportional,reference_height=197,ghost_before=scores,replaced=bad,ghost_after=[ghost(c) for c in frames],distinct=len({c.tobytes() for c in frames}),root_offsets=offsets)
(P/'metrics.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
