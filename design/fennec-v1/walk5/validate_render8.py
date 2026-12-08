"""Independent GPU sole-band check and candidate provenance validation."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parent;R=P/'build_slow';W=P/'build'
proof=json.loads((R/'build-report.json').read_text());meta=json.loads((R/'render_metadata.json').read_text(encoding='utf-8'));track=json.loads((R/'foot_track.json').read_text(encoding='utf-8'));audit=json.loads((R/'deployment8/patch-audit.json').read_text())
assert track['pck_provenance']['sha256']==audit['candidate_sha256']
result={'status':'PASS','candidate_sha256':audit['candidate_sha256'],'sequences':{},'comparisons':{},'holds':proof['hold_replacements'],'speed_px_s':{'adult':proof['stride_fit']['speed_adult'],'baby':proof['stride_fit']['speed_baby']},'authored_cycle_seconds':proof['authored_cycle_seconds'],'runtime_cycle_seconds':proof['authored_cycle_seconds']/1.5}
for name in ['fox','fox_baby']:
 ranges={};measurements=[]
 for r in meta[name]['frames']:
  if r['action']!='walk':continue
  cel=int(r['cel']);cx,cy=r['support_screen'];scale=abs(r['sprite_scale'][0]);point=proof['frames'][cel]['support_source'][0];bounds=proof['frames'][cel]['support_bounds']
  lo=int(np.floor(cx+(bounds[0]-point)*scale))-1;hi=int(np.ceil(cx+(bounds[1]-point)*scale))+1
  im=np.array(Image.open(R/r['file']))[:,:,3];top=max(0,int(np.floor(cy))-2);bot=min(im.shape[0],int(np.ceil(cy))+2)
  ay,ax=np.where(im[top:bot,max(0,lo):min(im.shape[1],hi)]>=128);assert len(ay),(name,r['frame'])
  lowest=ay.max();pixels=ax[ay==lowest]+max(0,lo);gpu=float(pixels.mean());key=(r['cycle'],r['support_segment']);ranges.setdefault(key,[]).append(gpu)
  measurements.append({'frame':r['frame'],'cel':cel,'support_screen_x':cx,'gpu_sole_x':gpu,'gpu_sole_y':int(top+lowest)})
 projected=max(z['range_px'] for z in track['tracks'][name]['stance_ranges']);raster=max(max(v)-min(v) for v in ranges.values());result['sequences'][name]={'projected_slip_px':projected,'gpu_sole_slip_px':raster,'stop_frame':meta[name]['stop_frame'],'completed_cycles':meta[name]['completed_cycles'],'frames':len(meta[name]['frames'])}
 track['tracks'][name]['gpu_support_measurements']=measurements;track['tracks'][name]['gpu_support_max_stance_range_px']=raster
 if max(projected,raster)>3:result['status']='FAIL'
# All published cels must be byte-identical to ordinary RIFE/source keys.
bank=Image.open(W/'adult.png').convert('RGBA');baby=Image.open(W/'baby.png').convert('RGBA');assert bank.tobytes()==baby.tobytes()
for i,entry in enumerate(proof['frames']):
 raw=Image.open(W/f"raw_{entry['hold_source']:02d}.png").convert('RGBA');cel=bank.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256));assert cel.tobytes()==raw.tobytes(),i
result['unwarped_cels_verified']=60
result['max_interior_translucent_pixels']=max(x['interior_translucent'] for x in proof['frames']);assert result['max_interior_translucent_pixels']<=20
result['reverse_travel_canvas']=proof['reverse_travel'];result['backward_distance_screen_per_cycle']=sum(-v['delta_canvas'] for v in proof['reverse_travel'])*81.84/197
result['max_root_step_screen_px']=max(abs(proof['travel_canvas'][i+1]-proof['travel_canvas'][i]) for i in range(60))*81.84/197
result['support_handoffs']=proof['support_handoffs']
result['travel_fit']=proof['travel_fit'];result['bob']=proof['bob']
result['support_monotone_lower_bound']=proof['support_monotone_lower_bound']
result['max_faint_brown_excess']=max(x['faint_brown_excess'] for x in proof['dense_selection'])
assert result['max_faint_brown_excess']<=90
result['min_increment_screen_px']=min(proof['travel_canvas'][i+1]-proof['travel_canvas'][i] for i in range(60))*81.84/197
result['holds_total']=len(proof['hold_replacements'])
result['slip_target_px']=3;result['slip_block_threshold_px']=3
result['target_3px_met']=all(max(x['projected_slip_px'],x['gpu_sole_slip_px'])<=3 for x in result['sequences'].values())
result['dense_resampled_cels']=[i for i,x in enumerate(proof['dense_selection']) if x['dense_index']!=x['nominal_index']]
result['max_dense_time_skip']=max(proof['dense_selection'][i+1]['dense_index']-proof['dense_selection'][i]['dense_index'] for i in range(59) if i//15==(i+1)//15)
if proof['travel_fit']['projected_slip_bound_px']>3 or proof['travel_fit']['max_to_mean']>1.50001 or result['min_increment_screen_px']<-.00001:result['status']='FAIL'

track['method']='Fox: grounded sole silhouette centroid in unwarped RIFE cels; actual sprite transform and independent GPU bottom-row centroid.'
track['limitations']=['GPU centroid is rasterized to native pixels; support identities and actual grounded handoffs are recorded per cel.','Ranges reset at the recorded grounded support handoffs and full-cycle boundaries, never per frame.']
(R/'foot_track.json').write_text(json.dumps(track,ensure_ascii=False,indent=2),encoding='utf-8');(R/'validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));assert result['status']=='PASS'
