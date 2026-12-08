from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
P=Path(__file__).resolve().parent;R=P/'input-renders'
ids=['rabbit','otter','squirrel','hedgehog','raccoon','fox','cat','penguin']
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
frames=[]
rows=json.loads((R/'input-evidence.json').read_text())
# Keep chronological real input; trim only 2s of already-finished wave idle.
selected=[v['frame']//5 for v in rows if v['file'].startswith('rabbit-') and not 390<=v['frame']<510]
for n in selected:
 t=n/12
 label='Petting / continuous 3 seconds' if t<3.5 else ('Belly click / tickle' if t<5 else ('Double click / high five' if t<9.5 else ('Eight clicks / sulk' if t<12.5 else 'Cursor eye contact')))
 im=Image.new('RGB',(1024,770),'#faf8f3');d=ImageDraw.Draw(im);d.text((16,12),label+'   |   60 Hz input / 12 fps capture',font=font,fill='#304b40')
 for j,s in enumerate(ids):
  # Exact 2x crop; no pose synthesis or redraw. Cursor dot is rendered by Godot.
  crop=Image.open(R/f'{s}-{n:03}.png').convert('RGB').crop((64,32,192,200)).resize((256,336),Image.Resampling.LANCZOS)
  x=j%4*256;y=j//4*360+50;im.paste(crop,(x,y+24));d.text((x+8,y+3),s,font=font,fill='#304b40')
 frames.append(im)
frames[0].save(P/'interact_preview.gif',save_all=True,append_images=frames[1:],duration=([80,80,90]*((len(frames)+2)//3))[:len(frames)],loop=0)
frames[0].save(P/'interact_preview.webp',save_all=True,append_images=frames[1:],duration=([83,83,84]*((len(frames)+2)//3))[:len(frames)],loop=0,quality=90)
review=Image.new('RGB',(1024,770*5))
for j,n in enumerate([25,49,65,99,174]):review.paste(frames[n],(0,j*770))
review.save(P/'input-preview-review.png')
rows=json.loads((R/'input-evidence.json').read_text())
proof={}
for s in ids:
 r=[v for v in rows if v['file'].startswith(s+'-')]
 proof[s]={'pet_cels':len({v['cel'] for v in r if v['time']<3 and v['action']=='pet'}),'deep_hearts':max(v['deep_hearts'] for v in r),'wave_seen':any(v['action']=='wave' and 5<=v['time']<6.5 for v in r),'angry_seen':any(v['reaction']=='angry' and 10<=v['time']<12.5 for v in r),'stroke_counted_as_tap':any(v['click_count'] for v in r if v['time']<3.5),'gaze_nonzero':any(abs(v['lean'])>.001 and v['time']>=12.5 for v in r),'gaze_facings':sorted({v['facing'] for v in r if v['time']>=12.5}),'startles':max(v['startles'] for v in r)}
assert all(v['pet_cels']>=3 and v['deep_hearts']==1 and v['wave_seen'] and v['angry_seen'] and not v['stroke_counted_as_tap'] and v['gaze_nonzero'] and v['gaze_facings']==[-1,1] and v['startles']==0 for v in proof.values()),proof
(P/'input-preview-checks.json').write_text(json.dumps({'status':'PASS','simulation_hz':60,'capture_fps':12,'frames':len(frames),'trimmed_simulation_interval':[6.5,8.5],'post_wave_idle_seconds':1.3,'species':proof},indent=2))
print('INPUT PREVIEW PASS',proof)
