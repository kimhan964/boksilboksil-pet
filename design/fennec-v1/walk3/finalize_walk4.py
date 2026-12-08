"""Ordinary whole-image RIFE only; travel is measured from grounded sole pixels."""
from pathlib import Path
import json,hashlib,numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;W=P/'build2'
ns={'__file__':str(P/'build_walk4.py')};exec((P/'build_walk4.py').read_text().split('sheet=Image.open(P/')[0],ns)
raw=[Image.open(W/f'raw_{i:02d}.png').convert('RGBA') for i in range(60)];metrics=[ns['leg_metric'](c) for c in raw]
for i,r in enumerate(metrics):
 t=i%15/15;k=i//15;r['faint_brown_excess']=r['leg_faint_brown_pixels']-((1-t)*metrics[k*15]['leg_faint_brown_pixels']+t*metrics[((k+1)%4)*15]['leg_faint_brown_pixels']);r['auto_suspect']=r['faint_brown_excess']>90
 alpha=np.array(raw[i])[:,:,3];inner=np.array(Image.fromarray(((alpha>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0
 r['interior_translucent']=int(((alpha>12)&(alpha<230)&inner).sum());r['auto_suspect']=r['auto_suspect'] or r['interior_translucent']>20
# Reviewed interpolation ghosts, including both entry/exit of the raised right foot.
reject={i for i,r in enumerate(metrics) if r['auto_suspect']}|{7,8,22,23,36,37,38,39,40,51,52,53,54}
reject-=set(range(0,60,15));holds={i:min(set(range(60))-reject,key=lambda j:(min(abs(i-j),60-abs(i-j)),j)) for i in sorted(reject)}
walk=[raw[holds.get(i,i)] for i in range(60)]
for i,m in enumerate(metrics):m.update(visual_review_suspect=i in reject,screen_suspect=i in reject)
def paws(c):
 a=np.array(c)[:,:,3]>=128;line=a[230:235,75:180].any(0);e=np.diff(np.r_[False,line,False].astype(int));result=[]
 for l,h in zip(np.where(e==1)[0]+75,np.where(e==-1)[0]+75):
  yy,xx=np.where(a[230:235,l:h])
  if len(xx)<5:continue
  bottom=int(230+yy.max());yy,xx=np.where(a[max(230,bottom-3):bottom+1,l:h]);result.append(dict(x=float(l+xx.mean()),y=bottom,lo=int(l),hi=int(h),side='left' if l+xx.mean()<120 else 'right'))
 assert result
 return result
points=[];segments=[];segment=0;previous=None
for i,c in enumerate(walk):
 options=paws(c)
 # Keep the front support through BR, use the newly grounded rear silhouette at
 # contact return; TR makes the right foot unavailable, so select the actual sole.
 preferred='left' if (27<=i<30 or i>=39) else 'right'
 selected=next((x for x in options if x['side']==preferred),max(options,key=lambda z:z['y']))
 if previous is not None and (selected['side']!=previous['side'] or i==30):segment+=1
 points.append(selected);segments.append(segment);previous=selected
travel=[0.]
for i in range(1,60):travel.append(travel[-1]+(points[i-1]['x']-points[i]['x'] if segments[i]==segments[i-1] else 0.))
end=min(paws(walk[0]),key=lambda q:q['x']);travel.append(travel[-1]+points[-1]['x']-end['x'])
stride=travel[-1];assert stride>0,travel
scale=81.84/197;runtime=stride*scale/24.;cycle=runtime*1.5;curve=[v/stride for v in travel]
rows=[]
for i,c in enumerate(walk):
 a=np.array(c);al=a[:,:,3];inside=np.array(Image.fromarray(((al>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0
 rows.append(dict(frame=i,held=i in holds,hold_source=holds.get(i,i),pixel_md5=hashlib.md5(c.tobytes().hex().encode()).hexdigest(),interior_translucent=int(((al>12)&(al<230)&inside).sum()),support_source=[points[i]['x'],points[i]['y']],support_bounds=[points[i]['lo'],points[i]['hi']],support_segment=segments[i],support_side=points[i]['side'],raw_screen_suspect=metrics[i]['screen_suspect']))
manifest=dict(version=14,species='fox',candidate_only=True,method='Unwarped whole-image RIFE [0,3,0,1]; exact neighbor holds; measured cel-step travel',stages={})
for age,growth in [('adult',1.),('baby',.65)]:
 ns['pack'](walk,W/(age+'.png'));ns['idle'].save(W/(age+'-idle.png'))
 manifest['stages'][age]=dict(file=age+'.png',idle_file=age+'-idle.png',count=60,columns=8,reference_height=197,cycle_seconds=cycle,authored_gait_timing=True,stride=stride,source_key_count=4,gait='biped',root=[128,232],mean_speed_px_s=24*growth,travel_curve=curve,travel_sample_mode='cel_hold',support_segments=segments)
(W/'manifest.json').write_text(json.dumps(manifest,indent=2))
negative=[dict(cel=i,delta_canvas=travel[i+1]-travel[i]) for i in range(60) if travel[i+1]<travel[i]-1e-8]
report=dict(key_order=[0,3,0,1],authored_cycle_seconds=cycle,frames=rows,raw_leg_metrics=metrics,hold_replacements=holds,travel_canvas=travel,travel_curve=curve,support_handoffs=[i for i in range(1,60) if segments[i]!=segments[i-1]],reverse_travel=negative,stride_fit=dict(stride=stride,speed_adult=24,speed_baby=15.6,method='sum of measured previous sole x minus current sole x; zero delta at actual grounded support handoffs'),limitations=['The input stance reverses direction in some cels; exact foot locking therefore includes backward root steps. No clamping or hidden image/root-offset correction.','Motion is sampled at the same cel as the sprite; linear interpolation would slide a held sprite between cels.'])
(W/'build-report.json').write_text(json.dumps(report,indent=2));ns['review'](walk,W/'frames_adult.png',holds=holds)
for page in range(2):
 out=Image.new('RGB',(3072,1540),'#fff8ed');d=ImageDraw.Draw(out)
 for j in range(30):
  i=page*30+j;c=walk[i].crop((0,116,256,256)).resize((512,280),Image.Resampling.NEAREST);x=j%6*512;y=j//6*308;out.paste(c,(x,y+28),c);d.text((x+8,y+7),str(i)+(' H <- '+str(holds[i]) if i in holds else ''),fill='black');d.line((x,y+28+234,x+511,y+28+234),fill='#789b83')
 out.save(W/f'legs_{page}.png')
print(json.dumps(dict(stride=stride,runtime_cycle=runtime,holds=holds,handoffs=report['support_handoffs'],reverse_canvas=sum(-x['delta_canvas'] for x in negative)),indent=2))
