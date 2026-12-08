from pathlib import Path
import json,math,io,shutil,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;S=P.parents[2];G=S.parent/'\ubcf5\uc2ac\ubcf5\uc2ac\ud3ab/output/v1-biped-20261112'
src=(P.parent/'adult-build-v2/build_adult.py').read_text();exec(src[:src.index("names=['idle'")]);OUT=P
names=['idle','stepL_0','stepL_1','stepR_0','stepR_1','jump_anticip','jump_air','jump_land'];raw={};info={}
for n in names:
 raw[n],info[n]=key(P/(n+'.png'))
 if n=='jump_land':
  a=np.array(raw[n]);cc=components(a[:,:,3]>12);main=max(cc,key=lambda c:c['area']);clean=np.zeros_like(a)
  for y,x,e in main['runs']:clean[y,x:e]=a[y,x:e]
  raw[n]=Image.fromarray(clean);info[n]['removed_components']=len(cc)-1
scale=196/(box(raw['idle'])[3]-box(raw['idle'])[1]);reg={}
for n in names:
 im=raw[n];eyes=np.array(info[n]['eyes']);rs=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS);c=Image.new('RGBA',(256,256));c.paste(rs,(round(140-eyes[:,0].mean()*scale),233-(box(rs)[3]-1)));reg[n]=c;info[n]['registered_bbox']=box(c);c.save(P/(n+'-registered.png'))
idle=reg['idle'];ref=box(idle)[3]-box(idle)[1];runtime=81.84/ref
def ghost(c):
 a=np.array(c)[:,:,3];inside=np.array(Image.fromarray(((a>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0;return int(((a>12)&(a<230)&inside).sum())
def paw(c,side):
 m=np.array(c)[:,:,3]>=128;lo,hi=[(100,128),(128,164)][side];yy,xx=np.where(m[211:,lo:hi]);bottom=int(yy.max()+211);yy,xx=np.where(m[bottom-3:bottom+1,lo:hi]);return float(xx.mean()+lo),bottom
comparison={}
for n in names[1:5]:
 a=np.array(reg[n]).astype(float);b=np.array(idle).astype(float);comparison[n]=dict(body_diff=float(np.abs(a[:204]-b[:204]).mean()),paws=[paw(reg[n],i) for i in range(2)],ghost=ghost(reg[n]))
chosen=[]
for side,prefix in [(0,'stepL'),(1,'stepR')]:
 candidates=[n for n in comparison if n.startswith(prefix) and comparison[n]['paws'][1-side][1]-comparison[n]['paws'][side][1]>=3]
 assert candidates,(prefix,comparison)
 chosen.append(min(candidates,key=lambda n:comparison[n]['body_diff']))
keys=[idle,reg[chosen[0]],idle,reg[chosen[1]]];walk=[]
for i in range(4):
 print('RIFE WALK',i,flush=True);walk+=bake.interpolate(keys[i],keys[(i+1)%4],15,P/'rife'/('walk'+str(i)))
def screen(frames,key_indices):
 scores=[ghost(c) for c in frames];clean=[i for i in key_indices if scores[i]<=20];assert clean
 bad=[i for i,v in enumerate(scores) if v>20]
 for i in bad:frames[i]=frames[min(clean,key=lambda j:abs(j-i))].copy()
 return scores,bad
ws,bad=screen(walk,[0,15,30,45])
# Integer body lift tapered above the ankle; the two planted soles never move vertically.
for i,c in enumerate(walk):
 a=np.array(c);out=a.copy();bob=round(2*math.sin(math.pi*i/30)**2)
 for y in range(216):out[y]=a[min(255,y+round(bob*min(1,max(0,(216-y)/30))))]
 walk[i]=Image.fromarray(out)
walk[0]=idle.copy();walk[30]=idle.copy()
# Linear travel, with small cyclic root registration keeping each support stance under1px.
stride=5.6;offsets=[];drift=[]
for i,c in enumerate(walk):
 side=1 if i<30 else 0;start=0 if i<30 else 30;u=(i-start)/30
 target=paw(idle,side)[0]+stride*.25-stride*.5*u
 dx=target-paw(c,side)[0]
 # Root returns continuously at the double-support contacts; spread residual over the stance.
 dx*=math.sin(math.pi*u)**.5
 offsets.append([dx,float(233-(box(c)[3]-1))])
for start,side in [(0,1),(30,0)]:
 world=[paw(walk[i],side)[0]+offsets[i][0]+stride*i/60 for i in range(start,start+30)];drift.append((max(world)-min(world))*runtime)
jkeys=[(0,idle),(2,reg['jump_anticip']),(4,reg['jump_air']),(10,reg['jump_air']),(11,reg['jump_land']),(15,idle)];jump=[]
for (a,ca),(b,cb) in zip(jkeys,jkeys[1:]):
 print('RIFE JUMP',a,b,flush=True);jump+=bake.interpolate(ca,cb,b-a,P/'rife'/('jump'+str(a)))
jump.append(idle.copy());js,jbad=screen(jump,[0,2,4,10,11,15]);jump[0]=idle.copy();jump[-1]=idle.copy()
settle=[jump[12],jump[13],jump[14],idle]
files=[]
def save(n,data):
 p=S/n;b=G/'source-before'/n;b.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and not b.exists():shutil.copy2(p,b)
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);q=G/'patch-stage'/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(data);files.append(n)
def atlas(cels,cols,rows):
 im=Image.new('RGBA',(cols*256,rows*256))
 for i,c in enumerate(cels):im.paste(c,(i%cols*256,i//cols*256))
 b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
save('assets/fennec-v1/adult-idle.png',atlas([idle],1,1));save('assets/fennec-v1/adult.png',atlas(walk,8,8));save('assets/fennec-v1/adult-jump.png',atlas(jump,16,1));save('assets/fennec-v1/adult-jump-settle.png',atlas(settle,4,1))
manifest=json.loads((S/'assets/walk-v14/fox/manifest.json').read_text())
for age in ['adult','baby']:
 manifest['stages'][age].update(reference_height=ref,stride=stride,contact_stride=stride,cycle_seconds=.55,runtime_cycle_seconds=.55,travel_curve=[i/60 for i in range(61)],root_offsets=offsets,fennec_toddle=True,fennec_biped=True,gait='biped')
manifest['quality_status']='Biped prototype: alternating lifted feet; strict ghost-screened RIFE and key holds';save('assets/walk-v14/fox/manifest.json',json.dumps(manifest,indent=2).encode())
sig=hashlib.md5((idle.tobytes()+jump[14].tobytes()).hex().encode()).hexdigest();jm=json.loads((S/'assets/species-v3/fox/jump-settle.json').read_text())
for age in ['adult','baby']:
 jm['stages'][age]['variants']=[dict(signature=sig,file='../../fennec-v1/adult-jump-settle.png',mode='hard_cut',count=4,fallback_reason=['Strict ghost-screened biped RIFE with nearest authored key fallback'],fallback_cel=14)]
save('assets/species-v3/fox/jump-settle.json',json.dumps(jm,indent=2).encode())
for n in ['scripts/fennec_prototype.gd','tests/fennec_routing_test.gd']:
 t=(S/n).read_text();old=t
 if n.endswith('fennec_prototype.gd'):t=t.replace('"height":176.0',f'"height":{ref}.0')
 else:t=t.replace('var lo=105 if side==0 else 143;var hi=143 if side==0 else 190','var lo=100 if side==0 else 128;var hi=128 if side==0 else 164').replace('var side=0 if i<30 else 1','var side=1 if i<30 else 0').replace('*.465<1.0',f'*{runtime}<1.0')
 save(n,t.encode())
 if n.startswith('scripts/'):
  installed=(G/'installed-before'/n).read_text();assert t==installed.replace('"height":176.0',f'"height":{ref}.0'),'Source/installed helper differs: apply separate transform'
for name,frames in [('biped_walk.png',walk),('biped_jump.png',jump+[idle])]:
 sheet=Image.new('RGB',(8*512,math.ceil(len(frames)/8)*536),'white');d=ImageDraw.Draw(sheet)
 for i,c in enumerate(frames):x=i%8*512;y=i//8*536;z=c.resize((512,512),Image.Resampling.NEAREST);sheet.paste(z,(x,y+24),z);d.text((x+5,y+5),str(i),fill='black')
 sheet.save(P/name)
report=dict(chosen=chosen,comparison=comparison,keys=info,reference_height=ref,runtime_scale=runtime,walk_replaced=bad,jump_replaced=jbad,walk_ghost_after=[ghost(c) for c in walk],jump_ghost_after=[ghost(c) for c in jump],stance_drift=drift,stride=stride,cycle=.55,ground=[box(c)[3]-1 for c in walk]);(P/'metrics.json').write_text(json.dumps(report,indent=2));(G/'changed-runtime-files.json').write_text(json.dumps(files,indent=2));print(json.dumps(report,indent=2))
