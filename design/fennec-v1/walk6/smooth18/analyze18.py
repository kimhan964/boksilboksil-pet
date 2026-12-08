from pathlib import Path
import numpy as np,json,hashlib,ast
from PIL import Image
P=Path(__file__).resolve().parent;B=P/'build';ROOT=P.parents[3]
rows=json.loads((B/'before-diagnose.json').read_text(encoding="utf-8"));diagnosis=[]
for r in rows:
 s=r['samples'];dx=np.diff([100]+[v['x'] for v in s]);frames=[np.array(Image.open(Path(r['folder'])/(str(i)+'.png')).convert('RGBA')).astype(float)/255 for i in range(60)];premul=[np.concatenate([v[:,:,:3]*v[:,:,3:],v[:,:,3:]],axis=2) for v in frames]
 diffs=[float(np.mean(abs(premul[(i+1)%60]-premul[i]))) for i in range(60)];hashes=[hashlib.sha256(v.tobytes()).hexdigest() for v in frames];rooty=np.array([v['root_y'] for v in s])*r['scale']
 diagnosis.append({'species':r['species'],'age':r['age'],'cycle_s':r['metadata']['cycle_seconds'],'speed_px_s':r['speed_px_s'],'bank_count':60,'bank_fps':60/r['metadata']['cycle_seconds'],'zero_movement_tick_fraction':float(np.mean(abs(dx)<1e-5)),'max_tick_dx_px':float(dx.max()),'tick_velocity_cv':float(dx.std()/dx.mean()),'root_vertical_range_px':float(np.ptp(rooty)),'max_root_vertical_step_px':float(np.max(abs(np.diff(rooty)))),'exact_duplicate_count':60-len(set(hashes)),'adjacent_pose_premul_mae':diffs,'max_pose_delta':max(diffs),'median_pose_delta':float(np.median(diffs)),'travel_mode':r['metadata'].get('travel_sample_mode','linear')})
(B/'diagnosis.json').write_text(json.dumps({'runtime':diagnosis,'notes':['Actual installed Motion.advance_travel at 240 samples/cycle for 4 cycles. Pose MAE uses decoded premultiplied RGBA, not a perceptual quality score.']},indent=2))
print([{k:v for k,v in x.items() if k!='adjacent_pose_premul_mae'} for x in diagnosis])
src=ast.parse((ROOT/'design/fennec-v1/walk5/speed15/fit15.py').read_text(encoding="utf-8"));exec(compile(ast.Module(body=[n for n in src.body if isinstance(n,ast.FunctionDef)],type_ignores=[]),'<fit>','exec'))
proof=json.loads((ROOT/'design/fennec-v1/walk5/build/build-report.json').read_text(encoding="utf-8"));segments=[r['support_segment'] for r in proof['frames']];points=np.array([r['support_source'][0] for r in proof['frames']])
for r in rows:
 if r['species']!=5:continue
 print('FIT',r['age'],[(cap,fit(r['metadata']['stride']*r['scale'],points*r['scale'],cap)[1]) for cap in [1.5,2,3,4,5,6.5]])
