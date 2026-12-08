from pathlib import Path
import sys,json,hashlib,shutil,subprocess,ast
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
P=Path(__file__).resolve().parent;ROOT=P.parents[3];B=P/'build';S=P/'resources';D='design/fennec-v1/walk5/build/'
sys.path.insert(0,str(ROOT/'tools'));import bake_wardrobe_v3 as bake
tree=ast.parse((ROOT/'design/fennec-v1/actions/build_actions11.py').read_text(encoding='utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['unmatte','ghost']],type_ignores=[]),'<helpers>','exec'))
meta=json.loads((B/'baseline/main'/D/'manifest.json').read_text());old=json.loads(json.dumps(meta));curve=np.array(meta['stages']['adult']['travel_curve']);raw=Image.open(B/'baseline/main'/D/'adult.png').convert('RGBA');source=[raw.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256)) for i in range(60)]
# Strict monotonic regularization keeps all source phases representable. The
# inverse distance clock gives continuous desktop speed without repainting keys.
curve=.98*curve+.02*np.linspace(0,1,61)
knots=np.array([0,12,38,51,60],float);values=np.array([0,15,30,45,60],float);h=np.diff(knots);delta=np.diff(values)/h;slopes=np.empty(5)
for j in range(4):
 prev=(j-1)%4;w1=2*h[j]+h[prev];w2=h[j]+2*h[prev];slopes[j]=(w1+w2)/(w1/delta[prev]+w2/delta[j])
slopes[4]=slopes[0];times=[]
for i in range(60):
 j=min(3,int(np.searchsorted(knots,i,side='right')-1));u=(i-knots[j])/h[j];times.append((2*u**3-3*u**2+1)*values[j]+(u**3-2*u**2+u)*h[j]*slopes[j]+(-2*u**3+3*u**2)*values[j+1]+(u**3-u**2)*h[j]*slopes[j+1])
times=np.array(times)
assert np.all(np.diff(times)>=0)
folder=B/'rife';folder.mkdir(exist_ok=True);cels=[];records=[]
for i,t in enumerate(times):
 lo=int(t)%60;hi=(lo+1)%60;fraction=float(t-int(t));a,b=source[lo],source[hi]
 if fraction<1e-7:im=a.copy();mode='original exact'
 else:
  work=folder/str(i);work.mkdir(exist_ok=True);out=work/'frame.png';signature=hashlib.sha256(a.tobytes()+b.tobytes()+str(fraction).encode()).hexdigest();stamp=work/'source.sha256'
  if not stamp.exists() or stamp.read_text()!=signature:
   bake.matte(a).save(work/'a.png');bake.matte(b).save(work/'b.png')
   r=subprocess.run([str(bake.RIFE/'rife-ncnn-vulkan.exe'),'-0',str(work/'a.png'),'-1',str(work/'b.png'),'-o',str(out),'-s',str(fraction),'-m',str(bake.RIFE/'rife-v4.6'),'-g','0','-j','1:2:2','-z'],capture_output=True)
   assert r.returncode==0,r.stderr;stamp.write_text(signature)
  im=unmatte(Image.open(out));mode='RIFE original adjacent cels'
  if ghost(im)>20:im=source[int(round(t))%60].copy();mode='ghost rejected: nearest original'
 cels.append(im);records.append({'index':i,'source_time':float(t),'mode':mode,'ghost':ghost(im),'support_segment':0 if t<24 else 1 if t<39 else 2});print('CEL18',i,mode,flush=True)
dest=S/D;dest.mkdir(parents=True,exist_ok=True);atlas=Image.new('RGBA',(2048,2048));review=Image.new('RGB',(2048,2240),'#fff8ee');draw=ImageDraw.Draw(review)
for i,im in enumerate(cels):
 atlas.paste(im,(i%8*256,i//8*256));review.paste(im,(i%8*256,i//8*280+20),im);draw.text((i%8*256+4,i//8*280+3),str(i)+' <- '+str(round(times[i],2)),fill='black')
for age in ['adult','baby']:
 assert (B/'baseline/main'/D/(age+'.png')).read_bytes()==(B/'baseline/main'/D/'adult.png').read_bytes()
 atlas.save(dest/(age+'.png'));spec=meta['stages'][age];roots=old['stages'][age]['root_offsets']+[old['stages'][age]['root_offsets'][0]]
 spec['cycle_seconds']=1.5;spec['stride']=old['stages'][age]['stride']/(2.2/1.5);spec['root_offsets']=[[0,0] for t in times];spec['travel_curve']=[i/60 for i in range(61)];spec['travel_sample_mode']='linear';spec['support_segments']=[r['support_segment'] for r in records]
meta['method']='smooth18: unchanged original key cels; inverse-distance RIFE retiming; 1s runtime cadence; continuous travel; no artificial vertical bob'
(dest/'manifest.json').write_text(json.dumps(meta,indent=2));review.save(B/'review-bank.png');(B/'retiming.json').write_text(json.dumps({'frames':records,'original_key_indices':[0,15,30,45],'exact_key_output_indices':[0,12,38,51]},indent=2))
