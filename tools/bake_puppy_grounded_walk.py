"""Stage whole-image puppy walk keys; never reconstruct individual limbs."""
import argparse,json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
import bake_wardrobe_v3 as bake

p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('--label',default='adult');p.add_argument('--columns',type=int,default=2);p.add_argument('--rows',type=int,default=2);p.add_argument('--toe-off',type=Path);p.add_argument('--prepare-only',action='store_true');p.add_argument('--stride',type=float,default=102);a=p.parse_args()
root=bake.ROOT;design=root/'design/puppy-grounded-walk-v1';dest=Path('D:/CodexAssetArchive/boksilboksil/puppy-grounded-walk-v1')/a.label;dest.mkdir(parents=True,exist_ok=True)
sheet=Image.open(a.source);old_spec=json.loads((root/'assets/walk-v14/puppy/manifest.json').read_text())['stages']['baby' if a.label=='baby' else 'adult']
old=Image.open(root/'assets/walk-v14/puppy'/old_spec['idle_file']).convert('RGBA')
def measure(im):
    mask=np.array(im)[:,:,3]>128;y,x=np.where(mask);top,bottom=int(y.min()),int(y.max());hy,hx=np.where(mask[top:round(top+(bottom-top)*.42)])
    pixels=np.array(im)
    dark=(pixels[:,:,:3].max(axis=2)<60)&mask
    candidates=[]
    for sy,sx in zip(*np.where(dark)):
        if not dark[sy,sx]: continue
        pending=[(int(sy),int(sx))];dark[sy,sx]=False;points=[]
        while pending:
            py,px=pending.pop();points.append((py,px))
            for dy,dx in [(1,0),(-1,0),(0,1),(0,-1)]:
                ny,nx=py+dy,px+dx
                if 0<=ny<im.height and 0<=nx<im.width and dark[ny,nx]:
                    dark[ny,nx]=False;pending.append((ny,nx))
        ys,xs=np.array(points).T;w=xs.max()-xs.min()+1;h=ys.max()-ys.min()+1
        cx=float(xs.mean());cy=float(ys.mean())
        if len(points)>im.width**2*.0003 and w*.95<h<w*2.2 and cx>im.width*.45 and top+(bottom-top)*.15<cy<top+(bottom-top)*.63 and len(points)<im.width**2*.018:
            candidates.append((len(points),cx,cy))
    eyes=sorted(sorted(candidates,reverse=True)[:2],key=lambda item:item[1])
    assert len(eyes)==2,(im.size,candidates)
    return dict(top=top,bottom=bottom,height=bottom-top+1,head_x=float((hx.min()+hx.max())/2),eye_x=(eyes[0][1]+eyes[1][1])/2,eye_span=eyes[1][1]-eyes[0][1])
oldm=measure(old);keys=[];metrics=[]
for i in range(a.columns*a.rows):
    cell=sheet.crop((round(i%a.columns*sheet.width/a.columns),round(i//a.columns*sheet.height/a.rows),round((i%a.columns+1)*sheet.width/a.columns),round((i//a.columns+1)*sheet.height/a.rows)))
    # Generated sheets may be 1536x1024 while assembled originals use 627px
    # cells. Normalize the full cel before reusing body registration for clothes.
    cell=cell.resize((627,627),Image.Resampling.LANCZOS)
    cel=bake.key_generated(cell);keys.append(cel);metrics.append(measure(cel))
if a.toe_off:
    toes=Image.open(a.toe_off)
    for index,position in [(1,4),(0,1)]:
        cel=bake.key_generated(toes.crop((round(index*toes.width/2)+4,4,round((index+1)*toes.width/2)-4,toes.height-4)).resize((627,627),Image.Resampling.LANCZOS))
        keys.insert(position,cel);metrics.insert(position,measure(cel))
scale=oldm['height']/float(np.median([m['height'] for m in metrics]));registered=[]
for i,(im,m) in enumerate(zip(keys,metrics)):
    # Match the original face using the eye pair; clothing/berets must not
    # affect character scale. This is offline whole-cel registration only.
    scale=oldm['height']/m['height'] if a.label=='baby' else oldm['eye_span']/m['eye_span']
    scaled=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS)
    # Whole-cel registration, measured from supporting front paws, not a limb rig.
    dx=([0,.25,.5,1,4,4.25,4.5,5] if len(keys)==8 else ([0,.5,1,4,4.5,5] if len(keys)==6 else [0,1,4,5]))[i]
    canvas=Image.new('RGBA',(256,256));canvas.alpha_composite(scaled,(round(oldm['eye_x']-m['eye_x']*scale+dx-10),round(232-m['bottom']*scale)))
    canvas.save(dest/f'key-{i}.png');registered.append(canvas)
cols=4 if len(keys)==8 else a.columns
contact=Image.new('RGB',(256*cols,280*2),'#fff8ef');d=ImageDraw.Draw(contact)
for i,im in enumerate(registered):
    x=i%cols*256;y=i//cols*280;contact.paste(im,(x,y),im);d.line((x,y+233,x+255,y+233),fill='#938b78');d.text((x+8,y+260),f'key {i}',fill='black')
contact.save(dest/'keys-contact.png')
(dest/'registration.json').write_text(json.dumps(dict(scale=scale,reference_height=old_spec['reference_height'],source=str(a.source),metrics=metrics),indent=2))
print(dest,flush=True)
if a.prepare_only:raise SystemExit()
phases=[0,6,12,24,30,36,42,54,60] if len(keys)==8 else ([0,12,24,30,42,54,60] if len(registered)==6 else [0,24,30,54,60])
frames=[]
def sole_x(im,expected):
    mask=np.asarray(im)[:,:,3]>160
    lo,hi=max(0,round(expected-20)),min(256,round(expected+21))
    # Find the sole close to its predicted center. A broad box can accidentally
    # choose the lower NEAR paw when tracking the FAR paw on the depth lane.
    yy,xx=np.where(mask[214:240,max(0,round(expected-6)):min(256,round(expected+7))]);bottom=int(yy.max()+214)
    on=np.any(mask[bottom-2:bottom+1,lo:hi],axis=0)
    edges=np.diff(np.r_[False,on,False].astype(int));runs=list(zip(np.where(edges==1)[0],np.where(edges==-1)[0]))
    run=min(runs,key=lambda r:abs(lo+(r[0]+r[1]-1)/2-expected))
    return lo+(run[0]+run[1]-1)/2,bottom
# Optical flow is not linear in foot position. Select dense inbetweens by
# planted-paw displacement so visual contact follows linear desktop travel.
# This changes frame sampling only, never splits or paints a limb.
contacts=[(193,172),(172,152),(152,142),(210,190),(190,170),(170,160)] if len(keys)==6 else [(193,152),(152,142),(210,170),(170,160)]
retiming=[]
for i,im in enumerate(registered):
    n=phases[i+1]-phases[i]
    if len(keys)==8:
        frames+=bake.interpolate(im,registered[(i+1)%len(registered)],n,dest/'flow-eight'/str(i))
        continue
    dense=bake.interpolate(im,registered[(i+1)%len(registered)],120,dest/('dense-six' if len(keys)==6 else 'dense-flow')/str(i),endpoint=True)
    guess0,guess1=contacts[i]
    x0,_=sole_x(dense[0],guess0);x1,_=sole_x(dense[-1],guess1)
    measured=np.array([sole_x(f,guess0+(guess1-guess0)*j/120)[0] for j,f in enumerate(dense)])
    monotonic=np.minimum.accumulate(measured)
    selected=[];previous=-1
    for j in range(n):
        wanted=x0+(x1-x0)*j/n
        start=previous+1;stop=121-(n-j-1)
        k=round(j*120/n) if len(keys)==6 else (0 if j==0 else start+int(np.argmin(np.abs(monotonic[start:stop]-wanted))))
        frames.append(dense[k]);selected.append(k);previous=k
    retiming.append(dict(interval=i,from_x=x0,to_x=x1,selected=selected))
(dest/'contact-retiming.json').write_text(json.dumps(retiming,indent=2))
atlas=Image.new('RGBA',(2048,2048));review=Image.new('RGB',(1280,768),'#fff8ef')
for i,im in enumerate(frames):
    box=im.getbbox();assert box and min(box[:2])>0 and max(box[2:])<256,(i,box)
    atlas.paste(im,(i%8*256,i//8*256));thumb=im.resize((128,128));review.paste(thumb,(i%10*128,i//10*128),thumb)
atlas.save(dest/'walk.png');review.save(dest/'all-60.png')
spec=dict(file=f'{a.label}-grounded-v1.png',idle_file=old_spec['idle_file'],count=60,columns=8,reference_height=old_spec['reference_height'],cycle_seconds=2.7,stride=a.stride,source_key_count=len(keys),key_phases=phases[:-1],gait='quadruped',root=[128,232])
(dest/'spec.json').write_text(json.dumps(spec,indent=2))
print('PUPPY_GROUNDED_STAGED',a.label,len(frames),len({hashlib.sha256(f.tobytes()).hexdigest() for f in frames}),flush=True)
