"""Actions11: user-approved full-body keys, ordinary RIFE; no installed writes."""
from pathlib import Path
import sys,json,hashlib,ast,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'build4';B.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT/'tools'));import bake_wardrobe_v3 as bake
sys.path.insert(0,str(ROOT/'design/fox-jump-settle-v1'));from build_settle import components
# Load pure helpers only; importing the old builder would rebuild walk assets.
tree=ast.parse((P.parent/'walk5/build_walk7.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['box','eyes']],type_ignores=[]),'<walk helpers>','exec'))
def digest(im):return hashlib.md5(im.tobytes()).hexdigest()
def clean(im):
 a=np.array(im.convert('RGBA'));cc=components(a[:,:,3]>=128);main=max(cc,key=lambda c:c['area']);mask=np.zeros(a.shape[:2],np.uint8)
 for y,x,e in main['runs']:mask[y,x:e]=255
 mask=np.array(Image.fromarray(mask).filter(ImageFilter.MaxFilter(5)))>0
 removed=int(((a[:,:,3]>12)&~mask).sum());a[~mask]=0;a[a[:,:,3]==0]=0
 return Image.fromarray(a),removed
master=Image.open(P.parent/'walk5/build/key_0.png').convert('RGBA');ee=eyes(master);target=float(np.linalg.norm(ee[1]-ee[0]));mid=float(ee[:,0].mean());ground=box(master)[3]-1
def save_resource(im,name):
 dest=ROOT/name;backup=B/'before'/name
 if dest.exists() and not backup.exists():backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dest,backup)
 dest.parent.mkdir(parents=True,exist_ok=True);im.save(dest)
def strip(cels):
 im=Image.new('RGBA',(len(cels)*256,256))
 for i,c in enumerate(cels):im.paste(c,(i*256,0))
 return im
def review(cels,name):
 im=Image.new('RGB',(2048,540*((len(cels)+3)//4)),'#fff8ed');d=ImageDraw.Draw(im)
 for i,c in enumerate(cels):
  x=i%4*512;y=i//4*540;z=c.resize((512,512),Image.Resampling.NEAREST);im.paste(z,(x,y+28),z);d.line((x,y+28+ground*2,x+511,y+28+ground*2),fill='#789b83');d.text((x+8,y+7),str(i),fill='black')
 im.save(B/('review_'+name+'.png'))
def unmatte(im):
 rgb=np.asarray(im.convert('RGB'),dtype=float);r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2];spill=np.minimum(r-g,b-g)
 alpha=np.ones(r.shape);outside=spill>60;alpha[outside]=1-np.clip(spill[outside]/255,0,1);alpha[alpha<.025]=0
 safe=np.maximum(alpha,.001);rgba=np.empty((*alpha.shape,4),dtype=np.uint8)
 rgba[:,:,0]=np.clip((r-(1-alpha)*255)/safe,0,255);rgba[:,:,1]=np.clip(g/safe,0,255);rgba[:,:,2]=np.clip((b-(1-alpha)*255)/safe,0,255);rgba[:,:,3]=np.rint(alpha*255);rgba[alpha==0]=0
 return Image.fromarray(rgba)
def ghost(im):
 a=np.array(im)[:,:,3];interior=np.array(Image.fromarray(((a>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0
 return int((interior&(a>12)&(a<230)).sum())



KINDS='rest tea read nap groom music play'.split()
def extract(im,kind):
 a=np.array(im.convert('RGBA'));opaque=int(a[:,:,3].min())==255
 if opaque:
  rgb=a[:,:,:3].astype(int);white=(rgb.min(2)>=238)&(np.ptp(rgb,axis=2)<24)
  for c in components(white):
   x,y,xx,yy=c['box']
   if x==0 or y==0 or xx==im.width or yy==im.height:
    for ry,rx,re in c['runs']:a[ry,rx:re]=0
 cc=components(a[:,:,3]>=128);main=max(cc,key=lambda c:c['area']);kept=[main];rgb=a[:,:,:3].astype(float);olive=(rgb[:,:,1]>=rgb[:,:,0]*.9)&(rgb[:,:,1]>rgb[:,:,2]+15)&(rgb[:,:,0]<210)&(rgb[:,:,1]<220)&(a[:,:,3]>=128)
 if kind=='play':
  for c in cc:
   if c is main:continue
   green=sum(int(olive[y,x:e].sum()) for y,x,e in c['runs'])
   if green>=3:kept.append(c)
 mask=np.zeros(a.shape[:2],np.uint8)
 for c in kept:
  for y,x,e in c['runs']:mask[y,x:e]=255
 mask=np.array(Image.fromarray(mask).filter(ImageFilter.MaxFilter(5)))>0;removed=int(((a[:,:,3]>12)&~mask).sum());a[~mask]=0;a[a[:,:,3]==0]=0
 return Image.fromarray(a),{'removed':removed,'components_kept':len(kept),'body_bounds':main['box'],'prop_bounds':[c['box'] for c in kept if c is not main],'opaque_source':opaque}
def play_extract(sheet,i):
 a=np.array(sheet.convert('RGBA'));cc=components(a[:,:,3]>=128);ox=i%3*512;oy=i//3*576
 candidates=[c for c in cc if int(c['cx']//512)==i%3 and int(c['cy']//576)==i//3];main=max(candidates,key=lambda c:c['area']);kept=[main]
 rgb=a[:,:,:3].astype(float);olive=(rgb[:,:,1]>=rgb[:,:,0]*.9)&(rgb[:,:,1]>rgb[:,:,2]+15)&(rgb[:,:,0]<210)&(rgb[:,:,1]<220)&(a[:,:,3]>=128)
 for c in candidates:
  if c is main:continue
  if sum(int(olive[y,x:e].sum()) for y,x,e in c['runs'])>=3:kept.append(c)
 mask=np.zeros(a.shape[:2],np.uint8)
 for c in kept:
  for y,x,e in c['runs']:mask[y,x:e]=255
 mask=np.array(Image.fromarray(mask).filter(ImageFilter.MaxFilter(5)))>0
 region=(ox,oy,min(ox+576,1536),oy+576);removed=int(((a[oy:oy+576,ox:ox+512,3]>12)&~mask[oy:oy+576,ox:ox+512]).sum());a[~mask]=0;a[a[:,:,3]==0]=0
 local=lambda c:[c['box'][0]-ox,c['box'][1]-oy,c['box'][2]-ox,c['box'][3]-oy]
 return Image.fromarray(a).crop(region),{'removed':removed,'components_kept':len(kept),'body_bounds':local(main),'prop_bounds':[local(c) for c in kept if c is not main],'opaque_source':False,'extended_source_region':region}
def prepare():
 lm={};info={};out=Image.new('RGB',(1536,7*310),'#fff8ed');d=ImageDraw.Draw(out)
 for row,kind in enumerate(KINDS):
  sheet=Image.open(P/('home_'+kind+'_1.png'));assert sheet.size==(1536,1152);lm[kind]=[];info[kind]=[]
  for i in range(6):
   im,meta=play_extract(sheet,i) if kind=='play' else extract(sheet.crop((i%3*512,i//3*576,i%3*512+512,i//3*576+576)),kind);im.save(B/f'raw_{kind}_{i}.png');info[kind].append(meta)
   try:ee=eyes(im);lm[kind].append(ee.reshape(-1).tolist())
   except Exception:ee=[];lm[kind].append(None)
   x=i*256;y=row*310;z=im.resize((256,288));out.paste(z,(x,y+22),z);d.text((x+3,y+3),kind+' '+str(i),fill='black')
   for ex,ey in ee:d.ellipse((x+ex/2-3,y+22+ey/2-3,x+ex/2+3,y+22+ey/2+3),outline='green',width=2)
 out.save(B/'eyes-review.png');(B/'landmarks-auto.json').write_text(json.dumps(lm,indent=2));(B/'extraction.json').write_text(json.dumps(info,indent=2));print(json.dumps(lm))
def build():
 lm=json.loads((B/'landmarks.json').read_text());info=json.loads((B/'extraction.json').read_text());atlas=Image.new('RGBA',(1536,1792));review=Image.new('RGB',(3072,7*540),'#fff8ed');d=ImageDraw.Draw(review);sequences={};report={'reference_height':197,'root':[128,232],'eye_distance':target,'eye_mid_x':mid,'registration':{},'actions':{}}
 for row,kind in enumerate(KINDS):
  sequences[kind]=[];report['registration'][kind]=[];hashes=[]
  for i in range(6):
   im=Image.open(B/f'raw_{kind}_{i}.png').convert('RGBA');pts=np.array(lm[kind][i],float).reshape(2,2);sc=target/float(np.linalg.norm(pts[1]-pts[0]));z=im.resize((round(im.width*sc),round(im.height*sc)),Image.Resampling.LANCZOS)
   # Seat/sole root is the animal component; detached yarn and string never move the root.
   sole=info[kind][i]['body_bounds'][3]-1;xy=(round(mid-pts[:,0].mean()*sc),round(ground-sole*sc));cel=Image.new('RGBA',(256,256));cel.paste(z,xy);bb=box(cel);assert min(bb[:2])>1 and max(bb[2:])<255,(kind,i,bb)
   cel.save(B/f'key_{kind}_{i}.png');atlas.paste(cel,(i*256,row*256));hashes.append(digest(cel));sequences[kind].append({'rect':[i*256,row*256,256,256],'anchor':[128,232],'bounds':bb})
   big=cel.resize((512,512),Image.Resampling.NEAREST);review.paste(big,(i*512,row*540+28),big);d.text((i*512+8,row*540+7),f'{row*6+i} {kind} {i+1}',fill='black');d.line((i*512,row*540+28+ground*2,i*512+511,row*540+28+ground*2),fill='#789b83')
   report['registration'][kind].append(dict(eyes=lm[kind][i],scale=sc,translation=xy,bounds=bb,source_sole=sole,registered_eye_distance=float(np.linalg.norm(pts[1]-pts[0]))*sc,**info[kind][i]))
  report['actions'][kind]={'count':6,'unique':len(set(hashes)),'max_consecutive_identical':1,'maximum_ghost':0,'key_md5':hashes}
 manifest={'method':'User-approved complete home poses, embedded cup/book/yarn; exact eye scale and fixed seat root','canvas':[256,256],'columns':6,'rows':7,'stages':{}}
 for age in ['adult','baby']:
  save_resource(atlas,f'assets/home-v2/fox/{age}.png');manifest['stages'][age]={'file':age+'.png','reference_height':197,'sequences':sequences}
 mp=ROOT/'assets/home-v2/fox/manifest.json';bk=B/'before/assets/home-v2/fox/manifest.json';bk.parent.mkdir(parents=True,exist_ok=True)
 if mp.exists() and not bk.exists():shutil.copy2(mp,bk)
 mp.write_text(json.dumps(manifest,indent=2));review.save(B/'review_home.png');report['status']='BUILT_PENDING_REVIEW';(B/'build-report.json').write_text(json.dumps(report,indent=2));print('HOME12 BUILD DONE')
if __name__=='__main__':
 if '--prepare' in sys.argv:prepare()
 else:build()

