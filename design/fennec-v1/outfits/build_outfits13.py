from pathlib import Path
import ast,json,hashlib,sys,struct,shutil,colorsys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'build';B.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT/'design/fox-jump-settle-v1'));from build_settle import components
tree=ast.parse((P.parent/'walk5/build_walk7.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['box','eyes']],type_ignores=[]),'<helpers>','exec'))
PACK=Path('C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview/DesktopFriends.pck')
BEFORE='a53a8ca90f5bb27b6feee8843cc4595410e62bfb746491c9aeca70e68bd679aa'
def packed(name):
 with PACK.open('rb') as f:
  h=f.read(128);base,di=struct.unpack_from('<QQ',h,24);f.seek(di);count=struct.unpack('<I',f.read(4))[0]
  for _ in range(count):
   n=struct.unpack('<I',f.read(4))[0];key=f.read(n).rstrip(b'\0').decode();off,size,md,flags=struct.unpack('<QQ16sI',f.read(36))
   if key==name:f.seek(base+off);return f.read(size)
 raise KeyError(name)
assert hashlib.sha256(PACK.read_bytes()).hexdigest()==BEFORE
(B/'baseline-installed-idle.png').write_bytes(packed('assets/fennec-v1/adult-idle.png'))
shutil.copy2(ROOT/'assets/fennec-v1/adult-idle.png',B/'installed-idle.png')
idle=Image.open(B/'installed-idle.png').convert('RGBA');ee=eyes(idle);target=float(np.linalg.norm(ee[1]-ee[0]));mid=ee.mean(0);ground=box(idle)[3]-1
COLORS=['88a879','dc9078','79a9c5','a790c2','c96f7b','d8bd88']
# Visible garment boundaries at half source resolution; exclude hands, ribbon and fur.
POLYS={
'cape':[(208,280),(218,280),(248,290),(274,299),(302,281),(318,276),(359,329),(358,337),(344,347),(330,353),(312,354),(292,344),(278,330),(268,341),(254,351),(238,356),(219,356),(204,350),(190,351),(178,345),(173,337)],
'vest':[(231,320),(246,326),(270,333),(285,330),(306,304),(319,314),(322,334),(326,355),(331,382),(328,390),(299,405),(284,403),(268,395),(249,406),(229,401),(210,390),(205,382),(217,362),(226,342)],
'sweater':[(206,290),(225,290),(255,306),(285,296),(307,284),(320,294),(337,317),(352,336),(361,350),(358,361),(337,368),(333,389),(330,400),(316,407),(285,411),(250,411),(218,406),(197,399),(199,370),(177,358),(178,344),(186,324)]}
def prepare(style):
 im=Image.open(P/(style+'_1.png')).convert('RGBA');a=np.array(im);rgb=a[:,:,:3].astype(float)
 white=(rgb.min(2)>235)&(np.ptp(rgb,axis=2)<25)
 for c in components(white):
  if c['box'][0]==0 or c['box'][1]==0 or c['box'][2]==1024 or c['box'][3]==1024:
   for y,x,e in c['runs']:a[y,x:e,3]=0
 body=Image.fromarray(a.copy());pts=eyes(body);scale=target/np.linalg.norm(pts[1]-pts[0]);sole=box(body)[3]-1;xy=(round(mid[0]-pts[:,0].mean()*scale),round(ground-sole*scale))
 poly=Image.new('L',im.size);ImageDraw.Draw(poly).polygon([(x*2,y*2) for x,y in POLYS[style]],fill=255);roi=np.array(poly)>0
 green=(rgb[:,:,1]>rgb[:,:,0]*1.015)&(rgb[:,:,1]>rgb[:,:,2]*1.10)&(rgb[:,:,1]>70)&roi
 seed=Image.fromarray((green*255).astype('uint8')).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
 filled=np.array(seed)>0
 for c in components(~filled):
  if c['box'][0]>0 and c['box'][1]>0 and c['box'][2]<1024 and c['box'][3]<1024:
   for y,x,e in c['runs']:filled[y,x:e]=True
 near=np.array(Image.fromarray((filled*255).astype('uint8')).filter(ImageFilter.MaxFilter(25)))>0
 pink=(rgb[:,:,0]>rgb[:,:,1]*1.15)&(rgb[:,:,2]>rgb[:,:,1]*1.05)&(rgb[:,:,0]>150)
 gold=(rgb[:,:,0]>180)&(rgb[:,:,1]>110)&(rgb[:,:,2]<rgb[:,:,1]*.8)&roi
 mask=(filled|near|gold)&roi&~pink
 # Keep attached trim/outline but remove detached specks.
 cc=components(mask);clean=np.zeros(mask.shape,np.uint8)
 for c in cc:
  if c['area']>300:
   for y,x,e in c['runs']:clean[y,x:e]=255
 a[:,:,3]=np.minimum(a[:,:,3],clean);a[a[:,:,3]==0]=0;cloth=Image.fromarray(a);cloth.save(B/(style+'-extracted.png'))
 z=cloth.resize((round(1024*scale),round(1024*scale)),Image.Resampling.LANCZOS);cel=Image.new('RGBA',(256,256));cel.paste(z,xy)
 if style=='vest':
  # Complete the occluded left chest using the source fabric; retain source buttons/tree.
  old=cel.copy();arr=np.array(old);green=(arr[:,:,1]>arr[:,:,0]*1.015)&(arr[:,:,1]>arr[:,:,2]*1.10)&(arr[:,:,3]>200)
  fabric=tuple(np.median(arr[green,:3],axis=0).astype('uint8'))+(255,)
  contour=[(100,163),(112,160),(125,178),(138,160),(151,163),(151,199),(138,210),(125,205),(112,210),(99,199)]
  panel=Image.new('L',(256,256));pd=ImageDraw.Draw(panel);pd.polygon(contour,fill=255)
  complete=Image.new('RGBA',(256,256),fabric);complete.putalpha(panel)
  shifted=Image.new('RGBA',(256,256));shifted.paste(old,(-8,0))
  sa=np.array(shifted);gmask=(sa[:,:,1]>sa[:,:,0]*1.015)&(sa[:,:,1]>sa[:,:,2]*1.10)&(sa[:,:,3]>200)&(np.array(panel)>0)
  ca=np.array(complete);ca[gmask,:3]=sa[gmask,:3];complete=Image.fromarray(ca)
  # Retain only the original two buttons and tree; discard occlusion/ribbon outlines.
  for decal in [(125,183,134,193),(125,193,134,203),(135,179,148,199)]:
   cut=shifted.crop(decal)
   if decal[0]==135:
    ca=np.array(cut);cr=ca[:,:,:3].astype(float);keep=(cr[:,:,0]>cr[:,:,1]*1.015)&(cr[:,:,0]>190)&(cr[:,:,1]>170);ca[~keep,3]=0;cut=Image.fromarray(ca)
   complete.alpha_composite(cut,(decal[0],decal[1]))
  complete.putalpha(panel)
  d=ImageDraw.Draw(complete);d.line(contour+[contour[0]],fill=(73,47,28,255),width=2)
  inner=[(102,164),(112,162),(125,181),(138,162),(149,164),(149,198),(138,207),(125,202),(112,207),(101,198)]
  d.line(inner+[inner[0]],fill=(255,239,189,255),width=1)
  # Source central seam and two buttons remain in front, connecting the two panels.
  d.line([(125,181),(125,202)],fill=(73,47,28,255),width=1)
  cel=complete
 cel.save(B/(style+'-registered.png'))
 reg=Image.new('RGBA',(256,256));reg.paste(body.resize(z.size,Image.Resampling.LANCZOS),xy);reg.save(B/(style+'-registered-body.png'))
 ra=np.array(reg).astype(float);rr,gg,bb=ra[:,:,0],ra[:,:,1],ra[:,:,2];pm=(rr>gg*1.2)&(bb>gg*1.05)&(rr>130)&(ra[:,:,3]>128);counts=pm[:,100:151].sum(1);groups=[];start=None
 for y in range(int(reg.getbbox()[1]+(reg.getbbox()[3]-reg.getbbox()[1])*.52),240):
  if counts[y]>=3:
   if start is None:start=y
  elif start is not None:
   if y-start>=3:groups.append(start)
   start=None
 neck_y=float(groups[-1] if groups else 164)
 return cel,dict(source_neck_y=neck_y,source_eyes=pts.tolist(),scale=float(scale),translation=xy,source_sole=sole,eye_distance=float(target),eye_mid_x=float(mid[0]),ground=ground)
def recolor(im,color):
 a=np.array(im);rgb=a[:,:,:3].astype(float);mask=(rgb[:,:,1]>rgb[:,:,0]*1.015)&(rgb[:,:,1]>rgb[:,:,2]*1.10)&(a[:,:,3]>20)
 # Same HSV hue/saturation/value ratio approach and six target colors as raccoon builder.
 pix=rgb[mask]/255;target_rgb=tuple(int(color[i:i+2],16)/255 for i in (0,2,4));th,ts,tv=colorsys.rgb_to_hsv(*target_rgb)
 base=np.median(pix,axis=0);bh,bs,bv=colorsys.rgb_to_hsv(*base)
 for j,p in enumerate(pix):
  h,s,v=colorsys.rgb_to_hsv(*p);pix[j]=colorsys.hsv_to_rgb(th,min(.9,s*ts/max(bs,.05)),min(1,v*tv/max(bv,.05)))
 a[mask,:3]=np.clip(pix*255,0,255).astype('uint8');return Image.fromarray(a)
def save(im,n):
 p=ROOT/n;b=B/'before'/n
 if p.exists() and not b.exists():b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,b)
 p.parent.mkdir(parents=True,exist_ok=True);im.save(p)
manifest={};report={'before_sha256':BEFORE,'idle_sha256':hashlib.sha256((B/'installed-idle.png').read_bytes()).hexdigest(),'registration':{},'files':[]}
review=Image.new('RGB',(6*512,3*540),'#fff8ed');draw=ImageDraw.Draw(review)
for row,style in enumerate(POLYS):
 cel,registration=prepare(style);report['registration'][style]=registration
 for age in ['adult','baby']:
  manifest[age+'-'+style]={'target_box':list(idle.getbbox()),'reference_height':197,'root':[128,232],'eye_distance':target,'neck_y':registration['source_neck_y'],'method':'installed fennec idle eye-scale / x-midpoint / sole; shared baby'}
  for col,color in enumerate(COLORS):
   im=recolor(cel,color);n=f'assets/outfits-varco-v1/fox/{age}-{style}-{col}.png';save(im,n);report['files'].append(n)
   if age=='adult':
    comp=Image.alpha_composite(idle,im).resize((512,512),Image.Resampling.NEAREST);review.paste(comp,(col*512,row*540+28),comp);draw.text((col*512+5,row*540+5),style+' '+str(col),fill='black')
mp=ROOT/'assets/outfits-varco-v1/fox/manifest.json';bk=B/'before/assets/outfits-varco-v1/fox/manifest.json';bk.parent.mkdir(parents=True,exist_ok=True)
if mp.exists() and not bk.exists():shutil.copy2(mp,bk)
mp.write_text(json.dumps(manifest,indent=2));report['files'].append('assets/outfits-varco-v1/fox/manifest.json')
review.save(B/'review_outfits.png');review.resize((1536,810)).save(B/'review_small.png');(B/'build-report.json').write_text(json.dumps(report,indent=2));print('OUTFITS13 BUILD PASS',len(report['files']))
