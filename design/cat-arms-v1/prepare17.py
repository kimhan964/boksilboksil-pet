from pathlib import Path
import sys,json,ast,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;ROOT=P.parents[1];B=P/'build';BASE=B/'baseline'
sys.path.insert(0,str(ROOT/'design/fox-jump-settle-v1'));from build_settle import components
source=ast.parse((ROOT/'design/fennec-v1/walk5/build_walk7.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in source.body if isinstance(n,ast.FunctionDef) and n.name in ['box','eyes']],type_ignores=[]),'<helpers>','exec'))
def decode(n):
 idx=json.loads((BASE/'main/assets/image-storage.json').read_text());e=idx.get('res://'+n);im=Image.open(BASE/'cat'/e['file'].removeprefix('res://')).convert('RGBA');out=Image.new('RGBA',e['size']);out.paste(im,tuple(e['offset']));return out
def clean(im):
 a=np.array(im.convert('RGBA'));rgb=a[...,:3].astype(int);white=(rgb.min(2)>=235)&(np.ptp(rgb,axis=2)<=25)
 if a[...,3].min()>200:
  for c in components(white):
   if c['box'][0]==0 or c['box'][1]==0 or c['box'][2]==512 or c['box'][3]==512:
    for y,x,e in c['runs']:a[y,x:e]=0
 cc=components(a[...,3]>128);main=max(cc,key=lambda c:c['area']);mask=np.zeros((512,512),np.uint8)
 for y,x,e in main['runs']:mask[y,x:e]=255
 mask=np.array(Image.fromarray(mask).filter(ImageFilter.MaxFilter(5)))>0;a[~mask]=0;a[a[...,3]==0]=0;return Image.fromarray(a)
def extract():
 (B/'keys').mkdir(exist_ok=True);files=[P/'keys_4.png']+sorted((P/'actions').glob('*.png'));raw={};land={};fixes={}
 for f in files:
  sheet=Image.open(f).convert('RGBA');assert sheet.size==(1024,1024)
  for i in range(4):
   im=clean(sheet.crop((i%2*512,i//2*512,i%2*512+512,i//2*512+512)))
   if f.stem=='eat_1':
    a=np.array(im);r,g,b=a[...,:3].astype(float).transpose(2,0,1);bb=box(im);yy,xx=np.indices(r.shape);mask=(yy>bb[1]+(bb[3]-bb[1])*.78)&(r-g>100)&(g-b<50)&(r>180)&(a[...,3]>100);near=(yy>bb[1]+(bb[3]-bb[1])*.65)&(r>170)&(g>115)&(g<185)&(b<130)&(a[...,3]>230);target=np.median(a[...,:3][near],axis=0);weight=np.clip((50-(g-b))/20,0,1)*np.clip((r-g-100)/40,0,1)*mask;corrected=target[None,None,:]*(r[...,None]/max(1,target[0]));a[...,:3]=np.rint(a[...,:3]*(1-weight[...,None])+corrected*weight[...,None]).clip(0,255).astype(np.uint8);im=Image.fromarray(a);fixes[str(i)]={'pixels':int(mask.sum()),'target_rgb':target.tolist()}
   key=f.stem+'-'+str(i);raw[key]=im
   try:land[key]=eyes(im).tolist()
   except AssertionError:land[key]=None
 ref=decode('assets/walk-v14/cat/adult-idle.png');ref.save(B/'original-idle.png');bb=box(ref);refeyes=eyes(ref);src=raw['idlejump_1-0'];srcbb=box(src);scale=(bb[3]-bb[1])/(srcbb[3]-srcbb[1]);pts=np.array(land['idlejump_1-0']);target=np.linalg.norm(pts[1]-pts[0])*scale;mid=refeyes[:,0].mean();root=232
 report={'target_height':bb[3]-bb[1],'eye_distance':target,'eye_mid':mid,'root':[128,232],'eat_fix':fixes,'keys':{}}
 for key,im in raw.items():
  pts=land[key];bb=box(im)
  if pts is None:
   peers=[np.linalg.norm(np.array(v)[1]-np.array(v)[0]) for k,v in land.items() if k.rsplit('-',1)[0]==key.rsplit('-',1)[0] and v is not None];dist=np.median(peers) if peers else np.linalg.norm(np.array(land['idlejump_1-0'])[1]-np.array(land['idlejump_1-0'])[0]);sc=target/dist;cx=(bb[0]+bb[2])*.5+20;source='closed-eye bounding fallback'
  else:pts=np.array(pts);sc=target/np.linalg.norm(pts[1]-pts[0]);cx=pts[:,0].mean();source='eye pair'
  sc=min(sc,220/(bb[3]-bb[1]),(mid-4)/max(1,cx-bb[0]),(251-mid)/max(1,bb[2]-cx));z=im.resize((round(512*sc),round(512*sc)),Image.Resampling.LANCZOS);xy=(round(mid-cx*sc),root-(box(z)[3]-1));out=Image.new('RGBA',(256,256));out.paste(z,xy);out.save(B/'keys'/(key+'.png'));report['keys'][key]={'eyes':land[key],'method':source,'scale':float(sc),'translation':xy,'bounds':box(out)}
 (B/'registration.json').write_text(json.dumps(report,indent=2));out=Image.new('RGB',(1024,280*((len(raw)+3)//4)),'#fff8ee');d=ImageDraw.Draw(out)
 for i,key in enumerate(raw):
  im=Image.open(B/'keys'/(key+'.png'));x=i%4*256;y=i//4*280;out.paste(im,(x,y+20),im);d.text((x+4,y+3),key,fill='black');d.line((x,y+252,x+255,y+252),fill='#98a98b')
 out.save(B/'registered-review.png');print('KEYS17',len(raw),'fallback',sum(v is None for v in land.values()))
if __name__=='__main__':extract()
