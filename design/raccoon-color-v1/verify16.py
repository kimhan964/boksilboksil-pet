from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image,ImageDraw,ImageFont
from color16 import lab,smooth
from inspect16 import P,B
report=[]
for tag in ['main','raccoon']:
 for f in (P/'resources'/tag).rglob('*'):
  if f.suffix not in ['.webp','.png']:continue
  n=f.relative_to(P/'resources'/tag);old=np.array(Image.open(B/'baseline'/tag/n).convert('RGBA'));new=np.array(Image.open(f).convert('RGBA'));assert old.shape==new.shape and np.array_equal(old[...,3],new[...,3]),str(n)
  c=old[...,:3].astype(float);r,g,b=c.transpose(2,0,1);L=lab(c)[...,0];mask=(np.max(c,axis=2)<75)|(np.min(c,axis=2)>250)|(old[...,3]==0)|((r-g>28)&(g-b>14)&(L<.7));assert np.array_equal(old[...,:3][mask],new[...,:3][mask]),str(n)
  mid=(old[...,3]>250)&(L>.55)&(L<.76)&(r-b>18)&(g-b>6)&(r-g<38)
  report.append({'file':tag+'/'+n.as_posix(),'shape':list(old.shape),'alpha_identical':True,'protected_rgb_identical':True,'fur_before_rgb':np.mean(c[mid],axis=0).tolist(),'fur_after_rgb':np.mean(new[...,:3][mid],axis=0).tolist()})
assert len(report)==68
(B/'pixel-validation.json').write_text(json.dumps({'status':'PASS','images':report,'count':len(report)},indent=2));print('PIXEL16 PASS images=',len(report))
actions=['idle','walk','eat','sleep','home_tea','home_shelf','home_play_rug','struggle','emotion'];sheet=Image.new('RGBA',(240*9,250*4),'#fff8ee');d=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',14)
for row,(age,tag) in enumerate([('adult','before'),('adult','after'),('baby','before'),('baby','after')]):
 records=json.loads((B/('render-'+tag)/'records.json').read_text())
 for col,action in enumerate(actions):
  name=age+'_'+action+'.png';record=next(x for x in records if x['file']==name)
  expected={'sleep':'sleep','struggle':'carry','emotion':'expression'}.get(action,'home_use' if action.startswith('home_') else action)
  assert record['actual']==expected,(record,expected)
  im=Image.open(B/('render-'+tag)/name).convert('RGBA');sheet.alpha_composite(im,(col*240,row*250+25));d.text((col*240+5,row*250+5),age+' '+tag+' / '+action,font=font,fill='#4a3a33')
sheet.save(P/'render16.png');print('COMPARISON16 PASS 36 frames')
