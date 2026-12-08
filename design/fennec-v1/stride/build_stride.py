from pathlib import Path
import sys,json,math,io
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
P=Path(__file__).resolve().parent;S=P.parents[2];src=(P.parent/'adult-build-v2/build_adult.py').read_text();exec(src[:src.index("names=['idle'")]);OUT=P
idle=Image.open(S/'assets/fennec-v1/adult-idle.png').convert('RGBA');raw=Image.open(P/'sheet_3.png').convert('RGBA');reg=[];details=[]
# Native alpha is already border-connected background removal. Preserve enclosed pale fur.
for i in range(4):
 c=raw.crop((i%2*512,i//2*512,i%2*512+512,i//2*512+512));a=np.array(c);a[:,:,3]=np.where(a[:,:,3]>=230,255,a[:,:,3]);c=Image.fromarray(a);c.save(P/f'key{i}-matte.png');c,info=key(P/f'key{i}-matte.png');eyes=np.array(info['eyes']);scale=41/(eyes[1,0]-eyes[0,0]);rs=c.resize((round(512*scale),round(512*scale)),Image.Resampling.LANCZOS);canvas=Image.new('RGBA',(256,256));canvas.paste(rs,(round(140-eyes[:,0].mean()*scale),233-(box(rs)[3]-1)))
 b=box(canvas);oldbottom=b[3]-1;out=np.array(canvas)
 canvas=Image.fromarray(out);reg.append(canvas);details.append(dict(source='sheet_3',eyes=info['eyes'],scale=scale,bbox=box(canvas),original_bottom=oldbottom));canvas.save(P/f'key{i}-registered.png')
def ghost(c):
 a=np.array(c)[:,:,3];inside=np.array(Image.fromarray(((a>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0;return int(((a>12)&(a<230)&inside).sum())
def soles(c):
 a=np.array(c);m=a[:,:,3]>=128;result=[]
 for lo,hi in [(85,130),(130,180)]:
  y,x=np.where(m[210:,lo:hi]);bottom=int(y.max()+210);y,x=np.where(m[bottom-2:bottom+1,lo:hi]);result.append([float(x.mean()+lo),bottom])
 return result
frames=[]
for i in range(4):
 print('RIFE STRIDE',i,flush=True);frames+=bake.interpolate(reg[i],reg[(i+1)%4],15,P/'rife'/str(i))
scores=[ghost(c) for c in frames];bad=[i for i,v in enumerate(scores) if v>20]
for i in bad:
 nearest=min([0,15,30,45],key=lambda j:min(abs(j-i),60-abs(j-i)));frames[i]=reg[nearest//15].copy()
for i,c in enumerate(frames):c.save(P/f'cel{i:02d}.png')
sheet=Image.new('RGB',(4*512,536),'white');d=ImageDraw.Draw(sheet)
for i,c in enumerate(reg):z=c.resize((512,512));sheet.paste(z,(i*512,24),z);d.text((i*512,0),str(i*15),fill='black')
sheet.save(P/'registered_keys.png');report=dict(keys=details,soles=[soles(c) for c in reg],ghost_before=scores,held_frames=bad,ghost_after=[ghost(c) for c in frames]);(P/'build_metrics.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
