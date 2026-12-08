"""Candidate-only adult fox settle bake. No installed/game asset writes.
python build_settle.py keyA.png [keyB.png] --out candidate_name
One key: phases0,2,4. Two keys: phases0,1,3,4. Output phases1..4.
Exit0=heuristic score passed; exit2=candidate produced but needs review.
"""
from pathlib import Path
import argparse,hashlib,json,math,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
BASE=Path(__file__).resolve().parent
REPO=BASE.parents[1]
sys.path.insert(0,str(REPO/'tools'))
import bake_wardrobe_v3 as bake

# Run-based8-connected labeling shared with the previous capture/bake audit.
def components(m):
 parent=[];boxes=[];areas=[];sumx=[];sumy=[];runs=[];prev=[]
 def find(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 def union(a,b):
  a=find(a);b=find(b)
  if a!=b:parent[b]=a
 for y,row in enumerate(m):
  d=np.diff(np.r_[False,row,False].astype(np.int8));starts=np.flatnonzero(d==1);ends=np.flatnonzero(d==-1);cur=[];j=0
  for x,e in zip(starts,ends):
   x=int(x);e=int(e);i=len(parent);parent.append(i);boxes.append([x,y,e,y+1]);n=e-x;areas.append(n);sumx.append((x+e-1)*n/2);sumy.append(y*n);cur.append((x,e,i));runs.append((y,x,e,i))
   while j<len(prev) and prev[j][1]<x:j+=1
   k=j
   while k<len(prev) and prev[k][0]<=e:union(i,prev[k][2]);k+=1
  prev=cur
 groups={}
 for i in range(len(parent)):
  p=find(i)
  if p not in groups:groups[p]={'box':boxes[i].copy(),'area':0,'sx':0,'sy':0,'runs':[]}
  g=groups[p];b=boxes[i];g['box']=[min(g['box'][0],b[0]),min(g['box'][1],b[1]),max(g['box'][2],b[2]),max(g['box'][3],b[3])];g['area']+=areas[i];g['sx']+=sumx[i];g['sy']+=sumy[i];g['runs'].append(runs[i][:3])
 for g in groups.values():g['cx']=g['sx']/g['area'];g['cy']=g['sy']/g['area']
 return list(groups.values())


def rgba(path):return Image.open(path).convert('RGBA')
def bbox(im,threshold=128):
 y,x=np.nonzero(np.array(im)[:,:,3]>=threshold)
 if not len(x):raise ValueError('Empty keyed foreground')
 return [int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)]
def bottom(im):return bbox(im)[3]-1

def unwrap(im):
 a=np.array(im.convert('RGB'));r,g,b=a.astype('int16').transpose(2,0,1)
 matte=(r>220)&(b>220)&(g<50)&(r-g>150)&(b-g>150)
 gap=matte.mean(axis=0)>=.995;n=len(gap)
 if gap.all():raise ValueError('Image is all magenta')
 if not gap.any():raise ValueError('No all-magenta column gap; crop to one figure or clean the background')
 runs=[]
 for start in np.flatnonzero(gap&~np.roll(gap,1)):
  length=0
  while length<n and gap[(int(start)+length)%n]:length+=1
  runs.append((length,int(start)))
 length,start=max(runs)
 if length<max(4,n*.01):raise ValueError('Magenta border gap too narrow')
 shift=-((start+length//2)%n)
 return Image.fromarray(np.roll(a,shift,axis=1)),{'roll_x':shift,'gap_start':start,'gap_width':length}

def clean_key(im):
 out=bake.key_generated(im);a=np.array(out);mask=a[:,:,3]>=13;cutoff=max(8,int(mask.sum()*.0002))
 for c in components(mask):
  if c['area']<cutoff:
   for y,x,e in c['runs']:a[y,x:e]=0
 return Image.fromarray(a)

def eyes(im,manual=None):
 if manual is not None:
  p=np.array(manual,dtype=float).reshape(2,2);p=p[np.argsort(p[:,0])]
  if p[1,0]-p[0,0]<1:raise ValueError('Eye positions must be distinct')
  return p
 a=np.array(im);l,t,r,b=bbox(im);w=r-l;h=b-t
 mask=(a[:,:,:3].max(axis=2)<70)&(a[:,:,3]>=230);items=[]
 for c in components(mask):
  x0,y0,x1,y1=c['box'];cw=x1-x0;ch=y1-y0
  if max(3,h*h*.0005)<=c['area']<=h*h*.015 and .4<=cw/max(ch,1)<=1.8 and cw<w*.17 and ch<h*.17 and l+w*.35<c['cx']<r and t+h*.2<c['cy']<t+h*.6:
   items.append(c)
 pairs=[]
 for i,a in enumerate(items):
  for b in items[i+1:]:
   dx=abs(a['cx']-b['cx']);dy=abs(a['cy']-b['cy']);ratio=max(a['area'],b['area'])/min(a['area'],b['area'])
   if .1*w<dx<.4*w and dy<h*.08 and ratio<2.5:
    loss=dy/h*10+abs(((a['cy']+b['cy'])/2-t)/h-.4)*3+abs(dx/w-.23)+abs(math.log(ratio))*.3
    pairs.append((loss,a,b))
 if not pairs:raise ValueError('Eye detection failed; use --eyes-a/--eyes-b x1 y1 x2 y2 measured on the saved unwrapped image')
 _,a,b=min(pairs,key=lambda p:p[0]);return np.array(sorted([[a['cx'],a['cy']],[b['cx'],b['cy']]]))

def register(im,phase,start,idle,manual=None):
 pair=eyes(im,manual);target=eyes(start)*(1-phase)+eyes(idle)*phase
 scale=(target[1,0]-target[0,0])/(pair[1,0]-pair[0,0]);size=(round(im.width*scale),round(im.height*scale))
 if min(size)<1 or max(size)>4096:raise ValueError('Implausible eye-distance scale')
 scaled=im.resize(size,Image.Resampling.LANCZOS);dx=round(target[:,0].mean()-pair[:,0].mean()*scale);dy=bottom(idle)-bottom(scaled)
 sb=bbox(scaled,13)
 if min(sb[0]+dx,sb[1]+dy)<2 or max(sb[2]+dx,sb[3]+dy)>254:raise ValueError('Registered pose clips the256px canvas; model proportions need correction')
 canvas=Image.new('RGBA',(256,256));canvas.paste(scaled,(dx,dy));eye_y_error=float(pair[:,1].mean()*scale+dy-target[:,1].mean())
 if abs(eye_y_error)>12:raise ValueError(f'Eye/bottom proportions inconsistent: eye y error {eye_y_error:.1f}px')
 return canvas,{'input_eyes':pair.tolist(),'target_eyes':target.tolist(),'scale':float(scale),'offset':[dx,dy],'eye_y_error':eye_y_error,'bottom':bottom(canvas)}

def align(im,ground):
 result=Image.new('RGBA',(256,256));result.paste(im,(0,ground-bottom(im)));return result

def score(im):
 a=np.array(im);alpha=a[:,:,3];opaque=alpha>=230;support=alpha>=13;inside=np.array(Image.fromarray(support.astype('uint8')*255).filter(ImageFilter.MinFilter(5)))>0
 trans=int(((alpha>=13)&(alpha<=229)&inside).sum());solid=np.array(Image.fromarray(opaque.astype('uint8')*255).filter(ImageFilter.MinFilter(5)))>0
 l,top,r,low=bbox(im);dark=(a[:,:,:3].max(axis=2)<100)&opaque;interior_dark=dark&solid;interior_dark[top+round((low-1-top)*.72):]=False
 eye_like=[c for c in components(interior_dark) if 3<=c['area']<=220 and .2<(c['box'][2]-c['box'][0])/max(1,c['box'][3]-c['box'][1])<5]
 outlines=[c for c in components(dark) if c['area']>=6]
 return {'interior_translucent':trans,'opaque_pixels':int(opaque.sum()),'eye_like_components':len(eye_like),'outline_components':len(outlines),'ground':low-1,'bbox':[l,top,r,low]}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('inputs',nargs='+',type=Path);p.add_argument('--out',type=Path,default=Path('candidate'));p.add_argument('--eyes-a',nargs=4,type=float);p.add_argument('--eyes-b',nargs=4,type=float);p.add_argument('--crop-a',nargs=4,type=int,metavar=('X','Y','W','H'));p.add_argument('--crop-b',nargs=4,type=int,metavar=('X','Y','W','H'));args=p.parse_args()
 if not 1<=len(args.inputs)<=2:p.error('Provide one or two model output files')
 out=(args.out if args.out.is_absolute() else BASE/args.out).resolve();out.relative_to(BASE)
 if out==BASE or (out.exists() and any(out.iterdir())):p.error('Use a new empty output subfolder inside fox-jump-settle-v1')
 out.mkdir(parents=True,exist_ok=True);start=rgba(BASE/'adult_original14.png');idle=rgba(BASE/'adult_idle.png');phases=[0,2,4] if len(args.inputs)==1 else [0,1,3,4];keys=[start];registration=[]
 for i,path in enumerate(args.inputs):
  im=Image.open(path).convert('RGB')
  if im.size not in [(1024,1024),(1024,512)]:raise ValueError(f'{path}: expected1024x1024 or1024x512, got{im.size}')
  crop=args.crop_a if i==0 else args.crop_b
  if crop is not None:
   x,y,w,h=crop;im=im.crop((x,y,x+w,y+h))
  unwrapped,wrap=unwrap(im);unwrapped.save(out/f'key_{i}_unwrapped.png');keyed=clean_key(unwrapped);keyed.save(out/f'key_{i}_keyed.png')
  key,reg=register(keyed,phases[i+1]/4,start,idle,args.eyes_a if i==0 else args.eyes_b);key.save(out/f'key_{i}_registered.png');keys.append(key);registration.append({'input':str(path.resolve()),'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),**wrap,**reg})
 keys.append(idle);frames=[]
 for i in range(len(keys)-1):
  count=phases[i+1]-phases[i]
  # Existing helper: whole-character optical flow on magenta, then key_flow.
  segment=bake.interpolate(keys[i],keys[i+1],count,out/'flow'/str(i),endpoint=True)[1:]
  frames.extend(align(im,bottom(idle)) for im in segment)
 frames[-1]=idle.copy();assert len(frames)==4 and frames[-1].tobytes()==idle.tobytes()
 baseline=[score(start),score(idle)];scores=[score(im) for im in frames];key_scores=[score(im) for im in keys[1:-1]];reasons=[]
 for label,s in [(f'cel{i}',s) for i,s in enumerate(scores)]+[(f'key{i}',s) for i,s in enumerate(key_scores)]:
  for field,extra in [('interior_translucent',8),('eye_like_components',1),('outline_components',2)]:
   if s[field]>max(b[field] for b in baseline)+extra:reasons.append(f'{label}: {field}={s[field]} exceeds endpoint baseline+{extra}')
  if min(s['bbox'][:2])<2 or max(s['bbox'][2:])>254:reasons.append(label+': clipping/margin')
 atlas=Image.new('RGBA',(1024,256))
 for i,im in enumerate(frames):atlas.paste(im,(i*256,0));im.save(out/f'settle_{i}.png')
 atlas.save(out/'adult-jump-settle-candidate.png')
 panels=[('original14',start)]+[(f'key {chr(65+i)}',im) for i,im in enumerate(keys[1:-1])]+[(f'cel{i}',im) for i,im in enumerate(frames)]+[('idle',idle)]
 sheet=Image.new('RGB',(256*4,284*math.ceil(len(panels)/4)),'white');draw=ImageDraw.Draw(sheet)
 for i,(label,im) in enumerate(panels):
  x=i%4*256;y=i//4*284;sheet.paste(im,(x,y+28),im);draw.text((x+5,y+5),label,fill='black')
 sheet.save(out/'contact_sheet.png');report={'candidate_only':True,'heuristic_pass':not reasons,'requires_visual_review':True,'rejection_reasons':reasons,'rife_binary':str(bake.RIFE/'rife-ncnn-vulkan.exe'),'rife_model':str(bake.RIFE/'rife-v4.6'),'key_phases':phases,'atlas_phases':[1,2,3,4],'recovery_slot_seconds':.12,'final_idle_hold_seconds':.12,'registration':registration,'endpoint_scores':baseline,'key_scores':key_scores,'cel_scores':scores,'final_idle_exact':True,'frozen_calibration':'Reference PNGs already calibrated from original jump cel0; only incoming model keys scaled to reference eye span and anchored to reference bottom. No per-frame area normalization or cross-dissolve.','reference_hashes':{n:hashlib.sha256((BASE/n).read_bytes()).hexdigest() for n in ['adult_original14.png','adult_idle.png']}}
 (out/'candidate.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps({'out':str(out),'heuristic_pass':not reasons,'rejection_reasons':reasons},indent=2));return 0 if not reasons else 2

if __name__=='__main__':sys.exit(main())
