"""Pack imagegen-edited whole poses through the existing animation pipeline.

Stage a new bank; do not overwrite the active manifest or previous artwork.
The generator removes the arms. This script only assembles/calibrates cels.
"""
import argparse, json
from pathlib import Path
from PIL import Image
import bake_wardrobe_v3 as bake
from bake_wardrobe_extras import keys, PAIRS

parser = argparse.ArgumentParser()
parser.add_argument('--species', choices=['squirrel', 'hedgehog', 'puppy', 'lamb'], default='squirrel')
parser.add_argument('--style', choices=['vest', 'knit', 'apron'], default='apron')
args = parser.parse_args()
species, style = args.species, args.style
source = bake.ROOT / 'design/wardrobe-v3/arm-cleanup-v1' / species
bake.WORK = Path('D:/CodexAssetArchive/boksilboksil/arm-cleanup-v1-work') / species
bake.DEST = bake.ROOT / 'builds/wardrobe-arm-cleanup-v1' / species / 'adult'
meta = json.loads((bake.ROOT / f'design/hold-transitions-v1/{species}/adult/poses.json').read_text())
core = keys(source / f'{style}-core-generated.png')
extra = keys(source / f'{style}-extras-generated.png')
spec = {}
for bank, indices, phases in [('walk',list(range(8)),[0,8,16,23,30,38,45,53,60]), ('struggle',list(range(8,12)),[0,15,30,45,60])]:
    frames = []
    for k, index in enumerate(indices):
        frames += bake.interpolate(core[index],core[indices[(k+1)%len(indices)]],phases[k+1]-phases[k],bake.WORK/style/bank/str(k))
    spec[bank] = bake.pack(frames,style,bank)
    print(bank, len(frames), flush=True)
spec['idle'] = bake.pack([core[12]],style,'idle')
spec['dizzy'] = bake.pack(extra[1:5],style,'dizzy')
spec['emotions'] = bake.pack(extra[5:9],style,'emotions')
poses = {'idle':core[12],'carry':extra[0],'dizzy0':extra[1],'dizzy3':extra[4],**{f'kick{i}':core[8+i] for i in range(4)}}
for name, cel in poses.items():
    calibration = meta[name]
    sx, sy = [200/calibration['height']*v for v in calibration['scale']]
    scaled = cel.resize((round(256*sx),round(256*sy)),Image.Resampling.LANCZOS)
    canvas = Image.new('RGBA',(384,384))
    canvas.alpha_composite(scaled,(64+round(128-calibration['anchor'][0]*sx),64+round(232-calibration['anchor'][1]*sy)))
    poses[name] = canvas
for name, (start,end) in PAIRS.items():
    frames = bake.interpolate(poses[start],poses[end],16,bake.WORK/style/('hold-'+name),endpoint=True)
    spec['hold-'+name] = bake.pack(frames,style,'hold-'+name)
    spec['hold-'+name].update(first_exact=frames[0].tobytes()==poses[start].tobytes(),last_exact=frames[-1].tobytes()==poses[end].tobytes())
    print('hold-'+name, len(frames), flush=True)
(bake.DEST/f'{style}-no-arms-spec.json').write_text(json.dumps(spec,indent=2),encoding='utf-8')
print('ARM_CLEANUP_STAGED',sum(s['count'] for s in spec.values()),flush=True)
