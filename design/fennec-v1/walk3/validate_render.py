"""Independent GPU sole-band check and candidate provenance validation."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parent;R=P/'render';W=P/'build'
proof=json.loads((W/'build-report.json').read_text());meta=json.loads((R/'render_metadata.json').read_text(encoding='utf-8'));track=json.loads((R/'foot_track.json').read_text(encoding='utf-8'));audit=json.loads((W/'deployment3/patch-audit.json').read_text())
assert track['pck_provenance']['sha256']==audit['candidate_sha256']
result={'status':'PASS','candidate_sha256':audit['candidate_sha256'],'sequences':{},'comparisons':{},'holds':proof['hold_replacements'],'speed_px_s':{'adult':proof['stride_fit']['speed_adult'],'baby':proof['stride_fit']['speed_baby']},'authored_cycle_seconds':proof['authored_cycle_seconds'],'runtime_cycle_seconds':proof['authored_cycle_seconds']/1.5}
for name in ['fox','fox_baby']:
 ranges={};measurements=[]
 for r in meta[name]['frames']:
  if r['action']!='walk':continue
  cel=int(r['cel']);source=proof['frames'][cel]['hold_source'];mask=np.array(Image.open(P/'guided'/f'support_{source:02d}.png'))[:,:,3]>=128;ys,xs=np.where(mask);bottom=int(ys.max());yy,xx=np.where(mask[bottom-3:bottom+1]);cx,cy=r['support_screen'];scale=abs(r['sprite_scale'][0]);point=proof['frames'][cel]['support_source'][0]
  lo=int(np.floor(cx+(xx.min()-point)*scale))-1;hi=int(np.ceil(cx+(xx.max()-point)*scale))+2
  im=np.array(Image.open(R/r['file']))[:,:,3];top=max(0,int(np.floor(cy))-2);bot=min(im.shape[0],int(np.ceil(cy))+2)
  ay,ax=np.where(im[top:bot,max(0,lo):min(im.shape[1],hi)]>=128);assert len(ay),(name,r['frame'])
  lowest=ay.max();pixels=ax[ay==lowest]+max(0,lo);gpu=float(pixels.mean());key=(r['cycle'],int(r['phase']>=.5));ranges.setdefault(key,[]).append(gpu)
  measurements.append({'frame':r['frame'],'cel':cel,'support_screen_x':cx,'gpu_sole_x':gpu,'gpu_sole_y':int(top+lowest)})
 projected=max(z['range_px'] for z in track['tracks'][name]['stance_ranges']);raster=max(max(v)-min(v) for v in ranges.values());result['sequences'][name]={'projected_slip_px':projected,'gpu_sole_slip_px':raster,'stop_frame':meta[name]['stop_frame'],'completed_cycles':meta[name]['completed_cycles'],'frames':len(meta[name]['frames'])}
 track['tracks'][name]['gpu_support_measurements']=measurements;track['tracks'][name]['gpu_support_max_stance_range_px']=raster
 if max(projected,raster)>3:result['status']='FAIL'
for tag in ['br_bl','br_tl','bl_br']:
 q=json.loads((P/'comparisons'/tag/'foot_track.json').read_text(encoding='utf-8'));spec=json.loads((P/'comparisons'/tag/'build-report.json').read_text());result['comparisons'][tag]={'order':spec['key_order'],'slip_px':{n:max(z['range_px'] for z in q['tracks'][n]['stance_ranges']) for n in ['fox','fox_baby']},'pck_sha256':q['pck_provenance']['sha256']}
track['method']='Fox: alpha sole centroid from explicit support-leg masks, projected by actual sprite transform; independent GPU bottom-row centroid within the mask footprint.'
track['limitations']=['GPU centroid is rasterized to native pixels; authored support identity is explicit in the leg masks.','Ranges reset only at half-cycle contact changes and full-cycle boundaries.']
(R/'foot_track.json').write_text(json.dumps(track,ensure_ascii=False,indent=2),encoding='utf-8');(R/'validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));assert result['status']=='PASS'
