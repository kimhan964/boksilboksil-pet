from pathlib import Path
import json,math
from PIL import Image,ImageDraw
B=Path(__file__).resolve().parent/'build2'
r=json.loads((B/'render-records.json').read_text(encoding='utf-8'))
for action in ['carry','struggle','dizzy','scenario']:
 count=len(r['adult/'+action]);rows=math.ceil(count/8);out=Image.new('RGB',(8*320,2*rows*284),'#fff8ed');d=ImageDraw.Draw(out)
 for age_index,age in enumerate(['adult','baby']):
  for i,rec in enumerate(r[age+'/'+action]):
   im=Image.open(B/rec['file']).convert('RGBA');x=i%8*320;y=(age_index*rows+i//8)*284;out.paste(im,(x,y+24),im);d.text((x+5,y+5),f'{age} {i} t={rec["t"]:.2f} {rec["bank"]}:{rec["index"]}',fill='black');d.line((x,y+246,x+319,y+246),fill='#789b83')
 out.save(B/('render_'+action+'.png'))
print('ALL 440 GPU FRAMES COMPOSED')
