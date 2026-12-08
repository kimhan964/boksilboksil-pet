"""Select dense whole-image RIFE samples; register and fit monotone support travel."""
from pathlib import Path
import json,hashlib,numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;W=P/'build';ns={'__file__':str(P/'build_walk7.py')};exec((P/'build_walk7.py').read_text(encoding='utf-8').split('sheet=Image.open(P/')[0],ns)
frames=[];selection=[];allmetrics=[]
def metric(c):
 a=np.array(c);al=a[:,:,3];inside=np.array(Image.fromarray(((al>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0
 return int(((al>12)&(al<230)&inside).sum())
for k in range(4):
 dense=[Image.open(W/f'key_{k}.png').convert('RGBA')]+[ns['unmatte_v14'](Image.open(W/'rife'/str(k)/'out'/f'{j+1:08d}.png')) for j in range(1,60)]
 origins=['original RIFE']*60
 for j in range(1,60):
  refined=W/'refined'/str(k)/f'{j:02d}.png'
  if refined.exists():
   alternative=Image.open(refined).convert('RGBA')
   if metric(alternative)<metric(dense[j]):dense[j]=alternative;origins[j]='local whole-image RIFE refinement'
 metrics=[metric(c) for c in dense];allmetrics.append(metrics)
 key_brown=[ns['leg_metric'](Image.open(W/f'key_{v}.png').convert('RGBA'))['leg_faint_brown_pixels'] for v in [k,(k+1)%4]]
 excess=[ns['leg_metric'](c)['leg_faint_brown_pixels']-((1-j/60)*key_brown[0]+j/60*key_brown[1]) for j,c in enumerate(dense)]
 # Strictly increasing dense source time: no repeated images/holds.
 dp={0:(0.,[0])}
 for cel in range(1,15):
  nxt={}
  for j in range(max(1,cel*4-10),min(59,cel*4+10)+1):
   if metrics[j]>20 or excess[j]>90:continue
   options=[(cost+(j-cel*4)**2,path+[j]) for prev,(cost,path) in dp.items() if prev<j]
   if options:nxt[j]=min(options,key=lambda z:z[0])
  assert nxt,('No clean dense sample',k,cel,metrics);dp=nxt
 selected=min(dp.values(),key=lambda z:z[0])[1]
 for j in selected:frames.append(dense[j]);selection.append(dict(interval=k,dense_index=j,nominal_index=(len(frames)-1)%15*4,interior_translucent=metrics[j],source=origins[j],faint_brown_excess=excess[j]))
rows=[];points=[];segments=[]
for i,c in enumerate(frames):
 c.save(W/f'raw_{i:02d}.png');a=np.array(c);mask=a[:,:,3]>=128;yy,xx=np.indices(mask.shape);roi=mask&(yy>205)&(xx>85)&(xx<175);bottom=int(yy[roi].max());sole=roi&(yy>=bottom-2)
 runs=np.diff(np.r_[False,sole.any(0),False].astype(int));parts=[]
 for lo,hi in zip(np.where(runs==1)[0],np.where(runs==-1)[0]):
  sy,sx=np.where(sole[:,lo:hi]);sx=sx+lo
  if len(sx)>=4:parts.append((sy,sx))
 assert parts,(i,bottom)
 sy,sx=(max(parts,key=lambda z:z[1].mean()) if 24<=i<39 else min(parts,key=lambda z:z[1].mean()))
 point=[float(sx.mean()),bottom]
 # Contact changes are visible lower-paw silhouette handoffs, fixed independently of fitting.
 segment=0 if i<24 else (1 if i<39 else 2)
 points.append(point);segments.append(segment)
 rows.append(dict(leg_metrics=ns['leg_metric'](c),frame=i,held=False,hold_source=i,pixel_md5=hashlib.md5(c.tobytes().hex().encode()).hexdigest(),interior_translucent=metric(c),support_source=point,support_bounds=[int(sx.min()),int(sx.max()+1)],support_segment=segment,raw_screen_suspect=metric(c)>20))
scale=81.84/197;p=np.array(points)[:,0]*scale
pairs=[(i,j,p[i]-p[j]) for i in range(60) for j in range(60) if segments[i]==segments[j]]
def solve(stride,slip):
 edges=[e for i in range(60) for e in [(i,i+1,stride/40),(i+1,i,0.)]]+[(0,60,stride),(60,0,-stride)]+[(i,j,slip+d) for i,j,d in pairs]
 y=np.zeros(61)
 for _ in range(62):
  changed=False
  for u,v,c in edges:
   if y[v]>y[u]+c+1e-8:y[v]=y[u]+c;changed=True
  if not changed:return y-y[0]
 return None
options=[]
for stride in np.arange(4.,20.01,.5):
 lo=0.;hi=15.
 for _ in range(15):
  mid=(lo+hi)/2
  if solve(stride,mid) is None:lo=mid
  else:hi=mid
 options.append((hi,float(stride)))
slip,stride=min(options);travel=solve(stride,slip+1e-5);travel=np.maximum.accumulate(travel);curve=travel/stride
raccoon_speed=8.523998129308822;runtime=stride/raccoon_speed;cycle=runtime*1.5
eye_y=[float(ns['eyes'](Image.open(W/f'key_{k}.png').convert('RGBA'))[:,1].mean()) for k in range(4)]
contact_y=(eye_y[0]+eye_y[2])/2
natural=[(contact_y-eye_y[k])*scale for k in [1,3]]
# Translate the whole sprite only, never individual body/leg pixels.
bob_offsets=[]
for i in range(60):
 half=0 if i<30 else 1
 correction=(natural[half]-1.5)/scale*np.sin(np.pi*(i%30)/30)**2
 bob_offsets.append([0.,float(correction)])
manifest=dict(version=14,species='fox',candidate_only=True,method='Four distinct alpha keys; whole-image dense RIFE selection; monotone bounded-step travel',stages={})
for age,growth in [('adult',1.),('baby',.65)]:
 ns['pack'](frames,W/(age+'.png'));ns['idle'].save(W/(age+'-idle.png'))
 manifest['stages'][age]=dict(file=age+'.png',idle_file=age+'-idle.png',count=60,columns=8,reference_height=197,cycle_seconds=cycle,authored_gait_timing=True,stride=stride/scale,source_key_count=4,gait='biped',root=[128,232],mean_speed_px_s=raccoon_speed*growth,travel_curve=curve.tolist(),travel_sample_mode='cel_hold',support_segments=segments,root_offsets=bob_offsets)
report=dict(key_order=[0,1,2,3],authored_cycle_seconds=cycle,frames=rows,raw_leg_metrics=[dict(screen_suspect=False) for _ in rows],hold_replacements={},dense_selection=selection,dense_interior_metrics=allmetrics,travel_canvas=(travel/scale).tolist(),travel_curve=curve.tolist(),support_handoffs=[24,39],reverse_travel=[],stride_fit=dict(stride=stride/scale,speed_adult=raccoon_speed,speed_baby=raccoon_speed*.65,method='minimax all-cel stance slip with nonnegative travel increments capped at 1.5 times mean'),travel_fit=dict(projected_slip_bound_px=slip,max_cel_step_px=float(np.diff(travel).max()),min_increment_px=float(np.diff(travel).min()),max_to_mean=float(np.diff(travel).max()/(stride/60)),stride_screen=stride,raccoon_speed_px_s=raccoon_speed),bob=dict(natural_pass_rise_px=natural,target_adult_rise_px=1.5,method='smooth whole-sprite vertical correction; no image warp'),support_monotone_lower_bound=dict(value_px=max((p[j]-p[i]) for i in range(60) for j in range(i,60) if segments[i]==segments[j]),witness=max(((p[j]-p[i]),i,j) for i in range(60) for j in range(i,60) if segments[i]==segments[j])[1:]),limitations=['Support drift target remains a measured quality gate, not assumed from fitting.'])
(W/'manifest.json').write_text(json.dumps(manifest,indent=2));(W/'build-report.json').write_text(json.dumps(report,indent=2));ns['review'](frames,W/'frames_adult.png')
for page in range(2):
 out=Image.new('RGB',(3072,1540),'#fff8ed');d=ImageDraw.Draw(out)
 for j in range(30):
  i=page*30+j;z=frames[i].crop((0,116,256,256)).resize((512,280),Image.Resampling.NEAREST);x=j%6*512;y=j//6*308;out.paste(z,(x,y+28),z);d.text((x+8,y+7),str(i),fill='black');d.line((x,y+28+234,x+511,y+28+234),fill='#789b83')
 out.save(W/f'legs_{page}.png')
print(json.dumps(dict(fit=report['travel_fit'],cycle=runtime,bob=report['bob']),indent=2))
