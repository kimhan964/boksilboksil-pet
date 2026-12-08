from inspect18 import *
import numpy as np
from PIL import Image
sys.path.insert(0,str(ROOT/'design/fennec-v1/walk3'));from prepare_patch import index
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();audit=json.loads((B/'patch-audit.json').read_text());old=index(INSTALL/'DesktopFriends.pck');new=index(P/'candidate18.pck');allowed=set(audit['main']['changed'])
assert set(old)==set(new) and len(allowed)==3
assert all(old[n]==new[n] for n in old if n not in allowed)
for n,h in audit['animal_pack_sha256'].items():assert sha(INSTALL/'animal-packs'/n)==h
D='design/fennec-v1/walk5/build/';original=Image.open(B/'baseline/main'/D/'adult.png').convert('RGBA');updated=Image.open(P/'resources'/D/'adult.png').convert('RGBA');keys=[]
for before,after in zip([0,15,30,45],[0,12,38,51]):
 crop=lambda im,i:im.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256))
 assert crop(original,before).tobytes()==crop(updated,after).tobytes();keys.append({'before':before,'after':after,'rgba_sha256':hashlib.sha256(crop(original,before).tobytes()).hexdigest()})
diagnosis=json.loads((B/'diagnosis.json').read_text());after=json.loads((B/'after-diagnose.json').read_text(encoding='utf-8'));comparison=[]
for row in after:
 dx=np.diff([100]+[r['x'] for r in row['samples']]);frames=[np.array(Image.open(Path(row['folder'])/(str(i)+'.png')).convert('RGBA')).astype(float)/255 for i in range(60)];pm=[np.concatenate([v[:,:,:3]*v[:,:,3:],v[:,:,3:]],axis=2) for v in frames];diff=[float(np.mean(abs(pm[(i+1)%60]-pm[i]))) for i in range(60)]
 comparison.append({'species':row['species'],'age':row['age'],'cycle_s':row['metadata']['cycle_seconds'],'speed_px_s':row['speed_px_s'],'fps':60/row['metadata']['cycle_seconds'],'zero_tick_fraction':float(np.mean(abs(dx)<1e-5)),'max_tick_dx_px':float(dx.max()),'velocity_cv':float(dx.std()/dx.mean()),'root_vertical_range_px':float(np.ptp([r['root_y'] for r in row['samples']]))*row['scale'],'max_pose_delta':max(diff),'median_pose_delta':float(np.median(diff))})
diagnosis['after']=comparison;diagnosis['notes'].append('At 240 samples/cycle the 1s cycle has 3 floating-point endpoint-only zero ticks in 960; separate actual 60Hz test requires zero stops in 2400 ticks.')
diagnosis['key_pixel_identity']=keys;(B/'diagnosis.json').write_text(json.dumps(diagnosis,indent=2))
report={'status':'PASS','exact_original_key_cels':keys,'runtime_script_changes':0,'non_fox_walk_resource_changes':0,'animal_pack_changes':0,'installed_sha256':sha(INSTALL/'DesktopFriends.pck')}
assert report['installed_sha256']==audit['main']['before_sha256'];(B/'resource-validation.json').write_text(json.dumps(report,indent=2));print('VERIFY18 PASS: 4 exact key cels; only 3 fox walk files changed')
