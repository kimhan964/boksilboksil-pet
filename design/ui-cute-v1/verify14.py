from pathlib import Path
import json,re,hashlib
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;B=P/'build';ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def funcs(text):
 chunks=re.split(r'(?=^func )',text,flags=re.M)
 return {re.match(r'func (\w+)',x).group(1):x.strip() for x in chunks if x.startswith('func ')}
allowed={'main.gd':{'show_info','advance_gift_notices'},'commerce_access.gd':{'begin'},'animal_pack_manager.gd':{'make_panel'}}
protected={}
for n,permit in allowed.items():
 a=funcs((B/'baseline/scripts'/n).read_text(encoding='utf-8-sig'));b=funcs((P/'resources/scripts'/n).read_text(encoding='utf-8-sig'))
 changed=[k for k in a if a[k]!=b.get(k)];assert set(changed)<=permit,(n,changed);protected[n]={'modified_functions':changed,'identical_functions':len(a)-len(changed)}
audit=json.loads((B/'patch-audit.json').read_text())
assert 'scripts/pet_state.gd' not in audit['changed'] and audit['all_other_resources_unchanged']
pngs=list((P/'resources/assets').rglob('*.png'));assert len(pngs)==44
for f in pngs:
 im=Image.open(f);assert im.mode=='RGBA' and not im.getbbox() is None
 assert im.width==256 if f.stem=='garland-strip-v1' else im.size==(128,128)
names=['menu_0','menu_1','menu_2','menu_3','meal_groups','meal_items','friends','furniture','activity_space','toys','furniture_size','album','notice','help','account','download','wardrobe_existing_hidden_route']
W=520;H=820;sheet=Image.new('RGB',(W*4,H*9),(255,248,238));d=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',18)
for i,n in enumerate(names):
 for j,tag in enumerate(['before','after']):
  im=Image.open(B/tag/(n+'.png')).convert('RGBA');assert im.getbbox(),(tag,n);im.thumbnail((W-20,H-55),Image.Resampling.LANCZOS);x=(i%2*2+j)*W;y=(i//2)*H
  d.text((x+12,y+10),tag+' / '+n,fill='#4a3a33',font=font);sheet.paste(im,(x+(W-im.width)//2,y+45),im)
sheet.save(P/'before_after.png',optimize=True)
(B/'protected-logic.json').write_text(json.dumps(protected,indent=2))
print('UI14 STRUCTURAL PASS',protected,'PNG',len(pngs))
