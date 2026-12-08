"""Safe, output-scoped puppy v3 bake. Does not execute the old top-level baker."""
import json, hashlib, time, os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from evaluate_candidates import ROOT, OUT, bake, cel, white
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
oldpath=ROOT/'assets/walk-v14/puppy/adult-short-v2.png'
babypath=ROOT/'assets/walk-v14/puppy/baby-short-v2.png'
before={str(p):digest(p) for p in [oldpath,babypath]}
atlas=Image.open(oldpath).convert('RGBA')
keys={i:cel(atlas,i) for i in [0,18,30,48]}
keys[39]=Image.open(OUT/'candidates/cand0_registered.png').convert('RGBA')
keys[60]=keys[0].copy()
keys[39].save(OUT/'adult_f039_v3_key.png')
phases=[0,18,30,39,48,60]
frames=[];segments=[]
os.chdir(OUT)
for a,b in zip(phases,phases[1:]):
 t=time.monotonic()
 part=bake.interpolate(keys[a],keys[b],b-a,OUT/'build-flow'/f'{a:02d}-{b:02d}')
 frames.extend(part);segments.append({'from':a,'to':b,'count':len(part),'seconds':round(time.monotonic()-t,3)})
 print('RIFE_SEGMENT '+json.dumps(segments[-1]),flush=True)
assert len(frames)==60
rebake_differences=[i for i in list(range(31))+list(range(48,60)) if frames[i].tobytes()!=cel(atlas,i).tobytes()]
# Restrict the repair to the defective interval. The other phases stay exactly original.
for i in list(range(31))+list(range(48,60)): frames[i]=cel(atlas,i)
packed=Image.new('RGBA',atlas.size)
for i,im in enumerate(frames): packed.paste(im,(i%8*256,i//8*256))
dest=ROOT/'assets/walk-v14/puppy/adult-short-v3.png'
assert not dest.exists(), 'Refusing to overwrite an existing v3 atlas'
packed.save(dest)
sheet=Image.new('RGB',(2560,2800),'white');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',30)
for n,i in enumerate(range(28,51)):
 x=n%5*512;y=n//5*560;draw.text((x+12,y+8),f'frame {i:02d}',fill='black',font=font);sheet.paste(white(frames[i]).resize((512,512),Image.Resampling.NEAREST),(x,y+48))
sheet.save(OUT/'adult_v3_sheet_28_50.png')
baby=cel(Image.open(babypath).convert('RGBA'),39)
bake.matte(baby).resize((512,512),Image.Resampling.NEAREST).save(OUT/'baby_f039_magenta.jpg',quality=82)
keys_equal={str(i):cel(packed,i).tobytes()==cel(atlas,i).tobytes() for i in [0,18,30,48]}
assert all(keys_equal.values())
after={str(p):digest(p) for p in [oldpath,babypath]}
assert before==after
report={'candidate':0,'phases':phases,'segments':segments,'original_keys_equal':keys_equal,'original_atlases_sha256':before,'unmodified_interval_rife_differences_restored':rebake_differences,'atlas_size':packed.size,'rgba_sha256':hashlib.sha256(packed.tobytes()).hexdigest(),'file_sha256':digest(dest)}
(OUT/'build_result.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print('BUILD_PASS '+json.dumps(report),flush=True)
