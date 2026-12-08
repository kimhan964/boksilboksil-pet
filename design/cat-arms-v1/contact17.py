from prepare17 import *
def sole(im,side):
 a=np.array(im)[...,3];lo,hi=(78,127) if side==0 else (135,177);roi=a[210:240,lo:hi];ys,xs=np.where(roi>=128);y=int(ys.max()+210);xx=np.where(a[y:y+1,lo:hi].max(0)>=128)[0]+lo
 return np.array([float(xx.mean()),float(y)]),[int(xx.min()),int(xx.max()+1)]
def deform(im,shifts):
 a=np.array(im).astype(float)/255;a[...,:3]*=a[...,3:4];yy,xx=np.indices(a.shape[:2],dtype=float)
 # The torso and both forepaws above the ankle band stay pixel-identical.
 def field(x,y):
  t=np.clip((y-212)/17,0,1);t=t*t*(3-2*t)
  return t*(shifts[0]*np.exp(-((x-105)/25)**4)+shifts[1]*np.exp(-((x-153)/25)**4))
 forward=xx+field(xx,yy)
 for _ in range(20):
  if np.diff(forward,axis=1).min()>.05:break
  shifts=shifts*.9;forward=xx+field(xx,yy)
 sx=np.array([np.interp(np.arange(256),forward[y],np.arange(256)) for y in range(256)])
 sx=np.clip(sx,0,255);x0=np.floor(sx).astype(int);x1=np.minimum(255,x0+1);w=sx-x0
 out=a[yy.astype(int),x0]*(1-w[...,None])+a[yy.astype(int),x1]*w[...,None];out[...,:3]/=np.maximum(out[...,3:4],1e-8);out=np.rint(np.clip(out,0,1)*255).astype(np.uint8);out[:212]=np.array(im)[:212];return Image.fromarray(out)
def make(age,stride):
 frames=[Image.open(B/'banks/walk'/(str(i)+'.png')).convert('RGBA') for i in range(60)];centers=[np.median([sole(im,s)[0][0] for im in frames]) for s in [0,1]];rows=[];dest=B/'contact'/age;dest.mkdir(parents=True,exist_ok=True)
 for i,im in enumerate(frames):
  goals=[centers[0]+stride*((i if i<30 else 60-i)/60-.25),centers[1]+stride*(.25-(i if i<30 else 60-i)/60)];shift=np.array(goals)-np.array([sole(im,s)[0][0] for s in [0,1]])
  for _ in range(5):
   shift=np.clip(shift,-17,17);out=deform(im,shift);err=np.array(goals)-np.array([sole(out,s)[0][0] for s in [0,1]]);shift+=err*.65
  side=1 if i<30 else 0;point,roi=sole(out,side);out.save(dest/(str(i)+'.png'));rows.append({'cel':i,'side':side,'point':point.tolist(),'roi':roi,'shift':shift.tolist(),'root_offset':[0,float(232-point[1])],'phase':i/60})
 report={'age':age,'stride':stride,'frames':rows,'source_upper_rows_unchanged':212,'max_shift':max(abs(x) for r in rows for x in r['shift'])};(dest/'contact.json').write_text(json.dumps(report,indent=2));return report
if __name__=='__main__':
 m=json.loads((BASE/'main/assets/walk-v14/cat/manifest.json').read_text());ref=m['stages']['adult']['reference_height']
 for age,s in m['stages'].items():
  scale=s['reference_height']/ref;r=make(age,s['stride']/scale);print(age,'max ankle warp',r['max_shift'],flush=True)
 frames=[Image.open(B/'contact/adult'/(str(i)+'.png')) for i in range(60)];out=Image.new('RGB',(2048,280*8),'#fff8ee');d=ImageDraw.Draw(out)
 for i,im in enumerate(frames):x=i%8*256;y=i//8*280;out.paste(im,(x,y+20),im);d.text((x+5,y+3),str(i),fill='black');d.line((x,y+252,x+255,y+252),fill='#789b83')
 out.save(B/'review_walk_contact.png')
