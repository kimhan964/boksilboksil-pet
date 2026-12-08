import ast,json,sys,hashlib,importlib.util
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('bake_v3_review',ROOT/'tools/bake_wardrobe_v3.py');bake=importlib.util.module_from_spec(spec);spec.loader.exec_module(bake)
tree=ast.parse((ROOT/'tools/bake_puppy_short_walk_v2.py').read_text(encoding='utf8'));ns={'np':np};exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='eye_pair'],type_ignores=[]),'eye_pair','exec'),ns);eye_pair=ns['eye_pair']
def cel(atlas,i):return atlas.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256))
def white(im):
 bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);return bg.convert('RGB')
def lab(rgb):
 v=np.asarray(rgb,dtype=float)/255;v=np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4);xyz=v@np.array([[.4124564,.3575761,.1804375],[.2126729,.7151522,.0721750],[.0193339,.1191920,.9503041]]).T/np.array([.95047,1,1.08883]);q=np.where(xyz>(6/29)**3,np.cbrt(xyz),xyz/(3*(6/29)**2)+4/29);return np.stack([116*q[...,1]-16,500*(q[...,0]-q[...,1]),200*(q[...,1]-q[...,2])],axis=-1)
def palette(im):
 a=np.array(im).astype(float);r,g,b=a[:,:,:3].transpose(2,0,1);opaque=a[:,:,3]>=242;yy,xx=np.mgrid[:256,:256]
 face=opaque&(xx>=118)&(xx<220)&(yy>=95)&(yy<165)&(r>205)&(g>180)&(b>135)&(r-g<70)&(g-b<85)
 collar=opaque&(xx>=70)&(xx<220)&(yy>=145)&(yy<200)&(r>150)&(g<90)&(b<90)
 return {k:{'pixels':int(m.sum()),'mean_rgb':a[:,:,:3][m].mean(axis=0).tolist(),'mean_lab':lab(a[:,:,:3][m]).mean(axis=0).tolist()} for k,m in [('face',face),('collar',collar)]}
def head(im):
 a=np.array(im);m=a[:,:,3]>=128;ys=np.where(m,np.arange(256)[:,None],999).min(axis=0);spans=[];widths=[]
 for y in range(85,131):
  x=np.flatnonzero(m[y]);
  if len(x):widths.append(int(x[-1]-x[0]+1))
 for x in range(100,191):
  y=int(ys[x]);
  if y>=100 or abs(int(ys[x+1])-int(ys[x-1]))>2:continue
  n=0
  while y+n<120 and a[y+n,x,3]>=128 and a[y+n,x,0]<130 and a[y+n,x,1]<100 and a[y+n,x,2]<90:n+=1
  if n:spans.append(n)
 return {'head_width_median':float(np.median(widths)),'outline_vertical_median':float(np.median(spans)) if spans else None,'outline_p90':float(np.percentile(spans,90)) if spans else None,'outline_samples':len(spans)}
def paw(im):
 a=np.array(im)[:,:,3];roi=np.zeros((256,256),bool);roi[200:240,32:220]=True;soft=(a>255*.05)&(a<255*.9);sil=(a>255*.05).astype('uint8')*255;core=np.array(Image.fromarray(sil).filter(ImageFilter.MinFilter(5)))>0;ghost=soft&core&roi
 return {'soft_pixels':int((soft&roi).sum()),'interior_soft_pixels':int(ghost.sum()),'interior_alpha_deficit':float(((1-a/255)*ghost).sum()),'opaque_pixels':int(((a>=255*.9)&roi).sum())}
def unwrap(im):
 arr=np.array(im.convert('RGB'));rgb=arr.astype(float);spill=np.minimum(rgb[:,:,0]-rgb[:,:,1],rgb[:,:,2]-rgb[:,:,1]);mag=spill>=175.2;columns=np.all(mag,axis=0);w=arr.shape[1];best=(0,0)
 for start in range(w):
  if not columns[start] or columns[(start-1)%w]:continue
  n=0
  while n<w and columns[(start+n)%w]:n+=1
  if n>best[1]:best=(start,n)
 if best[1]<8:raise RuntimeError('No safe magenta gap')
 seam=(best[0]+best[1]//2)%w;return Image.fromarray(np.roll(arr,-seam,axis=1)),{'gap_start':best[0],'gap_width':best[1],'roll_x':-seam,'threshold':'entire column has key_generated alpha<.04 (magenta spill>=175.2)' }
def main():
 dest=OUT/'candidates';dest.mkdir(exist_ok=True);atlas=Image.open(ROOT/'assets/walk-v14/puppy/adult-short-v2.png').convert('RGBA');refs=[cel(atlas,i) for i in [30,48]];target=np.mean([eye_pair(im) for im in refs],axis=0);reference={k:{f:np.mean([palette(im)[k][f] for im in refs],axis=0).tolist() for f in ['mean_rgb','mean_lab']} for k in ['face','collar']};rows=[];comparison=[]
 for i in range(3):
  source=OUT/'varco'/f'f039_cand{i}.png';unwrapped,wrap=unwrap(Image.open(source));unwrapped.save(dest/f'cand{i}_unwrapped.png');key=bake.key_generated(unwrapped);key.save(dest/f'cand{i}_keyed.png');eye=eye_pair(key);scale=float(target[1]/eye[1]);resized=key.resize((round(key.width*scale),round(key.height*scale)),Image.Resampling.LANCZOS);box=key.getbbox();xy=(round(target[0]-eye[0]*scale),round(233-box[3]*scale));registered=Image.new('RGBA',(256,256));registered.alpha_composite(resized,xy);registered.save(dest/f'cand{i}_registered.png');white(registered).resize((1024,1024),Image.Resampling.NEAREST).save(dest/f'cand{i}_registered_x4_white.png');pal=palette(registered)
  for name in pal:
   pal[name]['delta_rgb']=float(np.linalg.norm(np.array(pal[name]['mean_rgb'])-reference[name]['mean_rgb']));pal[name]['delta_e76']=float(np.linalg.norm(np.array(pal[name]['mean_lab'])-reference[name]['mean_lab']))
  row={'candidate':i,'wrap':wrap,'raw_eye':eye,'scale':scale,'translation':xy,'registered_eye':eye_pair(registered),'bbox':registered.getbbox(),'head':head(registered),'palette':pal,'paw':paw(registered)};rows.append(row);comparison.append((f'candidate {i}',registered))
 comparison=[('original f030',refs[0]),('original f039',cel(atlas,39)),('original f048',refs[1])]+comparison
 font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',30);sheet=Image.new('RGB',(1536,1120),'white');draw=ImageDraw.Draw(sheet)
 for i,(label,im) in enumerate(comparison):x=i%3*512;y=i//3*560;draw.text((x+10,y+8),label,fill='black',font=font);sheet.paste(white(im).resize((512,512),Image.Resampling.NEAREST),(x,y+48))
 sheet.save(dest/'registered_comparison.png');report={'target_eye':target.tolist(),'references':{str(i):{'eye':eye_pair(cel(atlas,i)),'head':head(cel(atlas,i)),'palette':palette(cel(atlas,i)),'paw':paw(cel(atlas,i))} for i in [30,39,48]},'candidates':rows};(dest/'metrics.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report))
if __name__=='__main__':main()
