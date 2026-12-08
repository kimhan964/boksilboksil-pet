from pathlib import Path
import sys,json
import numpy as np
from PIL import Image,ImageFilter
P=Path(__file__).resolve().parent;S=P.parents[2];sys.path.insert(0,str(S/'tools'));import bake_wardrobe_v3 as bake
src=(P.parent/'hop/build_hop.py').read_text();exec(src[src.index('def ghost('):src.index('# Thirty cels')],globals()) if False else None
# Reuse component and eye measurement helpers without executing an earlier build.
h=(P.parent/'adult-build-v2/build_adult.py').read_text();exec(h[:h.index("names=['idle'")]);OUT=P
r=(P/'register_keys.py').read_text();exec(r[r.index('def measure('):r.index('sheet=Image.open')]);keys={k:Image.open(P/(k+'-registered.png')).convert('RGBA') for k in ['land','stretch','air','crouch']}
a=np.array(keys['air']);mask=a[:,:,3];interior=np.array(Image.fromarray(((mask>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0;fix=(mask>12)&(mask<230)&interior;count=int(fix.sum());a[fix,3]=255;keys['air']=Image.fromarray(a);keys['air'].save(P/'air-clean.png')
results=bake.interpolate(keys['land'],keys['stretch'],4,P/'rife-land-stretch');report=[]
for i,c in enumerate(results[1:]):
 c.save(P/f'rife{i}.png');a=np.array(c);alpha=a[:,:,3];inside=np.array(Image.fromarray(((alpha>12)*255).astype('uint8')).filter(ImageFilter.MinFilter(5)))>0;ghost=int(((alpha>12)&(alpha<230)&inside).sum());cc=components((a[:,:,:3].max(2)<85)&(alpha>230));eyes=[v for v in cc if 35<v['area']<350 and 90<v['cx']<185 and 80<v['cy']<185 and .5<(v['box'][2]-v['box'][0])/max(1,v['box'][3]-v['box'][1])<1.6];detached=len([v for v in components(alpha>128) if v['area']>10]);report.append(dict(index=i,ghost=ghost,eye_components=len(eyes),outline_components=detached,accepted=False,reason='pending visual review' if ghost==0 and len(eyes)==2 and detached==1 else 'ghost/duplicate component gate'))
(P/'rife_scores.json').write_text(json.dumps(dict(air_fixed=count,candidates=report),indent=2));print(report)
