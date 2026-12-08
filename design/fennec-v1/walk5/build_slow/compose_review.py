"""Annotate GPU captures; no sprite synthesis or interpolation."""
from pathlib import Path
import json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent
data=json.loads((P/'render_metadata.json').read_text(encoding='utf-8'))
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
def panel(record,label='',scale=2):
 im=Image.open(P/record['file']).convert('RGBA')
 bg=Image.new('RGBA',im.size,'#fff8ed');bg.alpha_composite(im)
 bg=bg.convert('RGB').resize((320*scale,224*scale),Image.Resampling.NEAREST)
 out=Image.new('RGB',(320*scale,224*scale+34),'#fff8ed');out.paste(bg,(0,34));d=ImageDraw.Draw(out)
 d.line((0,34+190*scale,320*scale-1,34+190*scale),fill='#789b83')
 text=label or f"f{record['frame']:03d}  x={record['feet_x']:.2f}  cel={record['cel']:02d}  {record['action']}"
 d.text((8,7),text,font=font,fill='#302820')
 return out
def sheet(records,path,cols=10,labels=None):
 cells=[panel(r,labels[i] if labels else '') for i,r in enumerate(records)]
 w,h=cells[0].size;out=Image.new('RGB',(w*cols,h*math.ceil(len(cells)/cols)),'#fff8ed')
 for i,c in enumerate(cells):out.paste(c,(i%cols*w,i//cols*h))
 out.save(P/path)

fox=data['fox'];raccoon=data['raccoon'];sheet(fox['frames'][:60],'walk_fox_strip.png')
sheet(data['motion_cels'],'motion_strip.png')
stop=fox['stop_frame'];sheet(fox['frames'][stop-3:stop+3],'stop.png',6)
sheet(data['emotions'],'emotions_ingame.png',4,labels=[r['kind'] for r in data['emotions']])
if 'emotions_baby' in data:sheet(data['emotions_baby'],'emotions_baby_ingame.png',4,labels=[r['kind'] for r in data['emotions_baby']])
if 'warp_legs' in data:
 legs=Image.new('RGB',(6*512,5*308),'#fff8ed');draw=ImageDraw.Draw(legs)
 for j,r in enumerate(data['warp_legs']):
  im=Image.open(P/r['file']).convert('RGBA').crop((32,84,288,224)).resize((512,280),Image.Resampling.NEAREST)
  x=j%6*512;y=j//6*308;legs.paste(im,(x,y+28),im)
  draw.text((x+6,y+5),f"cel {r['cel']} whole-image RIFE + travel table",font=font,fill='#302820')
  draw.line((x,y+28+212,x+511,y+28+212),fill='#789b83')
 legs.save(P/'warp_legs.png')
frames=[]
for i,a in enumerate(fox['frames']):
 b=raccoon['frames'][min(i,len(raccoon['frames'])-1)]
 left=panel(a,f"FOX f{i:03d}  x={a['feet_x']:.2f}  {a['action']}")
 right=panel(b,f"RACCOON f{b['frame']:03d}  x={b['feet_x']:.2f}  {b['action']}")
 frame=Image.new('RGB',(left.width*2,left.height));frame.paste(left,(0,0));frame.paste(right,(left.width,0));frames.append(frame)
# GIF has 10ms ticks: 30/30/40ms preserves 30fps average; no in-between images.
frames[0].save(P/'fox_vs_raccoon.gif',save_all=True,append_images=frames[1:],duration=[30 if i%3<2 else 40 for i in range(len(frames))],loop=0,optimize=False,disposal=2)

tracks={}
for name in ['fox','fox_baby','raccoon']:
 records=data[name]['frames'];result=[];previous=None;origins={};ranges={}
 for r in records:
  # Authored support identity: fox screen-left first half, raccoon right.
  side=('left' if r['phase']<.5 else 'right') if name.startswith('fox') else ('right' if r['phase']<.5 else 'left')
  if name.startswith('fox'):side='segment_'+str(r['support_segment'])
  if r['action']=='idle':side='both'
  key=(r['cycle'],side);feet={}
  alpha=np.array(Image.open(P/r['file']).convert('RGBA'))[:,:,3]
  for s in ['left','right']:
   x,y=r[s+'_screen'];lo=max(0,round(x)-5);hi=min(alpha.shape[1],round(x)+6);top=max(0,round(y)-3);bottom=min(alpha.shape[0],round(y)+3)
   yy,xx=np.where(alpha[top:bottom,lo:hi]>=128)
   raster=None
   if len(yy):
    sole=yy.max();xs=xx[yy>=sole-1]+lo;raster=float(xs.mean())
   feet[s]=dict(projected_x=x,projected_y=y,gpu_alpha_sole_x=raster)
  x=None if side=='both' else (r['support_screen'][0] if name.startswith('fox') else feet[side]['projected_x'])
  slip=None
  if x is not None:
   origins.setdefault(key,x);ranges.setdefault(key,[]).append(x)
   if previous and previous['support']==side and previous['cycle']==r['cycle']:slip=x-previous['support_screen_x']
  entry=dict(frame=r['frame'],time=r['time'],cel=r['cel'],cycle=r['cycle'],action=r['action'],feet_x=r['feet_x'],support=side,support_screen_x=x,support_slip_step_px=slip,support_displacement_since_stance_start_px=None if x is None else x-origins[key],feet=feet)
  result.append(entry);previous=entry
 tracks[name]=dict(frames=result,stop_frame=data[name]['stop_frame'],completed_cycles=data[name]['completed_cycles'],max_abs_support_step_px=max(abs(r['support_slip_step_px'] or 0) for r in result),stance_ranges=[dict(cycle=k[0],support=k[1],range_px=max(v)-min(v)) for k,v in ranges.items()])
report=dict(units='native screen pixels, before 2x review magnification',method=data['metadata']['support_method'],raster_check='GPU alpha sole centroid within +/-5px x and +/-3px y of projected paw landmark; low-resolution confirmation, not optical-flow tracking',limitations=['Support labels follow authored phase, not force/contact sensing.','Paw deformation and source ROI ambiguity contribute to measured slip.','Continuous travel; fox support landmarks are selected grounded silhouettes with front-to-rear correspondence prior; switches may expose incorrect RIFE anatomical matching.','At idle both feet are reported; stance deltas reset at support switches/cycle boundaries.'],pck_provenance=json.loads((P/'provenance.json').read_text(encoding='utf-8')),tracks=tracks)
(P/'foot_track.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({n:dict(frames=len(tracks[n]['frames']),stop=tracks[n]['stop_frame'],max_step=tracks[n]['max_abs_support_step_px'],max_stance_range=max(x['range_px'] for x in tracks[n]['stance_ranges'])) for n in tracks},indent=2))
