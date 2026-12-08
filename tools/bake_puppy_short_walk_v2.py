"""Low, short-paw whole-character walk. No limb reconstruction or tint animation."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
import bake_wardrobe_v3 as bake

p=argparse.ArgumentParser();p.add_argument('--label',choices=['adult','baby','vest','knit','apron'],required=True);a=p.parse_args()
source=bake.ROOT/'design/puppy-short-walk-v2'/f'{a.label}-source.png'
dest=Path('D:/CodexAssetArchive/boksilboksil/puppy-short-walk-v2')/a.label;dest.mkdir(parents=True,exist_ok=True)
sheet=Image.open(source)
spec=json.loads((bake.ROOT/'assets/walk-v14/puppy/manifest.json').read_text())['stages']['baby' if a.label=='baby' else 'adult']
old=Image.open(bake.ROOT/'assets/walk-v14/puppy'/spec['idle_file']).convert('RGBA')
raw=[]
# The generated sheet contains repeated phases. Use one complete alternating
# cycle: near contact -> near support -> far contact -> near low return.
for index in [0,2,3,1]:
    cel=sheet.crop((round(index*sheet.width/4),0,round((index+1)*sheet.width/4),round(sheet.height/2)))
    raw.append(bake.key_generated(cel.resize((512,512),Image.Resampling.LANCZOS)))
def eye_pair(im):
    rgb=np.array(im);mask=(rgb[:,:,:3].max(axis=2)<65)&(rgb[:,:,3]>180);items=[]
    for sy,sx in zip(*np.where(mask)):
        if not mask[sy,sx]:continue
        stack=[(int(sy),int(sx))];mask[sy,sx]=False;points=[]
        while stack:
            y,x=stack.pop();points.append((y,x))
            for dy,dx in [(1,0),(-1,0),(0,1),(0,-1)]:
                yy,xx=y+dy,x+dx
                if 0<=yy<im.height and 0<=xx<im.width and mask[yy,xx]:mask[yy,xx]=False;stack.append((yy,xx))
        ys,xs=np.array(points).T;w=xs.max()-xs.min()+1;h=ys.max()-ys.min()+1
        if im.width**2*.0003<len(points)<im.width**2*.018 and .9*w<h<2.3*w and xs.mean()>im.width*.45 and ys.mean()<im.height*.7:
            items.append((len(points),float(xs.mean()),float(ys.mean())))
    pair=sorted(sorted(items,reverse=True)[:2],key=lambda q:q[1]);assert len(pair)==2,(im.size,items)
    return ((pair[0][1]+pair[1][1])/2,pair[1][1]-pair[0][1])
old_eye=eye_pair(old);eyes=[eye_pair(c) for c in raw]
heights=[c.getbbox()[3]-c.getbbox()[1] for c in raw]
scale=(old.getbbox()[3]-old.getbbox()[1])/float(np.median(heights))
if a.label in ['vest','knit','apron']:
    calibration=json.loads((dest.parent/'adult/calibration.json').read_text())
    scale=calibration['eye_span']/float(np.median([e[1] for e in eyes]))
keys=[]
for im,eye in zip(raw,eyes):
    box=im.getbbox();c=Image.new('RGBA',(256,256));scaled=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS)
    c.alpha_composite(scaled,(round(old_eye[0]-eye[0]*scale-5),round(233-box[3]*scale)))
    assert c.getbbox()[0]>1 and c.getbbox()[2]<255
    keys.append(c)
(dest/'calibration.json').write_text(json.dumps({'scale':scale,'eye_span':float(np.median([e[1] for e in eyes]))*scale,'source':str(source),'indices':[0,2,3,1]},indent=2))
phases=[0,18,30,48,60];frames=[]
for i,key in enumerate(keys):
    key.save(dest/f'key-{i}.png')
    frames+=bake.interpolate(key,keys[(i+1)%4],phases[i+1]-phases[i],dest/'flow'/str(i))
atlas=Image.new('RGBA',(2048,2048));contact=Image.new('RGB',(1280,768),'#fff8ef')
for i,im in enumerate(frames):
    box=im.getbbox();assert box and min(box[:2])>0 and max(box[2:])<256,(a.label,i,box)
    atlas.paste(im,(i%8*256,i//8*256));small=im.resize((128,128));contact.paste(small,(i%10*128,i//10*128),small)
atlas.save(dest/'walk.png');contact.save(dest/'all-60.png')
spec.update(file=f'{a.label}-short-v2.png',cycle_seconds=2.7,stride=48.0 if a.label!='baby' else 43.0,source_key_count=4,key_phases=phases[:-1],revision='short-cream-paws-v2')
(dest/'spec.json').write_text(json.dumps(spec,indent=2))
print('SHORT_PUPPY_STAGED',a.label,'60 frames',flush=True)
