from pathlib import Path
import json,hashlib,csv
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;S=P.parents[2];reg=json.loads((P/'registration.json').read_text());keys={k:Image.open(P/(k+'-registered.png')).convert('RGBA') for k in ['land','crouch','stretch','air']};scale=81.84/197;eyes={k:np.array(reg['keys'][k]['registered']['eyes']).mean(0) for k in keys};names=(['land']*5+['stretch']*4+['air']*16+['land']*5)*2
# Draft only: all original poses are grounded at row233; no source/runtime asset writes.
atlas=Image.new('RGBA',(2048,2048))
for i,k in enumerate(names):atlas.paste(keys[k],(i%8*256,i//8*256))
atlas.save(P/'adult-walk-candidate.png');keys['land'].save(P/'adult-idle-candidate.png')
jn=['land']+['crouch']*3+['stretch']+['air']*6+['land']*5;jump=Image.new('RGBA',(4096,256));settle=Image.new('RGBA',(1024,256))
for i,k in enumerate(jn):jump.paste(keys[k],(i*256,0))
for i in range(4):settle.paste(keys['land'],(i*256,0))
jump.save(P/'adult-jump-candidate.png');settle.save(P/'adult-jump-settle-candidate.png')
report={'status':'Awaiting decision on incompatible contact/three-drawing/3px transition constraints; not installed','registered_eyes':{k:v.tolist() for k,v in eyes.items()},'eye_midpoint_x_spread_atlas':float(np.ptp([v[0] for v in eyes.values()])),'land_stretch_grounded_eye_step_adult_px':float((eyes['land'][1]-eyes['stretch'][1])*scale),'air_eye_5px_above_stretch_required_clearance_adult_px':float((eyes['air'][1]-eyes['stretch'][1])*scale+5),'walk_unique_drawings':len(set(names)),'jump_unique_drawings':len(set(jn)),'source_sheet_sha256':hashlib.sha256((P.parent/'hop/air_v2_a.png').read_bytes()).hexdigest(),'keys':{}}
for k,im in keys.items():
 a=np.array(im)[:,:,3];interior=np.array(Image.fromarray(((a>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0;report['keys'][k]={'scale':reg['keys'][k]['scale'],'interior_translucent_pixels':int(((a>12)&(a<230)&interior).sum()),'opaque_bottom':int(np.where(a>=128)[0].max())}
# Side-by-side same-root diagnostic. Blue eye line is the grounded stretch baseline.
out=Image.new('RGB',(4*512,560),'white');draw=ImageDraw.Draw(out)
for i,k in enumerate(['land','stretch','air','crouch']):
 out.paste(keys[k].resize((512,512)),(512*i,35),keys[k].resize((512,512)));draw.line((512*i,35+466,512*(i+1),35+466),fill='red',width=2);draw.line((512*i,35+eyes['stretch'][1]*2,512*(i+1),35+eyes['stretch'][1]*2),fill='blue',width=2);draw.text((512*i+10,5),f'{k} eye y={eyes[k][1]:.3f} atlas',fill='black')
out.save(P/'registration_constraints.png');(P/'constraint_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
