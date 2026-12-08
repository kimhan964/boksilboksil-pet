from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
P=Path(__file__).resolve().parent;R=P/'request-renders'
ids=['rabbit','puppy','hamster','cat','owl','bear','raccoon','hedgehog']
font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',18)
phrase_font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',14)
rows=json.loads((R/'evidence.json').read_text());by={r['file']:r for r in rows};frames=[]
labels={'pet':'Pet me','more':'A little more','hug':'Hold me','five':'High five','watch':'Look at me','peace':'Make up'}
for scene,label in labels.items():
 for n in range(72):
  im=Image.new('RGB',(1024,850),'#faf8f3');d=ImageDraw.Draw(im);d.text((16,10),label+' | 60 Hz input / 12 fps capture',font=font,fill='#304b40')
  for j,s in enumerate(ids):
   name=f'{s}-{scene}-{n:03}.png';row=by[name]
   top=0 if row['carried'] else 20
   crop=Image.open(R/name).convert('RGB').crop((64,top,192,top+180)).resize((256,360),Image.Resampling.LANCZOS)
   x=j%4*256;y=j//4*402+42;im.paste(crop,(x,y+40));d.text((x+5,y),s,font=font,fill='#304b40');d.text((x+5,y+22),row['phrase'],font=phrase_font,fill='#304b40')
  frames.append(im)
 for n in [20,40,60]:frames[-72+n].save(P/f'preview-{scene}-{n}.png')
 n={'pet':44,'more':30,'hug':35,'five':32,'watch':45,'peace':30}[scene]
 frames[-72+n].save(P/f'success-{scene}.png')
frames[0].save(P/'request_preview.gif',save_all=True,append_images=frames[1:],duration=[80,80,90]*144,loop=0)
frames[0].save(P/'request_preview.webp',save_all=True,append_images=frames[1:],duration=[83,83,84]*144,loop=0,quality=88)
proof={scene:{s:max(r['successes'] for r in rows if r['scene']==scene and r['file'].startswith(s+'-')) for s in ids} for scene in labels}
words={'pet':['헤헤 좋아~','포근해~'],'more':['행복해~','최고야!'],'hug':['포근해~','따뜻해~'],'five':['짝!','나이스!'],'watch':['헤헤…','봐줘서 좋아'],'peace':['화해!','이제 괜찮아']}
for scene in labels:
 for s in ids:
  success=[r for r in rows if r['scene']==scene and r['file'].startswith(s+'-') and r['success_text']]
  assert success and all(r['success_text'] in words[scene] for r in success),(scene,s)
(P/'preview-results.json').write_text(json.dumps({'status':'PASS' if all(n>0 for v in proof.values() for n in v.values()) else 'FAIL','fulfilled':proof,'frames':len(frames)},indent=2))
print(proof)
