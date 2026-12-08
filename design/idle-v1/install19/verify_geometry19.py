from pathlib import Path
import json,numpy as np,hashlib
from PIL import Image,ImageFilter
P=Path(__file__).resolve().parent
stats={};all_good=True
for folder in (P.parent/'build').iterdir():
 if not folder.is_dir():continue
 manifest=json.loads((folder/'manifest.json').read_text())
 for age,meta in manifest['stages'].items():
  key=folder.name+'/'+age
  raw=np.fromfile(P/'resources/assets/idle19'/folder.name/(age+'.field'),dtype='<f4').reshape(256,256,3)
  src=np.load(folder/meta['fields'])
  equal=bool(np.array_equal(raw,np.stack([src['torso'],src['part_dx'],src['part_dy']],-1)))
  contact=src['contact']
  old=np.array(Image.open(P/'raw-first/baseline'/(folder.name+'-'+age+'.png')).convert('RGBA'))
  bank=Image.open(P/'resources/assets/idle19'/folder.name/(age+'.png'))
  approved=Image.open(folder/(age+'.png'));visible_changed=0
  maxnorm=0.;maxreset=0.;maxstep=0.;foot=0;clothmax=0.
  for i,row in enumerate(meta['frames']):
   shift=np.stack([raw[:,:,0]*row['torso_x_pixels']+raw[:,:,1]*row['secondary_multiplier'],raw[:,:,0]*row['torso_y_pixels']+raw[:,:,2]*row['secondary_multiplier']],-1)
   norm=np.linalg.norm(shift,axis=-1)
   limited=shift*np.minimum(1,2/np.maximum(norm,.000001))[:,:,None]
   maxnorm=max(maxnorm,float(np.linalg.norm(limited,axis=-1).max()))
   maxreset=max(maxreset,float(np.linalg.norm(shift-limited,axis=-1).max()))
   prev=limited
   for t in np.linspace(0,.16,11):
    k=t/.16;decay=1-(k*k*(3-2*k))
    following=shift*decay;ln=np.linalg.norm(following,axis=-1)
    following*=np.minimum(1,2/np.maximum(ln,.000001))[:,:,None]
    maxstep=max(maxstep,float(np.linalg.norm(prev-following,axis=-1).max()));prev=following
   cloth=np.stack([raw[:,:,0]*row['torso_x_pixels'],raw[:,:,0]*row['torso_y_pixels']],-1)
   clothmax=max(clothmax,float(np.linalg.norm(cloth,axis=-1).max()))
   foot=max(foot,int(np.any(np.abs(shift[contact])>1e-7)))
   cell=np.array(bank.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256)))
   assert np.array_equal(cell[contact],old[contact])
   prototype=np.array(approved.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256)))
   visible=(cell[:,:,3]>0)|(prototype[:,:,3]>0)
   visible_changed+=int(np.any(cell[visible]!=prototype[visible],axis=-1).sum())
  x=np.array(Image.open(P/'renders/baseline'/(folder.name+'-'+age+'-zero.png'))).astype(int)
  y=np.array(Image.open(P/'renders/candidate'/(folder.name+'-'+age+'-zero.png'))).astype(int)
  maximum=int(np.abs(x-y).max())
  good=equal and maxnorm<=2.000001 and maxreset<=.2 and foot==0 and maximum<=1 and visible_changed==0
  stats[key]=dict(pass_checks=good,visible_prototype_changed_pixels=visible_changed,field_float32_exact=equal,max_transition_warp_px=maxnorm,max_entry_clamp_correction_px=maxreset,max_60hz_residual_release_px=maxstep,max_clothing_torso_warp_px=clothmax,foot_motion=foot,frame0_gpu_max_channel_difference=maximum)
  all_good &= good
report=dict(status='PASS' if all_good else 'FAIL',banks=stats,scope='All 60 outgoing idle phases; added residual deformation <=2 source pixels, not the independent pre-existing authored walk pose difference. Clothing uses identical float32 torso field and frame coefficients; ear/tail excluded while idle.')
(P/'geometry-checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(report['status'],'max_transition',max(s['max_transition_warp_px'] for s in stats.values()),'entry correction',max(s['max_entry_clamp_correction_px'] for s in stats.values()),'GPU error',max(s['frame0_gpu_max_channel_difference'] for s in stats.values()),flush=True)
assert all_good
