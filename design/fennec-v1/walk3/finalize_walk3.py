
# Finalize the direct four-key candidate. No invented limb pixels or root x drift.
from pathlib import Path
import numpy as np,json,csv,hashlib,sys
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).resolve().parent;W=P/'build'
ns={'__file__':str(P/'build_walk3.py')};exec((P/'build_walk3.py').read_text().split('sheet=Image.open(P/')[0],ns)
guided='--guided' in sys.argv
G=P/'guided' if guided else W
raw=[Image.open(G/f'raw_{i:02d}.png').convert('RGBA') for i in range(60)]
guidance=json.loads((G/'guided.json').read_text()) if guided else {}
if guided:(W/'key_order.json').write_text(json.dumps(guidance['order']))
metrics=[ns['leg_metric'](c) for c in raw]
for i,(c,r) in enumerate(zip(raw,metrics)):
 t=i%15/15;k=i//15;a=np.array(c).astype(float)
 r['faint_brown_excess']=r['leg_faint_brown_pixels']-((1-t)*metrics[k*15]['leg_faint_brown_pixels']+t*metrics[((k+1)%4)*15]['leg_faint_brown_pixels'])
 # RIFE purple contamination is opaque, hence must not depend only on alpha.
 roi=a[190:235,80:178];r['lower_magenta_pixels']=int(((roi[:,:,0]-roi[:,:,1]>45)&(roi[:,:,2]-roi[:,:,1]>25)&(roi[:,:,3]>230)).sum())
 r['screen_suspect']=bool(r['faint_brown_excess']>70)
for i,r in enumerate(metrics):
 t=i%15/15;k=i//15
 r['magenta_excess']=r['lower_magenta_pixels']-((1-t)*metrics[k*15]['lower_magenta_pixels']+t*metrics[((k+1)%4)*15]['lower_magenta_pixels'])
 r['screen_suspect']=r['screen_suspect'] or (r['magenta_excess']>40 and not guided)
reject={i for i,r in enumerate(metrics) if r['screen_suspect']}
# Visual review additionally catches the blend into/out of the foot silhouette.

if guided:reject.update([7,8,9,10,11,21,22,23,24,36,37,38,39,40,51,52,53,54])
reject-=set(range(0,60,15))
for i,m in enumerate(metrics):
 m['auto_suspect']=m['screen_suspect'];m['visual_review_suspect']=i in reject
 m['screen_suspect']=m['auto_suspect'] or m['visual_review_suspect']
holds={i:min(set(range(60))-reject,key=lambda j:(min(abs(i-j),60-abs(i-j)),j)) for i in sorted(reject)}
walk=[raw[holds.get(i,i)].copy() for i in range(60)]
def candidates(c):
 a=np.array(c)[:,:,3]>=128; result=[]
 # Separate bottom silhouettes, not arbitrary left/right half boxes.
 band=a[223:235,75:180].any(0);edges=np.diff(np.r_[False,band,False].astype(int))
 for l,h in zip(np.where(edges==1)[0]+75,np.where(edges==-1)[0]+75):
  yy,xx=np.where(a[215:235,l:h]);sole=int(yy.max()+215)
  y,x=np.where(a[max(215,sole-3):sole+1,l:h]);result.append([float(l+x.mean()),sole])
 return result
ends=[candidates(walk[i]) for i in [0,30]]
front=np.mean([max(v[0] for v in z) for z in ends]);rear=np.mean([min(v[0] for v in z) for z in ends])
points=[]
for i,c in enumerate(walk):
 u=(i%30)/30;expected=front+(rear-front)*u;opts=candidates(c)
 best=min(opts,key=lambda v:abs(v[0]-expected));points.append(best)
if guided:
 points=[]
 for i in range(60):
  im=Image.open(G/f'support_{holds.get(i,i):02d}.png');aa=np.array(im)[:,:,3]>=128;yy,xx=np.where(aa);bottom=int(yy.max());yy,xx=np.where(aa[bottom-3:bottom+1]);points.append([float(xx.mean()),bottom])
x=np.array(points)[:,0];t=np.arange(60)%30/60
slope=-sum(np.dot(t[k:k+30]-t[k:k+30].mean(),x[k:k+30]-x[k:k+30].mean()) for k in [0,30])/sum(np.dot(t[k:k+30]-t[k:k+30].mean(),t[k:k+30]-t[k:k+30].mean()) for k in [0,30])
stride=float(guidance["stride"]) if guided else max(.001,float(slope));scale=81.84/197;cycle=2.2
if stride*scale/(cycle/1.5)>30:cycle=stride*scale/24*1.5
speed=stride*scale/(cycle/1.5)
offsets=[[float(guidance["front"]-stride*(i%30)/60-points[i][0]),float(231-points[i][1])] for i in range(60)] if guided else [[0,0] for _ in range(60)]
rows=[]
for i,c in enumerate(walk):
 a=np.array(c);alpha=a[:,:,3];inside=np.array(Image.fromarray(((alpha>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0
 rows.append(dict(frame=i,held=i in holds,hold_source=holds.get(i,i),pixel_md5=hashlib.md5(c.tobytes().hex().encode()).hexdigest(),interior_translucent=int(((alpha>12)&(alpha<230)&inside).sum()),support_source=points[i],support_candidates=candidates(c),raw_screen_suspect=metrics[i]['screen_suspect']))
manifest=dict(version=14,species='fox',candidate_only=True,quality_status='Guided candidate: GPU support-slip validation pending' if guided else 'Direct candidate',method='Eye normalization; support/swing root-and-sole RIFE registration; measured continuous stride; no travel_curve' if guided else 'Direct RIFE continuous stride',stages={})
for age,growth in [('adult',1.0),('baby',.65)]:
 ns['pack'](walk,W/(age+'.png'));ns['idle'].save(W/(age+'-idle.png'))
 manifest['stages'][age]=dict(file=age+'.png',idle_file=age+'-idle.png',count=60,columns=8,reference_height=197,cycle_seconds=cycle,stride=stride,source_key_count=4,gait='biped',root=[128,232],mean_speed_px_s=speed*growth,root_offsets=offsets)
(W/'manifest.json').write_text(json.dumps(manifest,indent=2))
report=dict(registration="support/swing RIFE layers; foot masks; connected roots; static per-cel sole alignment" if guided else "direct",root_offsets=offsets,key_order=guidance["order"] if guided else json.loads((W/"key_order.json").read_text()),authored_cycle_seconds=cycle,frames=rows,raw_leg_metrics=metrics,hold_replacements=holds,stride_fit=dict(stride=stride,speed_adult=speed,speed_baby=speed*.65,front=front,rear=rear,method='least squares grounded paw landmarks against continuous phase; support identity follows front-to-rear anatomical expectation'),limitations=['Support landmarks come from independently registered support-layer alpha masks; holds are exact cels with static root alignment. GPU verification is separate.' if guided else 'Direct RIFE support correspondence is ambiguous.'])
(W/'build-report.json').write_text(json.dumps(report,indent=2))
if guided:ns['ground']=232
ns['review'](walk,W/'frames_adult.png',holds=holds)
for page in range(2):
 out=Image.new('RGB',(3072,1540),'#fff8ed');d=ImageDraw.Draw(out)
 for j in range(30):
  i=page*30+j;c=walk[i].crop((0,116,256,256)).resize((512,280),Image.Resampling.NEAREST);xx=j%6*512;yy=j//6*308;out.paste(c,(xx,yy+28),c);d.text((xx+8,yy+7),str(i)+(' H <- '+str(holds[i]) if i in holds else ''),fill='black');d.line((xx,yy+28+(ns['ground']-116)*2,xx+511,yy+28+(ns['ground']-116)*2),fill='#789b83')
 out.save(W/f'legs_{page}.png')
print(json.dumps(dict(stride=stride,speed=speed,holds=holds,estimated_slip=[float(np.ptp(x[k:k+30]+np.array(offsets)[k:k+30,0]+stride*t[k:k+30])*scale) for k in [0,30]]),indent=2))
