"""Try support-leg warp, preserve trial evidence, choose reviewed final variant."""
from pathlib import Path
import json,shutil,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'build';REV=B/'revision2';REV.mkdir(exist_ok=True)
BASE=REV/'before';BASE.mkdir(exist_ok=True)
for n in ['adult.png','baby.png','manifest.json','build-report.json']:
 if not (BASE/n).exists():shutil.copy2(B/n,BASE/n)
manifest=json.loads((BASE/'manifest.json').read_text());atlas=Image.open(BASE/'adult.png').convert('RGBA')
frames=[atlas.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256)) for i in range(60)]
curve=manifest['stages']['adult']['travel_curve'];trials=[];records=[]
(REV/'masks').mkdir(exist_ok=True)
for i,im in enumerate(frames):
 a=np.array(im);mask=np.zeros((256,256),dtype=np.uint8);delta=0.
 if 9<=i<=22 or 40<=i<=52:
  first=9 if i<30 else 40;lo,hi=(95,130) if i<30 else (136,174)
  # Per-cel opaque silhouette, only selected support-side leg below pelvis.
  mask[211:235,lo:hi]=a[211:235,lo:hi,3]
  delta=manifest['stages']['adult']['stride']*(curve[i]-curve[first])
  layer=np.array(im);layer[:,:,3]=mask;layer[mask==0]=0
  background=a.copy();background[mask>0]=0
  warped=np.zeros_like(a)
  # Rowwise rigid leg shifts: 0 at hip, 100% through last five sole rows.
  for y in range(211,235):
   t=np.clip((y-211)/17,0,1);shift=delta*t*t*(3-2*t)
   row=Image.fromarray(layer[y:y+1]).transform((256,1),Image.Transform.AFFINE,(1,0,shift,0,1,0),Image.Resampling.BICUBIC)
   warped[y]=np.array(row)[0]
  out=Image.alpha_composite(Image.fromarray(background),Image.fromarray(warped))
 else:out=im.copy()
 Image.fromarray(mask).save(REV/'masks'/f'{i:02d}.png');trials.append(out)
 records.append(dict(cel=i,shift_canvas=delta,mask_pixels=int((mask>0).sum()),hip_y=211,full_weight_y=228))
sheet=Image.new('RGB',(6*512,5*308),'#fff8ed');d=ImageDraw.Draw(sheet)
indices=list(range(9,23))+list(range(40,53))
for j,i in enumerate(indices):
 x=j%6*512;y=j//6*308;c=trials[i].crop((0,116,256,256)).resize((512,280),Image.Resampling.NEAREST)
 sheet.paste(c,(x,y+28),c);d.text((x+8,y+7),f'TRIAL cel{i} shift {records[i]["shift_canvas"]:.1f}px',fill='black')
sheet.save(REV/'warp_trial.png')
(REV/'warp_trial.json').write_text(json.dumps(records,indent=2))
print('Warp trial saved; inspect before choosing final')

# Reviewed: cells 18..22 develop stretched/separated outlines; 47..52 split
# the right sole. Use the user's fallback, preserving all reviewed hold pixels.
for age in ['adult','baby']:
 spec=manifest['stages'][age];old_speed=spec['mean_speed_px_s'];spec['stride']*=1.7/old_speed
 spec['mean_speed_px_s']=1.7;spec['slip_strategy']='reviewed low-speed fallback; rejected leg warp'
 shutil.copy2(BASE/(age+'.png'),B/(age+'.png'))
manifest['quality_status']='Warp rejected after visual inspection; 1.7px/s fallback, GPU slip verification required'
(B/'manifest.json').write_text(json.dumps(manifest,indent=2))
report=json.loads((BASE/'build-report.json').read_text());report['movement'].update(adult_speed=1.7,baby_speed=1.7)
report['revision2']=dict(strategy='speed fallback',warp_rejected=True,reason='Stretched/separated leg outlines visible at cels18..22 and47..52',trial='revision2/warp_trial.png',speed_px_s=1.7)
(B/'build-report.json').write_text(json.dumps(report,indent=2))

# Reuse the original registration functions without running the old builder.
source=(P/'build_candidates.py').read_text(encoding='utf-8');ns={'__file__':str(P/'build_candidates.py')}
exec(source[:source.index("sheet=Image.open(P/'biped_2.png')")],ns)
sheet=Image.open(P.parent/'emotions/sheet_1.png');cels=[];measurements=[]
for i in range(4):
 im,mode=ns['matte'](sheet.crop((i%2*512,i//2*512,i%2*512+512,i//2*512+512)))
 ee=ns['eyes'](im);scale=ns['distance']/float(np.linalg.norm(ee[1]-ee[0]))
 c,xy=ns['register'](im,ee,scale,231);cels.append(c)
 measured=ns['eyes'](c);measurements.append(dict(cel=i,scale=scale,sole=ns['box'](c)[3]-1,eye_distance=float(np.linalg.norm(measured[1]-measured[0]))))
strip=Image.new('RGBA',(1024,256))
for i,c in enumerate(cels):strip.paste(c,(i*256,0))
for age in ['adult','baby']:
 strip.save(ROOT/'assets/emotions-v1/fox'/(age+'.png'))
 strip.save(P.parent/'emotions/build'/(age+'.png'))
(REV/'emotion_registration.json').write_text(json.dumps(dict(target_eye_distance=ns['distance'],baseline_last_pixel=231,frames=measurements),indent=2))
print(json.dumps(dict(strategy='speed fallback',speed=1.7,emotions=measurements),indent=2))
