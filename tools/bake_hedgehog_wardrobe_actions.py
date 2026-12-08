"""Stage new full-character activities without replacing the corrected limb banks."""
import argparse,json
from pathlib import Path
import bake_wardrobe_v3 as bake
from bake_wardrobe_actions import keys,TRACKS
p=argparse.ArgumentParser();p.add_argument('--style',choices=['vest','knit','apron'],required=True);a=p.parse_args()
style=a.style
source=bake.ROOT/'design/wardrobe-v3/actions/hedgehog/adult'
bake.WORK=Path('D:/CodexAssetArchive/boksilboksil/hedgehog-activities-work')
bake.DEST=bake.ROOT/'builds/wardrobe-actions/hedgehog/adult'
mapping=json.loads((source/'source-map.json').read_text())
homekeys=sum([keys(source/f'{style}-home{i}-generated.png',320) for i in range(3)],[])
banks={};spec={}
for i,m in enumerate(mapping['home']): banks.setdefault(m['bank'],[]).append(homekeys[i])
for bank,poses in banks.items():
    track=TRACKS[bank.removeprefix('home-')]
    phases=[round(i*59/(len(track)-1)) for i in range(len(track))];frames=[]
    for i in range(len(track)-1):
        frames+=bake.interpolate(poses[track[i]],poses[track[i+1]],phases[i+1]-phases[i],bake.WORK/style/bank/str(i))
    frames.append(poses[track[-1]])
    spec[bank]=bake.pack(frames,style,bank)
    spec[bank].update(padding=[0,0],reference_height=200,anchor=[160,276],source_key_count=6)
    print(style,bank,len(frames),flush=True)
slapmeta=json.loads((source/'slapstick-source.json').read_text())
slapkeys=keys(source/f'{style}-slapstick-generated.png',256)
for row,kind in enumerate(slapmeta['kinds']):
    poses=slapkeys[row*8:(row+1)*8];poses[-1]=poses[0].copy();frames=[]
    for i in range(7):
        frames+=bake.interpolate(poses[i],poses[i+1],slapmeta['phases'][i+1]-slapmeta['phases'][i],bake.WORK/style/kind/str(i))
    frames.append(poses[-1]);bank='silly-'+kind
    spec[bank]=bake.pack(frames,style,bank)
    spec[bank].update(reference_height=slapmeta['metadata']['reference_height'],anchor=[128,232],source_key_count=8,neutral_endpoints=frames[0].tobytes()==frames[-1].tobytes())
    print(style,bank,len(frames),flush=True)
(bake.DEST/f'{style}-activities-spec.json').write_text(json.dumps(spec,indent=2))
print('HEDGEHOG_ACTIVITIES_STAGED',style,sum(v['count'] for v in spec.values()),flush=True)
