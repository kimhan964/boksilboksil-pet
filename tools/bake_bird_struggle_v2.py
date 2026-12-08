"""Insert generated whole-character inbetweens; preserve four original endpoints."""
import argparse,json
from pathlib import Path
import numpy as np
from PIL import Image
import bake_wardrobe_v3 as bake
p=argparse.ArgumentParser();p.add_argument('--species',required=True);p.add_argument('--style',required=True);a=p.parse_args()
design=bake.ROOT/'design/wardrobe-v3/limb-audit-v2'
dest=Path('D:/CodexAssetArchive/boksilboksil/bird-struggle-v2')/a.species/a.style;dest.mkdir(parents=True,exist_ok=True)
ref=Image.open(design/f'{a.species}-{a.style}-reference.png').convert('RGBA')
old=[ref.crop((i*256,0,(i+1)*256,256)) for i in range(4)]
source=Image.open(design/f'{a.species}-{a.style}-generated.png')
raw=[]
for i in [1,3,5,7]:
    raw.append(bake.key_generated(source.crop((round(i%4*source.width/4),round(i//4*source.height/2),round((i%4+1)*source.width/4),round((i//4+1)*source.height/2)))))
# One size calibration per entire bank, not per cel. Match the upper head silhouette.
def head(im):
    alpha=np.array(im)[:,:,3]>180
    ys,xs=np.where(alpha);top=int(ys.min());height=int(ys.max()-top+1)
    hy,hx=np.where(alpha[top:top+round(height*.40)])
    return float(hx.min()),float(hx.max()),float(top)
oh=[head(im) for im in old];nh=[head(im) for im in raw]
scale=float(np.median([r-l for l,r,t in oh]))/float(np.median([r-l for l,r,t in nh]))
targetx=float(np.median([(l+r)/2 for l,r,t in oh]));targety=float(np.median([t for l,r,t in oh]))
keys=[]
for i,(im,(l,r,t)) in enumerate(zip(raw,nh)):
    cel=Image.new('RGBA',(256,256));s=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS)
    cel.alpha_composite(s,(round(targetx-(l+r)/2*scale),round(targety-t*scale)))
    keys.extend([old[i],cel])
phases=[0,7,15,22,30,37,45,52,60];frames=[]
for i,key in enumerate(keys):
    key.save(dest/f'key-{i}.png')
    frames+=bake.interpolate(key,keys[(i+1)%8],phases[i+1]-phases[i],dest/'flow'/str(i))
atlas=Image.new('RGBA',(2048,2048));review=Image.new('RGB',(1280,768),'#fff8ed')
for i,im in enumerate(frames):
    box=im.getbbox();assert box and min(box[:2])>0 and max(box[2:])<256,(i,box)
    atlas.paste(im,(i%8*256,i//8*256));thumb=im.resize((128,128));review.paste(thumb,(i%10*128,i//10*128),thumb)
atlas.save(dest/'struggle.png');review.save(dest/'all-60.png')
print('BIRD_STAGED',a.species,a.style,flush=True)
