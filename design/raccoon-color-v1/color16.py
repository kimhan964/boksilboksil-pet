from pathlib import Path
import numpy as np,json,sys
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;B=P/'build';BASE=B/'baseline'
def lab(rgb):
 x=rgb/255.;x=np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
 l=x@np.array([[.4122214708,.2119034982,.0883024619],[.5363325363,.6806995451,.2817188376],[.0514459929,.1073969566,.6299787005]])
 return np.cbrt(l)@np.array([[.2104542553,1.9779984951,.0259040371],[.793617785,-2.428592205,.7827717662],[-.0040720468,.4505937099,-.808675766]])
def rgb(q):
 l=q@np.array([[1,1,1],[.3963377774,-.1055613458,-.0894841775],[.2158037573,-.0638541728,-1.291485548]])
 x=l**3@np.array([[4.0767416621,-1.2684380046,-.0041960863],[-3.3077115913,2.6097574011,-.7034186147],[.2309699292,-.3413193965,1.707614701]])
 x=np.maximum(0,x);return np.clip(np.where(x<=.0031308,12.92*x,1.055*x**(1/2.4)-.055)*255,0,255)
def smooth(x,a,b):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def sample():
 chunks=[]
 for s in ['otter','cat']:
  im=np.array(Image.open(BASE/s/'assets/walk-v14'/s/'adult-idle.webp').convert('RGBA'));r,g,b=im[...,:3].astype(float).transpose(2,0,1);m=(g>r+3)&(g>b+10)&(im[...,3]>250)&(g>55)&(g<200);chunks.append(im[...,:3][m])
 q=lab(np.concatenate(chunks));levels=np.quantile(q[:,0],[.1,.5,.9]);colors=np.array([np.median(q[np.abs(q[:,0]-l)<.035],axis=0) for l in levels]);return colors
SAGE=sample();TARGET=lab(np.array([203.,176.,143.]));CREAM=lab(np.array([255.,246.,232.]))
def correct(im):
 a=np.array(im.convert('RGBA'));c=a[...,:3].astype(np.float64);q=lab(c);r,g,b=c.transpose(2,0,1);L=q[...,0];alpha=a[...,3];out=q.copy()
 # Smooth color-membership weights; no HSV conversion or 8-bit intermediate.
 warm=smooth(r-b,8,22)*smooth(g-b,1,9)*(1-smooth(r-g,38,65));midt=warm*smooth(L,.43,.55)*(1-smooth(L,.78,.88))*(alpha>250)
 sel=midt>.65;center=np.median(q[sel],axis=0) if sel.sum()>30 else TARGET
 fur=warm*smooth(L,.34,.46)*(1-smooth(L,.82,.92));target=q.copy();target[...,0]=q[...,0]+np.clip(TARGET[0]-center[0],-.035,.045);target[...,1]=TARGET[1]+(q[...,1]-center[1])*.25;target[...,2]=TARGET[2]+(q[...,2]-center[2])*.35
 out+=fur[...,None]*(target-q)
 # Cocoa shadows, including muted red stains below the eyes. Bright cream-area blush stays intact.
 red=smooth(r-g,15,30)*smooth(r-b,20,40)*(1-smooth(L,.65,.74));shadow=smooth(L,.32,.43)*(1-smooth(L,.55,.65))*np.maximum(warm,red)
 dark=out.copy();dark[...,1]=.023;dark[...,2]=.032;out=out*(1-shadow[...,None])+dark*shadow[...,None]
 cream=(1-smooth(np.maximum(r,g)-b,35,65))*smooth(L,.86,.95)*(1-smooth(r-g,13,28))*(1-smooth(L,.985,.999));cr=out.copy();cr[...,1:]=CREAM[1:];out=out*(1-cream[...,None])+cr*cream[...,None]
 blue=smooth(b-r,2,12)*smooth(b-g,-8,5)*smooth(L,.32,.45);sc=np.empty_like(q)
 # Use sampled otter/cat scarf light/shadow anchors, retaining blue scarf shading order.
 t=np.clip((L-.38)/(.86-.38),0,1)
 for k in range(3):sc[...,k]=np.interp(t,[0,.5,1],SAGE[:,k])
 out=out*(1-blue[...,None])+sc*blue[...,None]
 new=np.rint(rgb(out)).astype(np.uint8);protected=(np.max(c,axis=2)<75)|(np.min(c,axis=2)>250)|(alpha==0)|((r-g>28)&(g-b>14)&(L<.7));new[protected]=a[...,:3][protected]
 a[...,:3]=new
 return Image.fromarray(a),{'fur_source_lab':center.tolist(),'fur_target_lab':TARGET.tolist(),'protected_pixels':int(protected.sum()),'changed_pixels':int(np.any(new!=c,axis=2).sum())}
def canvas(tag,name):
 path=BASE/tag/name;im=Image.open(path).convert('RGBA');index=json.loads((BASE/'main/assets/image-storage.json').read_text());e=next((v for v in index.values() if v.get('file')=='res://'+name),None)
 if e:
  full=Image.new('RGBA',e['size']);full.paste(im,tuple(e['offset']));return full
 return im
if __name__=='__main__':
 mode=sys.argv[1] if len(sys.argv)>1 else 'preview';report={};(B/'palette.json').write_text(json.dumps({'sage_rgb':rgb(SAGE).tolist(),'sage_oklab':SAGE.tolist(),'fur_target_rgb':[203,176,143],'source':'installed otter/cat walk-v14 adult idle green pixels'},indent=2))
 if mode=='preview':
  specs=[('idle','assets/walk-v14/raccoon/adult-idle.webp',0,0),('walk 1','assets/walk-v14/raccoon/adult.webp',0,0),('walk 2','assets/walk-v14/raccoon/adult.webp',3,2),('eat','assets/species-v3/raccoon/adult-eat.webp',7,0),('home tea','assets/home-v2/raccoon/adult.webp',2,1),('emotion','assets/emotions-v1/raccoon/adult.webp',0,0)]
  sheet=Image.new('RGBA',(1536,850),'#fff8ee');d=ImageDraw.Draw(sheet)
  for i,(label,n,x,y) in enumerate(specs):
   im=canvas('raccoon',n);orig=im.crop((x*256,y*256,(x+1)*256,(y+1)*256));after,_=correct(im);after=after.crop((x*256,y*256,(x+1)*256,(y+1)*256));
   if label=='home tea':
    rect=json.loads((BASE/'raccoon/assets/home-v2/raccoon/manifest.json').read_text())['stages']['adult']['sequences']['tea'][2]['rect'];box=(rect[0],rect[1],rect[0]+rect[2],rect[1]+rect[3]);orig=im.crop(box);after=correct(im)[0].crop(box)
   sheet.alpha_composite(orig,(i*256,25));sheet.alpha_composite(after,(i*256,300));d.text((i*256+8,5),label+' BEFORE',fill='black');d.text((i*256+8,280),'AFTER',fill='black')
  for i,s in enumerate(['otter','cat','lamb']):sheet.alpha_composite(canvas(s,'assets/walk-v14/'+s+'/adult-idle.webp'),(i*400+130,580));d.text((i*400+130,560),s+' reference',fill='black')
  sheet.save(P/'preview.png')
 else:
  for tag in ['main','raccoon']:
   for f in (BASE/tag).rglob('*'):
    n=f.relative_to(BASE/tag).as_posix()
    if f.suffix not in ['.png','.webp'] or '/raccoon/' not in n or '/outfits-' in n:continue
    im=Image.open(f);new,stats=correct(im);dest=P/'resources'/tag/n;dest.parent.mkdir(parents=True,exist_ok=True)
    if f.suffix=='.webp':new.save(dest,lossless=True,quality=100,method=4,exact=True)
    else:new.save(dest,optimize=True)
    assert np.array_equal(np.array(im.convert('RGBA'))[...,3],np.array(new)[...,3]);report[tag+'/'+n]=stats
    print(len(report),n,flush=True)
  (B/'color-report.json').write_text(json.dumps(report,indent=2))
